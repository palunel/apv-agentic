from typing import Dict, List, Any
from unittest.mock import MagicMock, Mock

import jwt
import pytest
from autopv_auth.authentication import authentication
from autopv_projects.models import ProjectInformationResponse
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from api import app
from src.models import PointModel
from src.projects_client import get_company_id_from_project_id


@pytest.fixture()
def project_mock_data():
    return ProjectInformationResponse(
        project_id='p',
        project_name='123',
        description='456',
        project_state='active',
        company_id='company_123',
        client_id='client_123',
        created_on='2024-01-01T00:00:00',
        location='South Africa',
        is_marked_for_deletion=False,
        allocated_capacity=100.0,
        utilised_capacity=50.0,
        centroid='-28.3442,21.5747',
        requested_capacity=None
    )


@pytest.fixture()
def dc_dc_run_definition():
    return {
        'run_id': '',
        'build_config': {
            "project_details": {
                "project_name": "Default Project",
                "client": "Default Client",
                "location": "South Africa",
                "description": "Default",
                "iteration_description": "Default",
                "tag": "Default",
            },
            "site": {
                "ac_cable_variable_correction": 1.0,
                "architecture": "001",
                "grid_connection": "transmission",
                "mv_voltage": 33.0,
                "combiner_prefix": "CB",
                "conduit_fixed_correction": 1.0,
                "conduit_variable_correction": 1.0,
                "dc_cable_variable_correction": 1.0,
                "frequency": 50.0,
                "inverter_prefix": "INV",
                "pcu_prefix": "pcu",
                "pf": 1.0,
                "reference": {"x": 0.0, "y": 0.0},
                "string_prefix": "S",
                "projection": "utm_zone_13n",
                "code": "EPSG:20936"
            },
            "pv_array_geometry": {
                "pitch": 7.0,
                "main_corridor_width": 20.0,
                "minor_corridor_width": 0.0,
                "table_height": 1.5,
                "has_alt": True,
                "north_south_tracker_spacing": 20.0,
                "module_connection_offset_y": 0.5,
            },
            "sorting": {
                "block": False,
                "even_inputs": True,
                "even_jbs": True,
                "fill": "center",
                "in_block": False,
                "in_block_loc": "row_center",
            },
            "routing": {
                "seq": ["pile", "ground", "trench"],
                "cables_per_conduit": 3,
                "corridor_offset": 1.5,
                "direct_to_jb": False,
                "down_pile_offset": 0.5,
                "jb_setback": 0.8,
                "minor_corridors": False,
                "trench_depth": 0.5,
                "trench_routing": "row_ends",
                "trench_ignore_offset_rows": 0,
            },
            "kml_record": {
                "altitude": 0.0,
                "area": 2706057.3287364836,
                "average_temp": 22.996334614247708,
                "centroid": {"x": 21.573013877272093, "y": -28.35794726147754, "z": 0},
                "estimated_dc_capacity": 159.17984286685197,
                "max_temp": 27.2,
                "min_temp": 17.5,
                "perimeter": 10344.266873515731,
                "meteo_source": "merra2",
                "timezone": "Etc/GMT+2",
                "min_site_temp": 17.5,
                "min_design_temp": 15.0,
                "horizontal_irradiance": 159.14,
                "beam_irradiance": 145.62,
                "diffuse_irradiance": 62.42,
                "wind_speed_10m": 1.36
            },
            "cable_sizing": {
                "max_cables": 5,
                "min_cables": 3,
                "max_trench_width": 2.0,
                "trench_clearance_piles": 0.05,
                "soil_temp": 19.0,
                "native_tr": 2.0,
                "bedding_clearance": 0.05,
                "cable_spacing": 0.1,
                "cable_depth": 0.5,
            },
            "junction_boxes": {"jb_connect_height": 1.2, "symmetrical": True},
            "calc_params": {"precision": 3, "bend_correction": False},
            "sizing": {
                "ac_power_actual": 41750,
                "ac_power_target": 41538,
                "central_inverter_count": 92,
                "dc_ac_ratio_actual": 1.15,
                "dc_ac_ratio_target": 1.25,
                "dc_power_actual": 51922.5,
                "pcu_count": 5,
                "power_per_string": 17.5,
                "power_per_tracker": 42.5,
                "pts_count": 0,
                "string_count": {'tracker_main': 1800},
                "string_inverter_count": 0,
                "tracker_count": {'tracker_main': 600},
                "transformer_power_actual": 41750
            }
        },
        'build_catalogue': {
            "trackers": {"tracker_main": {
                "name": "NXTracker Single-Row 1P 3S-30M",
                "id": "NXT01",
                "type": "Single-Row",
                "oem": "NXTracker",
                "modules_in_series": 30,
                "number_of_strings": 3,
                "no_of_tables": 1,
                "module_gap": 0.02,
                "motor_gap": 0.5,
                "module_layout": "1P",
                "piles": {
                    "drive": 9,
                    "non-drive": 5
                },
                "tracker_config": "30B-30Z>B500-Z0",
                "wiring_config": "Daisy-Chain",
                "user_tag": "7SS",
                "pv_module": {
                    "id": 55,
                    "volt_imp": 650.2279,
                    "tag": "module",
                    "manufacturer": "Risen",
                    "model": "RSM132-8-650BMDG-650",
                    "width": 1.303,
                    "length": 2.348,
                    "height": 0.035,
                    "weight": 41.0,
                    "i_mp": 17.17,
                    "v_mp": 37.87,
                    "power_peak": 650.0,
                    "rate": 0.0,
                    "currency": "USD",
                    "architecture": "111",
                    "power_tolerance": 0.03,
                    "v_oc": 45.49,
                    "i_sc": 18.18,
                    "alpha_pmax": -0.34,
                    "alpha_voc": -0.25,
                    "alpha_isc": 0.04,
                    "cable": 4.0,
                    "fuse_max": 35.0,
                    "modules_per_container": 558.0,
                    "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf",
                    "bifaciality_factor": 0.7,
                }
            },
                "tracker_alt": {
                    "name": "NXTracker Single-Row 1P 3S-30M",
                    "id": "NXT01",
                    "type": "Single-Row",
                    "oem": "NXTracker",
                    "modules_in_series": 30,
                    "number_of_strings": 3,
                    "no_of_tables": 1,
                    "module_gap": 0.02,
                    "motor_gap": 0.5,
                    "module_layout": "1P",
                    "piles": {
                        "drive": 9,
                        "non-drive": 5
                    },
                    "tracker_config": "30Z>Z0",
                    "wiring_config": "Daisy-Chain",
                    "user_tag": "7SS",
                    "pv_module": {
                        "id": 55,
                        "volt_imp": 650.2279,
                        "tag": "module",
                        "manufacturer": "Risen",
                        "model": "RSM132-8-650BMDG-650",
                        "width": 1.303,
                        "length": 2.348,
                        "height": 0.035,
                        "weight": 41.0,
                        "i_mp": 17.17,
                        "v_mp": 37.87,
                        "power_peak": 650.0,
                        "rate": 0.0,
                        "currency": "USD",
                        "architecture": "111",
                        "power_tolerance": 0.03,
                        "v_oc": 45.49,
                        "i_sc": 18.18,
                        "alpha_pmax": -0.34,
                        "alpha_voc": -0.25,
                        "alpha_isc": 0.04,
                        "cable": 4.0,
                        "fuse_max": 35.0,
                        "modules_per_container": 558.0,
                        "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf",
                        "bifaciality_factor": 0.7,
                    }
                }},
            "dc_combiner_box": {
                "id": 1,
                "manufacturer": "Sungrow",
                "tag": "junction_box",
                "model": "PVS-24MH-24",
                "width": 0.95,
                "length": 0.275,
                "height": 0.73,
                "weight": 44.0,
                "inputs": 24,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "001",
                "dc_voltage": 1500.0,
                "dc_input_current": 15.5,
                "dc_output_current": 372.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/dc_combiner_boxes/DcCombinerBox_Sungrow_PVS-16MH-18MH-20MH-24MH.pdf",
            },
            "pcu": {
                "id": 1,
                "manufacturer": "Sungrow",
                "tag": "junction_box",
                "model": "SG6250HV-MV-32",
                "width": 12.192,
                "length": 2.438,
                "height": 2.896,
                "weight": 29000.0,
                "inputs": 32,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "001",
                "dc_voltage": 1500.0,
                "inverter_count": 2.0,
                "dc_current": 7994.0,
                "dc_inverter_current": 3997.0,
                "ac_power": 6250.0,
                "ac_inverter_power": 3125.0,
                "ac_current": 6616.0,
                "ac_inverter_current": 3308.0,
                "mvac_current": 199.0,
                "transformer_power": 6250.0,
                "lv_voltage_min": 0.6,
                "lv_voltage_max": 0.6,
                "mv_voltage_min": 20.0,
                "mv_voltage_max": 35.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/central_inverters/CentralInverter_Sungrow_SG6250HV-SG6800HV.pdf",
            },
            "string_cable": {
                "id": 8,
                "tag": "dc_jb_pcu_cable",
                "manufacturer": "KEI",
                "model": "1-Core 400mm2",
                "size": 400.0,
                "cores": 1,
                "bending_radius": 14.0,
                "diameter": 0,
                "material": "Al",
                "imp": 516.0,
                "ohm_km_20": 0.078,
                "ohm_km_90": 0.1,
                "reactance": 0.0,
                "rate": 2.5,
                "currency": "USD",
                "architecture": "001",
                "data_sheet": None,
                "inductance": 0,
            },
            "dc_jb_pcu_cable": {
                "id": 8,
                "tag": "dc_jb_pcu_cable",
                "manufacturer": "KEI",
                "model": "1-Core 400mm2",
                "size": 400.0,
                "cores": 1,
                "bending_radius": 14.0,
                "diameter": 0,
                "material": "Al",
                "imp": 516.0,
                "ohm_km_20": 0.078,
                "ohm_km_90": 0.1,
                "reactance": 0.0,
                "rate": 2.5,
                "currency": "USD",
                "architecture": "001",
                "data_sheet": None,
                "inductance": 0,
            }
        },
        "yield_config": {
            "ac_losses": {
                "ac_wiring": 1,
                "constant_transformer": 0.1,
                "mv_line": 0.4,
                "resistive_transformer": 1
            },
            "dc_losses": {
                "age": 0,
                "availability": 0,
                "connections": 0,
                "lid": 1.5,
                "mismatch": 2,
                "nameplate_rating": 1,
                "shading": 3,
                "snow": 0,
                "soiling": 2,
                "wiring": 1
            },
            "system": {
                "albedo": 0.2,
                "axis_azimuth": 0,
                "axis_tilt": 0,
                "backtrack": True,
                "max_angle": 55
            }
        }
    }


@pytest.fixture()
def dc_ac_run_definition():
    return {
        'run_id': '',
        'tag': 'test_tag',
        "build_config": {
            "project_details": {
                "project_name": "Default Project",
                "client": "Default Client",
                "location": "South Africa",
                "description": "Default",
                "iteration_description": "Default",
                "tag": "Default",
            },
            "site": {
                "ac_cable_variable_correction": 1.0,
                "architecture": "010",
                "grid_connection": "transmission",
                "mv_voltage": 33.0,
                "combiner_prefix": "CB",
                "conduit_fixed_correction": 1.0,
                "conduit_variable_correction": 1.0,
                "dc_cable_variable_correction": 1.0,
                "frequency": 50.0,
                "inverter_prefix": "INV",
                "pcu_prefix": "pcu",
                "pf": 1.0,
                "reference": {"x": 0.0, "y": 0.0},
                "string_prefix": "S",
                "projection": "utm_zone_13n",
                "code": "EPSG:20936"
            },
            "pv_array_geometry": {
                "pitch": 7.0,
                "main_corridor_width": 20.0,
                "minor_corridor_width": 0.0,
                "table_height": 1.5,
                "has_alt": True,
                "north_south_tracker_spacing": 20.0,
                "module_connection_offset_y": 0.5,
            },
            "sorting": {
                "block": False,
                "even_inputs": True,
                "even_jbs": True,
                "fill": "center",
                "in_block": False,
                "in_block_loc": "row_center",
            },
            "routing": {
                "seq": ["pile", "ground", "trench"],
                "cables_per_conduit": 3,
                "corridor_offset": 1.5,
                "direct_to_jb": False,
                "down_pile_offset": 0.5,
                "jb_setback": 0.8,
                "minor_corridors": False,
                "trench_depth": 0.5,
                "trench_routing": "row_ends",
                "trench_ignore_offset_rows": 0,
            },
            "kml_record": {
                "altitude": 500,
                "area": 2706057.3287364836,
                "average_temp": 22.996334614247708,
                "centroid": {"x": 21.573013877272093, "y": -28.35794726147754, "z": 0},
                "estimated_dc_capacity": 159.17984286685197,
                "max_temp": 27.2,
                "min_temp": 17.5,
                "perimeter": 10344.266873515731,
                "meteo_source": "merra2",
                "radiation_source": "PVGIS-ERA5",
                "timezone": "Etc/GMT+2",
                "min_site_temp": 0.0,
                "min_design_temp": 0.0,
                "horizontal_irradiance": 159.14,
                "beam_irradiance": 145.62,
                "diffuse_irradiance": 62.42,
                "wind_speed_10m": 1.36
            },
            "cable_sizing": {
                "max_cables": 5,
                "min_cables": 3,
                "max_trench_width": 2.0,
                "trench_clearance_piles": 0.05,
                "soil_temp": 19.0,
                "native_tr": 2.0,
                "bedding_clearance": 0.05,
                "cable_spacing": 0.1,
                "cable_depth": 0.5,
            },
            "junction_boxes": {"jb_connect_height": 1.2, "symmetrical": True},
            "calc_params": {"precision": 3, "bend_correction": False},
            "sizing": {
                "ac_power_actual": 41750,
                "ac_power_target": 41538,
                "central_inverter_count": 0,
                "dc_ac_ratio_actual": 1.15,
                "dc_ac_ratio_target": 1.25,
                "dc_power_actual": 51922.5,
                "pcu_count": 0,
                "power_per_string": 17.5,
                "power_per_tracker": 42.5,
                "pts_count": 5,
                "string_count": 1800,
                "string_inverter_count": 92,
                "tracker_count": 600,
                "transformer_power_actual": 41750
            }
        },
        "build_catalogue": {
            "trackers": {"tracker_main": {
                "name": "NXTracker Single-Row 1P 3S-30M",
                "id": "NXT01",
                "type": "Single-Row",
                "oem": "NXTracker",
                "modules_in_series": 30,
                "number_of_strings": 3,
                "no_of_tables": 1,
                "module_gap": 0.02,
                "motor_gap": 0.5,
                "module_layout": "1P",
                "piles": {
                    "drive": 9,
                    "non-drive": 5
                },
                "tracker_config": "30B-30Z>B500-Z0",
                "wiring_config": "Daisy-Chain",
                "user_tag": "7SS",
                'pv_module': {
                    "id": 55,
                    "volt_imp": 650.2279,
                    "tag": "module",
                    "manufacturer": "Risen",
                    "model": "RSM132-8-650BMDG-650",
                    "width": 1.303,
                    "length": 2.348,
                    "height": 0.035,
                    "weight": 41.0,
                    "i_mp": 17.17,
                    "v_mp": 37.87,
                    "power_peak": 650.0,
                    "rate": 0.0,
                    "currency": "USD",
                    "architecture": "111",
                    "power_tolerance": 0.03,
                    "v_oc": 45.49,
                    "i_sc": 18.18,
                    "alpha_pmax": -0.34,
                    "alpha_voc": -0.25,
                    "alpha_isc": 0.04,
                    "cable": 4.0,
                    "fuse_max": 35.0,
                    "modules_per_container": 558.0,
                    "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf",
                    "bifaciality_factor": 0.7,
                }
            },
                "tracker_alt": {
                    "name": "NXTracker Single-Row 1P 3S-30M",
                    "id": "NXT01",
                    "type": "Single-Row",
                    "oem": "NXTracker",
                    "modules_in_series": 30,
                    "number_of_strings": 2,
                    "no_of_tables": 1,
                    "module_gap": 0.02,
                    "motor_gap": 0.5,
                    "module_layout": "1P",
                    "piles": {
                        "drive": 9,
                        "non-drive": 5
                    },
                    "tracker_config": "30Z>Z0",
                    "wiring_config": "Daisy-Chain",
                    "user_tag": "7SS",
                    'pv_module': {
                        "id": 55,
                        "volt_imp": 650.2279,
                        "tag": "module",
                        "manufacturer": "Risen",
                        "model": "RSM132-8-650BMDG-650",
                        "width": 1.303,
                        "length": 2.348,
                        "height": 0.035,
                        "weight": 41.0,
                        "i_mp": 17.17,
                        "v_mp": 37.87,
                        "power_peak": 650.0,
                        "rate": 0.0,
                        "currency": "USD",
                        "architecture": "111",
                        "power_tolerance": 0.03,
                        "v_oc": 45.49,
                        "i_sc": 18.18,
                        "alpha_pmax": -0.34,
                        "alpha_voc": -0.25,
                        "alpha_isc": 0.04,
                        "cable": 4.0,
                        "fuse_max": 35.0,
                        "modules_per_container": 558.0,
                        "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf",
                        "bifaciality_factor": 0.7,
                    }
                }},
            "string_inverter": {
                "id": 1,
                "manufacturer": "Sungrow",
                "tag": "junction_box",
                "model": "SG250HX-24",
                "width": 1.051,
                "length": 0.363,
                "height": 0.66,
                "weight": 65.0,
                "inputs": 24,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "110",
                "dc_voltage": 1500.0,
                "dc_current": 312.0,
                "ac_power_30": 250.0,
                "ac_power_40": 225.0,
                "ac_current": 180.5,
                "ac_voltage": 800.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/string_inverters/StringInverter_Sungrow_SG250HX.pdf",
            },
            "pts": {
                "id": 1,
                "manufacturer": "Sungrow",
                "tag": "junction_box",
                "model": "MVS6750-LV-30",
                "width": 6.058,
                "length": 2.438,
                "height": 2.896,
                "weight": 23000.0,
                "inputs": 30,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "110",
                "ac_power": 6750.0,
                "lv_voltage_min": 0.8,
                "lv_voltage_max": 0.8,
                "mv_voltage_min": 20.0,
                "mv_voltage_max": 35.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/power_transformer_stations/PowerTransformerStation_Sungrow_MVS6750-LV.pdf",
            },
            "string_cable": {
                "id": 2,
                "tag": "string_cable",
                "manufacturer": "HELOKABEL",
                "model": "SOLARFLEX-X PV1-F(16mm)",
                "size": 16.0,
                "cores": 1,
                "bending_radius": 33.2,
                "diameter": 0,
                "material": "Cu",
                "imp": 205.92,
                "ohm_km_20": 1.24,
                "ohm_km_90": 0.0,
                "reactance": 0.0,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "111",
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/cables/Cable_Helukabel_SOLARFLEX-X-PV1-F.pdf",
                "inductance": 0,
            },
            "ac_jb_pcu_cable": {
                "id": 9,
                "tag": "ac_jb_pcu_cable",
                "manufacturer": "Prysmian",
                "model": "A2XRY 3x300",
                "size": 300.0,
                "cores": 3,
                "bending_radius": 12.0,
                "diameter": 0,
                "material": "Al",
                "imp": 461.0,
                "ohm_km_20": 0.1,
                "ohm_km_90": 0.132,
                "reactance": 0.062,
                "rate": 2.0,
                "currency": "USD",
                "architecture": "110",
                "data_sheet": None,
                "inductance": 0,
            }
        },
        "yield_config": {
            "ac_losses": {
                "ac_wiring": 1,
                "constant_transformer": 0.1,
                "mv_line": 0.4,
                "resistive_transformer": 1
            },
            "dc_losses": {
                "age": 0,
                "availability": 0,
                "connections": 0,
                "lid": 1.5,
                "mismatch": 2,
                "nameplate_rating": 1,
                "shading": 3,
                "snow": 0,
                "soiling": 2,
                "wiring": 1
            },
            "system": {
                "albedo": 0.2,
                "axis_azimuth": 0,
                "axis_tilt": 0,
                "backtrack": True,
                "max_angle": 55
            }
        }
    }


@pytest.fixture()
def dc_ac_ac_run_definition():
    return {
        'run_id': 'test',
        'build_config': {
            "project_details": {
                "project_name": "Default Project",
                "client": "Default Client",
                "location": "South Africa",
                "description": "Default",
                "iteration_description": "Default",
                "tag": "Default",
            },
            "site": {
                "ac_cable_variable_correction": 1.0,
                "architecture": "100",
                "grid_connection": "transmission",
                "mv_voltage": 33.0,
                "combiner_prefix": "CB",
                "conduit_fixed_correction": 1.0,
                "conduit_variable_correction": 1.0,
                "dc_cable_variable_correction": 1.0,
                "frequency": 50.0,
                "inverter_prefix": "INV",
                "pcu_prefix": "pcu",
                "pf": 1.0,
                "reference": {"x": 0.0, "y": 0.0},
                "string_prefix": "S",
                "projection": "utm_zone_13n",
                "code": "EPSG:20936"
            },
            "pv_array_geometry": {
                "pitch": 7.0,
                "main_corridor_width": 20.0,
                "minor_corridor_width": 0.0,
                "table_height": 1.5,
                "has_alt": True,
                "north_south_tracker_spacing": 20.0,
                "module_connection_offset_y": 0.5,
            },
            "sorting": {
                "block": False,
                "even_inputs": True,
                "even_jbs": True,
                "fill": "center",
                "in_block": False,
                "in_block_loc": "row_center",
            },
            "routing": {
                "seq": ["pile", "ground", "trench"],
                "cables_per_conduit": 3,
                "corridor_offset": 1.5,
                "direct_to_jb": False,
                "down_pile_offset": 0.5,
                "jb_setback": 0.8,
                "minor_corridors": False,
                "trench_depth": 0.5,
                "trench_routing": "row_ends",
                "trench_ignore_offset_rows": 0,
            },
            "kml_record": {
                "altitude": 0.0,
                "area": 2706057.3287364836,
                "average_temp": 22.996334614247708,
                "centroid": {"x": 21.573013877272093, "y": -28.35794726147754, "z": 0},
                "estimated_dc_capacity": 159.17984286685197,
                "max_temp": 27.2,
                "min_temp": 17.5,
                "perimeter": 10344.266873515731,
                "meteo_source": "merra2",
                "timezone": "Etc/GMT+2",
                "min_site_temp": 17.5,
                "min_design_temp": 0.0,
                "horizontal_irradiance": 159.14,
                "beam_irradiance": 145.62,
                "diffuse_irradiance": 62.42,
                "wind_speed_10m": 1.36
            },
            "cable_sizing": {
                "max_cables": 5,
                "min_cables": 3,
                "max_trench_width": 2.0,
                "trench_clearance_piles": 0.05,
                "soil_temp": 19.0,
                "native_tr": 2.0,
                "bedding_clearance": 0.05,
                "cable_spacing": 0.1,
                "cable_depth": 0.5,
            },
            "junction_boxes": {"jb_connect_height": 1.2, "symmetrical": True},
            "calc_params": {"precision": 3, "bend_correction": False},
            "sizing": {
                "ac_power_actual": 41750,
                "ac_power_target": 41538,
                "central_inverter_count": 0,
                "dc_ac_ratio_actual": 1.15,
                "dc_ac_ratio_target": 1.25,
                "dc_power_actual": 51922.5,
                "pcu_count": 0,
                "power_per_string": 17.5,
                "power_per_tracker": 42.5,
                "pts_count": 5,
                "string_count": 1800,
                "string_inverter_count": 92,
                "tracker_count": 600,
                "transformer_power_actual": 41750
            }
        },
        'build_catalogue': {
            "trackers": {"tracker_main": {
                "name": "NXTracker Single-Row 1P 3S-30M",
                "id": "NXT01",
                "type": "Single-Row",
                "oem": "NXTracker",
                "modules_in_series": 30,
                "number_of_strings": 3,
                "no_of_tables": 1,
                "module_gap": 0.02,
                "motor_gap": 0.5,
                "module_layout": "1P",
                "piles": {
                    "drive": 9,
                    "non-drive": 5
                },
                "tracker_config": "30B-30Z>B500-Z0",
                "wiring_config": "Daisy-Chain",
                "user_tag": "7SS",
                "pv_module": {
                    "id": 55,
                    "volt_imp": 650.2279,
                    "tag": "module",
                    "manufacturer": "Risen",
                    "model": "RSM132-8-650BMDG-650",
                    "width": 1.303,
                    "length": 2.348,
                    "height": 0.035,
                    "weight": 41.0,
                    "i_mp": 17.17,
                    "v_mp": 37.87,
                    "power_peak": 650.0,
                    "rate": 0.0,
                    "currency": "USD",
                    "architecture": "111",
                    "power_tolerance": 0.03,
                    "v_oc": 45.49,
                    "i_sc": 18.18,
                    "alpha_pmax": -0.34,
                    "alpha_voc": -0.25,
                    "alpha_isc": 0.04,
                    "cable": 4.0,
                    "fuse_max": 35.0,
                    "modules_per_container": 558.0,
                    "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf",
                    "bifaciality_factor": 0.7,
                }
            },
                "tracker_alt": {
                    "name": "NXTracker Single-Row 1P 3S-30M",
                    "id": "NXT01",
                    "type": "Single-Row",
                    "oem": "NXTracker",
                    "modules_in_series": 30,
                    "number_of_strings": 2,
                    "no_of_tables": 1,
                    "module_gap": 0.02,
                    "motor_gap": 0.5,
                    "module_layout": "1P",
                    "piles": {
                        "drive": 9,
                        "non-drive": 5
                    },
                    "tracker_config": "30Z>Z0",
                    "wiring_config": "Daisy-Chain",
                    "user_tag": "7SS",
                    "pv_module": {
                        "id": 55,
                        "volt_imp": 650.2279,
                        "tag": "module",
                        "manufacturer": "Risen",
                        "model": "RSM132-8-650BMDG-650",
                        "width": 1.303,
                        "length": 2.348,
                        "height": 0.035,
                        "weight": 41.0,
                        "i_mp": 17.17,
                        "v_mp": 37.87,
                        "power_peak": 650.0,
                        "rate": 0.0,
                        "currency": "USD",
                        "architecture": "111",
                        "power_tolerance": 0.03,
                        "v_oc": 45.49,
                        "i_sc": 18.18,
                        "alpha_pmax": -0.34,
                        "alpha_voc": -0.25,
                        "alpha_isc": 0.04,
                        "cable": 4.0,
                        "fuse_max": 35.0,
                        "modules_per_container": 558.0,
                        "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf",
                        "bifaciality_factor": 0.7,
                    }
                }},
            "string_inverter": {
                "id": 1,
                "manufacturer": "Sungrow",
                "tag": "junction_box",
                "model": "SG250HX-24",
                "width": 1.051,
                "length": 0.363,
                "height": 0.66,
                "weight": 65.0,
                "inputs": 24,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "110",
                "dc_voltage": 1500.0,
                "dc_current": 312.0,
                "ac_power_30": 250.0,
                "ac_power_40": 225.0,
                "ac_current": 180.5,
                "ac_voltage": 800.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/string_inverters/StringInverter_Sungrow_SG250HX.pdf",
            },
            "pts": {
                "id": 1,
                "manufacturer": "Sungrow",
                "tag": "junction_box",
                "model": "MVS6750-LV-30",
                "width": 6.058,
                "length": 2.438,
                "height": 2.896,
                "weight": 23000.0,
                "inputs": 30,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "110",
                "ac_power": 6750.0,
                "lv_voltage_min": 0.8,
                "lv_voltage_max": 0.8,
                "mv_voltage_min": 20.0,
                "mv_voltage_max": 35.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/power_transformer_stations/PowerTransformerStation_Sungrow_MVS6750-LV.pdf",
            },
            "ac_combiner_box": {
                "id": 1,
                "manufacturer": "Weidmueller",
                "tag": "junction_box",
                "model": "PV 40601S2V1C0A1ES-6",
                "width": 0.85,
                "length": 0.35,
                "height": 1.0,
                "weight": None,
                "inputs": 6,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "100",
                "ac_voltage": 400.0,
                "ac_input_current": 510.0,
                "ac_output_current": 600.0,
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/ac_combiner_boxes/AcCombinerBox_Weidmueller_400V-690V-800V.pdf",
            },
            "string_cable": {
                "id": 2,
                "tag": "string_cable",
                "manufacturer": "HELOKABEL",
                "model": "SOLARFLEX-X PV1-F(16mm)",
                "size": 16.0,
                "cores": 1,
                "bending_radius": 33.2,
                "diameter": 0,
                "material": "Cu",
                "imp": 205.92,
                "ohm_km_20": 1.24,
                "ohm_km_90": 0.0,
                "reactance": 0.0,
                "rate": 0.0,
                "currency": "USD",
                "architecture": "111",
                "data_sheet": "https://d2ib7z4286p8j1.cloudfront.net/cables/Cable_Helukabel_SOLARFLEX-X-PV1-F.pdf",
                "inductance": 0,
            },
            "ac_jb_pcu_cable": {
                "id": 10,
                "tag": "ac_jb_cb_cable",
                "manufacturer": "HELOKABEL",
                "model": "output cable",
                "size": 300.0,
                "cores": 1,
                "bending_radius": 12.0,
                "diameter": 0,
                "material": "Al",
                "imp": 249.0,
                "ohm_km_20": 0.1,
                "ohm_km_90": 0.132,
                "reactance": 0.056,
                "rate": 1.0,
                "currency": "USD",
                "architecture": "100",
                "data_sheet": None,
                "inductance": 0,
            },
            "ac_jb_cb_cable": {
                "id": 10,
                "tag": "ac_jb_cb_cable",
                "manufacturer": "HELOKABEL",
                "model": "output cable",
                "size": 300.0,
                "cores": 1,
                "bending_radius": 12.0,
                "diameter": 0,
                "material": "Al",
                "imp": 249.0,
                "ohm_km_20": 0.1,
                "ohm_km_90": 0.132,
                "reactance": 0.056,
                "rate": 1.0,
                "currency": "USD",
                "architecture": "100",
                "data_sheet": None,
                "inductance": 0,
            }
        },
        "yield_config": {
            "ac_losses": {
                "ac_wiring": 1,
                "constant_transformer": 0.1,
                "mv_line": 0.4,
                "resistive_transformer": 1
            },
            "dc_losses": {
                "age": 0,
                "availability": 0,
                "connections": 0,
                "lid": 1.5,
                "mismatch": 2,
                "nameplate_rating": 1,
                "shading": 3,
                "snow": 0,
                "soiling": 2,
                "wiring": 1
            },
            "system": {
                "albedo": 0.2,
                "axis_azimuth": 0,
                "axis_tilt": 0,
                "backtrack": True,
                "max_angle": 55
            }
        }
    }


@pytest.fixture()
def dc_dc_facility_and_block():
    facility = {
        "facility": {
            "ac_cable_count_by_tag": {},
            "ac_cable_length_by_tag": {},
            "ac_cable_power_loss_by_tag": {},
            "ac_power": 123200000.0,
            "ac_power_loss": 0,
            "ac_power_loss_percent": 0.0,
            "ac_power_mw": 123.2,
            "ac_sub_array_cable_terminations": 0,
            "ancillary_works": 3.0,
            "architecture": "DcDc",
            "aux_cable_terminations": 102.0,
            "aux_cables": 14784.0,
            "block_count": 28,
            "cctv_cameras_quantity": 18,
            "cctv_server_cabinets": 1,
            "ci_equipment": 1,
            "clean_project_area": 92525.64706256975,
            "clean_terrain": 2336562.258469034,
            "client": "Sonvanger",
            "concrete_drift": 532.224,
            "copper_earth_cables": 80535.0,
            "culverts_drainage": 61.53840000000001,
            "cut_and_fill": 24948.0,
            "dc_cable_count_by_tag": {
                "dc_jb_pcu_cable": 506,
                "string_cable": 7943
            },
            "dc_cable_length_by_tag": {
                "dc_jb_pcu_cable": 131721.65297999998,
                "string_cable": 856151.5064600003
            },
            "dc_cable_power_loss_by_tag": {
                "dc_jb_pcu_cable": 601434.6251951298,
                "string_cable": 674469.1750876907
            },
            "dc_power": 119145000.0,
            "dc_power_loss": 1275903.8002828206,
            "dc_power_loss_percent": 1.0708832097719758,
            "dc_sub_array_cable_terminations": 1012,
            "dc_sub_array_conduit_clamps": 112,
            "dc_sub_array_hdpe_conduits": 56,
            "dc_trench_lengths": 8699.779999999999,
            "earth_mats_bars_fittings": 31,
            "g5_layers": 4158.0,
            "g7_layers": 8316.0,
            "general_and_preliminary": 1,
            "gravel_wearing_course": 74905.6,
            "grid_connection_infrastructure": 1,
            "guardhouse_quantity": 1,
            "internal_road_width": 4,
            "junction_box_count_by_tag": {
                "dc_combiner_box": 506
            },
            "laux_trenching": 1500.0,
            "longitudinal_drainage": 16632.0,
            "lv_auxiliary_cables": 56,
            "lvac_cable_terminations": 0,
            "lvac_conduit_clamps": 112,
            "lvac_hdpe_conduits": 56,
            "main_corridor_width": 20.0,
            "max_ac_circuit_length": 0,
            "max_ac_string_circuit_length": 0,
            "max_ac_sub_array_circuit_length": 0,
            "max_ac_sub_array_volt_drop_percent": 0,
            "max_ac_string_volt_drop_percent": 0,
            "max_ac_volt_drop_percent": 0,
            "max_dc_circuit_length": 1182.76494,
            "max_dc_string_circuit_length": 994.5431600000001,
            "max_dc_sub_array_circuit_length": 994.5431600000001,
            "max_dc_string_volt_drop_percent": 2.296215170123137,
            "max_dc_sub_array_volt_drop_percent": 2.296215170123137,
            "max_dc_volt_drop_percent": 4.052252073648048,
            "met_station_quantity": 5,
            "module_count": 190632,
            "module_edge_cable_clips": 11272,
            "motor_gap_conduit_clamps": 5636,
            "motor_gap_conduits": 5636,
            "mv_cable_length": 29084.246000004554,
            "mv_cable_terminations": 168,
            "mvac_conduits": 28,
            "ncu": 40,
            "om_building_quantity": 1,
            "om_building_size": 546.4,
            "overhead_lines": 1,
            "perimeter_aux_transformer_plinths": 1,
            "perimeter_aux_transformers": 1,
            "perimeter_lights_quantity": 9,
            "perimeter_road_width": 3,
            "pile_count": 48169,
            "reactive_compensation": 1,
            "road_length": 16632.0,
            "scada_cable_wiremesh": 84.0,
            "scada_conduits": 700.0,
            "scada_copper_cable_length": 3696.0,
            "scada_equipment": 1,
            "scada_optical_fibre_cables": 1478.4,
            "scada_software": 1,
            "scada_trenching": 5400.0,
            "security_fence": 6811.458825027902,
            "security_gate": 1,
            "security_gate_house": 45,
            "side_drains": 1.0,
            "site_centroid": {
                "x": 26.673681428923953,
                "y": -28.426995564098036,
                "z": 0
            },
            "site_hemisphere": "south",
            "string_cable_terminations": 15886,
            "string_cable_ties": 418298.0,
            "string_count": 7943,
            "studies": 1,
            "sub_array_trench_length": 24007.55,
            "substation_quantity": 1,
            "surge_arrestors": 168,
            "table_count": 2818,
            "tracker_count_by_mode": {
                "alt": 511,
                "main": 2307
            },
            "table_to_trench_conduit_length": 108043.42,
            "testing_commissioning_documentation": 1,
            "torque_tube_conduit_clamps": 5636,
            "torque_tube_conduits": 2818,
            "weather_station": 4
        },
        "blocks": {
            "1": {
                "ac_cable_count": 0,
                "ac_cable_count_by_tag": {},
                "ac_cable_length_by_tag": {},
                "ac_cable_power_loss_by_tag": {},
                "ac_power": 4400000.0,
                "ac_power_loss": 0,
                "ac_power_loss_percent": 0.0,
                "ac_sub_array_cable_terminations": 0,
                "anchor_point": "0 0 0",
                "block_bearing": 180,
                "cables": [
                    "PCU01.CB1-S001",
                    "PCU01.CB1-S002",
                    "PCU01.CB2-S003",
                    "PCU01.CB2-S007",
                    "PCU01-CB1",
                    "PCU01-CB2",
                ],
                "dc_cable_count": 299,
                "dc_cable_count_by_tag": {
                    "dc_jb_pcu_cable": 18,
                    "string_cable": 281
                },
                "dc_cable_length_by_tag": {
                    "dc_jb_pcu_cable": 4300.3917,
                    "string_cable": 30233.99210000002
                },
                "dc_cable_power_loss_by_tag": {
                    "dc_jb_pcu_cable": 18725.990289097503,
                    "string_cable": 23818.092425732924
                },
                "dc_power": 4215000.0,
                "dc_power_loss": 42544.08271483042,
                "dc_power_loss_percent": 1.009349530600959,
                "dc_sub_array_cable_terminations": 36,
                "dc_trench_lengths": 259.0,
                "dc_volt_drop": None,
                "id": "1",
                "input_groups": [
                    "G_BK01_1",
                    "G_BK01_5",
                ],
                "jb_connect_height": 1.2,
                "jb_count": 18,
                "junction_box_count_by_tag": {
                    "dc_combiner_box": 18
                },
                "junction_boxes": [
                    "CB1",
                    "CB2",
                ],
                "lvac_cable_terminations": 0,
                "max_ac_circuit_length": 0,
                "max_ac_string_circuit_length": 0,
                "max_ac_sub_array_circuit_length": 0,
                "max_ac_string_volt_drop_percent": 0,
                "max_ac_sub_array_volt_drop_percent": 0,
                "max_ac_volt_drop_percent": 0,
                "max_dc_circuit_length": 632.1189999999999,
                "max_dc_string_circuit_length": 458.03317999999996,
                "max_dc_sub_array_circuit_length": 458.03317999999996,
                "max_dc_sub_array_volt_drop": 9.282069288,
                "max_dc_string_volt_drop_percent": 0.8354998639014906,
                "max_dc_sub_array_volt_drop_percent": 0.8354998639014906,
                "max_dc_volt_drop_percent": 1.8241860989727563,
                "pcu": "PCU01",
                "pcu_corridor": 1,
                "section": "North",
                "string_cable_terminations": 562,
                "sub_array_trench_length": 585.3489999999983,
                "tracker_count_by_mode": {
                    "alt": 1,
                    "main": 93
                },
                "table_to_trench_conduit_length": 3235.3,
                "total_ac_cable_length": 0,
                "total_ac_cable_offset_length": 0,
                "total_dc_cable_length": 34534.384,
                "total_dc_cable_offset_length": 33633.434,
                "total_module_count": 6744,
                "total_pile_count": 1687,
                "total_string_count": 281,
                "tray_drop": 0
            },
        }
    }
    return facility


@pytest.fixture()
def DcAc_facility_and_block():
    facility = {
        "facility": {
            "ac_cable_count_by_tag": {
                "ac_jb_pcu_cable": 504
            },
            "ac_cable_length_by_tag": {
                "ac_jb_pcu_cable": 40761.1456
            },
            "ac_cable_power_loss_by_tag": {
                "ac_jb_pcu_cable": 860875.3950720003
            },
            "ac_power": 161280000.0,
            "ac_power_loss": 860875.3950720001,
            "ac_power_loss_percent": 0.5337769066666667,
            "ac_power_mw": 161.28,
            "ac_sub_array_cable_terminations": 0,
            "ancillary_works": 3.0,
            "architecture": "DcAc",
            "aux_cable_terminations": 121.0,
            "aux_cables": 19353.6,
            "block_count": 28,
            "cctv_cameras_quantity": 22,
            "cctv_server_cabinets": 1,
            "ci_equipment": 1,
            "clean_project_area": 124586.46718378933,
            "clean_terrain": 2706057.3287364836,
            "client": "Default Client",
            "concrete_drift": 696.7296,
            "copper_earth_cables": 80535.0,
            "culverts_drainage": 80.55936,
            "cut_and_fill": 32659.2,
            "dc_cable_count_by_tag": {
                "string_cable": 7943
            },
            "dc_cable_length_by_tag": {
                "string_cable": 2344189.9018799984
            },
            "dc_cable_power_loss_by_tag": {
                "string_cable": 1105460.9269450507
            },
            "dc_power": 154888500.0,
            "dc_power_loss": 1105460.926945051,
            "dc_power_loss_percent": 0.7137140116568054,
            "dc_sub_array_cable_terminations": 0,
            "dc_sub_array_conduit_clamps": 112,
            "dc_sub_array_hdpe_conduits": 56,
            "dc_trench_lengths": 8628.92,
            "earth_mats_bars_fittings": 31,
            "g5_layers": 5443.2,
            "g7_layers": 10886.4,
            "general_and_preliminary": 1,
            "gravel_wearing_course": 98058.24,
            "grid_connection_infrastructure": 1,
            "guardhouse_quantity": 1,
            "internal_road_width": 4,
            "junction_box_count_by_tag": {
                "string_inverter": 504
            },
            "laux_trenching": 1800.0,
            "longitudinal_drainage": 21772.8,
            "lv_auxiliary_cables": 56,
            "lvac_cable_terminations": 0,
            "lvac_conduit_clamps": 112,
            "lvac_hdpe_conduits": 56,
            "main_corridor_width": 20.0,
            "max_ac_circuit_length": 510.54904000000005,
            "max_ac_string_circuit_length": 0,
            "max_ac_sub_array_circuit_length": 0,
            "max_ac_string_volt_drop_percent": 0,
            "max_ac_sub_array_volt_drop_percent": 0,
            "max_ac_volt_drop_percent": 3.7228093335225325,
            "max_dc_circuit_length": 1005.57034,
            "max_dc_string_circuit_length": 0,
            "max_dc_sub_array_circuit_length": 0,
            "max_dc_string_volt_drop_percent": 0,
            "max_dc_sub_array_volt_drop_percent": 0,
            "max_dc_volt_drop_percent": 2.4277732314754648,
            "met_station_quantity": 6,
            "module_count": 238290,
            "module_edge_cable_clips": 11272,
            "motor_gap_conduit_clamps": 5636,
            "motor_gap_conduits": 5636,
            "mv_cable_length": 29084.246000004554,
            "mv_cable_terminations": 168,
            "mvac_conduits": 28,
            "ncu": 52,
            "om_building_quantity": 1,
            "om_building_size": 622.56,
            "overhead_lines": 1,
            "perimeter_aux_transformer_plinths": 1,
            "perimeter_aux_transformers": 1,
            "perimeter_lights_quantity": 11,
            "perimeter_road_width": 3,
            "pile_count": 34590,
            "reactive_compensation": 1,
            "road_length": 21772.8,
            "scada_cable_wiremesh": 84.0,
            "scada_conduits": 700.0,
            "scada_copper_cable_length": 4838.4,
            "scada_equipment": 1,
            "scada_optical_fibre_cables": 1935.36,
            "scada_software": 1,
            "scada_trenching": 6600.0,
            "security_fence": 10344.266873515731,
            "security_gate": 1,
            "security_gate_house": 45,
            "side_drains": 1.0,
            "site_centroid": {
                "x": 21.573013877272093,
                "y": -28.35794726147754,
                "z": 0
            },
            "site_hemisphere": "south",
            "string_cable_terminations": 15886,
            "string_cable_ties": 516474.0,
            "string_count": 7943,
            "studies": 1,
            "sub_array_trench_length": 24350.63,
            "substation_quantity": 1,
            "surge_arrestors": 168,
            "table_count": 2818,
            "tracker_count_by_mode": {
                "alt": 511,
                "main": 2307
            },
            "table_to_trench_conduit_length": 356816.06,
            "testing_commissioning_documentation": 1,
            "torque_tube_conduit_clamps": 5636,
            "torque_tube_conduits": 2818,
            "weather_station": 4
        },
        "blocks": {
            "1": {
                "ac_cable_count": 18,
                "ac_cable_count_by_tag": {
                    "ac_jb_pcu_cable": 18
                },
                "ac_cable_length_by_tag": {
                    "ac_jb_pcu_cable": 945.16788
                },
                "ac_cable_power_loss_by_tag": {
                    "ac_jb_pcu_cable": 19961.9456256
                },
                "ac_power": 5760000.0,
                "ac_power_loss": 19961.9456256,
                "ac_power_loss_percent": 0.34656155600000005,
                "ac_sub_array_cable_terminations": 0,
                "anchor_point": "0 0 0",
                "block_bearing": 180,
                "cables": [
                    "PCU01.INV1-S001",
                    "PCU01.INV1-S002",
                    "PCU01.INV1-S003",
                    "PCU01.INV1-S007",
                    "PCU01.INV1-S008",
                    "PCU01-INV1",
                    "PCU01-INV2",
                ],
                "dc_cable_count": 281,
                "dc_cable_count_by_tag": {
                    "string_cable": 281
                },
                "dc_cable_length_by_tag": {
                    "string_cable": 81888.47865999998
                },
                "dc_cable_power_loss_by_tag": {
                    "string_cable": 38616.54444164465
                },
                "dc_power": 5479500.0,
                "dc_power_loss": 38616.54444164463,
                "dc_power_loss_percent": 0.7047457695345312,
                "dc_sub_array_cable_terminations": 0,
                "dc_trench_lengths": 259.0,
                "dc_volt_drop": None,
                "id": "1",
                "input_groups": [
                    "G_BK01_1",
                    "G_BK01_6",
                ],
                "jb_connect_height": 1.2,
                "jb_count": 18,
                "junction_box_count_by_tag": {
                    "string_inverter": 18
                },
                "junction_boxes": [
                    "INV1",
                    "INV2",
                    "INV3",
                ],
                "lvac_cable_terminations": 0,
                "max_ac_circuit_length": 95.77335,
                "max_ac_string_circuit_length": 0,
                "max_ac_sub_array_circuit_length": 0,
                "max_ac_string_volt_drop_percent": 0,
                "max_ac_sub_array_volt_drop_percent": 0,
                "max_ac_volt_drop_percent": 0.698357833133366,
                "max_dc_circuit_length": 633.69642,
                "max_dc_string_circuit_length": 0,
                "max_dc_sub_array_circuit_length": 0,
                "max_dc_sub_array_volt_drop": 0,
                "max_dc_string_volt_drop_percent": 0,
                "max_dc_sub_array_volt_drop_percent": 0,
                "max_dc_volt_drop_percent": 1.5299488699694874,
                "pcu": "PCU01",
                "pcu_corridor": 1,
                "section": "North",
                "string_cable_terminations": 562,
                "sub_array_trench_length": 620.4300000000003,
                "tracker_count_by_mode": {
                    "alt": 1,
                    "main": 93
                },
                "table_to_trench_conduit_length": 11057.31,
                "total_ac_cable_length": 945.168,
                "total_ac_cable_offset_length": 919.991,
                "total_dc_cable_length": 81888.479,
                "total_dc_cable_offset_length": 80535.282,
                "total_module_count": 8430,
                "total_pile_count": 1218,
                "total_string_count": 281,
                "tray_drop": 0
            },
        }
    }
    return facility


@pytest.fixture()
def DcAcAc_facility_and_block():
    facility = {
        "facility": {
            "ac_cable_count_by_tag": {
                "ac_jb_cb_cable": 504,
                "ac_jb_pcu_cable": 55
            },
            "ac_cable_length_by_tag": {
                "ac_jb_cb_cable": 79457.52285,
                "ac_jb_pcu_cable": 2454.63072
            },
            "ac_cable_power_loss_by_tag": {
                "ac_jb_cb_cable": 1652716.4752800004,
                "ac_jb_pcu_cable": 21811160.8805376
            },
            "ac_power": 161280000.0,
            "ac_power_loss": 23463877.3558176,
            "ac_power_loss_percent": 14.54853506685119,
            "ac_power_mw": 161.28,
            "ac_sub_array_cable_terminations": 0,
            "ancillary_works": 3.0,
            "architecture": "DcAcAc",
            "aux_cable_terminations": 121.0,
            "aux_cables": 19353.6,
            "block_count": 28,
            "cctv_cameras_quantity": 22,
            "cctv_server_cabinets": 1,
            "ci_equipment": 1,
            "clean_project_area": 124586.46718378933,
            "clean_terrain": 2706057.3287364836,
            "client": "Default Client",
            "concrete_drift": 696.7296,
            "copper_earth_cables": 80535.0,
            "culverts_drainage": 80.55936,
            "cut_and_fill": 32659.2,
            "dc_cable_count_by_tag": {
                "string_cable": 7943
            },
            "dc_cable_length_by_tag": {
                "string_cable": 2460393.393499999
            },
            "dc_cable_power_loss_by_tag": {
                "string_cable": 1160259.5673868835
            },
            "dc_power": 154888500.0,
            "dc_power_loss": 1160259.567386883,
            "dc_power_loss_percent": 0.749093423583341,
            "dc_sub_array_cable_terminations": 0,
            "dc_sub_array_conduit_clamps": 112,
            "dc_sub_array_hdpe_conduits": 56,
            "dc_trench_lengths": 8628.92,
            "earth_mats_bars_fittings": 31,
            "g5_layers": 5443.2,
            "g7_layers": 10886.4,
            "general_and_preliminary": 1,
            "gravel_wearing_course": 98058.24,
            "grid_connection_infrastructure": 1,
            "guardhouse_quantity": 1,
            "internal_road_width": 4,
            "junction_box_count_by_tag": {
                "ac_combiner_box": 55,
                "string_inverter": 504
            },
            "laux_trenching": 1800.0,
            "longitudinal_drainage": 21772.8,
            "lv_auxiliary_cables": 56,
            "lvac_cable_terminations": 0,
            "lvac_conduit_clamps": 112,
            "lvac_hdpe_conduits": 56,
            "main_corridor_width": 20.0,
            "max_ac_circuit_length": 582.45811,
            "max_ac_string_circuit_length": 163.57768,
            "max_ac_sub_array_circuit_length": 163.57768,
            "max_ac_string_volt_drop_percent": 13.895290520732859,
            "max_ac_sub_array_volt_drop_percent": 13.895290520732859,
            "max_ac_volt_drop_percent": 16.431921825732857,
            "max_dc_circuit_length": 1279.97522,
            "max_dc_string_circuit_length": 0,
            "max_dc_sub_array_circuit_length": 0,
            "max_dc_string_volt_drop_percent": 0,
            "max_dc_sub_array_volt_drop_percent": 0,
            "max_dc_volt_drop_percent": 3.090275689782098,
            "met_station_quantity": 6,
            "module_count": 238290,
            "module_edge_cable_clips": 11272,
            "motor_gap_conduit_clamps": 5636,
            "motor_gap_conduits": 5636,
            "mv_cable_length": 29084.246000004554,
            "mv_cable_terminations": 168,
            "mvac_conduits": 28,
            "ncu": 52,
            "om_building_quantity": 1,
            "om_building_size": 622.56,
            "overhead_lines": 1,
            "perimeter_aux_transformer_plinths": 1,
            "perimeter_aux_transformers": 1,
            "perimeter_lights_quantity": 11,
            "perimeter_road_width": 3,
            "pile_count": 34590,
            "reactive_compensation": 1,
            "road_length": 21772.8,
            "scada_cable_wiremesh": 84.0,
            "scada_conduits": 700.0,
            "scada_copper_cable_length": 4838.4,
            "scada_equipment": 1,
            "scada_optical_fibre_cables": 1935.36,
            "scada_software": 1,
            "scada_trenching": 6600.0,
            "security_fence": 10344.266873515731,
            "security_gate": 1,
            "security_gate_house": 45,
            "side_drains": 1.0,
            "site_centroid": {
                "x": 21.573013877272093,
                "y": -28.35794726147754,
                "z": 0
            },
            "site_hemisphere": "south",
            "string_cable_terminations": 15886,
            "string_cable_ties": 516474.0,
            "string_count": 7943,
            "studies": 1,
            "sub_array_trench_length": 18888.21,
            "substation_quantity": 1,
            "surge_arrestors": 168,
            "table_count": 2818,
            "tracker_count_by_mode": {
                "alt": 511,
                "main": 2307
            },
            "table_to_trench_conduit_length": 379243.38,
            "testing_commissioning_documentation": 1,
            "torque_tube_conduit_clamps": 5636,
            "torque_tube_conduits": 2818,
            "weather_station": 4
        },
        "blocks": {
            "1": {
                "ac_cable_count": 20,
                "ac_cable_count_by_tag": {
                    "ac_jb_cb_cable": 18,
                    "ac_jb_pcu_cable": 2
                },
                "ac_cable_length_by_tag": {
                    "ac_jb_cb_cable": 1856.02281,
                    "ac_jb_pcu_cable": 80.22349
                },
                "ac_cable_power_loss_by_tag": {
                    "ac_jb_cb_cable": 38605.27444800001,
                    "ac_jb_pcu_cable": 578701.2777216001
                },
                "ac_power": 5760000.0,
                "ac_power_loss": 617306.5521696002,
                "ac_power_loss_percent": 10.717127641833336,
                "ac_sub_array_cable_terminations": 0,
                "anchor_point": "0 0 0",
                "block_bearing": 180,
                "cables": [
                    "PCU01.CB1.INV1-S001",
                    "PCU01.CB1.INV1-S002",
                    "PCU01.CB1.INV1-S003",
                    "PCU01.CB1.INV1-S007",
                    "PCU01.CB1.INV1-S008",
                    "PCU01.CB1.INV1-S009",
                    "PCU01.CB1.INV1-S013",
                    "PCU01.CB1.INV1-S014",
                    "PCU01.CB1.INV1-S015",
                    "PCU01.CB1.INV1-S019",
                    "PCU01.CB1.INV1-S020",
                    "PCU01.CB1.INV2-S021",
                    "PCU01.CB1-INV1",
                    "PCU01.CB1-INV2",
                    "PCU01-CB1",
                    "PCU01-CB2"
                ],
                "dc_cable_count": 281,
                "dc_cable_count_by_tag": {
                    "string_cable": 281
                },
                "dc_cable_length_by_tag": {
                    "string_cable": 84787.17865999993
                },
                "dc_cable_power_loss_by_tag": {
                    "string_cable": 39983.49836733376
                },
                "dc_power": 5479500.0,
                "dc_power_loss": 39983.49836733374,
                "dc_power_loss_percent": 0.7296924603948124,
                "dc_sub_array_cable_terminations": 0,
                "dc_trench_lengths": 259.0,
                "dc_volt_drop": None,
                "id": "1",
                "input_groups": [
                    "G_BK01_1",
                    "G_BK01_6",
                    "G_BK01_2",
                    "G_BK01_10",
                    "G_BK01_7",
                    "G_BK01_3",
                    "G_BK01_8",
                    "G_BK01_4",
                ],
                "jb_connect_height": 1.2,
                "jb_count": 20,
                "junction_box_count_by_tag": {
                    "ac_combiner_box": 2,
                    "string_inverter": 18
                },
                "junction_boxes": [
                    "INV1",
                    "INV2",
                    "INV3",
                    "INV4",
                    "INV5",
                    "CB1",
                    "CB2"
                ],
                "lvac_cable_terminations": 0,
                "max_ac_circuit_length": 110.12353000000002,
                "max_ac_string_circuit_length": 40.54453,
                "max_ac_sub_array_circuit_length": 40.54453,
                "max_ac_string_volt_drop_percent": 3.2520580232216827,
                "max_ac_sub_array_volt_drop_percent": 3.2520580232216827,
                "max_ac_volt_drop_percent": 3.7043215232216826,
                "max_dc_circuit_length": 647.8364199999999,
                "max_dc_string_circuit_length": 0,
                "max_dc_sub_array_circuit_length": 0,
                "max_dc_sub_array_volt_drop": 0,
                "max_dc_string_volt_drop_percent": 0,
                "max_dc_sub_array_volt_drop_percent": 0,
                "max_dc_volt_drop_percent": 1.5640874201310433,
                "pcu": "PCU01",
                "pcu_corridor": 1,
                "section": "North",
                "string_cable_terminations": 562,
                "sub_array_trench_length": 428.8600000000006,
                "tracker_count_by_mode": {
                    "alt": 1,
                    "main": 93
                },
                "table_to_trench_conduit_length": 11533.31,
                "total_ac_cable_length": 1936.246,
                "total_ac_cable_offset_length": 672.553,
                "total_dc_cable_length": 84787.179,
                "total_dc_cable_offset_length": 83405.246,
                "total_module_count": 8430,
                "total_pile_count": 1218,
                "total_string_count": 281,
                "tray_drop": 0
            },
        }
    }
    return facility


@pytest.fixture()
def ac_cables():
    return {"PCU01.CB2-INV1": {"id": "PCU01.CB2-INV1", "buried_route_distance": 186.848, "circuit_length": 191.14048,
                               "buried_circuit_length": 186.848,
                               "circuit_volt_drop": 10.933235456000002, "circuit_volt_drop_percent": 1.3666544320000003,
                               "circuit_power_loss": 4810.62360064, "circuit_power_loss_percent": 1.3666544320000003,
                               "length": 573.42144, "offset_route_distance": 189.299, "route_distance": 189.248,
                               "route": ["-5.435 -22208.408 1.2", "-5.435 -22208.408 -0.5", "-10.435 -22208.408 -0.5",
                                         "-15.435 -22208.408 -0.5", "-20.435 -22208.408 -0.5",
                                         "-107.935 -22208.408 -0.5", "-107.935 -22289.256 -0.5",
                                         "-105.435 -22289.256 -0.5", "-105.435 -22289.256 1.2"],
                               "offset_route": ["-5.435 -22208.408 1.2", "-5.453 -22208.426 1.2",
                                                "-5.453 -22208.426 -0.5", "-10.453 -22208.426 -0.5",
                                                "-15.453 -22208.426 -0.5", "-20.453 -22208.426 -0.5",
                                                "-107.953 -22208.426 -0.5", "-107.953 -22289.274 -0.5",
                                                "-105.453 -22289.274 -0.5", "-105.453 -22289.274 1.2",
                                                "-105.435 -22289.256 1.2"], "start_node": "1-INV1", "end_node": "1-CB2",
                               "block_id": "1", "tag": "ac_jb_cb_cable", "var_correction": 0.01,
                               "resistance_20": 0.0001, "resistance_90": 0.00013000000000000002,
                               "ac_circuit_length": 392.24258999999995, "ac_circuit_power_loss": 873336.208009408,
                               "ac_circuit_power_loss_percent": 248.1068772754,
                               "ac_circuit_volt_drop": 178.68843190908547,
                               "ac_circuit_volt_drop_percent": 22.336053988635687, "current": 254.03411844343535,
                               "impedance": 0.00013000000000000002, "reactance": 0.0,
                               "subarray_circuit_length": 201.10210999999998,
                               "subarray_circuit_power_loss": 868525.584408768,
                               "subarray_circuit_power_loss_percent": 18.980017141799998,
                               "subarray_circuit_volt_drop": 167.75519645308546,
                               "subarray_circuit_volt_drop_percent": 20.96939955663568},
            "PCU06-CB2": {"id": "PCU06-CB2", "buried_route_distance": 99.24, "circuit_length": 102.6564,
                          "buried_circuit_length": 99.24,
                          "circuit_volt_drop": 59.2849614642565, "circuit_volt_drop_percent": 7.410620183032062,
                          "circuit_power_loss": 212495.79149568, "circuit_power_loss_percent": 6.707569176,
                          "length": 102.6564, "offset_route_distance": 102.84, "route_distance": 101.64,
                          "route": ["829.565 -22031.712 1.2", "829.565 -22031.712 -0.5", "834.565 -22031.712 -0.5",
                                    "837.065 -22031.712 -0.5", "837.065 -21950.864 -0.5", "838.398 -21950.864 -0.5",
                                    "838.398 -21942.305 -0.5", "838.398 -21942.305 1.2"],
                          "offset_route": ["829.565 -22031.712 1.2", "829.565 -22031.712 -0.5",
                                           "834.565 -22031.712 -0.5", "837.065 -22031.712 -0.5",
                                           "837.065 -21950.864 -0.5", "838.398 -21950.864 -0.5",
                                           "838.398 -21942.305 -0.5", "838.398 -21942.305 1.2", "838.398 -21942.305 0"],
                          "start_node": "6-CB2", "end_node": "6-PCU06", "block_id": "6", "tag": "ac_jb_pcu_cable",
                          "var_correction": 0.01, "resistance_20": 0.0001, "resistance_90": 0.000132,
                          "ac_circuit_length": 263.49688, "ac_circuit_power_loss": 216543.82469632,
                          "ac_circuit_power_loss_percent": 61.518132016, "ac_circuit_volt_drop": 68.4850369202565,
                          "ac_circuit_volt_drop_percent": 8.560629615032063, "current": 2286.307065990918,
                          "impedance": 0.00014583552379307315, "reactance": 6.2e-05}
            }


@pytest.fixture()
def dc_cables():
    return {
        "PCU01.CB1-BK-1_TS-0_TR0-TL0_S0": {
            "id": "PCU01.CB1-BK-1_TS-0_TR0-TL0_S0", "buried_route_distance": 17.5, "circuit_length": 156.05712,
            "circuit_volt_drop": 11.676820379810502, "circuit_volt_drop_percent": 1.1003411590473522,
            "circuit_power_loss": 202.12576077451976, "circuit_power_loss_percent": 1.1021033848119943,
            "length": 156.05712, "buried_circuit_length": 35, "subarray_circuit_length": 10,
            "subarray_circuit_power_loss": 10,
            "subarray_circuit_power_loss_percent": 0.02, "subarray_circuit_volt_drop": 10,
            "subarray_circuit_volt_drop_percent": 0.04,
            "offset_route_distance": 59.351, "route_distance": 59.244,
            "route": [
                "-20.435 -22248.952 1.5", "-20.435 -22209.908 1.5", "-20.435 -22209.908 -0.5",
                "-20.435 -22208.408 -0.5",
                "-15.435 -22208.408 -0.5", "-10.435 -22208.408 -0.5", "-6.565 -22208.408 -0.5",
                "-5.435 -22208.408 -0.5",
                "-5.435 -22208.408 1.2"
            ],
            "offset_route": [
                "-20.435 -22248.952 1.5", "-20.459 -22249.0 1.5", "-20.459 -22209.956 1.5", "-20.459 -22209.956 -0.5",
                "-20.459 -22208.456 -0.5", "-15.459 -22208.456 -0.5", "-10.459 -22208.456 -0.5",
                "-6.589 -22208.456 -0.5",
                "-5.459 -22208.456 -0.5", "-5.459 -22208.456 1.2", "-5.435 -22208.408 1.2"
            ],
            "start_node": "1-BK-1_TS-0_TR0-TL0_S0", "end_node": "CB1", "block_id": "1", "tag": "string_cable",
            "var_correction": 0.01, "resistance_20": 0.0033900000000000002, "resistance_90": 0.004322589000000001,
            "current": 17.31, "dc_circuit_length": 189.04372, "dc_circuit_power_loss": 455.1555508867757,
            "dc_circuit_power_loss_percent": 2.4817641814982316, "dc_circuit_volt_drop": 12.590417253410502,
            "dc_circuit_volt_drop_percent": 1.1864320819271108, "pos_length": 96.22068, "neg_length": 59.83644
        },
        "PCU01.CB1-BK-1_TS-0_TR0-TL0_S1": {
            "id": "PCU01.CB1-BK-1_TS-0_TR0-TL0_S1", "buried_route_distance": 17.5, "circuit_length": 80.21824000000001,
            "circuit_volt_drop": 6.002250840362364, "circuit_volt_drop_percent": 0.5656097663364459,
            "circuit_power_loss": 103.89896204667248, "circuit_power_loss_percent": 0.5665156054889448,
            "length": 80.21824000000001, "offset_route_distance": 21.794, "route_distance": 21.7,
            "buried_circuit_length": 35, "subarray_circuit_length": 10, "subarray_circuit_power_loss": 10,
            "subarray_circuit_power_loss_percent": 0.02, "subarray_circuit_volt_drop": 10,
            "subarray_circuit_volt_drop_percent": 0.04,
            "route": [
                "-20.435 -22211.408 1.5", "-20.435 -22209.908 1.5", "-20.435 -22209.908 -0.5",
                "-20.435 -22208.408 -0.5",
                "-15.435 -22208.408 -0.5", "-10.435 -22208.408 -0.5", "-6.565 -22208.408 -0.5",
                "-5.435 -22208.408 -0.5",
                "-5.435 -22208.408 1.2"
            ],
            "offset_route": [
                "-20.435 -22211.408 1.5", "-20.456 -22211.45 1.5", "-20.456 -22209.95 1.5", "-20.456 -22209.95 -0.5",
                "-20.456 -22208.45 -0.5", "-15.456 -22208.45 -0.5", "-10.456 -22208.45 -0.5", "-6.586 -22208.45 -0.5",
                "-5.456 -22208.45 -0.5", "-5.456 -22208.45 1.2", "-5.435 -22208.408 1.2"
            ],
            "start_node": "1-BK-1_TS-0_TR0-TL0_S1", "end_node": "CB1", "block_id": "1", "tag": "string_cable",
            "var_correction": 0.01, "resistance_20": 0.0033900000000000002, "resistance_90": 0.004322589000000001,
            "current": 17.31, "dc_circuit_length": 113.20484, "dc_circuit_power_loss": 356.9287521589284,
            "dc_circuit_power_loss_percent": 1.9461764021751822, "dc_circuit_volt_drop": 6.915847713962363,
            "dc_circuit_volt_drop_percent": 0.6517006892162046, "pos_length": 58.30124000000001,
            "neg_length": 21.916999999999998
        },
        "PCU06-CB17": {
            "id": "PCU06-CB17", "buried_route_distance": 110.803, "circuit_length": 228.67006,
            "circuit_volt_drop": 8.70821322492, "circuit_volt_drop_percent": 0.820600567745948,
            "circuit_power_loss": 3316.2617603140343, "circuit_power_loss_percent": 0.8219147814796357,
            "length": 228.67006, "offset_route_distance": 114.461, "route_distance": 113.203,
            "buried_circuit_length": 221,
            "route": ["819.565 -21851.736 1.2", "819.565 -21851.736 -0.5", "824.565 -21851.736 -0.5",
                      "829.565 -21851.736 -0.5", "834.565 -21851.736 -0.5", "837.065 -21851.736 -0.5",
                      "837.065 -21932.584 -0.5", "835.331 -21932.584 -0.5", "835.331 -21942.305 -0.5",
                      "835.331 -21942.305 1.2"],
            "offset_route": ["819.565 -21851.736 1.2", "819.583 -21851.682 1.2", "819.583 -21851.682 -0.5",
                             "824.583 -21851.682 -0.5", "829.583 -21851.682 -0.5", "834.583 -21851.682 -0.5",
                             "837.083 -21851.682 -0.5", "837.083 -21932.53 -0.5", "835.349 -21932.53 -0.5",
                             "835.349 -21942.251 -0.5", "835.349 -21942.251 1.2", "835.331 -21942.305 0"],
            "start_node": "6-CB17", "end_node": "PCU06", "block_id": "6", "tag": "dc_jb_pcu_cable",
            "var_correction": 0.01, "resistance_20": 7.8e-05, "resistance_90": 0.0001, "current": 380.82,
            "dc_circuit_length": 329.0883, "dc_circuit_power_loss": 3446.323837299937,
            "dc_circuit_power_loss_percent": 18.79129682279137, "dc_circuit_volt_drop": 16.221909180200363,
            "dc_circuit_volt_drop_percent": 1.5286382567094199, "pos_length": 114.33503,
            "neg_length": 114.33503
        },
        "PCU06-CB18": {
            "id": "PCU06-CB18", "buried_route_distance": 130.803, "circuit_length": 269.07006,
            "circuit_volt_drop": 10.24672602492, "circuit_volt_drop_percent": 0.965579158021108,
            "circuit_power_loss": 3902.1582048100345, "circuit_power_loss_percent": 0.9671255588405954,
            "length": 269.07006, "offset_route_distance": 134.471, "route_distance": 133.203,
            "buried_circuit_length": 261,
            "route": ["874.565 -21851.736 1.2", "874.565 -21851.736 -0.5", "869.565 -21851.736 -0.5",
                      "864.565 -21851.736 -0.5", "859.565 -21851.736 -0.5", "854.565 -21851.736 -0.5",
                      "849.565 -21851.736 -0.5", "844.565 -21851.736 -0.5", "839.565 -21851.736 -0.5",
                      "837.065 -21851.736 -0.5", "837.065 -21932.584 -0.5", "835.331 -21932.584 -0.5",
                      "835.331 -21942.305 -0.5", "835.331 -21942.305 1.2"],
            "offset_route": ["874.565 -21851.736 1.2", "874.586 -21851.673 1.2", "874.586 -21851.673 -0.5",
                             "869.586 -21851.673 -0.5", "864.586 -21851.673 -0.5", "859.586 -21851.673 -0.5",
                             "854.586 -21851.673 -0.5", "849.586 -21851.673 -0.5", "844.586 -21851.673 -0.5",
                             "839.586 -21851.673 -0.5", "837.086 -21851.673 -0.5", "837.086 -21932.521 -0.5",
                             "835.352 -21932.521 -0.5", "835.352 -21942.242 -0.5", "835.352 -21942.242 1.2",
                             "835.331 -21942.305 0"], "start_node": "6-CB18", "end_node": "PCU06",
            "block_id": "6", "tag": "dc_jb_pcu_cable", "var_correction": 0.01, "resistance_20": 7.8e-05,
            "resistance_90": 0.0001, "current": 380.82, "dc_circuit_length": 369.4883,
            "dc_circuit_power_loss": 4032.2202817959374, "dc_circuit_power_loss_percent": 21.985933924732482,
            "dc_circuit_volt_drop": 17.760421980200363, "dc_circuit_volt_drop_percent": 1.6736168469845798,
            "pos_length": 134.53503, "neg_length": 134.53503
        },
    }


@pytest.fixture()
def strings():
    return {"1-BK-1_TS-3_TR0-TL0_S0": {"id": "1-BK-1_TS-3_TR0-TL0_S0", "anchor_point": "-241.627 -22542.02 1.5",
                                       "imp": 17.31, "input_group": "11", "block_id": "1",
                                       "table_id": "1-BK-1_TS-3_TR0-TL0", "anchor": [0, 0], "elevation": [0, 0, 0, 0],
                                       "orientation": "north", "rotation": 180, "tag": "pv_string",
                                       "mode": "tracker_main",
                                       "tier": 3, "vmp": 1061.2, "dc_power": 18340, "length": 37.024, "width": 2.384},
            "1-BK-1_TS-3_TR0-TL0_S1": {"id": "1-BK-1_TS-3_TR0-TL0_S1", "anchor_point": "-241.627 -22504.476 1.5",
                                       "imp": 17.31, "input_group": "11", "block_id": "1",
                                       "table_id": "1-BK-1_TS-3_TR0-TL0", "anchor": [0, 0], "elevation": [0, 0, 0, 0],
                                       "orientation": "north", "rotation": 180, "tag": "pv_string",
                                       "mode": "tracker_main",
                                       "tier": 3, "vmp": 1061.2, "dc_power": 18340, "length": 37.024, "width": 2.384},
            "1-BK-1_TS-3_TR1-TL0_S0": {"id": "1-BK-1_TS-3_TR1-TL0_S0", "anchor_point": "-236.627 -22542.02 1.5",
                                       "imp": 17.31, "input_group": "11", "block_id": "1",
                                       "table_id": "1-BK-1_TS-3_TR1-TL0", "anchor": [0, 0], "elevation": [0, 0, 0, 0],
                                       "orientation": "north", "rotation": 180, "tag": "pv_string",
                                       "mode": "tracker_main",
                                       "tier": 3, "vmp": 1061.2, "dc_power": 18340, "length": 37.024, "width": 2.384},
            "1-BK-1_TS-3_TR1-TL0_S1": {"id": "1-BK-1_TS-3_TR1-TL0_S1", "anchor_point": "-236.627 -22504.476 1.5",
                                       "imp": 17.31, "input_group": "11", "block_id": "1",
                                       "table_id": "1-BK-1_TS-3_TR1-TL0", "anchor": [0, 0], "elevation": [0, 0, 0, 0],
                                       "orientation": "north", "rotation": 180, "tag": "pv_string",
                                       "mode": "tracker_main",
                                       "tier": 3, "vmp": 1061.2, "dc_power": 18340, "length": 37.024, "width": 2.384},
            "1-BK-1_TS-3_TR2-TL0_S0": {"id": "1-BK-1_TS-3_TR2-TL0_S0", "anchor_point": "-231.627 -22542.02 1.5",
                                       "imp": 17.31, "input_group": "11", "block_id": "1",
                                       "table_id": "1-BK-1_TS-3_TR2-TL0", "anchor": [0, 0], "elevation": [0, 0, 0, 0],
                                       "orientation": "north", "rotation": 180, "tag": "pv_string",
                                       "mode": "tracker_main",
                                       "tier": 3, "vmp": 1061.2, "dc_power": 18340, "length": 37.024, "width": 2.384}
            }


@pytest.fixture()
def junction_boxes_dcdc():
    return {"1-CB1": {"id": "1-CB1", "class": "dc_combiner_box", "anchor": [-5.91, -22208.408],
                      "elevation": [0, 0, 0, 0], "orientation": "south", "rotation": 180,
                      "anchor_point": "-5.91 -22208.408 0", "block_id": "1",
                      "input_sources": ["BK-1_TS-0_TR0-TL0_S0", "BK-1_TS-0_TR0-TL0_S1", "BK-1_TS-0_TR1-TL0_S0",
                                        "BK-1_TS-0_TR1-TL0_S1", "BK-1_TS-0_TR2-TL0_S0", "BK-1_TS-0_TR2-TL0_S1",
                                        "BK-1_TS-0_TR3-TL0_S0", "BK-1_TS-0_TR3-TL0_S1", "BK-1_TS-0_TR4-TL0_S0",
                                        "BK-1_TS-0_TR4-TL0_S1", "BK-1_TS-0_TR5-TL0_S0", "BK-1_TS-0_TR5-TL0_S1",
                                        "BK-1_TS-0_TR6-TL0_S0", "BK-1_TS-0_TR6-TL0_S1", "BK-1_TS-0_TR7-TL0_S0",
                                        "BK-1_TS-0_TR7-TL0_S1"], "inputs": 24, "inputs_utilised": 16,
                      "cables_in": ["PCU01.CB1-BK-1_TS-0_TR0-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR0-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR1-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR1-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR2-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR2-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR3-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR3-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR4-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR4-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR5-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR5-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR6-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR6-TL0_S1",
                                    "PCU01.CB1-BK-1_TS-0_TR7-TL0_S0", "PCU01.CB1-BK-1_TS-0_TR7-TL0_S1"],
                      "tag": "dc_combiner_box", "dc_power_loss": 2238.8928630556934, "dc_power": 293440,
                      "cable_out": "PCU01-CB1", "vmp": 1061.2, "imp": 276.96}
            }


@pytest.fixture()
def junction_boxes_dcacac():
    return {"1-INV1": {"id": "1-INV1", "class": "string_inverter", "anchor": [-6.003, -22208.408],
                       "elevation": [0, 0, 0, 0], "orientation": "south", "rotation": 180,
                       "anchor_point": "-6.003 -22208.408 0", "block_id": "1",
                       "input_sources": ["BK-1_TS-0_TR0-TL0_S0", "BK-1_TS-0_TR0-TL0_S1", "BK-1_TS-0_TR1-TL0_S0",
                                         "BK-1_TS-0_TR1-TL0_S1", "BK-1_TS-0_TR2-TL0_S0", "BK-1_TS-0_TR2-TL0_S1",
                                         "BK-1_TS-0_TR3-TL0_S0", "BK-1_TS-0_TR3-TL0_S1", "BK-1_TS-0_TR4-TL0_S0",
                                         "BK-1_TS-0_TR4-TL0_S1", "BK-1_TS-0_TR5-TL0_S0", "BK-1_TS-0_TR5-TL0_S1",
                                         "BK-1_TS-0_TR6-TL0_S0", "BK-1_TS-0_TR6-TL0_S1", "BK-1_TS-0_TR7-TL0_S0",
                                         "BK-1_TS-0_TR7-TL0_S1"], "inputs": 32, "inputs_utilised": 16,
                       "cables_in": ["PCU01.CB2.INV1-BK-1_TS-0_TR0-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR0-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR1-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR1-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR2-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR2-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR3-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR3-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR4-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR4-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR5-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR5-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR6-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR6-TL0_S1",
                                     "PCU01.CB2.INV1-BK-1_TS-0_TR7-TL0_S0", "PCU01.CB2.INV1-BK-1_TS-0_TR7-TL0_S1"],
                       "tag": "string_inverter", "ac_power_loss": 0, "ac_power": 352000, "ac_voltage": 800,
                       "dc_power_loss": 2238.8928630556934, "dc_power": 293440, "input_group": "1",
                       "cable_out": "PCU01.CB2-INV1", "string_counts_per_mode": {"tracker_main": 16}},
            "1-CB1": {"id": "1-CB1", "class": "ac_combiner_box", "anchor": [-30.75, -22028.432],
                      "elevation": [0, 0, 0, 0], "orientation": "north", "rotation": 0,
                      "anchor_point": "-30.75 -22028.432 0", "block_id": "1",
                      "input_sources": ["INV14", "INV15", "INV16", "INV17", "INV18"], "inputs": 2, "inputs_utilised": 5,
                      "cables_in": ["PCU01.CB1-INV14", "PCU01.CB1-INV15", "PCU01.CB1-INV16", "PCU01.CB1-INV17",
                                    "PCU01.CB1-INV18"], "tag": "ac_combiner_box", "dc_power_loss": 15409.195618544853,
                      "dc_power": 1944040, "input_group": None, "ac_power_loss": 10791.77262592, "ac_power": 1760000,
                      "ac_voltage": 800, "cable_out": "PCU01-CB1"}
            }


@pytest.fixture()
def mvs_dcdc():
    return {"1-PCU01": {"id": "1-PCU01", "class": "pcu", "anchor": [-6.565, -22196.608], "elevation": [0, 0, 0, 0],
                        "orientation": "north", "rotation": 0, "anchor_point": "-6.565 -22196.608 0", "block_id": "1",
                        "input_sources": ["CB1", "CB2", "CB3", "CB4", "CB5", "CB6", "CB7", "CB8", "CB9", "CB10", "CB11",
                                          "CB12", "CB13", "CB14", "CB15", "CB16", "CB17", "CB18", "CB19", "CB20"],
                        "inputs": 32, "inputs_utilised": 20, "tag": "pcu",
                        "string_counts_per_mode": {"tracker_main": 30},
                        "cables_in": ["PCU01-CB1", "PCU01-CB2", "PCU01-CB3", "PCU01-CB4", "PCU01-CB5", "PCU01-CB6",
                                      "PCU01-CB7", "PCU01-CB8", "PCU01-CB9", "PCU01-CB10", "PCU01-CB11", "PCU01-CB12",
                                      "PCU01-CB13", "PCU01-CB14", "PCU01-CB15", "PCU01-CB16", "PCU01-CB17",
                                      "PCU01-CB18", "PCU01-CB19", "PCU01-CB20"], "ac_power": 6874000,
                        "ac_power_loss": 0, "ac_voltage": 33000.0, "dc_power": 7336000,
                        "dc_power_loss": 175568.6762692812, "frequency": 50, "input_group": None, "lv_voltage_max": 0.6,
                        "lv_voltage_min": 0.6, "model": "SG6800HV-MV-32", "mv_voltage_max": 35, "mv_voltage_min": 20,
                        "oem": "Sungrow"}}


@pytest.fixture()
def mvs_dcacac():
    return {"2-PCU02": {"id": "2-PCU02", "class": "pts", "anchor": [99.59, -22197.699], "elevation": [0, 0, 0, 0],
                        "orientation": "north", "rotation": 0, "anchor_point": "99.59 -22197.699 0", "block_id": "2",
                        "input_sources": ["CB1", "CB2"], "inputs": 18, "inputs_utilised": 2,
                        "cables_in": ["PCU02-CB1", "PCU02-CB2"], "tag": "pts", "ac_power": 5280000,
                        "ac_power_loss": 282105.570372736, "ac_voltage": 33000.0, "dc_power": 6272280,
                        "dc_power_loss": 53384.07787217608, "frequency": 50, "input_group": None, "lv_voltage_max": 0.8,
                        "lv_voltage_min": 0.8, "model": "STS-3000K-H1-18", "mv_voltage_max": 35, "mv_voltage_min": 10,
                        "oem": "Huawei"}}


@pytest.fixture()
def dc_dc_facility_record():
    return {
        'mvs': {
            'PCU01': {
                'ac_power': 4400000.0,
                'ac_power_loss': 0,
                'ac_voltage': 33000.0,
                'anchor_point': '-32451.593 -3145173.559 0',
                'block_id': 'BK01',
                'cables_in': [
                    'PCU01-CB1',
                    'PCU01-CB2'
                ],
                'dc_power': 4215000.0,
                'dc_power_loss': 42544.08271483042,
                'frequency': 50,
                'id': 'PCU01',
                'inputs': 20,
                'input_group': None,
                'input_sources': [
                    'CB1',
                    'CB2'
                ],
                'lv_voltage_max': 0.63,
                'lv_voltage_min': 0.63,
                'model': 'SG4400UD-MV-20',
                'mv_voltage_max': 35.0,
                'mv_voltage_min': 10.0,
                'oem': 'Sungrow',
                'orientation': 'north',
                'rotation': 0,
                'tag': 'pcu'
            },
            'PCU02': {
                'ac_power': 4400000.0,
                'ac_power_loss': 0,
                'ac_voltage': 33000.0,
                'anchor_point': '-32326.519 -3145173.559 0',
                'block_id': 'BK02',
                'cables_in': [
                    'PCU02-CB1',
                    'PCU02-CB2'
                ],
                'dc_power': 4320000.0,
                'dc_power_loss': 45599.90068094584,
                'frequency': 50,
                'id': 'PCU02',
                'inputs': 20,
                'input_group': None,
                'input_sources': [
                    'CB1',
                    'CB2'
                ],
                'lv_voltage_max': 0.63,
                'lv_voltage_min': 0.63,
                'model': 'SG4400UD-MV-20',
                'mv_voltage_max': 35.0,
                'mv_voltage_min': 10.0,
                'oem': 'Sungrow',
                'orientation': 'north',
                'rotation': 0,
                'tag': 'pcu'
            }
        },
        'junction_boxes': {
            'BK01_CB1': {
                'id': 'BK01_CB1',
                'anchor_point': '-32510.243 -3145166.921 0',
                'rotation': 0,
                'block_id': 'BK01',
                'inputs': [
                    'S001',
                    'S002'
                ],
                'cables_in': [
                    'PCU01.CB1-S001',
                    'PCU01.CB1-S002'
                ],
                'cable_out': 'PCU01-CB1',
                'tag': 'dc_combiner_box'
            },
            'BK01_CB2': {
                'id': 'BK01_CB2',
                'anchor_point': '-32475.243 -3145166.921 0',
                'rotation': 180,
                'block_id': 'BK01',
                'inputs': [
                    'S036',
                    'S037'
                ],
                'cables_in': [
                    'PCU01.CB2-S036',
                    'PCU01.CB2-S037'
                ],
                'cable_out': 'PCU01-CB2',
                'tag': 'dc_combiner_box'
            }
        },
        'tables': {
            'BK01_TN-2-1': {
                'id': 'BK01_TN-2-1',
                'anchor_point': '-32525.0 -3145166.121 1.5',
                'rotation': 0,
                'piles': [
                    '-32523.767 -3145166.121 0',
                    '-32523.767 -3145156.909 0'
                ],
                'row_id': 'RN002',
                'block_id': 'BK01',
                'strings': [
                    'BK01_S001',
                    'BK01_S002'
                ],
                'tier': 0,
                'tracker_type': 'main',
                'length': 83.408,
                'width': 2.465
            },
            'BK01_TN-2-2': {
                'id': 'BK01_TN-2-2',
                'anchor_point': '-32525.0 -3145077.573 1.5',
                'rotation': 180,
                'piles': [
                    '-32523.767 -3145077.573 0',
                    '-32523.767 -3145068.361 0'
                ],
                'row_id': 'RN002',
                'block_id': 'BK01',
                'strings': [
                    'BK01_S004',
                    'BK01_S005'
                ],
                'tier': 1,
                'tracker_type': 'main',
                'length': 83.408,
                'width': 2.465
            }
        },
        'strings': {
            'BK01_S001': {
                'id': 'BK01_S001',
                'anchor_point': '-32525.0 -3145166.121 1.5',
                'rotation': 0,
                'imp': 13.5,
                'input_group': '1',
                'row_id': 'RN002',
                'block_id': 'BK01',
                'table_id': 'BK01_TN-2-1',
                'tier': 0,
                'vmp': 1110.96,
                'length': 27.636,
                'width': 2.465},
            'BK01_S002': {
                'id': 'BK01_S002',
                'anchor_point': '-32525.0 -3145138.485 1.5',
                'rotation': 180,
                'imp': 13.5,
                'input_group': '1',
                'row_id': 'RN002',
                'block_id': 'BK01',
                'table_id': 'BK01_TN-2-1',
                'tier': 0,
                'vmp': 1110.96,
                'length': 28.136,
                'width': 2.465
            }
        }
    }


@pytest.fixture()
def dc_ac_facility_record():
    return {
        'mvs': {
            'PTS01': {
                'ac_power': 4400000.0,
                'ac_power_loss': 0,
                'ac_voltage': 33000.0,
                'anchor_point': '-32451.593 -3145173.559 0',
                'block_id': 'BK01',
                'cables_in': [
                    'PTS01-CB1',
                    'PTS01-CB2'
                ],
                'dc_power': 4215000.0,
                'dc_power_loss': 42544.08271483042,
                'frequency': 50,
                'id': 'PTS01',
                'inputs': 20,
                'input_group': None,
                'input_sources': [
                    'INV1',
                    'INV2'
                ],
                'lv_voltage_max': 0.63,
                'lv_voltage_min': 0.63,
                'model': 'SG4400UD-MV-20',
                'mv_voltage_max': 35.0,
                'mv_voltage_min': 10.0,
                'oem': 'Sungrow',
                'orientation': 'north',
                'rotation': 0,
                'tag': 'pts'
            },
            'PTS02': {
                'ac_power': 4400000.0,
                'ac_power_loss': 0,
                'ac_voltage': 33000.0,
                'anchor_point': '-32326.519 -3145173.559 0',
                'block_id': 'BK02',
                'cables_in': [
                    'PTS02-CB1',
                    'PTS02-CB2'
                ],
                'dc_power': 4320000.0,
                'dc_power_loss': 45599.90068094584,
                'frequency': 50,
                'id': 'PTS02',
                'inputs': 20,
                'input_group': None,
                'input_sources': [
                    'INV1',
                    'INV2'
                ],
                'lv_voltage_max': 0.63,
                'lv_voltage_min': 0.63,
                'model': 'SG4400UD-MV-20',
                'mv_voltage_max': 35.0,
                'mv_voltage_min': 10.0,
                'oem': 'Sungrow',
                'orientation': 'north',
                'rotation': 0,
                'tag': 'pts'
            }
        },
        'junction_boxes': {
            'BK01_INV1': {
                'id': 'BK01_INV1',
                'anchor_point': '-32510.243 -3145166.921 0',
                'rotation': 0,
                'block_id': 'BK01',
                'inputs': [
                    'S001',
                    'S002'
                ],
                'cables_in': [
                    'PCU01.INV1-S001',
                    'PCU01.INV1-S002'
                ],
                'cable_out': 'PCU01-INV1',
                'tag': 'string_inverter'
            },
            'BK01_INV2': {
                'id': 'BK01_INV2',
                'anchor_point': '-32475.243 -3145166.921 0',
                'rotation': 180,
                'block_id': 'BK01',
                'inputs': [
                    'S036',
                    'S037'
                ],
                'cables_in': [
                    'PCU01.INV2-S036',
                    'PCU01.INV2-S037'
                ],
                'cable_out': 'PCU01-INV2',
                'tag': 'string_inverter'
            }
        },
        'tables': {
            'BK01_TN-2-1': {
                'id': 'BK01_TN-2-1',
                'anchor_point': '-32525.0 -3145166.121 1.5',
                'rotation': 0,
                'piles': [
                    '-32523.767 -3145166.121 0',
                    '-32523.767 -3145156.909 0'
                ],
                'row_id': 'RN002',
                'block_id': 'BK01',
                'strings': [
                    'BK01_S001',
                    'BK01_S002'
                ],
                'tier': 0,
                'tracker_type': 'main',
                'length': 83.408,
                'width': 2.465
            },
            'BK01_TN-2-2': {
                'id': 'BK01_TN-2-2',
                'anchor_point': '-32525.0 -3145077.573 1.5',
                'rotation': 180,
                'piles': [
                    '-32523.767 -3145077.573 0',
                    '-32523.767 -3145068.361 0'
                ],
                'row_id': 'RN002',
                'block_id': 'BK01',
                'strings': [
                    'BK01_S004',
                    'BK01_S005'
                ],
                'tier': 1,
                'tracker_type': 'main',
                'length': 83.408,
                'width': 2.465
            }
        },
        'strings': {
            'BK01_S001': {
                'id': 'BK01_S001',
                'anchor_point': '-32525.0 -3145166.121 1.5',
                'rotation': 0,
                'imp': 13.5,
                'input_group': '1',
                'row_id': 'RN002',
                'block_id': 'BK01',
                'table_id': 'BK01_TN-2-1',
                'tier': 0,
                'vmp': 1110.96,
                'length': 27.636,
                'width': 2.465},
            'BK01_S002': {
                'id': 'BK01_S002',
                'anchor_point': '-32525.0 -3145138.485 1.5',
                'rotation': 180,
                'imp': 13.5,
                'input_group': '1',
                'row_id': 'RN002',
                'block_id': 'BK01',
                'table_id': 'BK01_TN-2-1',
                'tier': 0,
                'vmp': 1110.96,
                'length': 28.136,
                'width': 2.465
            }
        }
    }


@pytest.fixture()
def dc_ac_ac_facility_record():
    return {
        'mvs': {
            'PTS01': {
                'ac_power': 4400000.0,
                'ac_power_loss': 0,
                'ac_voltage': 33000.0,
                'anchor_point': '-32451.593 -3145173.559 0',
                'block_id': 'BK01',
                'cables_in': [
                    'PTS01-CB1',
                    'PTS01-CB2'
                ],
                'dc_power': 4215000.0,
                'dc_power_loss': 42544.08271483042,
                'frequency': 50,
                'id': 'PTS01',
                'inputs': 20,
                'input_group': None,
                'input_sources': [
                    'CB1',
                    'CB2'
                ],
                'lv_voltage_max': 0.63,
                'lv_voltage_min': 0.63,
                'model': 'SG4400UD-MV-20',
                'mv_voltage_max': 35.0,
                'mv_voltage_min': 10.0,
                'oem': 'Sungrow',
                'orientation': 'north',
                'rotation': 0,
                'tag': 'pts'
            },
            'PTS02': {
                'ac_power': 4400000.0,
                'ac_power_loss': 0,
                'ac_voltage': 33000.0,
                'anchor_point': '-32326.519 -3145173.559 0',
                'block_id': 'BK02',
                'cables_in': [
                    'PTS02-CB1',
                    'PTS02-CB2'
                ],
                'dc_power': 4320000.0,
                'dc_power_loss': 45599.90068094584,
                'frequency': 50,
                'id': 'PTS02',
                'inputs': 20,
                'input_group': None,
                'input_sources': [
                    'CB1',
                    'CB2'
                ],
                'lv_voltage_max': 0.63,
                'lv_voltage_min': 0.63,
                'model': 'SG4400UD-MV-20',
                'mv_voltage_max': 35.0,
                'mv_voltage_min': 10.0,
                'oem': 'Sungrow',
                'orientation': 'north',
                'rotation': 0,
                'tag': 'pts'
            }
        },
        'junction_boxes': {
            'BK01_INV1': {
                'id': 'BK01_INV1',
                'anchor_point': '-32510.243 -3145166.921 0',
                'rotation': 0,
                'block_id': 'BK01',
                'inputs': [
                    'S001',
                    'S002'
                ],
                'cables_in': [
                    'PCU01.INV1-S001',
                    'PCU01.INV1-S002'
                ],
                'cable_out': 'PCU01-INV1',
                'tag': 'string_inverter'
            },
            'BK01_INV2': {
                'id': 'BK01_INV2',
                'anchor_point': '-32475.243 -3145166.921 0',
                'rotation': 180,
                'block_id': 'BK01',
                'inputs': [
                    'S036',
                    'S037'
                ],
                'cables_in': [
                    'PCU01.INV2-S036',
                    'PCU01.INV2-S037'
                ],
                'cable_out': 'PCU01-INV2',
                'tag': 'string_inverter'
            },
            'BK01_CB1': {
                'id': 'BK01_CB1',
                'anchor_point': '-32510.243 -3145166.921 0',
                'rotation': 0,
                'block_id': 'BK01',
                'inputs': [
                    'S001',
                    'S002'
                ],
                'cables_in': [
                    'PCU01.CB1-S001',
                    'PCU01.CB1-S002'
                ],
                'cable_out': 'PCU01-CB1',
                'tag': 'ac_combiner_box'
            },
            'BK01_CB2': {
                'id': 'BK01_CB2',
                'anchor_point': '-32475.243 -3145166.921 0',
                'rotation': 180,
                'block_id': 'BK01',
                'inputs': [
                    'S036',
                    'S037'
                ],
                'cables_in': [
                    'PCU01.CB2-S036',
                    'PCU01.CB2-S037'
                ],
                'cable_out': 'PCU01-CB2',
                'tag': 'ac_combiner_box'
            }
        },
        'tables': {
            'BK01_TN-2-1': {
                'id': 'BK01_TN-2-1',
                'anchor_point': '-32525.0 -3145166.121 1.5',
                'rotation': 0,
                'piles': [
                    '-32523.767 -3145166.121 0',
                    '-32523.767 -3145156.909 0'
                ],
                'row_id': 'RN002',
                'block_id': 'BK01',
                'strings': [
                    'BK01_S001',
                    'BK01_S002'
                ],
                'tier': 0,
                'tracker_type': 'main',
                'length': 83.408,
                'width': 2.465
            },
            'BK01_TN-2-2': {
                'id': 'BK01_TN-2-2',
                'anchor_point': '-32525.0 -3145077.573 1.5',
                'rotation': 180,
                'piles': [
                    '-32523.767 -3145077.573 0',
                    '-32523.767 -3145068.361 0'
                ],
                'row_id': 'RN002',
                'block_id': 'BK01',
                'strings': [
                    'BK01_S004',
                    'BK01_S005'
                ],
                'tier': 1,
                'tracker_type': 'main',
                'length': 83.408,
                'width': 2.465
            }
        },
        'strings': {
            'BK01_S001': {
                'id': 'BK01_S001',
                'anchor_point': '-32525.0 -3145166.121 1.5',
                'rotation': 0,
                'imp': 13.5,
                'input_group': '1',
                'row_id': 'RN002',
                'block_id': 'BK01',
                'table_id': 'BK01_TN-2-1',
                'tier': 0,
                'vmp': 1110.96,
                'length': 27.636,
                'width': 2.465},
            'BK01_S002': {
                'id': 'BK01_S002',
                'anchor_point': '-32525.0 -3145138.485 1.5',
                'rotation': 180,
                'imp': 13.5,
                'input_group': '1',
                'row_id': 'RN002',
                'block_id': 'BK01',
                'table_id': 'BK01_TN-2-1',
                'tier': 0,
                'vmp': 1110.96,
                'length': 28.136,
                'width': 2.465
            }
        }
    }


@pytest.fixture
def yield_results():
    return {
        "yield_output": {
            "gcrs": {"tracker_main": 0.4768, "tracker_alt": 0.560},
            "layout_spans": {"tracker_main": 2.384, "tracker_alt": 2.974}, "total_nominal_power": 7336000,
            "tmy_source": "PVGIS-ERA5 2005-2023 (TMY API)", "tmy_min_max": "2005-2023",
            "timezone": "UTC", "radiation_db": "PVGIS-ERA5", "meteo_db": "ERA5", "altitude": 668.0,
            "max_temp": 32.05, "min_temp": -13.33, "average_temp": 12.1, "ghi": 1394107,
            "g_poa": {"tracker_main": 1685000}, "g_poa_effective": {"tracker_main": 1673106},
            "transposition_model_monofacial": "Perez", "transposition_model_bifacial": "Hay-Davies",
            "iam_model": "Ashrae", "temp_model": "PVSyst",
            "dc_model": "PVWatts", "ac_model": "PVWatts", "losses_model": "PVWatts",
            "shading_losses": -3.0, "snow_losses": 0.0, "iam_losses": -1.328,
            "soiling_losses": -2.0, "degradation_losses": 0.0, "temp_losses": -4.565,
            "nameplate_rating_losses": 1.0, "lid_losses": -1.5, "mismatch_losses": -2.0,
            "connections_losses": 0.0, "dc_wiring_losses": -1.0, "availability_losses": 0.0,
            "inverter_losses": -2.283, "ac_wiring_losses": -1.0, "mv_line_losses": -0.4,
            "transformer_constant_losses": -0.1, "transformer_resistive_losses": -1.0,
            "array_nominal_energy": 12439050892, "array_virtual_energy": 10747485834,
            "available_inverter_energy": 10502074139,
            "annual_energy_production": 10241658622, "specific_production": 1431,
            "performance_ratio": 82,
            "collection_losses": {
                "1": 80, "2": 100, "3": 170, "4": 180, "5": 210, "6": 190, "7": 180, "8": 160, "9": 140, "10": 110,
                "11": 80, "12": 70
            },
            "system_losses": {
                "1": 30, "2": 35, "3": 45, "4": 50, "5": 60, "6": 50, "7": 50, "8": 45, "9": 40, "10": 35, "11": 30,
                "12": 30
            }
        },
        "yield_monthly": {
            "temp_air": {
                "1": 0, "2": -1, "3": 5, "4": 15, "5": 15, "6": 20, "7": 20, "8": 25, "9": 20, "10": 15, "11": 5,
                "12": 5, "total": 12
            },
            "ghi": {
                "1": 70, "2": 80, "3": 140, "4": 145, "5": 180, "6": 155, "7": 150, "8": 135, "9": 115, "10": 90,
                "11": 65, "12": 60, "total": 1385
            },
            "dni": {
                "1": 85, "2": 85, "3": 140, "4": 135, "5": 145, "6": 105, "7": 115, "8": 105, "9": 110, "10": 90,
                "11": 70, "12": 85, "total": 1270
            },
            "dhi": {
                "1": 30, "2": 35, "3": 45, "4": 50, "5": 65, "6": 70, "7": 60, "8": 55, "9": 40, "10": 35, "11": 30,
                "12": 25, "total": 540
            },
            "g_poa": {
                "1": 80, "2": 100, "3": 170, "4": 180, "5": 210, "6": 180, "7": 180, "8": 160, "9": 150, "10": 110,
                "11": 80, "12": 70, "total": 1670
            },
            "g_eff": {
                "1": 80, "2": 100, "3": 170, "4": 180, "5": 210, "6": 180, "7": 180, "8": 160, "9": 140, "10": 110,
                "11": 80, "12": 70, "total": 1660
            },
            "array_virtual_energy": {
                "1": 530, "2": 630, "3": 1080, "4": 1160, "5": 1370, "6": 1160, "7": 1140, "8": 1040, "9": 930,
                "10": 720, "11": 500, "12": 470, "total": 10730
            },
            "active_grid_energy": {
                "1": 510, "2": 600, "3": 1040, "4": 1100, "5": 1310, "6": 1110, "7": 1090, "8": 1000, "9": 890,
                "10": 680, "11": 470, "12": 440, "total": 10240
            },
            "performance_ratio": {
                "1": 81, "2": 81, "3": 82, "4": 82, "5": 82, "6": 82, "7": 82, "8": 82, "9": 82, "10": 81, "11": 81,
                "12": 81, "total": 82
            }
        }
    }


private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)
private_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)


def auth_header(
        service: str,
        router: str,
        read: List[str] = None, write: List[str] = None, delete: List[str] = None,
        user_id: str = '', company_id: str = '', user_roles: List[str] = None
) -> Dict[str, Any]:
    claims = {'read': read if read else [], 'write': write if write else [], 'delete': delete if delete else []}
    permissions = {'claims': {f'{service}:{router}': claims}}
    context = {'user_id': user_id, 'company_id': company_id, 'user_roles': user_roles}
    return {'Authorization': f'Bearer {get_token(permissions, context)}'}


def get_token(permissions: {}, context: Dict[str, str] = None) -> str:
    payload = {
        "permissions": permissions or {},
        "context": context or {}
    }
    return jwt.encode(payload, key=private_pem, algorithm="RS256")


@pytest.fixture
def reports_read_all_header() -> Dict[str, str]:
    return auth_header(
        'reports',
        'reports',
        read=['all'],
        user_id='123',
        company_id='456',
        user_roles=['apvsuperadmin']
    )


@pytest.fixture
def reports_read_company_header() -> Dict[str, str]:
    return auth_header(
        'reports',
        'reports',
        read=['company'],
        user_id='123',
        company_id='456',
        user_roles=['apvsuperadmin']
    )


@pytest.fixture
def users_read_all_header() -> Dict[str, str]:
    return auth_header(
        'users',
        'users',
        read=['own'],
        user_id='123',
        company_id='456',
        user_roles=['apvsuperadmin']
    )


@pytest.fixture
def mock_run_definition_request():
    return {
        'project_id': '456',
        'tag': 'test',
        'run_id': 'test',
        'iteration_description': 'test',
        'build_config': {'site': {'architecture': '010'}},
        'build_catalogue': {
            'trackers': {
                'tracker_main': {
                    'id': 20,
                    'model': 'generic', 'module_gap': 0.02,
                    'module_layout': '1P', 'modules_in_series': 25, 'motor_gap': 0.5,
                    'name': '100mtracker Single-Row 1P 3S-25M', 'no_of_tables': 1,
                    'number_of_strings': 3,
                    'piles': {'drive': 10, 'non_drive': 9},
                    'pv_module': {'alpha_isc': 0.04, 'alpha_pmax': -0.34, 'alpha_voc': -0.25,
                                  'bifaciality_factor': 0.7,
                                  'cable': 4, 'company_id': None, 'currency': 'USD',
                                  'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf',
                                  'efficiency': 0.208,
                                  'equipment_name': 'Risen RSM132-8-645BMDG-645', 'fuse_max': 35,
                                  'height': 0.035, 'i_mp': 17.12, 'i_sc': 18.13, 'id': 50,
                                  'length': 2.348,
                                  'manufacturer': 'Risen', 'model': 'RSM132-8-645BMDG-645',
                                  'modules_per_container': 558,
                                  'power_peak': 645, 'power_tolerance_percentage': 0.03,
                                  'power_tolerance_watts': None,
                                  'rate': 0, 'tag': 'module', 'technology': 'Mono', 'v_mp': 37.69,
                                  'v_oc': 45.29,
                                  'volt_imp': 645.2528, 'weight': 41, 'width': 1.303},
                    'tracker_length': 99.68499999999999,
                    'type': 'Single-Row', 'user_tag': 'tracker', 'wiring_config': 'Daisy-Chain'}
            }
        },
        'yield_config': {}
    }


@pytest.fixture
def override_dependencies():
    mock_authentication = MagicMock()
    app.dependency_overrides[authentication] = lambda: mock_authentication

    return {
        'mocks': {
            'authentication': mock_authentication,
        }
    }


@pytest.fixture
def override_with_correct_company_id_from_project_id():
    app.dependency_overrides[get_company_id_from_project_id] = lambda: "456"


@pytest.fixture
def override_with_incorrect_company_id_from_project_id():
    app.dependency_overrides[get_company_id_from_project_id] = lambda: "123"


@pytest.fixture
def mock_report_builder():
    return Mock()


@pytest.fixture
def auto_layout_facility_model():
    return {
        'mvs': {'019c2df3-a889-7d90-ae06-be07ce2906db': {'block_id': '019c2df3-a889-7d90-ae06-be07ce2906db',
                                                         'mvs_vertices': [[224.37348372119396, -21900.155531803903],
                                                                          [224.37348371997035, -21897.717531804345],
                                                                          [236.56548371877614, -21897.717531803635],
                                                                          [236.56548371815782, -21900.155531804612]],
                                                         'anchor_point': PointModel(x=224.37348372119396,
                                                                                    y=-21900.155531803903,
                                                                                    z=0.0)},
                'tables': {'TR0-T0': {'anchor_point': '-1429933.475533073 -6425664.398573225',
                                      'id': '019c2dbf-ecff-7948-b74d-034468642049',
                                      'lat_lng_vertices': [[-30.681345119653333, 22.956284392211817],
                                                           [-30.68202214937359, 22.956429596958003],
                                                           [-30.68202589684072, 22.95640620701781],
                                                           [-30.681348867020084, 22.956261002413402]],
                                      'length': 79.83999999985099, 'mode': 'tracker_main',
                                      'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                      'vertices': [[-1429933.475533073, -6425664.398573225],
                                                   [-1429933.475533073, -6425584.5585732255],
                                                   [-1429931.091533073, -6425584.5585732255],
                                                   [-1429931.091533073, -6425664.398573225]],
                                      'width': 2.384000000078231},
                           'TR1-T0': {'anchor_point': '-1430013.475533073 -6425571.5585732255',
                                      'id': '019c2dbf-ed00-70fe-aa93-e665f8c85fce',
                                      'lat_lng_vertices': [[-30.682006630428017, 22.95723813603392],
                                                           [-30.68268365597556, 22.957383351254613],
                                                           [-30.682687403687115, 22.957359961296813],
                                                           [-30.682010378039166, 22.957214746217794]],
                                      'length': 79.83999999985099, 'mode': 'tracker_main',
                                      'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                      'vertices': [[-1430013.475533073, -6425571.5585732255],
                                                   [-1430013.475533073, -6425491.718573226],
                                                   [-1430011.091533073, -6425491.718573226],
                                                   [-1430011.091533073, -6425571.5585732255]],
                                      'width': 2.384000000078231},
                           'TR10-T0': {'anchor_point': '-1429869.475533073 -6425571.5585732255',
                                       'id': '019c2dbf-ed04-7d2c-9d94-cdf930062f4e',
                                       'lat_lng_vertices': [[-30.682232989376832, 22.95582532048343],
                                                            [-30.68291002098792, 22.955970527143343],
                                                            [-30.68291376846966, 22.955947136920667],
                                                            [-30.682236736758195, 22.95580193040253]],
                                       'length': 79.83999999985099, 'mode': 'tracker_main',
                                       'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                       'vertices': [[-1429869.475533073, -6425571.5585732255],
                                                    [-1429869.475533073, -6425491.718573226],
                                                    [-1429867.091533073, -6425491.718573226],
                                                    [-1429867.091533073, -6425571.5585732255]],
                                       'width': 2.384000000078231},
                           'TR11-T0': {'anchor_point': '-1429853.475533073 -6425571.5585732255',
                                       'id': '019c2dbf-ed05-7624-bece-737a00fea209',
                                       'lat_lng_vertices': [[-30.682258139514317, 22.95566833999037],
                                                            [-30.68293517179911, 22.95581354569902],
                                                            [-30.682938919255303, 22.955790155446877],
                                                            [-30.682261886870126, 22.955644949880007]],
                                       'length': 79.83999999985099, 'mode': 'tracker_main',
                                       'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                       'vertices': [[-1429853.475533073, -6425571.5585732255],
                                                    [-1429853.475533073, -6425491.718573226],
                                                    [-1429851.091533073, -6425491.718573226],
                                                    [-1429851.091533073, -6425571.5585732255]],
                                       'width': 2.384000000078231},
                           'TR12-T0': {'anchor_point': '-1429837.475533073 -6425571.5585732255',
                                       'id': '019c2dbf-ed05-7624-bece-737bd0c2819e',
                                       'lat_lng_vertices': [[-30.682283289480406, 22.955511359299763],
                                                            [-30.682960322438916, 22.955656564057143],
                                                            [-30.68296406986957, 22.95563317377564],
                                                            [-30.68228703681068, 22.955487969159936]],
                                       'length': 79.83999999985099, 'mode': 'tracker_main',
                                       'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                       'vertices': [[-1429837.475533073, -6425571.5585732255],
                                                    [-1429837.475533073, -6425491.718573226],
                                                    [-1429835.091533073, -6425491.718573226],
                                                    [-1429835.091533073, -6425571.5585732255]],
                                       'width': 2.384000000078231},
                           'TR13-T0': {'anchor_point': '-1429821.475533073 -6425571.5585732255',
                                       'id': '019c2dbf-ed06-71cb-941e-c0ea09960530',
                                       'lat_lng_vertices': [[-30.682308439275126, 22.955354378411656],
                                                            [-30.682985472907315, 22.955499582217822],
                                                            [-30.682989220312454, 22.955476191906854],
                                                            [-30.68231218657985, 22.955330988242412]],
                                       'length': 79.83999999985099, 'mode': 'tracker_main',
                                       'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                       'vertices': [[-1429821.475533073, -6425571.5585732255],
                                                    [-1429821.475533073, -6425491.718573226],
                                                    [-1429819.091533073, -6425491.718573226],
                                                    [-1429819.091533073, -6425571.5585732255]],
                                       'width': 2.384000000078231},
                           'TR14-T0': {'anchor_point': '-1429805.475533073 -6425571.5585732255',
                                       'id': '019c2dbf-ed06-71cb-941e-c0eb00d58f39',
                                       'lat_lng_vertices': [[-30.682333588898448, 22.95519739732605],
                                                            [-30.68301062320434, 22.95534260018095],
                                                            [-30.68301437058394, 22.955319209840518],
                                                            [-30.68233733617768, 22.955174007127393]],
                                       'length': 79.83999999985099, 'mode': 'tracker_main',
                                       'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                       'vertices': [[-1429805.475533073, -6425571.5585732255],
                                                    [-1429805.475533073, -6425491.718573226],
                                                    [-1429803.091533073, -6425491.718573226],
                                                    [-1429803.091533073, -6425571.5585732255]],
                                       'width': 2.384000000078231},
                           'TR15-T0': {'anchor_point': '-1429789.475533073 -6425571.5585732255',
                                       'id': '019c2dbf-ed06-71cb-941e-c0eca21126a1',
                                       'lat_lng_vertices': [[-30.68235873835043, 22.95504041604294],
                                                            [-30.683035773329998, 22.955185617946576],
                                                            [-30.683039520684066, 22.95516222757673],
                                                            [-30.682362485604113, 22.95501702581482]],
                                       'length': 79.83999999985099, 'mode': 'tracker_main',
                                       'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                                       'vertices': [[-1429789.475533073, -6425571.5585732255],
                                                    [-1429789.475533073, -6425491.718573226],
                                                    [-1429787.091533073, -6425491.718573226],
                                                    [-1429787.091533073, -6425571.5585732255]],
                                       'width': 2.384000000078231}
                           }
                }
    }

@pytest.fixture
def auto_layout_facility_model_no_mvs():
    return {
        'mvs': {},
        'tables': {'TR0-T0': {'anchor_point': '-1429933.475533073 -6425664.398573225',
                              'id': '019c2dbf-ecff-7948-b74d-034468642049',
                              'lat_lng_vertices': [[-30.681345119653333, 22.956284392211817],
                                                   [-30.68202214937359, 22.956429596958003],
                                                   [-30.68202589684072, 22.95640620701781],
                                                   [-30.681348867020084, 22.956261002413402]],
                              'length': 79.83999999985099, 'mode': 'tracker_main',
                              'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                              'vertices': [[-1429933.475533073, -6425664.398573225],
                                           [-1429933.475533073, -6425584.5585732255],
                                           [-1429931.091533073, -6425584.5585732255],
                                           [-1429931.091533073, -6425664.398573225]],
                              'width': 2.384000000078231},
                   'TR1-T0': {'anchor_point': '-1430013.475533073 -6425571.5585732255',
                              'id': '019c2dbf-ed00-70fe-aa93-e665f8c85fce',
                              'lat_lng_vertices': [[-30.682006630428017, 22.95723813603392],
                                                   [-30.68268365597556, 22.957383351254613],
                                                   [-30.682687403687115, 22.957359961296813],
                                                   [-30.682010378039166, 22.957214746217794]],
                              'length': 79.83999999985099, 'mode': 'tracker_main',
                              'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                              'vertices': [[-1430013.475533073, -6425571.5585732255],
                                           [-1430013.475533073, -6425491.718573226],
                                           [-1430011.091533073, -6425491.718573226],
                                           [-1430011.091533073, -6425571.5585732255]],
                              'width': 2.384000000078231},
                   'TR10-T0': {'anchor_point': '-1429869.475533073 -6425571.5585732255',
                               'id': '019c2dbf-ed04-7d2c-9d94-cdf930062f4e',
                               'lat_lng_vertices': [[-30.682232989376832, 22.95582532048343],
                                                    [-30.68291002098792, 22.955970527143343],
                                                    [-30.68291376846966, 22.955947136920667],
                                                    [-30.682236736758195, 22.95580193040253]],
                               'length': 79.83999999985099, 'mode': 'tracker_main',
                               'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                               'vertices': [[-1429869.475533073, -6425571.5585732255],
                                            [-1429869.475533073, -6425491.718573226],
                                            [-1429867.091533073, -6425491.718573226],
                                            [-1429867.091533073, -6425571.5585732255]],
                               'width': 2.384000000078231},
                   'TR11-T0': {'anchor_point': '-1429853.475533073 -6425571.5585732255',
                               'id': '019c2dbf-ed05-7624-bece-737a00fea209',
                               'lat_lng_vertices': [[-30.682258139514317, 22.95566833999037],
                                                    [-30.68293517179911, 22.95581354569902],
                                                    [-30.682938919255303, 22.955790155446877],
                                                    [-30.682261886870126, 22.955644949880007]],
                               'length': 79.83999999985099, 'mode': 'tracker_main',
                               'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                               'vertices': [[-1429853.475533073, -6425571.5585732255],
                                            [-1429853.475533073, -6425491.718573226],
                                            [-1429851.091533073, -6425491.718573226],
                                            [-1429851.091533073, -6425571.5585732255]],
                               'width': 2.384000000078231},
                   'TR12-T0': {'anchor_point': '-1429837.475533073 -6425571.5585732255',
                               'id': '019c2dbf-ed05-7624-bece-737bd0c2819e',
                               'lat_lng_vertices': [[-30.682283289480406, 22.955511359299763],
                                                    [-30.682960322438916, 22.955656564057143],
                                                    [-30.68296406986957, 22.95563317377564],
                                                    [-30.68228703681068, 22.955487969159936]],
                               'length': 79.83999999985099, 'mode': 'tracker_main',
                               'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                               'vertices': [[-1429837.475533073, -6425571.5585732255],
                                            [-1429837.475533073, -6425491.718573226],
                                            [-1429835.091533073, -6425491.718573226],
                                            [-1429835.091533073, -6425571.5585732255]],
                               'width': 2.384000000078231},
                   'TR13-T0': {'anchor_point': '-1429821.475533073 -6425571.5585732255',
                               'id': '019c2dbf-ed06-71cb-941e-c0ea09960530',
                               'lat_lng_vertices': [[-30.682308439275126, 22.955354378411656],
                                                    [-30.682985472907315, 22.955499582217822],
                                                    [-30.682989220312454, 22.955476191906854],
                                                    [-30.68231218657985, 22.955330988242412]],
                               'length': 79.83999999985099, 'mode': 'tracker_main',
                               'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                               'vertices': [[-1429821.475533073, -6425571.5585732255],
                                            [-1429821.475533073, -6425491.718573226],
                                            [-1429819.091533073, -6425491.718573226],
                                            [-1429819.091533073, -6425571.5585732255]],
                               'width': 2.384000000078231},
                   'TR14-T0': {'anchor_point': '-1429805.475533073 -6425571.5585732255',
                               'id': '019c2dbf-ed06-71cb-941e-c0eb00d58f39',
                               'lat_lng_vertices': [[-30.682333588898448, 22.95519739732605],
                                                    [-30.68301062320434, 22.95534260018095],
                                                    [-30.68301437058394, 22.955319209840518],
                                                    [-30.68233733617768, 22.955174007127393]],
                               'length': 79.83999999985099, 'mode': 'tracker_main',
                               'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                               'vertices': [[-1429805.475533073, -6425571.5585732255],
                                            [-1429805.475533073, -6425491.718573226],
                                            [-1429803.091533073, -6425491.718573226],
                                            [-1429803.091533073, -6425571.5585732255]],
                               'width': 2.384000000078231},
                   'TR15-T0': {'anchor_point': '-1429789.475533073 -6425571.5585732255',
                               'id': '019c2dbf-ed06-71cb-941e-c0eca21126a1',
                               'lat_lng_vertices': [[-30.68235873835043, 22.95504041604294],
                                                    [-30.683035773329998, 22.955185617946576],
                                                    [-30.683039520684066, 22.95516222757673],
                                                    [-30.682362485604113, 22.95501702581482]],
                               'length': 79.83999999985099, 'mode': 'tracker_main',
                               'tracker_mode': 'tracker_main', 'type': 'Single-Row',
                               'vertices': [[-1429789.475533073, -6425571.5585732255],
                                            [-1429789.475533073, -6425491.718573226],
                                            [-1429787.091533073, -6425491.718573226],
                                            [-1429787.091533073, -6425571.5585732255]],
                               'width': 2.384000000078231}
                   }
    }
