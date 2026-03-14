from src.constants import Architecture
from src.drawings.title_block.builders.ga_title_block_director import GaTitleBlockDirector
from src.drawings.title_block.definitions.system_info_definition import SystemInfo


class TestSystemContentBuilder:

    def test_build_row_specs_with_string_inverter_returns_correct_system_voltage(
            self, build_catalogue_string_inverter, build_config_string_inverter, project_information
    ):
        row_specs = SystemInfo(project_information, build_catalogue=build_catalogue_string_inverter,
                               build_config=build_config_string_inverter, facility_model={}).generate()

        row = next(
            (row for row in row_specs if (row.tag == 'SYSTEM VOLTAGE') and Architecture.DCAC in row.architectures),
            None
        )

        result = row.cells[1].value

        assert result == '1,500 V'

    def test_build_row_specs_with_string_inverter_returns_correct_string_count(
            self, build_catalogue_string_inverter, build_config_string_inverter, project_information
    ):
        row_specs = SystemInfo(project_information, build_catalogue=build_catalogue_string_inverter,
                               build_config=build_config_string_inverter, facility_model={}).generate()

        row = next((row for row in row_specs if row.tag == 'TOTAL NO. OF PV STRINGS'), None)

        result = row.cells[1].value

        assert result == '1,900'

    def test_build_row_specs_with_string_inverter_single_module_type_returns_correct_no_of_pv_modules(
            self, build_catalogue_string_inverter, build_config_string_inverter, project_information
    ):
        row_specs = SystemInfo(project_information, build_catalogue=build_catalogue_string_inverter,
                               build_config=build_config_string_inverter, facility_model={}).generate()

        row = next((row for row in row_specs if row.tag == 'TOTAL NO. OF PV MODULES'), None)

        result = row.cells[1].value

        assert result == '53,200'

    def test_build_row_specs_with_string_inverter_multi_tracker_type_returns_correct_no_of_pv_modules(
            self, run_definition_multi_tracker, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_tracker.get('build_catalogue', {}),
                               build_config=run_definition_multi_tracker.get('build_config', {}),
                               facility_model={}).generate()

        row = next((spec for spec in row_specs if spec.tag == 'TOTAL NO. OF PV MODULES'), None)

        result = row.cells[1].value

        # tracker a: 3 strings, 28 modules in series , 5001 off
        # tracker b: 2 strings, 28 modules in series , 393 off
        # tracker c: 1 strings, 28 modules in series , 651 off

        assert result == '460,320'

    def test_build_row_specs_with_string_inverter_multi_module_type_returns_correct_no_of_pv_modules(
            self, run_definition_multi_modules, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                               build_config=run_definition_multi_modules.get('build_config', {}),
                               facility_model={}).generate()

        type_1 = next(
            (row for row in row_specs for cell in row.cells if cell.value == 'TOTAL NO. OF PV MODULES TYPE 1'), None
        )
        type_2 = next(
            (row for row in row_specs for cell in row.cells if cell.value == 'TOTAL NO. OF PV MODULES TYPE 2'), None
        )

        result = [type_1.cells[1].value, type_2.cells[1].value]

        assert result == ['420,084', '40,236']

    def test_build_content_for_string_inverter_returns_pts_and_not_pcu(
            self, run_definition_multi_tracker, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_tracker.get('build_catalogue', {}),
                               build_config=run_definition_multi_tracker.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        pts = next((row for row in table if row[0]['value'] == 'TOTAL NO. OF PTSs'), None)
        pcu = next((row for row in table if row[0]['value'] == 'TOTAL NO. OF PCUs'), None)

        result = pts and not pcu

        assert result

    def test_build_content_for_single_module_returns_correct_entry(
            self, run_definition_multi_tracker, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_tracker.get('build_catalogue', {}),
                               build_config=run_definition_multi_tracker.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        result = next((row for row in table if row[0]['value'] == 'TOTAL NO. OF PV MODULES'), None)

        assert result

    def test_build_content_for_multi_modules_returns_correct_entries(
            self, run_definition_multi_modules, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_modules.get('build_catalogue', {}),
                               build_config=run_definition_multi_modules.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        module_1 = next((row for row in table if row[0]['value'] == 'TOTAL NO. OF PV MODULES TYPE 1'), None)
        module_2 = next((row for row in table if row[0]['value'] == 'TOTAL NO. OF PV MODULES TYPE 2'), None)
        module_3 = next((row for row in table if row[0]['value'] == 'TOTAL NO. OF PV MODULES'), None)

        result = module_1 and module_2 and not module_3

        assert result

    def test_build_content_for_multi_modules_in_series_returns_correct_entries(
            self, run_definition_multi_string_lengths, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_string_lengths.get('build_catalogue', {}),
                               build_config=run_definition_multi_string_lengths.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        length_1 = next(
            (row for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING TRACKER_A'), None)
        length_2 = next(
            (row for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING TRACKER_B'), None)
        length_3 = next(
            (row for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING'), None)

        result = length_1 and length_2 and not length_3

        assert result

    def test_build_content_for_single_modules_in_series_returns_correct_entries(
            self, run_definition_multi_tracker, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_tracker.get('build_catalogue', {}),
                               build_config=run_definition_multi_tracker.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        length_1 = next(
            (row for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING TRACKER_A'), None)
        length_2 = next(
            (row for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING TRACKER_B'), None)
        length_3 = next(
            (row for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING'), None)

        result = length_3 and not (length_1 and length_2)

        assert result

    def test_build_content_for_multi_modules_in_series_returns_correct_values(
            self, run_definition_multi_string_lengths, project_information
    ):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_string_lengths.get('build_catalogue', {}),
                               build_config=run_definition_multi_string_lengths.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        length_1 = next(
            (row[1]['value'] for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING TRACKER_A'), None)
        length_2 = next(
            (row[1]['value'] for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING TRACKER_B'), None)

        result = length_1 == '30' and length_2 == '28'

        assert result

    def test_build_content_for_single_modules_in_series_returns_correct_values(self, run_definition_multi_tracker,
                                                                               project_information):
        row_specs = SystemInfo(project_information,
                               build_catalogue=run_definition_multi_tracker.get('build_catalogue', {}),
                               build_config=run_definition_multi_tracker.get('build_config', {}),
                               facility_model={}).generate()

        table = GaTitleBlockDirector(, scale._build_table(row_specs, Architecture.DCAC)

        result = next((row[1]['value'] for row in table if row[0]['value'] == 'MODULES IN SERIES PER STRING'), None)

        assert result == '28'
