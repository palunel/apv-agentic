from src.yield_report.yield_report_model import YieldReportModel


class TestYieldReportModel:

    def test__get_site_parameters_when_called_returns_correct_values(self, yield_results, dc_ac_run_definition):
        model = YieldReportModel(yield_results, dc_ac_run_definition, version_tag="")
        result = model._get_site_parameters()

        assert result == {'site_parameters': {'altitude': 668.0,
                                              'average_temp': '12.10',
                                              'latitude': '-28.357947',
                                              'longitude': '21.573014',
                                              'max_temp': 32.05,
                                              'min_temp': -13.33,
                                              'solar_source': 'PVGIS-ERA5',
                                              'timezone': 'UTC',
                                              'tmy_years': '2005-2023',
                                              'projection': 'utm_zone_13n'}}

    def test__get_system_parameters_when_called_returns_correct_values(self, yield_results, dc_ac_run_definition):
        model = YieldReportModel(yield_results, dc_ac_run_definition, version_tag="")
        result = model._get_system_parameters()

        assert result == {'system_parameters': {'albedo': '0.200',
                                                'architecture': 'String Inverter',
                                                'axis_azimuth': 0,
                                                'axis_tilt': 0,
                                                'backtracking': True,
                                                'bifaciality_factor': '',
                                                'bifaciality_factor_tracker_main': 0.7,
                                                'bifaciality_factor_tracker_alt': 0.7,
                                                'dc_ac_ratio': 1.15,
                                                'gcr': '',
                                                'gcr_tracker_main': 0.477,
                                                'gcr_tracker_alt': 0.560,
                                                'height': 1.5,
                                                'max_angle': '+/-55',
                                                'mv_voltage': 33.0,
                                                'pitch': '7.00',
                                                'width': '',
                                                'width_tracker_main': 2.384,
                                                'width_tracker_alt': 2.974}}
