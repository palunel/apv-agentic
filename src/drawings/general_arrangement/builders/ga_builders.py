from typing import Tuple

import contextily as ctx
import xyzservices as xyz
from ezdxf import bbox as ezbbox
from ezdxf.addons.drawing import config, RenderContext as EzDxfRenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.document import Drawing
from matplotlib import pyplot as plt, patches
from matplotlib.axes import Axes
from xyzservices import providers

from src.constants import DPI, MM_PER_INCH
from src.drawings.base_drawing_builder import BaseDrawingBuilder
from src.drawings.border import IsoBorder, IsoReferenceGrid
from src.drawings.dxf_configuration import ModelExtents, CanvasArea, DxfLineWeights, PaperSizeInches, DxfColoursPdf
from src.drawings.title_block.builders.ga_title_block_director import GaTitleBlockDirector
from src.drawings.title_block.title_block_configuration import TitleBlockDimensions


class GaDxfBuilder(BaseDrawingBuilder):

    def make(self, file_name: str, **kwargs) -> None:
        self._build_drawing()
        self._drawing.saveas(file_name)


class GaPdfBuilder(BaseDrawingBuilder):

    def __init__(self, run_definition, project_information, facility_model: dict, layers: list[str], version_tag: str,
                 colours, kml_geometry: dict | None = None, include_image: bool = False,
                 paper_size: tuple[float, float] = PaperSizeInches.A1.value):
        super().__init__(run_definition, project_information, facility_model, layers, version_tag, colours,
                         kml_geometry, include_image)
        self._colours: DxfColoursPdf = colours
        self._paper_size = paper_size

    def make(self, file_name: str, **kwargs) -> None:
        self._build_drawing()
        self._to_pdf(file_name=file_name)

    def _to_pdf(self, file_name: str):

        fig, ax = self._create_drawing_area()
        layout = self._render_layout_to_axes(self._drawing, ax)
        model = self._get_layout_extents(layout)
        canvas_area = self._create_canvas(fig, ax, self._paper_size)
        drawing_area, title_area = self._get_drawing_areas(canvas_area, self._paper_size)
        scale = self._model_to_figure_scale(model, drawing_area)

        self._update_with_title_block(title_area, scale, ax, self._paper_size)

        x_lim, y_lim = self._fit_view_to_usable_area(model, canvas_area)
        ax.set_xlim(*x_lim)
        ax.set_ylim(*y_lim)

        if self._include_image:
            self._add_satellite_image(ax, canvas_area)

        self._save_pdf(fig, file_name)

    def _create_drawing_area(self):
        fig = plt.figure()
        ax = fig.add_axes((0, 0, 1, 1))
        ax.set_aspect("equal", adjustable="datalim")
        ax.axis("off")
        return fig, ax

    def _render_layout_to_axes(self, drawing: Drawing, ax):
        layout = drawing.modelspace()

        cfg = config.Configuration(
            lineweight_scaling=DxfLineWeights.scaling,
            min_lineweight=DxfLineWeights.min_weight,
        )
        context = EzDxfRenderContext(drawing)
        backend = MatplotlibBackend(ax)
        Frontend(context, backend, config=cfg).draw_layout(layout)
        return layout

    def _create_canvas(self, fig, ax, paper_size: Tuple[float, float]) -> CanvasArea:
        border = IsoBorder()
        border.add_to_figure(fig, ax, paper_size)
        IsoReferenceGrid().add_to_figure(fig, paper_size)

        x0, y0, width, height = border.drawing_area_fraction(paper_size)

        return CanvasArea(
            x0=x0,
            y0=y0,
            width=width,
            height=height,
        )

    def _update_with_title_block(self, canvas_area: CanvasArea, scale, ax: Axes, paper_size: tuple[float, float]):

        GaTitleBlockDirector(title_area=canvas_area, scale=scale).construct(
            project_information=self._project_information,
            build_config=self._build_config,
            build_catalogue=self._build_catalogue,
            drawing=self._drawing,
            facility=self._facility,
            canvas_area=canvas_area,
            paper_size=paper_size,
            ax=ax
        )

    def _get_layout_extents(self, layout) -> ModelExtents:
        cache = ezbbox.Cache()
        box = ezbbox.extents(layout, cache=cache)
        if not box.has_data:
            raise ValueError("Could not compute extents for layout.")

        x_min, y_min, _ = box.extmin
        x_max, y_max, _ = box.extmax
        return ModelExtents(x_min=x_min, y_min=y_min, x_max=x_max, y_max=y_max)

    def _model_to_figure_scale(self, model: ModelExtents, drawing_area: CanvasArea) -> float:
        if model.aspect > drawing_area.aspect:
            new_width = model.width
        else:
            new_width = model.height * drawing_area.aspect
        return 1.0 / new_width

    def _fit_view_to_usable_area(
            self,
            model: ModelExtents,
            drawing_area: CanvasArea,
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        """
        Fits model extents to the given area (figure fraction units) and centers
        the drawing in that area.
        """
        target_aspect = drawing_area.aspect

        if model.aspect > drawing_area.aspect:
            new_width = model.width
            new_height = model.width / drawing_area.aspect
        else:
            new_height = model.height
            new_width = model.height * drawing_area.aspect

        area_center_x_fig = drawing_area.x0 + drawing_area.width / 2
        area_center_y_fig = drawing_area.y0 + drawing_area.height / 2

        page_center_x_fig = 0.5
        page_center_y_fig = 0.5

        dx_fig = area_center_x_fig - page_center_x_fig
        dy_fig = area_center_y_fig - page_center_y_fig

        center_x = model.center_x - dx_fig * new_width
        center_y = model.center_y - dy_fig * new_height

        x_lim = (center_x - new_width / 2, center_x + new_width / 2)
        y_lim = (center_y - new_height / 2, center_y + new_height / 2)
        return x_lim, y_lim

    def _add_satellite_image(self, ax: Axes, canvas_area: CanvasArea):

        PLACE_HOLDER = "" * 13

        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        extent = (x1 - x0)

        new_x0 = x0 - extent * 0.5
        new_x1 = x1 + extent * 0.5

        ax.set_xlim(new_x0, new_x1)

        crs = self._kml_geometry.get('crs', {}).get('name', '')

        ESRI_WORLD_IMAGERY = xyz.TileProvider(
            name="Esri_WorldImagery",
            url="https://server.arcgisonline.com/ArcGIS/rest/services/"
                "World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attribution=f"{PLACE_HOLDER}{providers.Esri.WorldImagery.attribution}",
            zoom=15
        )
        ctx.add_basemap(
            ax,
            source=ESRI_WORLD_IMAGERY,
            crs=crs,
        )

        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)

        img = ax.images[-1]

        clip_rect = patches.Rectangle(
            (canvas_area.x0, canvas_area.y0),
            canvas_area.width,
            canvas_area.height,
            transform=ax.transAxes
        )
        img.set_clip_path(clip_rect)

    def _save_pdf(self, fig, file_name: str):
        fig.savefig(
            file_name,
            format="pdf",
            dpi=DPI,
            pad_inches=0,
        )
        plt.close(fig)

    def _get_drawing_areas(self, canvas: CanvasArea, paper_size: tuple[float, float]) -> tuple[CanvasArea, CanvasArea]:

        paper_width = paper_size[0] * MM_PER_INCH
        title_block_width = TitleBlockDimensions().width / paper_width

        if title_block_width >= canvas.width:
            raise ValueError("Title column width exceeds border drawing width.")

        title_block_area = CanvasArea(
            x0=canvas.x0 + (canvas.width - title_block_width),
            y0=canvas.y0,
            width=title_block_width,
            height=canvas.height,
        )
        drawing_area = CanvasArea(
            x0=canvas.x0,
            y0=canvas.y0,
            width=canvas.width - title_block_width,
            height=canvas.height,
        )
        return drawing_area, title_block_area
