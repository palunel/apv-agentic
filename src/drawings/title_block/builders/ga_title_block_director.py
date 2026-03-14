from ezdxf.document import Drawing
from matplotlib.axes import Axes

from src.drawings.dxf_configuration import CanvasArea
from src.drawings.title_block.builders.base_title_block_director import BaseTitleBlockDirector
from src.drawings.title_block.definitions.drawing_info_definition import DrawingInfo
from src.drawings.title_block.definitions.equipment_info_definition import EquipmentInfo
from src.drawings.title_block.definitions.legend_info_definition import LegendInfo
from src.drawings.title_block.definitions.system_info_definition import SystemInfo
from src.drawings.title_block.title_block_configuration import BuildModel


class GaTitleBlockDirector(BaseTitleBlockDirector):

    def __init__(self, title_area: CanvasArea, scale: float):
        super().__init__(title_area, scale)

    def construct(
            self, project_information: BuildModel, build_config: BuildModel, build_catalogue: BuildModel,
            drawing: Drawing, facility: BuildModel, canvas_area: CanvasArea, paper_size: tuple[float, float],
            ax: Axes
    ) -> None:
        title_section = [{'title': DrawingInfo}]
        table_sections = [
            {'EQUIPMENT INFO': EquipmentInfo},
            {'SYSTEM INFO': SystemInfo},
        ]
        legend_section = [{'legend': LegendInfo}]
        self._construct(
            title_section=title_section, table_sections=table_sections,
            legend_section=legend_section, project_information=project_information,
            build_config=build_config, build_catalogue=build_catalogue, drawing=drawing,
            facility_model=facility, canvas_area=canvas_area, paper_size=paper_size, ax=ax
        )
