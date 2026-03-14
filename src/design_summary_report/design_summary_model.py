from copy import deepcopy
from src.utils.model_validation import get_architecture_name, get_module_types
from src.report_utils import format_round, comma_format


class DesignSummaryModel:
    def __init__(self, run_definition, facility, version_tag):
        self._version_tag = version_tag
        self._build_catalogue = run_definition["build_catalogue"]
        self._config = run_definition["build_config"]
        self._facility = facility.get("facility", {})
        self._blocks = facility.get("blocks", {})
        self._ac_power = run_definition.get("build_config", {}).get('sizing').get('ac_power_actual', 0) * 1e3
        self._dc_power = run_definition.get("build_config", {}).get('sizing').get('dc_power_actual', 0) * 1e3
        self._dc_ac_ratio = run_definition.get("build_config", {}).get('sizing').get('dc_ac_ratio_actual')

    def make(self):
        architecture = self._config.get("site", {}).get("architecture")
        model = {
            "version_tag": self._version_tag,
            "site_parameters": self._get_site_parameters(),
            "equipment_details": self._get_key_equipment(architecture),
            "pv_array_details": self._get_pv_array_details(),
            "system_details": self._get_system_details(architecture),
            "block_tags": self._get_block_tags(architecture),
            "block_values": self._get_block_values(architecture),
            "electrical_details": self._get_electrical_details(architecture),
            "site_config": self._get_site_config(),
            "table_config": self._get_table_config(),
            "routing_config": self._get_routing_config(),
            "sorting_config": self._get_sorting_config()
        }
        return model

    def _get_site_parameters(self):
        kml_record = self._config.get("kml_record", {})
        meteo_source = kml_record.get("meteo_source")
        site = [
            {"parameter": "Latitude, Longitude",
             "value": f"{round(kml_record["centroid"]["y"], 6)}, {round(kml_record["centroid"]["x"], 6)}",
             "unit": None},
            {"parameter": "Altitude", "value": f"{kml_record["altitude"]:.1f}", "unit": "m"},
            {"parameter": "Coordinate Reference System", "value": self._config.get('site', {}).get('projection', ''),
             "unit": None},
            {"parameter": "Time Zone", "value": kml_record["timezone"], "unit": None},
            {"parameter": "Minimum Temperature", "value": f"{kml_record["min_temp"]:.2f}", "unit": "°C"},
            {"parameter": "Average Temperature", "value": f"{kml_record["average_temp"]:.2f}", "unit": "°C"},
            {"parameter": "Maximum Temperature", "value": f"{kml_record["max_temp"]:.2f}", "unit": "°C"},
            {"parameter": "Global Horizontal Irradiance", "value": f"{kml_record["horizontal_irradiance"]:.2f}",
             "unit": "W/m\u00b2"},
            {"parameter": "Diffuse Irradiance", "value": format_round(kml_record["diffuse_irradiance"]),
             "unit": "W/m\u00b2"},
            {"parameter": "Average Wind Speed", "value": format_round(kml_record["wind_speed_10m"]), "unit": "m/s"},
            {"parameter": "Meteorological Data Source", "value": meteo_source, "unit": None},
        ]
        return site

    def _get_key_equipment(self, architecture):
        inverter = self._build_catalogue.get("string_inverter", {})
        dc_combiner = self._build_catalogue.get("dc_combiner_box", {})
        ac_combiner = self._build_catalogue.get("ac_combiner_box", {})
        pcu = self._build_catalogue.get("pcu", {})
        pts = self._build_catalogue.get("pts", {})

        key_equipment = []
        if architecture == "001":
            key_equipment.extend([
                {"parameter": "DC Combiner Box Type", "value": f"{dc_combiner["manufacturer"]}, {dc_combiner["model"]}",
                 "unit": None},
                {"parameter": "PCU Type", "value": f"{pcu["manufacturer"]}, {pcu["model"]}", "unit": None},
                {"parameter": "PCU Rating", "value": comma_format(pcu["ac_power"]), "unit": "kVA"}
            ])
        if architecture == "010" or architecture == "100":
            key_equipment.extend([
                {"parameter": "Inverter Type", "value": f"{inverter["manufacturer"]}, {inverter["model"]}",
                 "unit": None},
                {"parameter": "Inverter Rating (30°C)", "value": comma_format(inverter["ac_power_30"]), "unit": "kVA"},
                {"parameter": "PTS Type", "value": f"{pts["manufacturer"]}, {pts["model"]}", "unit": None},
                {"parameter": "PTS Rating", "value": comma_format(pts["ac_power"]), "unit": "kVA"}
            ])
        if architecture == "100":
            key_equipment.extend([
                {"parameter": "AC Combiner Box Type", "value": f"{ac_combiner["manufacturer"]}, {ac_combiner["model"]}",
                 "unit": None}
            ])
        return key_equipment

    def _get_pv_array_details(self) -> dict[str, list]:
        trackers = dict(sorted(self._build_catalogue.get("trackers").items()))
        modules = get_module_types(trackers)
        key_equipment_details = {"pv_modules": [], "pv_trackers": []}

        for module_type, module in enumerate(modules.values()):
            key_equipment_details["pv_modules"].extend(
                [{"parameter": f"PV Module Type {module_type + 1}",
                  "value": f"{module["manufacturer"]}, {module["model"]}", "unit": None},
                 {"parameter": f"PV Module Power Type {module_type + 1} (at STC)",
                  "value": comma_format(module["power_peak"]), "unit": "Wp"},
                 {"parameter": f"PV Module Dimensions Type {module_type + 1}",
                  "value": f"{module["length"]} x {module["width"]} x {module["height"]}",
                  "unit": "m"}
                 ])

        for tracker_type, (tracker_name, tracker) in enumerate(trackers.items()):
            key_equipment_details["pv_trackers"].extend(
                [
                    {"parameter": f"PV Tracker Type {tracker_type + 1}", "value": f"{tracker["name"]}", "unit": None},
                    {"parameter": f"Module orientation Type {tracker_type + 1}", "value": tracker["module_layout"], "unit": None},
                    {"parameter": f"Gap Between PV Modules Type {tracker_type + 1}", "value": f"{tracker["module_gap"]:.3f}", "unit": "m"},
                    {"parameter": f"PV Modules in Series per String Type {tracker_type + 1}",
                     "value": tracker["modules_in_series"],
                     "unit": None}
                ])
        return key_equipment_details

    def _get_system_details(self, architecture):
        facility = self._facility
        pv_array = self._config.get("pv_array_geometry", {})
        site = self._config.get("site", {})
        system = [
            {"parameter": "Plant Architecture", "value": get_architecture_name(facility["architecture"]), "unit": None},
            {"parameter": "Pitch", "value": f"{pv_array["pitch"]:.2f}", "unit": "m"},
            {"parameter": "Road Width (Internal | Perimeter)",
             "value": f"{facility["internal_road_width"]} | {facility["perimeter_road_width"]}", "unit": "m"},
            {"parameter": "Major Corridor Width", "value": f"{facility.get("main_corridor_width", 0):.2f}",
             "unit": "m"},
            {"parameter": "Total PV Strings", "value": comma_format(facility["string_count"]), "unit": None},
            {"parameter": "Total PV Modules", "value": comma_format(facility["module_count"]), "unit": None},
            {"parameter": "Total Trackers",
             "value": comma_format(self._get_tracker_total(facility)),
             "unit": None},
            {"parameter": "Total PV Tracker Piles", "value": comma_format(facility["pile_count"]), "unit": None},
        ]
        if architecture == "001":
            system.extend([
                {"parameter": "Total DC Combiner Boxes",
                 "value": comma_format(facility["junction_box_count_by_tag"]["dc_combiner_box"]),
                 "unit": None}
            ])
        elif architecture == "010":
            system.extend([
                {"parameter": "Total String Inverters",
                 "value": comma_format(facility["junction_box_count_by_tag"]["string_inverter"]), "unit": None}
            ])
        elif architecture == "100":
            system.extend([
                {"parameter": "Total String Inverters",
                 "value": comma_format(facility["junction_box_count_by_tag"]["string_inverter"]), "unit": None},
                {"parameter": "Total AC Combiner Boxes",
                 "value": comma_format(facility["junction_box_count_by_tag"]["ac_combiner_box"]), "unit": None}
            ])
        system.extend([
            {"parameter": "No. of PV Blocks", "value": comma_format(facility["block_count"]), "unit": None},
            {"parameter": "Plant DC Power (25°C)", "value": f"{self._dc_power / 1e6:.2f}", "unit": "MWdc"},
            {"parameter": "Plant AC Power (30°C)", "value": f"{self._ac_power / 1e6:.2f}", "unit": "MWac"},
            {"parameter": "Assumed Power Factor", "value": format_round(site["pf"]), "unit": None},
            {"parameter": "DC/AC Ratio (25°C / 30°C)",
             "value": format_round(self._dc_ac_ratio), "unit": None}
        ])

        return system

    def _get_tracker_total(self, storage):
        return sum(tracker_count for tracker_count in storage.get("tracker_count_by_mode", {}).values())

    def _get_electrical_details(self, architecture):
        electrical_tags = self._get_electrical_tags(architecture)
        electrical_quantities = self._get_electrical_values(architecture)
        details = {tag_key: [tag_value, quantity_value] for tag_key, tag_value in electrical_tags.items()
                   for quantity_key, quantity_value in electrical_quantities.items() if tag_key == quantity_key}

        electrical_details = {}
        for key, value in details.items():
            for i in range(len(value[0])):
                value[0][i].update(value[1][i])
            value.pop()
            electrical_details.update({key: deepcopy(value[0])})

        return electrical_details

    def _get_electrical_tags(self, architecture):
        electrical_tags = {
            "general": [
                {"parameter": "System DC Voltage", "unit": "Vdc"},
                {"parameter": "System LVac Voltage", "unit": "Vac"},
                {"parameter": "DC String Cable Type & Size", "unit": "mm\u00b2"}
            ],
            "dc_string_cables": []
        }
        if architecture == "001":
            electrical_tags["dc_sub_array_cables"] = []
            electrical_tags["general"].append(
                {"parameter": "DC Sub Array Cable Type & Size", "unit": "mm\u00b2"})
        if architecture == "010" or architecture == "100":
            electrical_tags["lv_ac_string_cables"] = []
            electrical_tags["general"].append(
                {"parameter": "LVac String Cable Type & Size", "unit": "mm\u00b2"})
        if architecture == "100":
            electrical_tags["lv_ac_sub_array_cables"] = []
            electrical_tags["general"].append(
                {"parameter": "LVac Sub Array Cable Type & Size", "unit": "mm\u00b2"})

        self._get_common_tags(architecture, electrical_tags)
        return electrical_tags

    def _get_electrical_values(self, architecture):
        facility = self._facility
        build = self._build_catalogue
        dc_string_cable = "string_cable"
        electrical_values = {
            "general": [
                {"value": comma_format(format_round(self._get_dc_system_voltage()))},
                {"value": comma_format(format_round(self._get_ac_system_voltage()))},
                {"value": f"{build[dc_string_cable]["material"]}, {build[dc_string_cable]["size"]}"},
            ]
        }
        if architecture == "001":
            dc_sub_array_cable = "dc_jb_pcu_cable"
            electrical_values["general"].append({
                "value": f"{build[dc_sub_array_cable]["material"]}, {build[dc_sub_array_cable]["size"]}"
            })
        if architecture == "010":
            lv_ac_string_cable = "ac_jb_pcu_cable"
            electrical_values["general"].append({
                "value": f"{build[lv_ac_string_cable]["material"]}, {build[lv_ac_string_cable]["size"]}"
            })
        if architecture == "100":
            lv_ac_string_cable = "ac_jb_cb_cable"
            lv_ac_sub_array_cable = "ac_jb_pcu_cable"
            electrical_values["general"].extend([
                {"value": f"{build[lv_ac_string_cable]["material"]}, {build[lv_ac_string_cable]["size"]}"},
                {"value": f"{build[lv_ac_sub_array_cable]["material"]}, {build[lv_ac_sub_array_cable]["size"]}"}
            ])

        self._get_common_values(architecture, electrical_values, facility)
        return electrical_values

    def _get_block_tags(self, architecture):
        block_tags = {
            "general": [
                {"parameter": "No. of PV Strings", "unit": None},
                {"parameter": "No. of PV Modules", "unit": None},
                {"parameter": "No. of Trackers", "unit": None},
                {"parameter": "No. of Piles", "unit": None},
            ]
        }
        self._get_common_tags(architecture, block_tags)
        cable_tag = [{"parameter": "No. of Cables", "unit": None}]
        block_tags["dc_string_cables"][:0] = cable_tag

        if architecture == "001":
            block_tags["general"].append(
                {"parameter": "No. of DC Combiners", "unit": None})
        if architecture == "010":
            block_tags["general"].append(
                {"parameter": "No. of String Inverters", "unit": None})
        if architecture == "100":
            block_tags["general"].extend([
                {"parameter": "No. of String Inverters", "unit": None},
                {"parameter": "No. of AC Combiners", "unit": None}])

        return block_tags

    def _get_block_values(self, architecture):
        blocks = self._blocks
        block_values = {}
        for count in range(len(blocks)):
            block_id = f"{count + 1}"
            block = blocks[block_id]
            current_block = {
                "general": [
                    {"value": comma_format(block["total_string_count"])},
                    {"value": comma_format(block["total_module_count"])},
                    {"value": comma_format(self._get_tracker_total(block))},
                    {"value": comma_format(block["total_pile_count"])},
                ]
            }
            self._get_common_values(architecture, current_block, block)
            current_block["dc_string_cables"][:0] = [
                {"value": comma_format(block["dc_cable_count_by_tag"]["string_cable"])}]

            if architecture == "001":
                current_block["general"].append(
                    {"value": comma_format(block["junction_box_count_by_tag"]["dc_combiner_box"])})
                current_block["dc_sub_array_cables"][:0] = [
                    {"value": comma_format(block["dc_cable_count_by_tag"]["dc_jb_pcu_cable"])}]
            if architecture == "010":
                current_block["general"].append(
                    {"value": comma_format(block["junction_box_count_by_tag"]["string_inverter"])})
                current_block["lv_ac_string_cables"][:0] = [
                    {"value": comma_format(block["ac_cable_count_by_tag"]["ac_jb_pcu_cable"])}]
            if architecture == "100":
                current_block["general"].extend([
                    {"value": comma_format(block["junction_box_count_by_tag"]["string_inverter"])},
                    {"value": comma_format(block["junction_box_count_by_tag"]["ac_combiner_box"])}])
                current_block["lv_ac_string_cables"][:0] = [
                    {"value": comma_format(block["ac_cable_count_by_tag"]["ac_jb_cb_cable"])}]
                current_block["lv_ac_sub_array_cables"][:0] = [
                    {"value": comma_format(block["ac_cable_count_by_tag"]["ac_jb_pcu_cable"])}]

            block_values[block_id] = current_block

        return block_values

    def _get_common_tags(self, architecture, tags):
        common_entries = [
            {"parameter": "Total Length of Cables", "unit": "m"},
            {"parameter": "Max Circuit Length", "unit": "m"},
            {"parameter": "Total Power Loss", "unit": "kWdc"},
            {"parameter": "Total Power Loss", "unit": "%"},
            {"parameter": "Max Voltage Drop", "unit": "%"},
        ]
        tags["dc_string_cables"] = common_entries

        if architecture == "001":
            tags["dc"] = [
                {"parameter": "Max DC Circuit Length", "unit": "m"},
                {"parameter": "Total DC Power Loss", "unit": "kWdc"},
                {"parameter": "Total DC Power Loss", "unit": "%"},
                {"parameter": "Max DC Voltage Drop", "unit": "%"},
            ]
            tags["dc_sub_array_cables"] = common_entries

        if architecture == "010" or architecture == "100":
            tags["lv_ac_string_cables"] = common_entries

        if architecture == "100":
            tags["lv_ac"] = [
                {"parameter": "Max LVac Circuit Length", "unit": "m"},
                {"parameter": "Total LVac Power Loss", "unit": "kWdc"},
                {"parameter": "Total LVac Power Loss", "unit": "%"},
                {"parameter": "Max LVac Voltage Drop", "unit": "%"},
            ]
            tags["lv_ac_sub_array_cables"] = common_entries

        return tags

    def _get_common_values(self, architecture, values, section):
        values["dc_string_cables"] = [
            {"value": comma_format(format_round(section["dc_cable_length_by_tag"]["string_cable"]))},
            {"value": comma_format(format_round(section["max_dc_string_circuit_length"]))},
            {"value": comma_format(format_round(section["dc_cable_power_loss_by_tag"]["string_cable"] / 1e3))},
            {"value": f"{section["dc_cable_power_loss_by_tag"]["string_cable"] /
                         self._dc_power * 100:.3f}"},
            {"value": format_round(section["max_dc_string_volt_drop_percent"])},
        ]

        if architecture == "001":
            values["dc"] = [
                {"value": comma_format(format_round(section["max_dc_circuit_length"]))},
                {"value": comma_format(format_round(section["dc_power_loss"] / 1e3))},
                {"value": format_round(section["dc_power_loss_percent"])},
                {"value": format_round(section["max_dc_volt_drop_percent"])},
            ]
            values["dc_sub_array_cables"] = [
                {"value": comma_format(format_round(section["dc_cable_length_by_tag"]["dc_jb_pcu_cable"]))},
                {"value": format_round(section["max_dc_sub_array_circuit_length"])},
                {"value": format_round(section["dc_cable_power_loss_by_tag"]["dc_jb_pcu_cable"] / 1e3)},
                {"value": f"{section["dc_cable_power_loss_by_tag"]["dc_jb_pcu_cable"] /
                             self._dc_power * 100:.3f}"},
                {"value": format_round(section["max_dc_sub_array_volt_drop_percent"])},
            ]

        if architecture == "010":
            values["lv_ac_string_cables"] = [
                {"value": comma_format(format_round(section["ac_cable_length_by_tag"]["ac_jb_pcu_cable"]))},
                {"value": comma_format(format_round(section["max_ac_string_circuit_length"]))},
                {"value": comma_format(format_round(section["ac_cable_power_loss_by_tag"]["ac_jb_pcu_cable"] / 1e3))},
                {"value": f"{section["ac_cable_power_loss_by_tag"]["ac_jb_pcu_cable"] /
                             self._ac_power * 100:.3f}"},
                {"value": format_round(section["max_ac_string_volt_drop_percent"])},
            ]

        if architecture == "100":
            values["lv_ac"] = [
                {"value": format_round(section["max_ac_circuit_length"])},
                {"value": comma_format(format_round((section["ac_cable_power_loss_by_tag"]["ac_jb_pcu_cable"] +
                                                     section.get("ac_cable_power_loss_by_tag", {}).get("ac_jb_cb_cable",
                                                                                                  0)) / 1e3))},
                {"value": f"{(section["ac_cable_power_loss_by_tag"]["ac_jb_pcu_cable"] +
                              section.get("ac_cable_power_loss_by_tag", {}).get("ac_jb_cb_cable", 0)) /
                             self._ac_power * 100:.3f}"},
                {"value": format_round(section["max_ac_volt_drop_percent"])},
            ]
            values["lv_ac_string_cables"] = [
                {"value": comma_format(format_round(section["ac_cable_length_by_tag"]["ac_jb_cb_cable"]))},
                {"value": comma_format(format_round(section["max_ac_string_circuit_length"]))},
                {"value": comma_format(format_round(section["ac_cable_power_loss_by_tag"]["ac_jb_cb_cable"] / 1e3))},
                {"value": f"{section["ac_cable_power_loss_by_tag"]["ac_jb_cb_cable"] /
                             self._ac_power * 100:.3f}"},
                {"value": format_round(section["max_ac_string_volt_drop_percent"])},
            ]
            values["lv_ac_sub_array_cables"] = [
                {"value": comma_format(format_round(section["ac_cable_length_by_tag"]["ac_jb_pcu_cable"]))},
                {"value": format_round(section["max_ac_sub_array_circuit_length"])},
                {"value": comma_format(format_round(section["ac_cable_power_loss_by_tag"]["ac_jb_pcu_cable"] / 1e3))},
                {"value": f"{section["ac_cable_power_loss_by_tag"]["ac_jb_pcu_cable"] /
                             self._ac_power * 100:.3f}"},
                {"value": format_round(section["max_ac_sub_array_volt_drop_percent"])},
            ]

        return values

    def _get_site_config(self):
        site = self._config.get("site", {})
        site_config = [
            {"parameter": "AC Cable Variation Correction", "value": format_round(site["ac_cable_variable_correction"]),
             "unit": None},
            {"parameter": "Architecture", "value": site["architecture"], "unit": None},
            {"parameter": "Combiner Box Prefix", "value": site["combiner_prefix"], "unit": None},
            {"parameter": "Conduit Fixed Correction", "value": format_round(site["conduit_fixed_correction"]),
             "unit": None},
            {"parameter": "Conduit Variable Correction", "value": format_round(site["conduit_variable_correction"]),
             "unit": None},
            {"parameter": "DC Cable Variation Correction", "value": format_round(site["dc_cable_variable_correction"]),
             "unit": None},
            {"parameter": "Frequency", "value": site["frequency"], "unit": "Hz"},
            {"parameter": "Inverter Prefix", "value": site["inverter_prefix"], "unit": None},
            {"parameter": "PCU Prefix", "value": site["pcu_prefix"], "unit": None},
            {"parameter": "Power Factor", "value": site["pf"], "unit": None},
            {"parameter": "PV String Prefix", "value": site["string_prefix"], "unit": None},
            {"parameter": "Reference Point", "value": f"X: {site["reference"]["x"]}, Y: {site["reference"]["y"]}",
             "unit": None},
        ]
        return site_config

    def _get_table_config(self):
        pv_array = self._config.get("pv_array_geometry", {})

        table_config = [
            {"parameter": "Module Connection Offset Y",
             "value": format_round(pv_array.get("module_connection_offset_y")), "unit": "m"}
        ]
        return table_config

    def _get_routing_config(self):
        routing = self._config.get("routing", {})
        routing_config = [
            {"parameter": "Cables per Conduit", "value": routing["cables_per_conduit"], "unit": None},
            {"parameter": "Direct to Junction Box", "value": routing["direct_to_jb"], "unit": None},
            {"parameter": "Down Pile Offset", "value": format_round(routing["down_pile_offset"]), "unit": None},
            {"parameter": "Junction Box Setback", "value": format_round(routing["jb_setback"]), "unit": None},
            {"parameter": "Minor Corridors", "value": routing["minor_corridors"], "unit": None},
            {"parameter": "Routing Sequence", "value": routing["seq"], "unit": None},
            {"parameter": "Trench Depth", "value": format_round(routing["trench_depth"]), "unit": "m"},
            {"parameter": "Trench Ignore Offset Rows", "value": format_round(routing["trench_ignore_offset_rows"]),
             "unit": None},
            {"parameter": "Trench Routing", "value": routing["trench_routing"], "unit": None}
        ]
        return routing_config

    def _get_sorting_config(self):
        sorting = self._config.get("sorting", {})
        sorting_config = [
            {"parameter": "In Block", "value": sorting["in_block"], "unit": None},
            {"parameter": "In Block Location", "value": sorting["in_block_loc"], "unit": None},
        ]
        return sorting_config

    def _get_dc_system_voltage(self):
        build_catalogue = self._build_catalogue
        if "string_inverter" in build_catalogue and build_catalogue["string_inverter"] is not None:
            return build_catalogue.get("string_inverter", {}).get("dc_voltage")
        if "dc_combiner_box" in build_catalogue and build_catalogue["dc_combiner_box"] is not None:
            return build_catalogue.get("pcu", {}).get("dc_voltage")
        return None

    def _get_ac_system_voltage(self):
        build_catalogue = self._build_catalogue
        if "string_inverter" in build_catalogue and build_catalogue["string_inverter"] is not None:
            return build_catalogue.get("string_inverter", {}).get("ac_voltage")
        if "dc_combiner_box" in build_catalogue and build_catalogue["dc_combiner_box"] is not None:
            return float(build_catalogue.get("pcu", {}).get("lv_voltage_max")) * 1000
        return None
