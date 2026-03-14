from dataclasses import dataclass
from typing import Any

from src.constants import Architecture
from src.drawings.title_block.builders._title_block_section_template import TitleBlockSectionTemplate
from src.drawings.title_block.title_block_configuration import State, CellSpec, CellType, RowSpec
from src.drawings.utils import fmt


@dataclass
class SystemInfoEntries:
    SYSTEM_TYPE = 'SYSTEM TYPE'
    SYSTEM_VOLTAGE = 'SYSTEM VOLTAGE'
    PV_TABLE_CONFIGURATION = 'PV TABLE CONFIGURATION'
    PITCH = 'PITCH'
    MODULES_IN_SERIES_PER_STRING = 'MODULES IN SERIES PER STRING'
    TOTAL_NO_OF_PV_STRINGS = 'TOTAL NO. OF PV STRINGS'
    TOTAL_NO_OF_PV_MODULES = 'TOTAL NO. OF PV MODULES'
    TOTAL_NO_OF_DC_COMBINER_BOXES = 'TOTAL NO. OF DC COMBINER BOXES'
    TOTAL_NO_OF_STRING_INVERTERS = 'TOTAL NO. OF STRING INVERTERS'
    TOTAL_NO_OF_AC_COMBINER_BOXES = 'TOTAL NO. OF AC COMBINER BOXES'
    TOTAL_NO_OF_PTSs = 'TOTAL NO. OF PTSs'
    TOTAL_NO_OF_PCUs = 'TOTAL NO. OF PCUs'
    PLANT_AC_POWER = 'PLANT AC POWER'
    PLANT_DC_POWER = 'PLANT DC POWER'
    DC_AC_RATIO = 'DC/AC RATIO'


class SystemInfo(TitleBlockSectionTemplate):
    ORDER = [
        SystemInfoEntries.SYSTEM_TYPE,
        SystemInfoEntries.SYSTEM_VOLTAGE,
        SystemInfoEntries.PV_TABLE_CONFIGURATION,
        SystemInfoEntries.PITCH,
        SystemInfoEntries.MODULES_IN_SERIES_PER_STRING,
        SystemInfoEntries.TOTAL_NO_OF_PV_STRINGS,
        SystemInfoEntries.TOTAL_NO_OF_PV_MODULES,
        SystemInfoEntries.TOTAL_NO_OF_DC_COMBINER_BOXES,
        SystemInfoEntries.TOTAL_NO_OF_STRING_INVERTERS,
        SystemInfoEntries.TOTAL_NO_OF_AC_COMBINER_BOXES,
        SystemInfoEntries.TOTAL_NO_OF_PTSs,
        SystemInfoEntries.TOTAL_NO_OF_PCUs,
        SystemInfoEntries.PLANT_AC_POWER,
        SystemInfoEntries.PLANT_DC_POWER,
        SystemInfoEntries.DC_AC_RATIO,

    ]

    def __init__(self, project_information, build_catalogue: dict[str, Any], build_config,
                 facility_model: dict[str, Any]):
        super().__init__(project_information, build_config=build_config, build_catalogue=build_catalogue,
                         facility_model=facility_model)

    def _build_state(self) -> State:
        trackers = self._build_catalogue.get("trackers", {})
        first_tracker_key = next(iter(trackers), None)
        tracker = trackers.get(first_tracker_key, {}) if first_tracker_key else {}
        sizing = self._build_config.get("sizing", {})
        string_count_dict = sizing.get("string_count", {}) or {}

        return {
            'system_voltage_dcdc': (self._build_catalogue.get('pcu', {}) or {}).get('dc_voltage', 0),
            'system_voltage_dcac': (self._build_catalogue.get('string_inverter', {}) or {}).get('dc_voltage', 0),
            'dc_ac_ratio': sizing.get("dc_ac_ratio_actual", 0),
            'ac_power': sizing.get("ac_power_actual", 0),
            'dc_power': sizing.get("dc_power_actual", 0),
            'pts_count': sizing.get("pts_count", 0),
            'pcu_count': sizing.get("pcu_count", 0),
            'string_inverter_count': sizing.get('string_inverter_count', 0),
            'dc_combiner_box_count': sizing.get('dc_combiner_box_count', 0),
            'ac_combiner_box_count': sizing.get('ac_combiner_box_count', 0),
            'string_count': sum(string_count_dict.values()) if isinstance(string_count_dict, dict) else 0,
            'modules_in_series': 0,
            'pitch': self._build_config.get("pv_array_geometry", {}).get("pitch", ""),
            'pv_table_config': tracker.get("module_layout", "")

        }

    def _build_row_definitions(self, state: State) -> list[RowSpec]:
        specs = [
            RowSpec(tag=SystemInfoEntries.SYSTEM_VOLTAGE,
                    architectures=[Architecture.DCDC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.SYSTEM_VOLTAGE,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["system_voltage_dcdc"], unit="V"),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )
                    ]),
            RowSpec(tag=SystemInfoEntries.SYSTEM_VOLTAGE,
                    architectures=[Architecture.DCACAC, Architecture.DCAC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.SYSTEM_VOLTAGE,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["system_voltage_dcac"], unit="V"),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )
                    ]),
            RowSpec(tag=SystemInfoEntries.SYSTEM_TYPE,
                    architectures=[Architecture.DCDC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.SYSTEM_TYPE,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value="CENTRAL INVERTER"),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )
                    ]),
            RowSpec(tag=SystemInfoEntries.SYSTEM_TYPE,
                    architectures=[Architecture.DCAC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.SYSTEM_TYPE,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value="STRING INVERTER"),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )
                    ]),
            RowSpec(tag=SystemInfoEntries.SYSTEM_TYPE,
                    architectures=[Architecture.DCACAC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.SYSTEM_TYPE,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value="STRING INVERTER WITH AC COMBINER BOXES"),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )
                    ]),
            RowSpec(tag=SystemInfoEntries.DC_AC_RATIO,
                    architectures=SystemInfo.ALL_ARCHS,
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.DC_AC_RATIO,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["dc_ac_ratio"], dec=2),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )
                    ]),
            RowSpec(tag=SystemInfoEntries.PLANT_AC_POWER,
                    architectures=SystemInfo.ALL_ARCHS,
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.PLANT_AC_POWER,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["ac_power"], unit='kVA'),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.PLANT_DC_POWER,
                    architectures=SystemInfo.ALL_ARCHS,
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.PLANT_DC_POWER,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["dc_power"], unit='kWp'),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.TOTAL_NO_OF_PTSs,
                    architectures=[Architecture.DCACAC, Architecture.DCAC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.TOTAL_NO_OF_PTSs,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["pts_count"]),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )])
            ,
            RowSpec(tag=SystemInfoEntries.TOTAL_NO_OF_PCUs,
                    architectures=[Architecture.DCDC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.TOTAL_NO_OF_PCUs,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ), CellSpec(
                            value=fmt(value=state['pcu_count']),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.TOTAL_NO_OF_DC_COMBINER_BOXES,
                    architectures=[Architecture.DCDC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.TOTAL_NO_OF_DC_COMBINER_BOXES,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state['dc_combiner_box_count']),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.TOTAL_NO_OF_STRING_INVERTERS,
                    architectures=[Architecture.DCACAC, Architecture.DCAC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.TOTAL_NO_OF_STRING_INVERTERS,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state['string_inverter_count']),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.TOTAL_NO_OF_AC_COMBINER_BOXES,
                    architectures=[Architecture.DCACAC],
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.TOTAL_NO_OF_AC_COMBINER_BOXES,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state['ac_combiner_box_count']),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.TOTAL_NO_OF_PV_STRINGS,
                    architectures=SystemInfo.ALL_ARCHS,
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.TOTAL_NO_OF_PV_STRINGS,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state["string_count"]),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.PITCH,
                    architectures=SystemInfo.ALL_ARCHS,
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.PITCH,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=state['pitch'], unit='m', dec=2),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    ),
            RowSpec(tag=SystemInfoEntries.PV_TABLE_CONFIGURATION,
                    architectures=SystemInfo.ALL_ARCHS,
                    cells=[
                        CellSpec(
                            value=SystemInfoEntries.PV_TABLE_CONFIGURATION,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=str(state['pv_table_config']).upper()),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                    )
        ]
        specs.extend(self._get_module_row_spec(SystemInfoEntries.TOTAL_NO_OF_PV_MODULES))
        specs.extend(self._get_string_length_row_spec(SystemInfoEntries.MODULES_IN_SERIES_PER_STRING))

        return specs

    def _get_module_row_spec(self, name: str) -> list[RowSpec]:
        architectures = SystemInfo.ALL_ARCHS
        modules = self._get_modules()
        if len(modules) == 1:
            return [
                RowSpec(
                    tag=name,
                    architectures=architectures,
                    cells=[
                        CellSpec(
                            value=name,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=modules[next(iter(modules.keys()))].get('count', 0)),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                )
            ]

        return [
            RowSpec(
                tag=name,
                architectures=architectures,
                cells=[
                    CellSpec(
                        value=f'{name} TYPE {module.get('number', 0)}',
                        cell_type=CellType.TABLE_ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(module.get('count', 0)),
                        cell_type=CellType.TABLE_ITEM_VALUE,
                    )]
            ) for module in modules.values()
        ]

    def _get_modules(self) -> dict[str, Any]:
        modules = {}
        trackers = self._build_catalogue.get('trackers', {})
        tracker_count = self._build_config.get('sizing', {}).get('tracker_count', {})
        for number, (tracker_name, tracker) in enumerate(trackers.items()):
            module = tracker.get('pv_module', {})
            manufacturer = module.get('manufacturer', 'OEM')
            model = module.get('model', 'model')
            module_key = f"{manufacturer}-{model}"
            modules.setdefault(module_key, {
                'number': number + 1,
                'count': 0
            })
            count = (
                    tracker.get('number_of_strings', 0) *
                    tracker.get('modules_in_series', 0) *
                    tracker_count.get(tracker_name, 0)
            )
            modules[module_key]['count'] += count

        return modules

    def _get_string_length_row_spec(self, name) -> list[RowSpec]:
        architectures = SystemInfo.ALL_ARCHS
        string_lengths = self._get_string_lengths()
        if len(string_lengths) == 1:
            return [
                RowSpec(
                    tag=name,
                    architectures=architectures,
                    cells=[
                        CellSpec(
                            value=name,
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=next(iter(string_lengths.keys()))),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                )
            ]
        return [
            RowSpec(
                tag=name,
                architectures=architectures,
                cells=[
                    CellSpec(
                        value=f'{name} {tracker_name.upper()}',
                        cell_type=CellType.TABLE_ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=length),
                        cell_type=CellType.TABLE_ITEM_VALUE,
                    )]
            ) for length, tracker_name in string_lengths.items()
        ]

    def _get_string_lengths(self) -> dict[str, Any]:
        string_lengths = {}
        trackers = self._build_catalogue.get('trackers', {})
        for tracker_name, tracker in trackers.items():
            string_lengths.setdefault(tracker.get('modules_in_series', 0), tracker_name)
        return string_lengths
