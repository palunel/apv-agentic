from typing import Any

from ezdxf.document import Drawing

from src.constants import Architecture
from src.drawings.title_block.title_block_configuration import State, RowSpec


class TitleBlockSectionTemplate:
    ORDER = []
    ALL_ARCHS = [Architecture.DCDC, Architecture.DCACAC, Architecture.DCAC]

    def __init__(self, project_information, build_config: dict[str, Any], build_catalogue: dict[str, Any],
                 facility_model: dict[str, Any], drawing: Drawing = None):
        self._project_information = project_information
        self._facility = facility_model
        self._build_catalogue = build_catalogue
        self._build_config = build_config
        self._drawing= drawing
        self._architecture = Architecture(build_config.get('site', {}).get('architecture'))

    def generate(self) -> list[RowSpec]:
        state = self._build_state()
        definitions = self._build_row_definitions(state)
        definitions = self._sort_row_definitions(definitions)
        return definitions

    def _build_state(self) -> State:
        pass

    def _build_row_definitions(self, state: State) -> list[RowSpec]:
        pass

    def _sort_row_definitions(self, definitions: list[RowSpec]) -> list[RowSpec]:
        if self.ORDER:
            definitions.sort(key=lambda definition: next(
                (i for i, name in enumerate(self.ORDER) if definition.tag.startswith(name)), float('inf')
            ))
        return definitions
