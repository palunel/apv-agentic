from src.constants import Architecture
from src.drawings.title_block.definitions.equipment_info_definition import EquipmentInfo, EquipmentInfoEntries


class TestEquipmentInfoBuilder:

    def test_generate_with_string_inverter_returns_correct_module(
            self, build_catalogue_string_inverter, build_config_string_inverter, project_information
    ):
        row_specs = EquipmentInfo(project_information, build_catalogue=build_catalogue_string_inverter,
                                  build_config=build_config_string_inverter, facility_model={}).generate()

        row = next(
            (row for row in row_specs if
             (row.tag == EquipmentInfoEntries.PV_MODULE) and Architecture.DCAC in row.architectures),
            None
        )

        result = row.cells[1].value

        assert result == 'TRINASOLAR TSM-DEG19RC.20-550'

    def test_generate_with_multiple_modules_return_correct_values(
            self, run_definition_multi_modules, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                                  build_config=run_definition_multi_modules.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE]

        result = {rows[0].cells[1].value, rows[1].cells[1].value}

        assert result == {'CANADIANSOLAR OTHER MODEL', 'CANADIANSOLAR CS7N-715TB-AG-715'}

    def test_generate_with_string_inverter_return_correct_inverter_rating(
            self, run_definition_multi_modules, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                                  build_config=run_definition_multi_modules.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.INVERTER_RATING]

        result = rows[0].cells[1].value

        assert result == '330 kW'

    def test_generate_with_central_inverter_return_correct_inverter_rating(
            self, run_definition_central_inverter, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_central_inverter.get('build_catalogue', {}),
                                  build_config=run_definition_central_inverter.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.INVERTER_RATING]

        result = rows[0].cells[1].value

        assert result == '6,250 kW'

    def test_generate_with_single_module_return_correct_module_type(
            self, run_definition_central_inverter, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_central_inverter.get('build_catalogue', {}),
                                  build_config=run_definition_central_inverter.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE]

        result = rows[0].cells[0].value

        assert result == 'PV MODULE'

    def test_generate_with_single_module_return_correct_module_name(
            self, run_definition_central_inverter, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_central_inverter.get('build_catalogue', {}),
                                  build_config=run_definition_central_inverter.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE]

        result = rows[0].cells[1].value

        assert result == 'CANADIANSOLAR CS7N-715TB-AG-715'

    def test_generate_with_single_module_return_correct_module_power(
            self, run_definition_central_inverter, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_central_inverter.get('build_catalogue', {}),
                                  build_config=run_definition_central_inverter.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE_POWER]

        result = rows[0].cells[1].value

        assert result == '715 Wp'

    def test_generate_with_single_module_return_correct_dimensions(
            self, run_definition_central_inverter, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_central_inverter.get('build_catalogue', {}),
                                  build_config=run_definition_central_inverter.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE_DIMS]

        result = rows[0].cells[1].value

        assert result == '2.384 x 1.303 x 0.033 m'

    def test_generate_with_multi_modules_return_correct_module_types(
            self, run_definition_multi_modules, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                                  build_config=run_definition_multi_modules.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE]

        type_1 = rows[0].cells[0].value
        type_2 = rows[1].cells[0].value

        result = {type_1, type_2}

        assert result == {'PV MODULE TYPE 1', 'PV MODULE TYPE 2'}

    def test_generate_with_multi_modules_return_correct_module_names(
            self, run_definition_multi_modules, project_information
    ):
        row_specs = EquipmentInfo(project_information,
                                  build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                                  build_config=run_definition_multi_modules.get('build_config', {}),
                                  facility_model={}).generate()

        rows = [row for row in row_specs if row.tag == EquipmentInfoEntries.PV_MODULE]

        type_1 = rows[0].cells[1].value
        type_2 = rows[1].cells[1].value

        result = {type_1, type_2}

        assert result == {'CANADIANSOLAR CS7N-715TB-AG-715', 'CANADIANSOLAR OTHER MODEL'}

    def test_generate_with_multi_modules_return_correct_order(
            self, run_definition_multi_modules, project_information
    ):
        info = EquipmentInfo(project_information,
                             build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                             build_config=run_definition_multi_modules.get('build_config', {}),
                             facility_model={})

        info.ORDER = [
            EquipmentInfoEntries.INVERTER_MANUFACTURER,
            EquipmentInfoEntries.INVERTER_MODEL,
            EquipmentInfoEntries.INVERTER_RATING,
            EquipmentInfoEntries.PV_MODULE,
        ]

        row_specs = info.generate()

        result = [row.tag for row in row_specs]

        assert result == [
            'INVERTER MANUFACTURER',
            'INVERTER MODEL',
            'INVERTER RATING',
            'PV MODULE',
            'PV MODULE POWER',
            'PV MODULE DIMENSIONS',
            'PV MODULE',
            'PV MODULE POWER',
            'PV MODULE DIMENSIONS',

        ]
