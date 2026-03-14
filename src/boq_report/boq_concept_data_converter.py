def convert_sizing_to_concept_facility(config, sizing_model):
    concept_facility = {
        "module_count": sizing_model.get("module_count"),
        "module_count_by_mode": sizing_model.get('module_count_by_mode'),
        "tracker_count_by_mode": config.get('sizing', {}).get('tracker_count'),
        "junction_box_count_by_tag": {
            "string_inverter": config.get('sizing', {}).get("string_inverter_count", None),
            "dc_combiner_box": sizing_model.get("dc_combiner_box_count", None),
            "ac_combiner_box": sizing_model.get("ac_combiner_box_count", None)
        },
        "block_count": config["sizing"]["pts_count"] if config["sizing"]["pts_count"] else config["sizing"]["pcu_count"],
        "clean_terrain": sizing_model.get('clean_terrain'),
        "clean_project_area": sizing_model.get('clean_project_area'),
        "road_cut": sizing_model.get('road_cut'),
        "road_fill": sizing_model.get('road_fill'),
        "road_length": sizing_model.get('road_length'),
        "security_fence_length": sizing_model.get('security_fence_length'),
        "security_gate_qty": sizing_model.get('security_gate_qty'),
        "security_gate_house_size": sizing_model.get('security_gate_house_size'),
        "om_building_size": sizing_model.get('om_building_size'),
        "equipment_earth_mat_count": sizing_model.get('equipment_earth_mat_count'),
        "site_earth_mat_count": sizing_model.get('site_earth_mat_count'),
        "lighting_protection_qty": sizing_model.get('lighting_protection_qty'),
        "additional_tracker_bonding": sizing_model.get('additional_tracker_bonding'),
        "testing_commissioning_documentation_qty": sizing_model.get('testing_commissioning_documentation_qty'),
        "general_and_preliminary_qty": sizing_model.get('general_and_preliminary_qty'),
        "studies_qty": sizing_model.get('studies_qty'),
        "grid_connection_infrastructure_qty": sizing_model.get('grid_connection_infrastructure_qty'),
        "overhead_lines_qty": sizing_model.get('overhead_lines_qty'),
        "tracker_count": config.get('sizing', {}).get('tracker_count'),
        "dc_combiner_box_count": sizing_model.get('dc_combiner_box_count'),
        "string_inverter_count": config.get('sizing', {}).get('string_inverter_count'),
        "ac_combiner_box_count": sizing_model.get('ac_combiner_box_count'),
     }

    return concept_facility
