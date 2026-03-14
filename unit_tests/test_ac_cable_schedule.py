from unittest.mock import patch

from src.schedule_reports.ac_cable_schedule_model import AcCableScheduleModel


class TestAcCableSchedule:

    def test_make_when_called_returns_correct_ac_cable_values(self, dc_ac_ac_run_definition, ac_cables,
                                                              junction_boxes_dcacac):

        with patch("src.schedule_reports.ac_cable_schedule_model.get_facility_model") as mock_get_facility_model:
            mock_get_facility_model.return_value = {'ac_cables': ac_cables, 'junction_boxes': junction_boxes_dcacac}
            ac_cable_schedule_model = AcCableScheduleModel(dc_ac_ac_run_definition)
            result = ac_cable_schedule_model.make()

            assert result["version_tag"] == "v1.1.0"
            assert result['ac_cables'] == {'ac_string_cable': [{'ac_circuit_volt_drop': 178.68843190908547,
                                                                'ac_circuit_volt_drop_percent': 22.336053988635687,
                                                                'bending_radius': 12.0,
                                                                'block_id': '1',
                                                                'buried_circuit_length': 186.848,
                                                                'cable_length': 573.42144,
                                                                'circuit_length': 191.14048,
                                                                'circuit_power_loss': 4810.62360064,
                                                                'circuit_power_loss_percent': 1.3666544320000003,
                                                                'circuit_volt_drop': 10.933235456000002,
                                                                'circuit_volt_drop_percent': 1.3666544320000003,
                                                                'cores': 1,
                                                                'current': 254.03411844343535,
                                                                'destination': '1-CB2',
                                                                'id': 'PCU01.CB2-INV1',
                                                                'impedance': 0.00013000000000000002,
                                                                'inverters_in_subarray_circuit': 16,
                                                                'manufacturer': 'HELOKABEL',
                                                                'model': 'output cable',
                                                                'number': None,
                                                                'outside_diameter': 0,
                                                                'power': 352000,
                                                                'resistance_90': 0.00013000000000000002,
                                                                'size': 300.0,
                                                                'source': '1-INV1',
                                                                'subarray_circuit_volt_drop': 167.75519645308546,
                                                                'subarray_circuit_volt_drop_percent': 20.96939955663568,
                                                                'voltage': 800,
                                                                'power_loss': None,
                                                                'power_loss_percent': None,
                                                                'volt_drop': None,
                                                                'volt_drop_percent': None,
                                                                }],
                                           'ac_subarray_cable': [{'ac_circuit_volt_drop': 68.4850369202565,
                                                                  'ac_circuit_volt_drop_percent': 8.560629615032063,
                                                                  'bending_radius': 12.0,
                                                                  'block_id': '6',
                                                                  'buried_circuit_length': 99.24,
                                                                  'cable_length': 102.6564,
                                                                  'circuit_length': 102.6564,
                                                                  'circuit_power_loss': 212495.79149568,
                                                                  'circuit_power_loss_percent': 6.707569176,
                                                                  'circuit_volt_drop': 59.2849614642565,
                                                                  'circuit_volt_drop_percent': 7.410620183032062,
                                                                  'cores': 1,
                                                                  'current': 2286.307065990918,
                                                                  'destination': '6-PCU06',
                                                                  'id': 'PCU06-CB2',
                                                                  'impedance': 0.00014583552379307315,
                                                                  'inverters_in_subarray_circuit': None,
                                                                  'manufacturer': 'HELOKABEL',
                                                                  'model': 'output cable',
                                                                  'number': None,
                                                                  'outside_diameter': 0,
                                                                  'power': None,
                                                                  'resistance_90': 0.000132,
                                                                  'size': 300.0,
                                                                  'source': '6-CB2',
                                                                  'subarray_circuit_volt_drop': None,
                                                                  'subarray_circuit_volt_drop_percent': None,
                                                                  'voltage': None,
                                                                  'power_loss': None,
                                                                  'power_loss_percent': None,
                                                                  'volt_drop': None,
                                                                  'volt_drop_percent': None,
                                                                  }]}

