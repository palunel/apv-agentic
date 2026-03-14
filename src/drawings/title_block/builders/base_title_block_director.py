from ezdxf.document import Drawing
from matplotlib.axes import Axes

from src.constants import Architecture
from src.drawings.dxf_configuration import CanvasArea
from src.drawings.title_block.builders.title_block_renderer import TitleBlockRenderer
from src.drawings.title_block.title_block_configuration import RowSpec, CellType, TitleSection, BuildModel, \
    TitleSectionContent


class BaseTitleBlockDirector:

    def __init__(self, title_area: CanvasArea, scale: float):
        self._title_area = title_area
        self._scale = scale

    def construct(self, project_information: BuildModel, build_config: BuildModel, build_catalogue: BuildModel,
                  drawing: Drawing, facility: BuildModel, canvas_area: CanvasArea, paper_size: tuple[float, float],
                  ax: Axes) -> None:
        pass

    def _construct(
            self,
            title_section: TitleSectionContent,
            table_sections: TitleSectionContent,
            legend_section: TitleSectionContent,
            project_information: BuildModel, build_config: BuildModel,
            build_catalogue: BuildModel, drawing: Drawing, facility_model: BuildModel,
            canvas_area: CanvasArea, paper_size: tuple[float, float], ax: Axes
    ) -> None:
        architecture = Architecture(build_config['site']['architecture'])
        title_content = self._get_title_content(
            title_section, architecture, build_catalogue, build_config, facility_model, project_information
        )
        table_content = self._get_table_content(
            table_sections, architecture, build_catalogue, build_config, facility_model, project_information
        )
        legend_content = self._get_legend_content(
            legend_section, architecture, build_catalogue, build_config, facility_model, project_information, drawing
        )
        title_block = TitleBlockRenderer(canvas=canvas_area, scale=self._scale, ax=ax, paper_size=paper_size)
        title_block.render(title=title_content, table=table_content, legend=legend_content)

    def _get_title_content(
            self,
            title_section: TitleSectionContent,
            architecture: Architecture,
            build_catalogue: BuildModel,
            build_config: BuildModel,
            facility_model: BuildModel,
            project_information: BuildModel
    ) -> TitleSection:
        title_section = next(iter(title_section), [])
        content = []
        content += self._build_table(title_section['title'](
            project_information,
            build_catalogue=build_catalogue,
            build_config=build_config,
            facility_model=facility_model
        ).generate(), architecture)

        return content

    def _get_table_content(
            self,
            table_sections: TitleSectionContent,
            architecture: Architecture,
            build_catalogue: BuildModel,
            build_config: BuildModel,
            facility_model: BuildModel,
            project_information: BuildModel
    ) -> TitleSection:
        content = []
        for section in reversed(table_sections):
            name = next(iter(section.keys()))
            builder = next(iter(section.values()))
            content += [[{"type": CellType.HEADING, "value": name}]] if name else []
            content += self._build_table(
                builder(
                    project_information,
                    build_catalogue=build_catalogue,
                    build_config=build_config,
                    facility_model=facility_model
                ).generate(), architecture)
            content += [[{"type": CellType.SEPERATOR, "value": ''}]]

        return content

    def _get_legend_content(
            self, legend_section: TitleSectionContent, architecture: Architecture,
            build_catalogue: BuildModel, build_config: BuildModel, facility_model: BuildModel,
            project_information: BuildModel, drawing: Drawing
    ) -> TitleSection:
        legend_section = next(iter(legend_section), [])
        builder = next(iter(legend_section.values()), None)
        content = self._build_table(
            builder(
                project_information,
                build_catalogue,
                build_config,
                facility_model,
                drawing
            ).generate(), architecture)

        return content

    def _build_table(self, rows: list[RowSpec], architecture: Architecture) -> TitleSection:
        return [[
            {'type': cell.cell_type, 'value': cell.value}
            for cell in row.cells
        ] for row in rows if row.resolve(architecture)]


