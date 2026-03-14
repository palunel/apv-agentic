from src.design_summary_report.design_summary_model import DesignSummaryModel


class TestDesignSummaryModel:

    def test__get_site_parameters_when_called_with_DcDc_facility_return_correct_output(self, dc_dc_run_definition,
                                                                                       dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_site_parameters()

        assert result == [{'parameter': 'Latitude, Longitude',
                           'unit': None,
                           'value': '-28.357947, 21.573014'},
                          {'parameter': 'Altitude', 'unit': 'm', 'value': '0.0'},
                          {'parameter': 'Coordinate Reference System', 'unit': None, 'value': 'utm_zone_13n'},
                          {'parameter': 'Time Zone', 'unit': None, 'value': 'Etc/GMT+2'},
                          {'parameter': 'Minimum Temperature', 'unit': '°C', 'value': '17.50'},
                          {'parameter': 'Average Temperature', 'unit': '°C', 'value': '23.00'},
                          {'parameter': 'Maximum Temperature', 'unit': '°C', 'value': '27.20'},
                          {'parameter': 'Global Horizontal Irradiance',
                           'unit': 'W/m²',
                           'value': '159.14'},
                          {'parameter': 'Diffuse Irradiance', 'unit': 'W/m²', 'value': 62.42},
                          {'parameter': 'Average Wind Speed', 'unit': 'm/s', 'value': 1.36},
                          {'parameter': 'Meteorological Data Source', 'unit': None, 'value': 'merra2'}]

    def test__get_key_equipment_when_called_with_DcDc_facility_return_correct_output(self, dc_dc_run_definition,
                                                                                     dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_key_equipment("001")

        assert result == [
            {"parameter": "DC Combiner Box Type", "value": "Sungrow, PVS-24MH-24", "unit": None},
            {"parameter": "PCU Type", "value": "Sungrow, SG6250HV-MV-32", "unit": None},
            {"parameter": "PCU Rating", "value": '6,250.0', "unit": "kVA"}
        ]

    def test__get_pv_array_details_when_called_with_DcDc_facility_return_correct_output(self, dc_dc_run_definition,
                                                                                        dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_pv_array_details()

        assert result == {
            "pv_modules":
                [{"parameter": "PV Module Type 1", "value": "Risen, RSM132-8-650BMDG-650", "unit": None},
                 {"parameter": "PV Module Power Type 1 (at STC)", "value": '650.0', "unit": "Wp"},
                 {"parameter": "PV Module Dimensions Type 1", "value": "2.348 x 1.303 x 0.035",
                  "unit": "m"}
                 ],
            "pv_trackers": [
                {"parameter": "PV Tracker Type 1", "value": "NXTracker Single-Row 1P 3S-30M",
                 "unit": None},
                {'parameter': 'Module orientation Type 1', 'unit': None, 'value': '1P'},
                {'parameter': 'Gap Between PV Modules Type 1', 'unit': 'm', 'value': '0.020'},
                {'parameter': 'PV Modules in Series per String Type 1', 'unit': None, 'value': 30},
                {"parameter": "PV Tracker Type 2", "value": "NXTracker Single-Row 1P 3S-30M",
                 "unit": None},
                {'parameter': 'Module orientation Type 2', 'unit': None, 'value': '1P'},
                {'parameter': 'Gap Between PV Modules Type 2', 'unit': 'm', 'value': '0.020'},
                {'parameter': 'PV Modules in Series per String Type 2', 'unit': None, 'value': 30}
            ]
        }

    def test__get_system_details_when_called_with_DcDc_facility_return_correct_output(self, dc_dc_run_definition,
                                                                                      dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_system_details("001")

        assert result == [{'parameter': 'Plant Architecture', 'unit': None, 'value': 'Central Inverter'},
                          {'parameter': 'Pitch', 'unit': 'm', 'value': '7.00'},
                          {'parameter': 'Road Width (Internal | Perimeter)',
                           'unit': 'm',
                           'value': '4 | 3'},
                          {'parameter': 'Major Corridor Width', 'unit': 'm', 'value': '20.00'},
                          {'parameter': 'Total PV Strings', 'unit': None, 'value': '7,943'},
                          {'parameter': 'Total PV Modules', 'unit': None, 'value': '190,632'},
                          {'parameter': 'Total Trackers', 'unit': None, 'value': '2,818'},
                          {'parameter': 'Total PV Tracker Piles', 'unit': None, 'value': '48,169'},
                          {'parameter': 'Total DC Combiner Boxes', 'unit': None, 'value': '506'},
                          {'parameter': 'No. of PV Blocks', 'unit': None, 'value': '28'},
                          {'parameter': 'Plant DC Power (25°C)', 'unit': 'MWdc', 'value': '51.92'},
                          {'parameter': 'Plant AC Power (30°C)', 'unit': 'MWac', 'value': '41.75'},
                          {'parameter': 'Assumed Power Factor', 'unit': None, 'value': 1.0},
                          {'parameter': 'DC/AC Ratio (25°C / 30°C)', 'unit': None, 'value': 1.15}]

    def test__get_electrical_tags_when_called_with_DcDc_facility_return_correct_tags(self, dc_dc_run_definition,
                                                                                     dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_tags("001")

        assert result == {
            "general": [
                {"parameter": "System DC Voltage", "unit": "Vdc"},
                {"parameter": "System LVac Voltage", "unit": "Vac"},
                {"parameter": "DC String Cable Type & Size", "unit": "mm\u00b2"},
                {"parameter": "DC Sub Array Cable Type & Size", "unit": "mm\u00b2"},
            ],
            "dc": [
                {'parameter': 'Max DC Circuit Length', "unit": "m"},
                {"parameter": "Total DC Power Loss", "unit": "kWdc"},
                {"parameter": "Total DC Power Loss", "unit": "%"},
                {"parameter": "Max DC Voltage Drop", "unit": "%"},
            ],
            "dc_string_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
            "dc_sub_array_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
        }

    def test__get_electrical_values_when_called_with_DcDc_facility_return_correct_values(self, dc_dc_run_definition,
                                                                                         dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_values("001")

        assert result == {'dc': [{'value': '1,183'},
                                 {'value': '1,276'},
                                 {'value': 1.071},
                                 {'value': 4.052}],
                          'dc_string_cables': [{'value': '856,152'},
                                               {'value': '994.5'},
                                               {'value': '674.5'},
                                               {'value': '1.299'},
                                               {'value': 2.296}],
                          'dc_sub_array_cables': [{'value': '131,722'},
                                                  {'value': 994.5},
                                                  {'value': 601.4},
                                                  {'value': '1.158'},
                                                  {'value': 2.296}],
                          'general': [{'value': '1,500'},
                                      {'value': '600.0'},
                                      {'value': 'Al, 400.0'},
                                      {'value': 'Al, 400.0'}]}

    def test__get_electrical_tags_and__get_electrical_values_when_called_with_DcDc_facility_return_matching_keys(self,
                                                                                                                 dc_dc_run_definition,
                                                                                                                 dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        tags = design_summary_model._get_electrical_tags("001")
        values = design_summary_model._get_electrical_values("001")

        assert tags.keys() == values.keys()

    def test__get_electrical_details_when_called_with_DcDc_facility_returns_correct_output(self, dc_dc_run_definition,
                                                                                           dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_details("001")

        assert result == {'dc': [{'parameter': 'Max DC Circuit Length', 'unit': 'm', 'value': '1,183'},
                                 {'parameter': 'Total DC Power Loss', 'unit': 'kWdc', 'value': '1,276'},
                                 {'parameter': 'Total DC Power Loss', 'unit': '%', 'value': 1.071},
                                 {'parameter': 'Max DC Voltage Drop', 'unit': '%', 'value': 4.052}],
                          'dc_string_cables': [{'parameter': 'Total Length of Cables',
                                                'unit': 'm',
                                                'value': '856,152'},
                                               {'parameter': 'Max Circuit Length',
                                                'unit': 'm',
                                                'value': '994.5'},
                                               {'parameter': 'Total Power Loss',
                                                'unit': 'kWdc',
                                                'value': '674.5'},
                                               {'parameter': 'Total Power Loss',
                                                'unit': '%',
                                                'value': '1.299'},
                                               {'parameter': 'Max Voltage Drop',
                                                'unit': '%',
                                                'value': 2.296}],
                          'dc_sub_array_cables': [{'parameter': 'Total Length of Cables',
                                                   'unit': 'm',
                                                   'value': '131,722'},
                                                  {'parameter': 'Max Circuit Length',
                                                   'unit': 'm',
                                                   'value': 994.5},
                                                  {'parameter': 'Total Power Loss',
                                                   'unit': 'kWdc',
                                                   'value': 601.4},
                                                  {'parameter': 'Total Power Loss',
                                                   'unit': '%',
                                                   'value': '1.158'},
                                                  {'parameter': 'Max Voltage Drop',
                                                   'unit': '%',
                                                   'value': 2.296}],
                          'general': [{'parameter': 'System DC Voltage',
                                       'unit': 'Vdc',
                                       'value': '1,500'},
                                      {'parameter': 'System LVac Voltage',
                                       'unit': 'Vac',
                                       'value': '600.0'},
                                      {'parameter': 'DC String Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Al, 400.0'},
                                      {'parameter': 'DC Sub Array Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Al, 400.0'}], }

    def test__get_block_tags_when_called_with_DcDc_facility_return_correct_tags(self, dc_dc_run_definition,
                                                                                dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_block_tags("001")

        assert result == {
            "general": [
                {"parameter": "No. of PV Strings", "unit": None},
                {"parameter": "No. of PV Modules", "unit": None},
                {"parameter": "No. of Trackers", "unit": None},
                {"parameter": "No. of Piles", "unit": None},
                {"parameter": "No. of DC Combiners", "unit": None},
            ],
            "dc": [
                {'parameter': 'Max DC Circuit Length', "unit": "m"},
                {"parameter": "Total DC Power Loss", "unit": "kWdc"},
                {"parameter": "Total DC Power Loss", "unit": "%"},
                {"parameter": "Max DC Voltage Drop", "unit": "%"},
            ],
            "dc_string_cables": [
                {"parameter": "No. of Cables", "unit": None},
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
            "dc_sub_array_cables": [
                {"parameter": "No. of Cables", "unit": None},
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
        }

    def test__get_block_values_when_called_with_DcDc_facility_return_correct_values(self, dc_dc_run_definition,
                                                                                    dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        result = design_summary_model._get_block_values("001")["1"]

        assert result == {'dc': [{'value': '632.1'},
                                 {'value': '42.54'},
                                 {'value': 1.009},
                                 {'value': 1.824}],
                          'dc_string_cables': [{'value': '281'},
                                               {'value': '30,234'},
                                               {'value': '458.0'},
                                               {'value': '23.82'},
                                               {'value': '0.046'},
                                               {'value': 0.835}],
                          'dc_sub_array_cables': [{'value': '18'},
                                                  {'value': '4,300'},
                                                  {'value': 458.0},
                                                  {'value': 18.73},
                                                  {'value': '0.036'},
                                                  {'value': 0.835}],
                          'general': [{'value': '281'},
                                      {'value': '6,744'},
                                      {'value': '94'},
                                      {'value': '1,687'},
                                      {'value': '18'}], }

    def test__get_block_tags_and__get_block_values_when_called_with_DcDc_facility_return_matching_keys(self,
                                                                                                       dc_dc_run_definition,
                                                                                                       dc_dc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_dc_run_definition, dc_dc_facility_and_block, version_tag='0')
        tags = design_summary_model._get_block_tags("001")
        values = design_summary_model._get_block_values("001")["1"]

        assert tags.keys() == values.keys()

    def test__get_site_parameters_when_called_with_DcAc_facility_return_correct_output(self, dc_ac_run_definition,
                                                                                       DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_site_parameters()

        assert result == [{'parameter': 'Latitude, Longitude',
                           'unit': None,
                           'value': '-28.357947, 21.573014'},
                          {'parameter': 'Altitude', 'unit': 'm', 'value': '500.0'},
                          {'parameter': 'Coordinate Reference System', 'unit': None, 'value': 'utm_zone_13n'},
                          {'parameter': 'Time Zone', 'unit': None, 'value': 'Etc/GMT+2'},
                          {'parameter': 'Minimum Temperature', 'unit': '°C', 'value': '17.50'},
                          {'parameter': 'Average Temperature', 'unit': '°C', 'value': '23.00'},
                          {'parameter': 'Maximum Temperature', 'unit': '°C', 'value': '27.20'},
                          {'parameter': 'Global Horizontal Irradiance',
                           'unit': 'W/m²',
                           'value': '159.14'},
                          {'parameter': 'Diffuse Irradiance', 'unit': 'W/m²', 'value': 62.42},
                          {'parameter': 'Average Wind Speed', 'unit': 'm/s', 'value': 1.36},
                          {'parameter': 'Meteorological Data Source', 'unit': None, 'value': 'merra2'}]

    def test__get_key_equipment_when_called_with_DcAc_facility_return_correct_output(self, dc_ac_run_definition,
                                                                                     DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_key_equipment("010")

        assert result == [
            {"parameter": "Inverter Type", "value": "Sungrow, SG250HX-24", "unit": None},
            {"parameter": "Inverter Rating (30°C)", "value": '250.0', "unit": "kVA"},
            {"parameter": "PTS Type", "value": "Sungrow, MVS6750-LV-30", "unit": None},
            {"parameter": "PTS Rating", "value": "6,750.0", "unit": 'kVA'}
        ]

    def test__get_pv_array_details_when_called_with_DcAc_facility_return_correct_output(self, dc_ac_run_definition,
                                                                                        DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_pv_array_details()

        assert result == {
            "pv_modules": [
                {"parameter": "PV Module Type 1", "value": "Risen, RSM132-8-650BMDG-650", "unit": None},
                {"parameter": "PV Module Power Type 1 (at STC)", "value": '650.0', "unit": "Wp"},
                {"parameter": "PV Module Dimensions Type 1", "value": "2.348 x 1.303 x 0.035", "unit": "m"}
            ],
            "pv_trackers": [{"parameter": "PV Tracker Type 1", "value": "NXTracker Single-Row 1P 3S-30M", "unit": None},
                            {'parameter': 'Module orientation Type 1', 'unit': None, 'value': '1P'},
                            {'parameter': 'Gap Between PV Modules Type 1', 'unit': 'm', 'value': '0.020'},
                            {'parameter': 'PV Modules in Series per String Type 1', 'unit': None, 'value': 30},
                            {"parameter": "PV Tracker Type 2", "value": "NXTracker Single-Row 1P 3S-30M", "unit": None},
                            {'parameter': 'Module orientation Type 2', 'unit': None, 'value': '1P'},
                            {'parameter': 'Gap Between PV Modules Type 2', 'unit': 'm', 'value': '0.020'},
                            {'parameter': 'PV Modules in Series per String Type 2', 'unit': None, 'value': 30}
                            ]}

    def test__get_system_details_when_called_with_DcAc_facility_return_correct_output(self, dc_ac_run_definition,
                                                                                      DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_system_details("010")

        assert result == [{'parameter': 'Plant Architecture', 'unit': None, 'value': 'String Inverter'},
                          {'parameter': 'Pitch', 'unit': 'm', 'value': '7.00'},
                          {'parameter': 'Road Width (Internal | Perimeter)',
                           'unit': 'm',
                           'value': '4 | 3'},
                          {'parameter': 'Major Corridor Width', 'unit': 'm', 'value': '20.00'},
                          {'parameter': 'Total PV Strings', 'unit': None, 'value': '7,943'},
                          {'parameter': 'Total PV Modules', 'unit': None, 'value': '238,290'},
                          {'parameter': 'Total Trackers', 'unit': None, 'value': '2,818'},
                          {'parameter': 'Total PV Tracker Piles', 'unit': None, 'value': '34,590'},
                          {'parameter': 'Total String Inverters', 'unit': None, 'value': '504'},
                          {'parameter': 'No. of PV Blocks', 'unit': None, 'value': '28'},
                          {'parameter': 'Plant DC Power (25°C)', 'unit': 'MWdc', 'value': '51.92'},
                          {'parameter': 'Plant AC Power (30°C)', 'unit': 'MWac', 'value': '41.75'},
                          {'parameter': 'Assumed Power Factor', 'unit': None, 'value': 1.0},
                          {'parameter': 'DC/AC Ratio (25°C / 30°C)', 'unit': None, 'value': 1.15}]

    def test__get_electrical_tags_when_called_with_DcAc_facility_return_correct_tags(self, dc_ac_run_definition,
                                                                                     DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_tags("010")

        assert result == {
            "general": [
                {"parameter": "System DC Voltage", "unit": "Vdc"},
                {"parameter": "System LVac Voltage", "unit": "Vac"},
                {"parameter": "DC String Cable Type & Size", "unit": "mm\u00b2"},
                {"parameter": "LVac String Cable Type & Size", "unit": "mm\u00b2"},
            ],
            "dc_string_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
            "lv_ac_string_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
        }

    def test__get_electrical_values_when_called_with_DcAc_facility_return_correct_values(self, dc_ac_run_definition,
                                                                                         DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_values("010")

        assert result == {'dc_string_cables': [{'value': '2,344,190'},
                                               {'value': '0'},
                                               {'value': '1,105'},
                                               {'value': '2.129'},
                                               {'value': 0}],
                          'general': [{'value': '1,500'},
                                      {'value': '800.0'},
                                      {'value': 'Cu, 16.0'},
                                      {'value': 'Al, 300.0'}],
                          'lv_ac_string_cables': [{'value': '40,761'},
                                                  {'value': '0'},
                                                  {'value': '860.9'},
                                                  {'value': '2.062'},
                                                  {'value': 0}]}

    def test__get_electrical_tags_and__get_electrical_values_when_called_with_DcAc_facility_return_matching_keys(self,
                                                                                                                 dc_ac_run_definition,
                                                                                                                 DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        tags = design_summary_model._get_electrical_tags("010")
        values = design_summary_model._get_electrical_values("010")

        assert tags.keys() == values.keys()

    def test__get_electrical_details_when_called_with_DcAc_facility_returns_correct_output(self, dc_ac_run_definition,
                                                                                           DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_details("010")

        assert result == {'dc_string_cables': [{'parameter': 'Total Length of Cables',
                                                'unit': 'm',
                                                'value': '2,344,190'},
                                               {'parameter': 'Max Circuit Length',
                                                'unit': 'm',
                                                'value': '0'},
                                               {'parameter': 'Total Power Loss',
                                                'unit': 'kWdc',
                                                'value': '1,105'},
                                               {'parameter': 'Total Power Loss',
                                                'unit': '%',
                                                'value': '2.129'},
                                               {'parameter': 'Max Voltage Drop',
                                                'unit': '%',
                                                'value': 0}],
                          'general': [{'parameter': 'System DC Voltage',
                                       'unit': 'Vdc',
                                       'value': '1,500'},
                                      {'parameter': 'System LVac Voltage',
                                       'unit': 'Vac',
                                       'value': '800.0'},
                                      {'parameter': 'DC String Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Cu, 16.0'},
                                      {'parameter': 'LVac String Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Al, 300.0'}],
                          'lv_ac_string_cables': [{'parameter': 'Total Length of Cables',
                                                   'unit': 'm',
                                                   'value': '40,761'},
                                                  {'parameter': 'Max Circuit Length',
                                                   'unit': 'm',
                                                   'value': '0'},
                                                  {'parameter': 'Total Power Loss',
                                                   'unit': 'kWdc',
                                                   'value': '860.9'},
                                                  {'parameter': 'Total Power Loss',
                                                   'unit': '%',
                                                   'value': '2.062'},
                                                  {'parameter': 'Max Voltage Drop',
                                                   'unit': '%',
                                                   'value': 0}], }

    def test__get_block_tags_when_called_with_DcAc_facility_return_correct_tags(self, dc_ac_run_definition,
                                                                                DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_block_tags("010")

        assert result == {
            "general": [
                {"parameter": "No. of PV Strings", "unit": None},
                {"parameter": "No. of PV Modules", "unit": None},
                {"parameter": "No. of Trackers", "unit": None},
                {"parameter": "No. of Piles", "unit": None},
                {"parameter": "No. of String Inverters", "unit": None},
            ],
            "dc_string_cables": [
                {"parameter": "No. of Cables", "unit": None},
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
            "lv_ac_string_cables": [
                {"parameter": "No. of Cables", "unit": None},
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
        }

    def test__get_block_values_when_called_with_DcAc_facility_return_correct_values(self, dc_ac_run_definition,
                                                                                    DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_block_values("010")["1"]

        assert result == {'dc_string_cables': [{'value': '281'},
                                               {'value': '81,888'},
                                               {'value': '0'},
                                               {'value': '38.62'},
                                               {'value': '0.074'},
                                               {'value': 0}],
                          'general': [{'value': '281'},
                                      {'value': '8,430'},
                                      {'value': '94'},
                                      {'value': '1,218'},
                                      {'value': '18'}],
                          'lv_ac_string_cables': [{'value': '18'},
                                                  {'value': '945.2'},
                                                  {'value': '0'},
                                                  {'value': '19.96'},
                                                  {'value': '0.048'},
                                                  {'value': 0}]}

    def test__get_block_tags_and__get_block_values_when_called_with_DcAc_facility_return_matching_keys(self,
                                                                                                       dc_ac_run_definition,
                                                                                                       DcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_run_definition, DcAc_facility_and_block, version_tag='0')
        tags = design_summary_model._get_block_tags("010")
        values = design_summary_model._get_block_values("010")["1"]

        assert tags.keys() == values.keys()

    def test__get_site_parameters_when_called_with_DcAcAc_facility_return_correct_output(self, dc_ac_ac_run_definition,
                                                                                         DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_site_parameters()

        assert result == [{'parameter': 'Latitude, Longitude',
                           'unit': None,
                           'value': '-28.357947, 21.573014'},
                          {'parameter': 'Altitude', 'unit': 'm', 'value': '0.0'},
                          {'parameter': 'Coordinate Reference System', 'unit': None, 'value': 'utm_zone_13n'},
                          {'parameter': 'Time Zone', 'unit': None, 'value': 'Etc/GMT+2'},
                          {'parameter': 'Minimum Temperature', 'unit': '°C', 'value': '17.50'},
                          {'parameter': 'Average Temperature', 'unit': '°C', 'value': '23.00'},
                          {'parameter': 'Maximum Temperature', 'unit': '°C', 'value': '27.20'},
                          {'parameter': 'Global Horizontal Irradiance',
                           'unit': 'W/m²',
                           'value': '159.14'},
                          {'parameter': 'Diffuse Irradiance', 'unit': 'W/m²', 'value': 62.42},
                          {'parameter': 'Average Wind Speed', 'unit': 'm/s', 'value': 1.36},
                          {'parameter': 'Meteorological Data Source', 'unit': None, 'value': 'merra2'}]

    def test__get_key_equipment_when_called_with_DcAcAc_facility_return_correct_output(self, dc_ac_ac_run_definition,
                                                                                       DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_key_equipment("100")

        assert result == [
            {'parameter': 'Inverter Type', 'unit': None, 'value': 'Sungrow, SG250HX-24'},
            {'parameter': 'Inverter Rating (30°C)', 'unit': 'kVA', 'value': '250.0'},
            {'parameter': 'PTS Type', 'unit': None, 'value': 'Sungrow, MVS6750-LV-30'},
            {'parameter': 'PTS Rating', 'unit': 'kVA', 'value': '6,750.0'},
            {'parameter': 'AC Combiner Box Type', 'unit': None, 'value': 'Weidmueller, PV 40601S2V1C0A1ES-6'}
        ]

    def test__get_pv_array_details_when_called_with_DcAcAc_facility_return_correct_output(self, dc_ac_ac_run_definition,
                                                                                          DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_pv_array_details()

        assert result == {
            "pv_modules": [
                {'parameter': 'PV Module Type 1', 'unit': None, 'value': 'Risen, RSM132-8-650BMDG-650'},
                {'parameter': 'PV Module Power Type 1 (at STC)', 'unit': 'Wp', 'value': '650.0'},
                {'parameter': 'PV Module Dimensions Type 1', 'unit': 'm', 'value': '2.348 x 1.303 x 0.035'}],
            "pv_trackers": [
                {'parameter': 'PV Tracker Type 1', 'unit': None, 'value': 'NXTracker Single-Row 1P 3S-30M'},
                {'parameter': 'Module orientation Type 1', 'unit': None, 'value': '1P'},
                {'parameter': 'Gap Between PV Modules Type 1', 'unit': 'm', 'value': '0.020'},
                {'parameter': 'PV Modules in Series per String Type 1', 'unit': None, 'value': 30},
                {'parameter': 'PV Tracker Type 2', 'unit': None, 'value': 'NXTracker Single-Row 1P 3S-30M'},
                {'parameter': 'Module orientation Type 2', 'unit': None, 'value': '1P'},
                {'parameter': 'Gap Between PV Modules Type 2', 'unit': 'm', 'value': '0.020'},
                {'parameter': 'PV Modules in Series per String Type 2', 'unit': None, 'value': 30}
            ]}

    def test__get_system_details_when_called_with_DcAcAc_facility_return_correct_output(self, dc_ac_ac_run_definition,
                                                                                        DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_system_details("100")

        assert result == [{'parameter': 'Plant Architecture',
                           'unit': None,
                           'value': 'String Inverter with Combiner Boxes'},
                          {'parameter': 'Pitch', 'unit': 'm', 'value': '7.00'},
                          {'parameter': 'Road Width (Internal | Perimeter)',
                           'unit': 'm',
                           'value': '4 | 3'},
                          {'parameter': 'Major Corridor Width', 'unit': 'm', 'value': '20.00'},
                          {'parameter': 'Total PV Strings', 'unit': None, 'value': '7,943'},
                          {'parameter': 'Total PV Modules', 'unit': None, 'value': '238,290'},
                          {'parameter': 'Total Trackers', 'unit': None, 'value': '2,818'},
                          {'parameter': 'Total PV Tracker Piles', 'unit': None, 'value': '34,590'},
                          {'parameter': 'Total String Inverters', 'unit': None, 'value': '504'},
                          {'parameter': 'Total AC Combiner Boxes', 'unit': None, 'value': '55'},
                          {'parameter': 'No. of PV Blocks', 'unit': None, 'value': '28'},
                          {'parameter': 'Plant DC Power (25°C)', 'unit': 'MWdc', 'value': '51.92'},
                          {'parameter': 'Plant AC Power (30°C)', 'unit': 'MWac', 'value': '41.75'},
                          {'parameter': 'Assumed Power Factor', 'unit': None, 'value': 1.0},
                          {'parameter': 'DC/AC Ratio (25°C / 30°C)', 'unit': None, 'value': 1.15}]

    def test__get_electrical_tags_when_called_with_DcAcAc_facility_return_correct_tags(self, dc_ac_ac_run_definition,
                                                                                       DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_tags("100")

        assert result == {
            "general": [
                {"parameter": "System DC Voltage", "unit": "Vdc"},
                {"parameter": "System LVac Voltage", "unit": "Vac"},
                {"parameter": "DC String Cable Type & Size", "unit": "mm\u00b2"},
                {"parameter": "LVac String Cable Type & Size", "unit": "mm\u00b2"},
                {"parameter": "LVac Sub Array Cable Type & Size", "unit": "mm\u00b2"},
            ],
            "lv_ac": [
                {'parameter': 'Max LVac Circuit Length', "unit": "m"},
                {"parameter": "Total LVac Power Loss", "unit": "kWdc"},
                {"parameter": "Total LVac Power Loss", "unit": "%"},
                {"parameter": "Max LVac Voltage Drop", "unit": "%"},
            ],
            "dc_string_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
            "lv_ac_string_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
            "lv_ac_sub_array_cables": [
                {"parameter": "Total Length of Cables", "unit": "m"},
                {"parameter": "Max Circuit Length", "unit": "m"},
                {'parameter': 'Total Power Loss', "unit": "kWdc"},
                {'parameter': 'Total Power Loss', "unit": "%"},
                {'parameter': 'Max Voltage Drop', "unit": "%"},
            ],
        }

    def test__get_electrical_values_when_called_with_DcAcAc_facility_return_correct_values(
            self, dc_ac_ac_run_definition, DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_values("100")

        assert result == {'dc_string_cables': [{'value': '2,460,393'},
                                               {'value': '0'},
                                               {'value': '1,160'},
                                               {'value': '2.235'},
                                               {'value': 0}],
                          'general': [{'value': '1,500'},
                                      {'value': '800.0'},
                                      {'value': 'Cu, 16.0'},
                                      {'value': 'Al, 300.0'},
                                      {'value': 'Al, 300.0'}],
                          'lv_ac': [{'value': 582.5},
                                    {'value': '23,464'},
                                    {'value': '56.201'},
                                    {'value': 16.43}],
                          'lv_ac_string_cables': [{'value': '79,458'},
                                                  {'value': '163.6'},
                                                  {'value': '1,653'},
                                                  {'value': '3.959'},
                                                  {'value': 13.9}],
                          'lv_ac_sub_array_cables': [{'value': '2,455'},
                                                     {'value': 163.6},
                                                     {'value': '21,811'},
                                                     {'value': '52.242'},
                                                     {'value': 13.9}]}

    def test__get_electrical_tags_and__get_electrical_values_when_called_with_DcAcAc_facility_return_matching_keys(self,
                                                                                                                   dc_ac_ac_run_definition,
                                                                                                                   DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        tags = design_summary_model._get_electrical_tags("100")
        values = design_summary_model._get_electrical_values("100")

        assert tags.keys() == values.keys()

    def test__get_electrical_details_when_called_with_DcAcAc_facility_returns_correct_output(
            self, dc_ac_ac_run_definition, DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_electrical_details("100")

        assert result == {'dc_string_cables': [{'parameter': 'Total Length of Cables',
                                                'unit': 'm',
                                                'value': '2,460,393'},
                                               {'parameter': 'Max Circuit Length',
                                                'unit': 'm',
                                                'value': '0'},
                                               {'parameter': 'Total Power Loss',
                                                'unit': 'kWdc',
                                                'value': '1,160'},
                                               {'parameter': 'Total Power Loss',
                                                'unit': '%',
                                                'value': '2.235'},
                                               {'parameter': 'Max Voltage Drop',
                                                'unit': '%',
                                                'value': 0}],
                          'general': [{'parameter': 'System DC Voltage',
                                       'unit': 'Vdc',
                                       'value': '1,500'},
                                      {'parameter': 'System LVac Voltage',
                                       'unit': 'Vac',
                                       'value': '800.0'},
                                      {'parameter': 'DC String Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Cu, 16.0'},
                                      {'parameter': 'LVac String Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Al, 300.0'},
                                      {'parameter': 'LVac Sub Array Cable Type & Size',
                                       'unit': 'mm²',
                                       'value': 'Al, 300.0'}],
                          'lv_ac': [{'parameter': 'Max LVac Circuit Length',
                                     'unit': 'm',
                                     'value': 582.5},
                                    {'parameter': 'Total LVac Power Loss',
                                     'unit': 'kWdc',
                                     'value': '23,464'},
                                    {'parameter': 'Total LVac Power Loss',
                                     'unit': '%',
                                     'value': '56.201'},
                                    {'parameter': 'Max LVac Voltage Drop', 'unit': '%', 'value': 16.43}],
                          'lv_ac_string_cables': [{'parameter': 'Total Length of Cables',
                                                   'unit': 'm',
                                                   'value': '79,458'},
                                                  {'parameter': 'Max Circuit Length',
                                                   'unit': 'm',
                                                   'value': '163.6'},
                                                  {'parameter': 'Total Power Loss',
                                                   'unit': 'kWdc',
                                                   'value': '1,653'},
                                                  {'parameter': 'Total Power Loss',
                                                   'unit': '%',
                                                   'value': '3.959'},
                                                  {'parameter': 'Max Voltage Drop',
                                                   'unit': '%',
                                                   'value': 13.9}],
                          'lv_ac_sub_array_cables': [{'parameter': 'Total Length of Cables',
                                                      'unit': 'm',
                                                      'value': '2,455'},
                                                     {'parameter': 'Max Circuit Length',
                                                      'unit': 'm',
                                                      'value': 163.6},
                                                     {'parameter': 'Total Power Loss',
                                                      'unit': 'kWdc',
                                                      'value': '21,811'},
                                                     {'parameter': 'Total Power Loss',
                                                      'unit': '%',
                                                      'value': '52.242'},
                                                     {'parameter': 'Max Voltage Drop',
                                                      'unit': '%',
                                                      'value': 13.9}]}

    def test__get_block_tags_when_called_with_DcAcAc_facility_return_correct_tags(self, dc_ac_ac_run_definition,
                                                                                  DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_block_tags("100")

        assert result == {'dc_string_cables': [{'parameter': 'No. of Cables', 'unit': None},
                                               {'parameter': 'Total Length of Cables', 'unit': 'm'},
                                               {'parameter': 'Max Circuit Length', 'unit': 'm'},
                                               {'parameter': 'Total Power Loss', 'unit': 'kWdc'},
                                               {'parameter': 'Total Power Loss', 'unit': '%'},
                                               {'parameter': 'Max Voltage Drop', 'unit': '%'}],
                          'general': [{'parameter': 'No. of PV Strings', 'unit': None},
                                      {'parameter': 'No. of PV Modules', 'unit': None},
                                      {'parameter': 'No. of Trackers', 'unit': None},
                                      {'parameter': 'No. of Piles', 'unit': None},
                                      {'parameter': 'No. of String Inverters', 'unit': None},
                                      {'parameter': 'No. of AC Combiners', 'unit': None}],
                          'lv_ac': [{'parameter': 'Max LVac Circuit Length', 'unit': 'm'},
                                    {'parameter': 'Total LVac Power Loss', 'unit': 'kWdc'},
                                    {'parameter': 'Total LVac Power Loss', 'unit': '%'},
                                    {'parameter': 'Max LVac Voltage Drop', 'unit': '%'}],
                          'lv_ac_string_cables': [{'parameter': 'No. of Cables', 'unit': None},
                                                  {'parameter': 'Total Length of Cables', 'unit': 'm'},
                                                  {'parameter': 'Max Circuit Length', 'unit': 'm'},
                                                  {'parameter': 'Total Power Loss', 'unit': 'kWdc'},
                                                  {'parameter': 'Total Power Loss', 'unit': '%'},
                                                  {'parameter': 'Max Voltage Drop', 'unit': '%'}],
                          'lv_ac_sub_array_cables': [{'parameter': 'No. of Cables', 'unit': None},
                                                     {'parameter': 'Total Length of Cables',
                                                      'unit': 'm'},
                                                     {'parameter': 'Max Circuit Length', 'unit': 'm'},
                                                     {'parameter': 'Total Power Loss', 'unit': 'kWdc'},
                                                     {'parameter': 'Total Power Loss', 'unit': '%'},
                                                     {'parameter': 'Max Voltage Drop', 'unit': '%'}]}

    def test__get_block_values_when_called_with_DcAcAc_facility_return_correct_values(self, dc_ac_ac_run_definition,
                                                                                      DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        result = design_summary_model._get_block_values("100")["1"]

        assert result == {'dc_string_cables': [{'value': '281'},
                                               {'value': '84,787'},
                                               {'value': '0'},
                                               {'value': '39.98'},
                                               {'value': '0.077'},
                                               {'value': 0}],
                          'general': [{'value': '281'},
                                      {'value': '8,430'},
                                      {'value': '94'},
                                      {'value': '1,218'},
                                      {'value': '18'},
                                      {'value': '2'}],
                          'lv_ac': [{'value': 110.1},
                                    {'value': '617.3'},
                                    {'value': '1.479'},
                                    {'value': 3.704}],
                          'lv_ac_string_cables': [{'value': '18'},
                                                  {'value': '1,856'},
                                                  {'value': '40.54'},
                                                  {'value': '38.61'},
                                                  {'value': '0.092'},
                                                  {'value': 3.252}],
                          'lv_ac_sub_array_cables': [{'value': '2'},
                                                     {'value': '80.22'},
                                                     {'value': 40.54},
                                                     {'value': '578.7'},
                                                     {'value': '1.386'},
                                                     {'value': 3.252}]}

    def test__get_block_tags_and__get_block_values_when_called_with_DcAcAc_facility_return_matching_keys(self,
                                                                                                         dc_ac_ac_run_definition,
                                                                                                         DcAcAc_facility_and_block):
        design_summary_model = DesignSummaryModel(dc_ac_ac_run_definition, DcAcAc_facility_and_block, version_tag='0')
        tags = design_summary_model._get_block_tags("100")
        values = design_summary_model._get_block_values("100")["1"]

        assert tags.keys() == values.keys()
