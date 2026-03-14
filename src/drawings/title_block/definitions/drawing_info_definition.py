from dataclasses import dataclass
from typing import Any

from src.drawings.dxf_configuration import LOGO_PATH
from src.drawings.title_block.builders._title_block_section_template import TitleBlockSectionTemplate
from src.drawings.title_block.title_block_configuration import State, CellSpec, CellType, RowSpec
from src.drawings.utils import fmt


@dataclass
class DrawingInfoEntries:
    LOGO = 'LOGO'
    SCALE = 'SCALE'
    SIZE = 'SIZE'
    DESCRIPTION = 'DESCRIPTION'
    PROJECT = 'PROJECT'
    COMPANY = 'COMPANY'


class DrawingInfo(TitleBlockSectionTemplate):
    ORDER = [
        DrawingInfoEntries.LOGO,
        DrawingInfoEntries.SCALE,
        DrawingInfoEntries.DESCRIPTION,
        DrawingInfoEntries.PROJECT,
        DrawingInfoEntries.COMPANY,
    ]

    def __init__(
            self, project_information: dict[str, Any], build_catalogue: dict[str, Any], build_config,
            facility_model: dict[str, Any]
    ):
        super().__init__(project_information=project_information, build_config=build_config,
                         build_catalogue=build_catalogue, facility_model=facility_model)

    def _build_state(self) -> State:

        return {
            'logo': LOGO_PATH,
            'scale': 'NOT TO SCALE',
            'size': 'A1',
            'description': self._project_information.get('description', 'Description'),
            'project': self._project_information.get('project_name', 'Project'),
            'company': self._build_config.get('project_details', {}).get('company', 'Company')
        }

    def _build_row_definitions(self, state: State) -> list[RowSpec]:
        definitions = [
            RowSpec(
                tag=DrawingInfoEntries.LOGO,
                architectures=DrawingInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=fmt(value=state["logo"]),
                        cell_type=CellType.IMAGE,
                    )
                ]),
            RowSpec(
                tag=DrawingInfoEntries.SCALE,
                architectures=DrawingInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=DrawingInfoEntries.SCALE,
                        cell_type=CellType.ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["scale"]),
                        cell_type=CellType.ITEM_VALUE,
                    ),
                    CellSpec(
                        value=DrawingInfoEntries.SIZE,
                        cell_type=CellType.ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["size"]),
                        cell_type=CellType.ITEM_VALUE,
                    )
                ]),
            RowSpec(
                tag=DrawingInfoEntries.DESCRIPTION,
                architectures=DrawingInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=DrawingInfoEntries.DESCRIPTION,
                        cell_type=CellType.ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["description"]),
                        cell_type=CellType.ITEM_VALUE,
                    )
                ]),
            RowSpec(
                tag=DrawingInfoEntries.PROJECT,
                architectures=DrawingInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=DrawingInfoEntries.PROJECT,
                        cell_type=CellType.ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["project"]),
                        cell_type=CellType.ITEM_VALUE,
                    )
                ]),
            RowSpec(
                tag=DrawingInfoEntries.COMPANY,
                architectures=DrawingInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=DrawingInfoEntries.COMPANY,
                        cell_type=CellType.ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["company"]),
                        cell_type=CellType.ITEM_VALUE,
                    )
                ])
        ]

        return definitions
