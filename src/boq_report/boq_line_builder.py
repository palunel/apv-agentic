from src.boq_report.boq_line import BoqLine
from src.constants import MODULE, TRACKER
from src.report_utils import format_round


class BoqLineBuilder:
    def __init__(self, description):
        self._data = {"description": description}

    def make(self, line_template, facility, blocks, build_catalogue):
        return NotImplementedError


class ActivityLineBuilder(BoqLineBuilder):
    def __init__(self, description):
        super().__init__(description)

    def make(self, line_template, facility, blocks, build_catalogue):
        self._data = self._data | {"unit": line_template["unit"], "quantity": line_template["quantity"]}
        return BoqLine(self._data)


class CalculatedLineBuilder(BoqLineBuilder):
    def __init__(self, description):
        super().__init__(description)

    def make(self, line_template, facility, blocks, build_catalogue):
        quantity = facility.get(line_template["hook"], "")

        if blocks is not None:
            blocks_quantities = dict(
                [(block_id,
                  self._get_component_block_quantity(blocks[block_id], line_template["hook"], facility, blocks))
                 for block_id in blocks]
            )
            blocks_quantities = self._round_block_quantities(blocks_quantities)

            self._data = self._data | {
                "unit": line_template["unit"],
                "quantity": format_round(quantity),
                "blocks_quantities": blocks_quantities
            }
            return BoqLine(self._data)
        else:
            self._data = self._data | {
                "unit": line_template["unit"],
                "quantity": format_round(quantity),
            }
            return BoqLine(self._data)

    def _round_block_quantities(self, blocks_quantities):
        for key, value in blocks_quantities.items():
            blocks_quantities[key] = format_round(value)
        return blocks_quantities

    def _get_component_block_quantity(self, block, hook, facility, blocks):
        components_for_direct_lookup = [
            "string_cable_terminations", "dc_sub_array_cable_terminations", "lvac_cable_terminations",
            "ac_sub_array_cable_terminations", "string_cable_ties", "module_edge_cable_clips", "motor_gap_conduits",
            "torque_tube_conduits", "table_to_trench_conduit_length", "motor_gap_conduit_clamps",
            "torque_tube_conduit_clamps", "mv_cable_terminations"
        ]
        components_not_at_block_level = ["mv_cable_terminations", "dc_sub_array_hdpe_conduits",
                                         "dc_sub_array_conduit_clamps", "mvac_conduits", "lvac_hdpe_conduits",
                                         "lvac_conduit_clamps", "mv_cable_length", "surge_arrestors",
                                         "mvac_trench_lengths"
                                         ]

        if hook in components_for_direct_lookup:
            return block[hook]
        if hook in components_not_at_block_level:
            return facility.get(hook) / len(blocks)
        return None


class ComponentLineBuilder(BoqLineBuilder):
    def __init__(self, description):
        super().__init__(description)

    def make(self, line_template, facility, blocks, build_catalogue, pv_array_component=None):
        component_data = build_catalogue.get(line_template["hook"])

        manufacturer, model = self._get_model_manufacturer(component_data, line_template, pv_array_component)

        quantity = self._get_component_facility_quantity(facility, line_template["hook"], build_catalogue)
        self._data = self._data | {
            "unit": line_template["unit"],
            "quantity": format_round(quantity),
            "manufacturer": manufacturer,
            "model": model
        }
        if blocks is not None:
            blocks_quantities = dict(
                [(block_id,
                  self._get_component_block_quantity(blocks[block_id], line_template["hook"], build_catalogue))
                 for block_id in blocks]
            )

            blocks_quantities = self._round_block_quantities(blocks_quantities)

            self._data = self._data | {"blocks_quantities": blocks_quantities}

        return BoqLine(self._data)

    def _get_model_manufacturer(self, component_data, line_template, pv_array_component):
        definition = line_template.get("definition", "")
        if pv_array_component or MODULE in definition:
            if TRACKER in definition and pv_array_component:
                return (
                    pv_array_component.get("oem", "Generic"),
                    pv_array_component.get("name", "Generic")
                )
            return (
                pv_array_component.get("manufacturer") if pv_array_component else None,
                pv_array_component.get("model") if pv_array_component else None
            )

        return (
            component_data.get("manufacturer", "Generic") if component_data else "Generic",
            component_data.get("model", "Generic") if component_data else "Generic"
        )

    def _get_component_facility_quantity(self, facility, hook, build_catalogue=None):
        components_for_direct_lookup = [
            "string_cable_terminations", "dc_sub_array_cable_terminations", "lvac_cable_terminations",
            "ac_sub_array_cable_terminations", "mv_cable_terminations"
        ]
        if hook in components_for_direct_lookup:
            return facility[hook]

        component_facility_quantity = {
            "module": facility.get("module_count", {}),
            "module_interconnection": facility.get("module_count", {}),
            "pile": facility.get("pile_count", {}),
            "string_inverter": facility.get("junction_box_count_by_tag", {}).get("string_inverter", 0),
            "dc_combiner_box": facility.get("junction_box_count_by_tag", {}).get("dc_combiner_box", 0),
            "ac_combiner_box": facility.get("junction_box_count_by_tag", {}).get("ac_combiner_box", 0),
            "pts": facility.get("block_count", {}),
            "pcu": facility.get("block_count", {}),
            "string_cable": facility.get("dc_cable_length_by_tag", {}).get("string_cable", 0),
            "dc_jb_pcu_cable": facility.get("dc_cable_length_by_tag", {}).get("dc_jb_pcu_cable", 0),
            "ac_jb_pcu_cable": facility.get("ac_cable_length_by_tag", {}).get("ac_jb_pcu_cable", 0),
            "ac_jb_cb_cable": facility.get("ac_cable_length_by_tag", {}).get("ac_jb_cb_cable", 0),
        }

        trackers = dict(sorted(build_catalogue.get("trackers").items()))
        for tracker_name, tracker in trackers.items():
            component_facility_quantity[tracker_name] = facility.get("tracker_count_by_mode", {}).get(tracker_name, 0)
            module_model = tracker['pv_module']['model']
            component_facility_quantity[module_model] = (facility.get("module_count_by_mode", {}).get(module_model, 0)
                                                         if len(trackers) != 1 else facility.get("module_count", {}))

        return component_facility_quantity[hook]

    def _get_component_block_quantity(self, block, hook, build_catalogue=None):
        components_for_direct_lookup = [
            "string_cable_terminations", "dc_sub_array_cable_terminations", "lvac_cable_terminations",
            "ac_sub_array_cable_terminations", "mv_cable_terminations"
        ]
        if hook in components_for_direct_lookup:
            return block[hook]

        component_block_quantity = {
            "module": block["total_module_count"],
            "module_interconnection": block["total_module_count"],
            "tracker": sum([tracker_count for tracker_count in block["tracker_count_by_mode"].values()]),
            "pile": block["total_pile_count"],
            "string_inverter": block["junction_box_count_by_tag"].get("string_inverter", 0),
            "dc_combiner_box": block["junction_box_count_by_tag"].get("dc_combiner_box", 0),
            "ac_combiner_box": block["junction_box_count_by_tag"].get("ac_combiner_box", 0),
            "pts": 1,
            "pcu": 1,
            "string_cable": block["dc_cable_length_by_tag"].get("string_cable", 0),
            "dc_jb_pcu_cable": block["dc_cable_length_by_tag"].get("dc_jb_pcu_cable", 0),
            "ac_jb_pcu_cable": block["ac_cable_length_by_tag"].get("ac_jb_pcu_cable", 0),
            "ac_jb_cb_cable": block["ac_cable_length_by_tag"].get("ac_jb_cb_cable", 0),
        }

        trackers = dict(sorted(build_catalogue.get("trackers").items()))
        for tracker_name, tracker in trackers.items():
            component_block_quantity[tracker_name] = block.get("tracker_count_by_mode", {}).get(tracker_name, 0)
            module_model = tracker['pv_module']['model']
            component_block_quantity[module_model] = (block.get("module_count_by_mode", {}).get(module_model, 0)
                                                      if len(trackers) != 1 else block.get("total_module_count", 0))

        return component_block_quantity[hook]

    def _round_block_quantities(self, blocks_quantities):
        for key, value in blocks_quantities.items():
            blocks_quantities[key] = format_round(value)
        return blocks_quantities
