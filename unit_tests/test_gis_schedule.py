from src.gis_report.gis_schedule import GisSchedule


class TestGisSchedule:

    def test__component_wkt_when_called_with_component_returns_correct_string(
            self, dc_dc_run_definition, dc_dc_facility_and_block
    ):
        schedule = GisSchedule(
            run_definition=dc_dc_run_definition, facility_model=dc_dc_facility_and_block,
            with_offset=False, output_path="", version_tag=""
        )

        component_data = {'id': 'test', 'anchor_point': '-11678.782 -3103842.197 0.000', 'elevation': [5, 5, 10, 10]}

        result = schedule._component_wkt(component_data, 2.438, 6.058)

        assert result == ('POLYGON(( '
                          '-11672.724 -3103842.197 10.000, '
                          '-11672.724 -3103839.759 10.000, '
                          '-11678.782 -3103839.759 5.000, '
                          '-11678.782 -3103842.197 5.000, '
                          '-11672.724 -3103842.197 10.000))')
