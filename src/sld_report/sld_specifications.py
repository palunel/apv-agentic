from enum import Enum


class SLDSpecifications(Enum):
    # Blocks
    DRAWING_TITLE_TEXT = "standard_title_text"
    SCALE_BAR = "standard_barscale"
    NORTH_POINT_GOLD = "north_point_gold"
    NORTH_POINT_GREY = "north_point_grey"
    SWITCHING_STATION = "switching_station"
    DETAIL_CALLOUT = "standard_detail_callout"

    BUSBAR = "busbar"
    COLLECTOR_33KV = "collector_33kv"
    CONDUCTOR_CABLE = "conductor_cable"
    PCU_PTS = "pcu_pts"
    LAST_PCU_PTS = "last_pcu_pts"
    PCU_EXPANDED_INVERTERS = "pcu_expanded_inverters"
    PCU_EXPANDED_NO_INVERTERS = "pcu_expanded_no_inverters"
    COMBINER_BOX = "combiner_box"
    COMBINER_BOX_EXPANDED = "combiner_box_expanded"
    STRING_INVERTER = "string_inverter"
    STRING_INVERTER_WITH_ISOLATOR = "string_inverter_with_isolator"
    PV_STRING = "pv_string"
    PV_STRING_LABEL = "pv_string_label"

    CIRCUIT_BREAKER = "circuit_breaker"
    CABLE_TYPE_1 = "cable_type_1"
    CABLE_TYPE_2 = "cable_type_2"
    CAPACITIVE_INDICATOR = "capacitive_indicator_1"
    CAPACITIVE_INDICATOR_2 = "capacitive_indicator_2"
    RATED_FUSE = "rated_fuse"
    RATED_ISOLATOR = "rated_isolator"
    D_PLSO = "d_plso1"
    DC_FUSE = "dc_fuse"
    DC_SWITCH = "dc_switch"
    DISCONNECTOR = "disconnector"
    EARTH = "earth"
    EARTH_SWITCH = "earth_switch"
    EARTH_SWITCH_2 = "earth_switch_2"
    EARTH_CB_DISC = "earth_cb_disc"
    EARTH_CB_LBSD = "earth_cb_lbsd"
    SURGE_ARRESTOR = "surge_arrestor"
    SURGE_ARRESTOR_2 = "surge_arrestor_2"
    SURGE_ARRESTOR_WITH_ARROW = "surge_arrester_w_arrow"
    FUSE_TRANSFORMER_PROTECTION = "fuse_transformer_protection"
    GFDI = "gfdi"
    ISOLATOR_2 = "isolator_2"
    LBSD_EARTHED = "lbsd_earthed"
    LBSD_EARTHED_2 = "lbsd_earthed_2"
    MOTOR = "motor"
    RCM = "rcm"
    SWITCH_DISCONNECTOR = "switch_disconnector"
    TRANSFORMER_Y_D = "transformer_y_d"
    TRANSFORMER_Y_D_EARTHED = "transformer_y_d_earthed"
    TRANSFORMER_Y_D_EARTHED_2 = "transformer_y_d_earthed_2"
    FEEDER_22KV = "feeder_22kv"
    SURGE_PROTECTION_DEVICE = "surge_protection_device"

    # Layers
    LEGEND_LAYER = "APV - Legend"
    NOTES_LAYER = "APV - Notes"
    TITLE_BLOCK_LAYER = "APV - Title Block"
    SUBSTATION_LAYER = 'APV - Substation'
    ELECTRICAL_LAYER = 'APV - Electrical'
    CABLE_LAYER = 'APV - Cables'
    MVS_LAYER = 'APV - MVS'
    JUNCTION_BOX_LAYER = 'APV - Junction Box'
    PV_STRING_LAYER = 'APV - PV Strings'
