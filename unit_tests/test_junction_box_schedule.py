from unittest.mock import patch

from src.schedule_reports.junction_box_schedule_model import JunctionBoxScheduleModel


class TestJunctionBoxSchedule:

    def test_make_when_called_returns_correct_jb_values(
            self, dc_dc_run_definition, junction_boxes_dcdc, mvs_dcdc):

        with patch("src.schedule_reports.junction_box_schedule_model.get_facility_model") as mock_get_facility_model:
            mock_get_facility_model.return_value = {'junction_boxes': junction_boxes_dcdc, "mvs": mvs_dcdc}
            jb_schedule_model = JunctionBoxScheduleModel(dc_dc_run_definition)
            result = jb_schedule_model.make()

            assert result["version_tag"] == "v1.1.0"
            assert result["junction_boxes"] == {'dc_combiner_box': [{'ac_power': None,
                                                                     'block_id': '1',
                                                                     'dc_power': 293440,
                                                                     'id': '1-CB1',
                                                                     'input_1': 'BK-1_TS-0_TR0-TL0_S0',
                                                                     'input_10': 'BK-1_TS-0_TR4-TL0_S1',
                                                                     'input_11': 'BK-1_TS-0_TR5-TL0_S0',
                                                                     'input_12': 'BK-1_TS-0_TR5-TL0_S1',
                                                                     'input_13': 'BK-1_TS-0_TR6-TL0_S0',
                                                                     'input_14': 'BK-1_TS-0_TR6-TL0_S1',
                                                                     'input_15': 'BK-1_TS-0_TR7-TL0_S0',
                                                                     'input_16': 'BK-1_TS-0_TR7-TL0_S1',
                                                                     'input_2': 'BK-1_TS-0_TR0-TL0_S1',
                                                                     'input_3': 'BK-1_TS-0_TR1-TL0_S0',
                                                                     'input_4': 'BK-1_TS-0_TR1-TL0_S1',
                                                                     'input_5': 'BK-1_TS-0_TR2-TL0_S0',
                                                                     'input_6': 'BK-1_TS-0_TR2-TL0_S1',
                                                                     'input_7': 'BK-1_TS-0_TR3-TL0_S0',
                                                                     'input_8': 'BK-1_TS-0_TR3-TL0_S1',
                                                                     'input_9': 'BK-1_TS-0_TR4-TL0_S0',
                                                                     'inputs_utilised': 16,
                                                                     'number': None,
                                                                     'x': -5.91,
                                                                     'y': -22208.408,
                                                                     'z': 0.0}],
                                                'pcu': [{'ac_power': 6874000,
                                                         'block_id': '1',
                                                         'dc_power': 7336000,
                                                         'id': '1-PCU01',
                                                         'input_1': 'CB1',
                                                         'input_10': 'CB10',
                                                         'input_11': 'CB11',
                                                         'input_12': 'CB12',
                                                         'input_13': 'CB13',
                                                         'input_14': 'CB14',
                                                         'input_15': 'CB15',
                                                         'input_16': 'CB16',
                                                         'input_17': 'CB17',
                                                         'input_18': 'CB18',
                                                         'input_19': 'CB19',
                                                         'input_2': 'CB2',
                                                         'input_20': 'CB20',
                                                         'input_3': 'CB3',
                                                         'input_4': 'CB4',
                                                         'input_5': 'CB5',
                                                         'input_6': 'CB6',
                                                         'input_7': 'CB7',
                                                         'input_8': 'CB8',
                                                         'input_9': 'CB9',
                                                         'inputs_utilised': 20,
                                                         'number': None,
                                                         'x': -6.565,
                                                         'y': -22196.608,
                                                         'z': 0.0}]}
