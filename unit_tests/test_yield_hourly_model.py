from src.yield_report.yield_hourly_model import YieldHourlyModel


class TestYieldHourlyModel:

    def setup_method(self):
        self._test_hourly_data = {
            'index': ['2021-01-01 10:00:00', '2023-02-01 11:00:00', '2016-06-01 12:00:00'],
            'columns': ['ghi', 'dhi', 'temp_air', 'temp_cell', 'g_poa', 'energy_production'],
            'data': [[500.11111, 60.11111, 5.11111, 20.11111, 550.11111, 6000000.11111],
                     [600, 70, 10, 26, 650, 7500000], [0, 0, 8, 0, 0, 0]],
        }

    def test_make_returns_correctly_formatted_hourly_yield_and_metadata(self, dc_ac_run_definition, project_mock_data):
        hourly_yield_model = YieldHourlyModel(dc_ac_run_definition, project_mock_data, self._test_hourly_data, 'v0.0.0')
        result = hourly_yield_model.make()

        assert result['hourly_results'].to_dict(orient='split') == {
            'index': ['2021-01-01 10:00:00', '2023-02-01 11:00:00', '2016-06-01 12:00:00'],
            'columns': [
                'Global Horizontal Irradiance [W/m²]', 'Diffuse Horizontal Irradiance [W/m²]',
                'Air Temperature [°C]', 'Cell Temperature [°C]',
                'Global Plane of Array Irradiance [W/m²]', 'Energy Production [Wh]'
            ],
            'data': [
                [500.111, 60.111, 5.11, 20.11, 550.111, 6000000.111],
                [600.0, 70.0, 10.0, 26.0, 650.0, 7500000.0], [0.0, 0.0, 8.0, 0.0, 0.0, 0.0]
            ]
        }

        assert result['metadata'] == [
            '#Project Name: 123', '#Iteration Name: test_tag', '#Latitude [°]: -28.357947',
            '#Longitude [°]: 21.573014', '#Altitude [m]: 500', '#Timezone: Etc/GMT+2',
            '#Solar Resource TMY: PVGIS-ERA5', '#TMY Years: 2016-2023', '#v0.0.0'
        ]
