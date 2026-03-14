from dataclasses import dataclass
from typing import Any

from src.constants import Architecture
from src.drawings.title_block.builders._title_block_section_template import TitleBlockSectionTemplate
from src.drawings.title_block.title_block_configuration import State, CellSpec, CellType, RowSpec
from src.drawings.utils import fmt


@dataclass
class EquipmentInfoEntries:
    PV_MODULE = 'PV MODULE'
    PV_MODULE_POWER = 'PV MODULE POWER'
    PV_MODULE_DIMS = 'PV MODULE DIMENSIONS'
    INVERTER_MANUFACTURER = 'INVERTER MANUFACTURER'
    INVERTER_MODEL = 'INVERTER MODEL'
    INVERTER_RATING = 'INVERTER RATING'


class EquipmentInfo(TitleBlockSectionTemplate):
    ORDER = [
        EquipmentInfoEntries.PV_MODULE,
        EquipmentInfoEntries.INVERTER_MANUFACTURER,
        EquipmentInfoEntries.INVERTER_MODEL,
        EquipmentInfoEntries.INVERTER_RATING,
    ]

    def __init__(
            self, project_information: dict[str, Any], build_catalogue: dict[str, Any], build_config,
            facility_model: dict[str, Any]
    ):
        super().__init__(project_information=project_information, build_config=build_config,
                         build_catalogue=build_catalogue, facility_model=facility_model)

    def _build_state(self) -> State:

        if self._architecture in [Architecture.DCAC, Architecture.DCACAC]:
            return {
                'inverter_manufacturer': self._build_catalogue.get('string_inverter', {}).get('manufacturer',
                                                                                              "SI Manufacturer"),
                'inverter_model': self._build_catalogue.get('string_inverter', {}).get('model', "SI Model"),
                'inverter_rating': self._build_catalogue.get('string_inverter', {}).get('ac_power_30', "0")
            }

        return {
            'inverter_manufacturer': self._build_catalogue.get('pcu', {}).get('manufacturer', "SI Manufacturer"),
            'inverter_model': self._build_catalogue.get('pcu', {}).get('model', "SI Model"),
            'inverter_rating': self._build_catalogue.get('pcu', {}).get('ac_power', "0")
        }


    def _build_row_definitions(self, state: State) -> list[RowSpec]:
        definitions = [
            RowSpec(
                tag=EquipmentInfoEntries.INVERTER_MANUFACTURER,
                architectures=EquipmentInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=EquipmentInfoEntries.INVERTER_MANUFACTURER,
                        cell_type=CellType.TABLE_ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["inverter_manufacturer"]),
                        cell_type=CellType.TABLE_ITEM_VALUE,
                    )
                ]),
            RowSpec(
                tag=EquipmentInfoEntries.INVERTER_MODEL,
                architectures=EquipmentInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=EquipmentInfoEntries.INVERTER_MODEL,
                        cell_type=CellType.TABLE_ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=state["inverter_model"]),
                        cell_type=CellType.TABLE_ITEM_VALUE,
                    )
                ]),
            RowSpec(
                tag=EquipmentInfoEntries.INVERTER_RATING,
                architectures=EquipmentInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=EquipmentInfoEntries.INVERTER_RATING,
                        cell_type=CellType.TABLE_ITEM_NAME,
                    ),
                    CellSpec(
                        value=fmt(value=fmt(value=state["inverter_rating"], unit='kW', dec=0)),
                        cell_type=CellType.TABLE_ITEM_VALUE,
                    )
                ])
        ]

        definitions.extend(self._get_module_row_spec())

        return definitions

    def _get_module_row_spec(self) -> list[RowSpec]:
        architectures = EquipmentInfo.ALL_ARCHS
        modules = self._get_modules()
        module_count = len(modules)
        rows = []

        for module_no, module in enumerate(modules.values()):
            infix = "" if module_count == 1 else  f' TYPE {module_no + 1}'
            pv_module = f'{module.get('manufacturer', 'Module Manufacturer')} {module.get('model', 'Module Model')}'
            rows += [
                RowSpec(
                    tag=EquipmentInfoEntries.PV_MODULE,
                    architectures=architectures,
                    cells=[
                        CellSpec(
                            value=f'PV MODULE{infix}',
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(pv_module.upper()),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                ),
                RowSpec(
                    tag=EquipmentInfoEntries.PV_MODULE_POWER,
                    architectures=architectures,
                    cells=[
                        CellSpec(
                            value=f'PV MODULE{infix} POWER',
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=module.get('power_peak', 0), unit='Wp', dec=0),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                ),
                RowSpec(
                    tag=EquipmentInfoEntries.PV_MODULE_DIMS,
                    architectures=architectures,
                    cells=[
                        CellSpec(
                            value=f'PV MODULE{infix} DIMENSIONS',
                            cell_type=CellType.TABLE_ITEM_NAME,
                        ),
                        CellSpec(
                            value=fmt(value=module.get('dimensions'), unit='m'),
                            cell_type=CellType.TABLE_ITEM_VALUE,
                        )]
                )
            ]

        return rows

    def _get_modules(self) -> dict[str, Any]:
        modules = {}
        trackers = self._build_catalogue.get('trackers', {})
        for number, (tracker_name, tracker) in enumerate(trackers.items()):
            module = tracker.get('pv_module', {})
            manufacturer = module.get('manufacturer', 'OEM')
            model = module.get('model', 'model')
            module_key = f"{manufacturer}-{model}"
            modules.setdefault(module_key, {
                'number': number + 1,
                'manufacturer': manufacturer,
                'model': model,
                'power_peak': module.get('power_peak', 0),
                'dimensions': f"{module.get('length', 0):.3f} x {module.get('width', 0):.3f} x {module.get('height', 0):.3f}",
            })

        return modules
