from typing import Tuple

from matplotlib.axes import Axes

from src.constants import MM_PER_INCH
from src.drawings.dxf_configuration import CanvasArea
from src.drawings.title_block.cells import TitleCell, ImageCell, EmptyCell, TextCell, NoCell, LegendSymbolCell
from src.drawings.title_block.title_block_configuration import CELL_CONFIG, REL_TABLE_WIDTH, TitleSection
from src.drawings.title_block.title_block_configuration import IsoBorderDimensions, CellType
from src.utils.converters import mm_to_points


class TitleBlockRenderer:

    def __init__(self, canvas: CanvasArea, scale: float, ax, paper_size):
        self._ax = ax
        self._paper_size = paper_size
        self._title_area = canvas
        self._scale = scale

    def render(self, title: TitleSection, table: TitleSection, legend: TitleSection = None) -> None:

        self._draw_title_area_border(self._ax, self._title_area)
        y0 = self._render_section(title, self._ax, self._title_area)

        table_area = CanvasArea(
            x0=self._title_area.x0 + ((1 - REL_TABLE_WIDTH) * self._title_area.width) / 2,
            y0=y0,
            width=REL_TABLE_WIDTH * self._title_area.width,
            height=self._title_area.height
        )

        y0 = self._render_section(table, self._ax, table_area)

        legend_area = CanvasArea(
            x0=table_area.x0,
            y0=y0,
            width=self._title_area.width,
            height=self._title_area.height - y0
        )

        if legend:
            self._render_section(legend, self._ax, legend_area)

    def _draw_title_area_border(self, ax: Axes, area_size: CanvasArea):
        border = TitleCell(area_size, self._scale, self._paper_size)
        border.make(ax, mm_to_points(IsoBorderDimensions.thickness))

    def _render_section(self, content: TitleSection, ax: Axes, area_size: CanvasArea) -> float:
        height = 0
        y0 = area_size.y0
        for row in reversed(content):
            row_extent = sum([len(cell.get('value', 0)) for cell in row])
            x0 = area_size.x0
            for cell in row:

                cell_type = cell.get('type', None)
                if cell_type is CellType.NONE:
                    continue

                cell_config = CELL_CONFIG.get(cell_type, {}).get('cell', {})
                content_config = CELL_CONFIG.get(cell_type, {}).get('content', {})

                height = cell_config.get('height', 0) / MM_PER_INCH / self._paper_size[1]
                value = cell.get('value', "")
                cell_fraction = cell_config.get('fraction', 0)
                fraction = (
                    cell_fraction
                    if cell_fraction
                    else len(value) / row_extent
                    if row_extent
                    else 1
                )
                cell_size = CanvasArea(x0, y0, width=fraction * area_size.width, height=height)
                line_width = CELL_CONFIG.get(cell_type, {}).get('cell', {}).get('line_width', 0.5)

                factory = self._cell_factory(
                    cell_type=cell_type, cell_size=cell_size, paper_size_in=self._paper_size, **content_config
                )
                factory.make(ax, value, line_width)

                x0 += cell_size.width
            y0 += height
        return y0

    def _cell_factory(
            self,
            cell_type: CellType,
            cell_size: CanvasArea,
            paper_size_in: Tuple[float, float],
            **kwargs
    ):
        if cell_type is CellType.IMAGE:
            return ImageCell(cell_size, self._scale, paper_size_in, **kwargs)
        if cell_type is CellType.LEGEND_SYMBOL:
            return LegendSymbolCell(cell_size, self._scale, paper_size_in)
        if cell_type is CellType.SEPERATOR:
            return EmptyCell(cell_size, self._scale, paper_size_in)
        if cell_type is CellType.NONE:
            return NoCell(cell_size, self._scale, paper_size_in)
        return TextCell(cell_size, self._scale, paper_size_in, **kwargs)
