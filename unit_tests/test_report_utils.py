import pytest
from autopv_projects import ProjectInformationResponse

from src.report_utils import format_round
from src.file_manager import get_report_file_name
from src.utils.converters import UnitConverter, NumberFormatter


class TestReportUtils:
    @pytest.fixture
    def project_information(self):
        return ProjectInformationResponse(
            project_id='abc',
            project_name='Test Project',
            project_state='active',
            company_id='def',
            client_id='ghi',
            created_on='2025-11-12T07:15:18.771387',
            location='South Africa',
        )

    def test_f_round_when_called_with_number_between_0_point_0_1_and_10_returns_3_decimal_places(self):
        number = 0.1234321

        result = format_round(number)

        assert result == 0.123

    def test_f_round_when_called_with_number_between_0_point_0_1_and_negative_10_returns_3_decimal_places(self):
        number = -0.1234321
        result = format_round(number)

        assert result == -0.123

    def test_f_round_when_called_with_number_less_than_0_point_0_1_returns_scientific_notation(self):
        number = 0.0001234

        result = format_round(number)

        assert result == "1.234e-4"

    def test_f_round_when_called_with_negative_number_less_than_0_point_0_1_returns_scientific_notation(self):
        number = -0.000012546534321

        result = format_round(number)

        assert result == "-1.255e-5"


    def test_unit_conversion_mm_grom_m_when_called_returns_correct_value(self):
        converter = UnitConverter()

        result = converter.mm_from_m(123456.7895)

        assert result == 123456790


    def test_unit_conversion_m_grom_m_when_called_returns_correct_value(self):
        converter = UnitConverter()

        result = converter.m_from_m(123456.7885345)

        assert result == 123456.789

    def test_unit_conversion_compact_when_called_with_trailing_zeros_returns_correct_value(self):
        formatter = NumberFormatter()

        result = formatter.compact(56.788500)

        assert result == "56.7885"

    def test_unit_conversion_compact_when_called_with_no_trailing_zeros_returns_correct_value(self):
        formatter = NumberFormatter()

        result = formatter.compact(56.788502)

        assert result == "56.788502"

    def test_get_report_file_name_when_called_with_empty_run_definition_returns_only_project_and_report_name(self, project_information):
        run_definition = {}

        result = get_report_file_name(project_information, run_definition, "APV report", ".apv")

        assert result == "Test Project - APV report.apv"

    def test_get_report_file_name_when_called_with_project_and_iteration_returns_full_file_name(self, project_information):
        project_information.project_name = 'Test Project'
        run_definition = {"tag": "It 2"}

        result = get_report_file_name(project_information, run_definition, "APV report", ".apv")

        assert result == "Test Project - It 2 - APV report.apv"
