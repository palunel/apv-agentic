import ezdxf
import pytest
from ezdxf.document import Drawing
from ezdxf.entities.polygon import RGB
from ezdxf.layouts import BlockLayout

from src.drawings.dxf_configuration import CanvasArea
from src.drawings.title_block.definitions.legend_info_definition import LegendInfo
from src.drawings.title_block.title_block_configuration import TitleSection, CellType, State


@pytest.fixture
def build_catalogue_string_inverter():
    return {
        'ac_combiner_box': None,
        'ac_jb_cb_cable': {'ac_voltage_um': 1000, 'ac_voltage_uo': 600, 'architecture': '100',
                           'armouring': 'Unarmoured', 'bending_radius': 261, 'cores': 1, 'currency': 'USD',
                           'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/cables/Cable_Cabelte_LXZ1.pdf',
                           'dc_voltage_um': 1000, 'dc_voltage_uo': 600, 'diameter': 29,
                           'equipment_name': ':Cabelte-1C-Al-300.0mm²-XLPE-1000.0 kV DC / 1000.0 kV AC', 'id': 6,
                           'imp': 0, 'insulation': 'XLPE', 'manufacturer': ':Cabelte', 'material': 'Al',
                           'model': 'LXZ1', 'ohm_km_20': 0.1, 'ohm_km_90': 0.13, 'rate': 0, 'reactance': 0,
                           'size': 300, 'tag': 'ac_jb_cb_cable'},
        'ac_jb_pcu_cable': {'ac_voltage_um': 3000, 'ac_voltage_uo': 1800, 'architecture': '110',
                            'armouring': 'Armoured', 'bending_radius': 847, 'cores': 3, 'currency': 'USD',
                            'data_sheet': '', 'dc_voltage_um': 3000, 'dc_voltage_uo': 1800, 'diameter': 71,
                            'equipment_name': 'Prysmian-3C-Al-300.0mm²-XLPE-3000.0 kV DC / 3000.0 kV AC', 'id': 9,
                            'imp': 461, 'insulation': 'XLPE', 'manufacturer': 'Prysmian', 'material': 'Al',
                            'model': 'A2XRY 3x300', 'ohm_km_20': 0.1, 'ohm_km_90': 0.132, 'rate': 2,
                            'reactance': 0.062, 'size': 300, 'tag': 'ac_jb_pcu_cable'}, 'dc_combiner_box': None,
        'dc_jb_pcu_cable': {'ac_voltage_um': 1100, 'ac_voltage_uo': 1100, 'architecture': '001',
                            'armouring': 'Armoured', 'bending_radius': 478.8, 'cores': 1, 'currency': 'USD',
                            'data_sheet': '', 'dc_voltage_um': 1800, 'dc_voltage_uo': 1800, 'diameter': 34.2,
                            'equipment_name': 'Kei-1C-Al-400.0mm²-XLPE-1800.0 kV DC / 1100.0 kV AC', 'id': 8,
                            'imp': 516, 'insulation': 'XLPE', 'manufacturer': 'Kei', 'material': 'Al',
                            'model': '1-Core 400mm²', 'ohm_km_20': 0.078, 'ohm_km_90': 0.1, 'rate': 2.5,
                            'reactance': 0, 'size': 400, 'tag': 'dc_jb_pcu_cable'}, 'pcu': None,
        'pts': {'ac_power': 6300, 'architecture': '110', 'company_id': None, 'currency': 'USD',
                'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/power_transformer_stations/PowerTransformerStation_Huawei_STS-6000K-H1-GCA.pdf',
                'equipment_name': 'Huawei STS-6000K-H1-36', 'height': 2.896, 'id': 17, 'inputs': 36,
                'length': 2.438, 'lv_voltage_max': 0.8, 'lv_voltage_min': 0.8, 'manufacturer': 'Huawei',
                'model': 'STS-6000K-H1-36', 'mv_voltage_max': 34.5, 'mv_voltage_min': 20, 'rate': 0,
                'tag': 'junction_box', 'weight': 23000, 'width': 6.058},
        'string_cable': {'ac_voltage_um': 1000, 'ac_voltage_uo': 600, 'architecture': '111',
                         'armouring': 'Unarmoured', 'bending_radius': 23.6, 'cores': 1, 'currency': 'USD',
                         'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/cables/Cable_Helukabel_SOLARFLEX-X-PV1-F.pdf',
                         'dc_voltage_um': 1800, 'dc_voltage_uo': 1800, 'diameter': 5.9,
                         'equipment_name': 'Helukabel-1C-Cu-6.0mm²-XLPE-1800.0 kV DC / 1000.0 kV AC', 'id': 4,
                         'imp': 109.2, 'insulation': 'XLPE', 'manufacturer': 'Helukabel', 'material': ':Cu',
                         'model': 'SOLARFLEX-X PV1-F(6mm²)', 'ohm_km_20': 3.39, 'ohm_km_90': 0, 'rate': 0,
                         'reactance': 0, 'size': 6, 'tag': 'string_cable'},
        'string_inverter': {'ac_current': 254, 'ac_power_30': 352, 'ac_power_40': 320, 'ac_voltage': 800,
                            'architecture': '110', 'company_id': None, 'currency': 'USD',
                            'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/string_inverters/StringInverter_Sungrow_SG350HX.pdf',
                            'dc_current': 480, 'dc_voltage': 1500, 'efficiency': 0.9901,
                            'equipment_name': 'Sungrow SG350HX-32', 'height': 0.87, 'id': 4, 'inputs': 32,
                            'length': 0.361, 'manufacturer': 'Sungrow', 'model': 'SG350HX-32', 'rate': 0,
                            'tag': 'junction_box', 'weight': 110, 'width': 1.136},
        'trackers': {
            'tracker_alt': {'id': 84, 'module_gap': 0.02, 'module_layout': '1P', 'modules_in_series': 28,
                            'motor_gap': 1, 'name': 'Samoosa Single-Row 1P 2S-28M', 'no_of_tables': 1,
                            'number_of_strings': 2, 'oem': None, 'piles': {'drive': 10, 'non_drive': 9},
                            'pv_module': {'alpha_isc': 0.04, 'alpha_pmax': -0.34, 'alpha_voc': -0.25,
                                          'architecture': None, 'bifaciality_factor': 0.7, 'cable': 4,
                                          'compliance': None, 'country_exclusions': None, 'country_inclusions': None,
                                          'currency': 'USD',
                                          'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/modules/Module_Trinasolar_TSMDEG19RC.20-550W-575W.pdf',
                                          'efficiency': 0.203, 'equipment_name': 'TrinaSolar TSM-DEG19RC.20-550',
                                          'fuse_max': 35, 'height': 0.03, 'i_mp': 14.78, 'i_sc': 15.76, 'id': 35,
                                          'length': 2.384, 'manufacturer': 'TrinaSolar', 'model': 'TSM-DEG19RC.20-550',
                                          'modules_per_container': 620, 'power_peak': 550, 'power_tolerance_watts': 5,
                                          'rate': 0, 'tag': 'module', 'technology': 'Mono', 'v_mp': 37.2, 'v_oc': 44.8,
                                          'volt_imp': 549.816, 'weight': 33.4, 'width': 1.134},
                            'tracker_length': 65.58399999999999, 'type': 'Single-Row', 'user_tag': 'tracker',
                            'wiring_config': 'Daisy-Chain'},
            'tracker_main': {'id': 85, 'module_gap': 0.02, 'module_layout': '1P', 'modules_in_series': 28,
                             'motor_gap': 1, 'name': 'Samoosa Single-Row 1P 3S-28M', 'no_of_tables': 1,
                             'number_of_strings': 3, 'oem': None, 'piles': {'drive': 10, 'non_drive': 9},
                             'pv_module': {'alpha_isc': 0.04, 'alpha_pmax': -0.34, 'alpha_voc': -0.25,
                                           'architecture': None, 'bifaciality_factor': 0.7, 'cable': 4,
                                           'compliance': None, 'country_exclusions': None, 'country_inclusions': None,
                                           'currency': 'USD',
                                           'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/modules/Module_Trinasolar_TSMDEG19RC.20-550W-575W.pdf',
                                           'efficiency': 0.203, 'equipment_name': 'TrinaSolar TSM-DEG19RC.20-550',
                                           'fuse_max': 35, 'height': 0.03, 'i_mp': 14.78, 'i_sc': 15.76, 'id': 35,
                                           'length': 2.384, 'manufacturer': 'TrinaSolar', 'model': 'TSM-DEG19RC.20-550',
                                           'modules_per_container': 620, 'power_peak': 550, 'power_tolerance_watts': 5,
                                           'rate': 0, 'tag': 'module', 'technology': 'Mono', 'v_mp': 37.2, 'v_oc': 44.8,
                                           'volt_imp': 549.816, 'weight': 33.4, 'width': 1.134},
                             'tracker_length': 97.89599999999999, 'type': 'Single-Row', 'user_tag': 'tracker',
                             'wiring_config': 'Daisy-Chain'}
        }
    }


@pytest.fixture()
def build_config_string_inverter():
    return {
        'cable_sizing': {'bedding_clearance': 0.05, 'cable_depth': 0.5, 'cable_spacing': 0.1, 'max_cables': 5,
                         'max_trench_width': 2, 'min_cables': 3, 'native_tr': 2, 'soil_temp': 19,
                         'trench_clearance_piles': 0.05}, 'calc_params': {'bend_correction': False, 'precision': 3},
        'junction_boxes': {'jb_connect_height': 1.2, 'symmetrical': True},
        'kml_record': {'altitude': 555, 'area': 601869.08207673, 'average_temp': 22.97, 'beam_irradiance': 0,
                       'centroid': {'x': 34.601998329162605, 'y': -14.440373946338898, 'z': 0},
                       'diffuse_irradiance': 63.82, 'estimated_dc_capacity': 0, 'horizontal_irradiance': 225.96,
                       'max_temp': 35.96, 'meteo_source': '', 'min_design_temp': 0, 'min_site_temp': 9.9,
                       'min_temp': 13.67, 'perimeter': 4853.632126411657, 'radiation_source': 'PVGIS-ERA5',
                       'timezone': '', 'wind_speed_10m': 1.89},
        'project_details': {'client': 'Golomoti', 'company': '', 'config_description': '',
                            'description': 'Golomoti', 'location': 'Malawi', 'project_name': 'Golomoti'},
        'pv_array_geometry': {'main_corridor_width': 21, 'minor_corridor_width': 11,
                              'module_connection_offset_y': 1.5, 'north_south_tracker_spacing': 20, 'pitch': 5.95,
                              'table_height': 1.5},
        'routing': {'cables_per_conduit': 3, 'corridor_offset': 1.5, 'direct_to_jb': False, 'down_pile_offset': 0.5,
                    'in_block_trench': False, 'jb_setback': 0.8, 'minor_corridors': True,
                    'seq': ['pile', 'ground', 'trench'], 'trench_depth': 0.5, 'trench_ignore_offset_rows': True,
                    'trench_routing': 'row_ends'},
        'site': {'ac_cable_variable_correction': 1, 'architecture': '010', 'code': 'EPSG:32736',
                 'combiner_prefix': ':CB', 'conduit_fixed_correction': 1, 'conduit_variable_correction': 1,
                 'dc_cable_variable_correction': 1, 'frequency': 50, 'grid_connection': 'transmission',
                 'inverter_prefix': 'INV', 'multi_process': False, 'mv_voltage': 33, 'orientation': 'EW',
                 'pcu_prefix': 'PCU', 'pf': 1, 'projection': 'WGS 84 / UTM zone 36S', 'reference': {'x': 0, 'y': 0},
                 'string_prefix': 'S', 'terrain': False},
        'sizing': {'ac_power_actual': 35200, 'ac_power_target': 35200, 'central_inverter_count': 0,
                   'dc_ac_ratio_actual': 0.83125, 'dc_ac_ratio_target': 0.83125, 'dc_power_actual': 29260,
                   'pcu_count': 0, 'power_per_string': {'tracker_alt': 15.4, 'tracker_main': 15.4},
                   'power_per_tracker': {'tracker_alt': 30.8, 'tracker_main': 46.2}, 'pts_count': 4,
                   'string_count': {'tracker_alt': 94, 'tracker_main': 1806}, 'string_inverter_count': 100,
                   'tracker_count': {'tracker_alt': 47, 'tracker_main': 602}, 'transformer_power_actual': 25200},
        'sorting': {'block': False, 'even_inputs': True, 'even_jbs': True, 'exact_box_allocation': True,
                    'fill': 'center', 'in_block': False, 'in_block_loc': 'row_end'}
    }


@pytest.fixture
def run_definition_multi_tracker():
    return {
        "run_id": "7ade761940064dd4a26295289efb8330",
        "build_catalogue": {
            "ac_combiner_box": None,
            "ac_jb_cb_cable": {
                "ac_voltage_um": 1000,
                "ac_voltage_uo": 600,
                "architecture": "100",
                "armouring": "Unarmoured",
                "bending_radius": 261,
                "cores": 1,
                "currency": "USD",
                "data_sheet": "https://d11gctj5q8dkd4.cloudfront.net/cables/Cable_Cabelte_LXZ1.pdf",
                "dc_voltage_um": 1000,
                "dc_voltage_uo": 600,
                "diameter": 29,
                "equipment_name": "Cabelte-1C-Al-300.0mm²-XLPE-1000.0 kV DC / 1000.0 kV AC",
                "id": 6,
                "imp": 0,
                "insulation": "XLPE",
                "manufacturer": "Cabelte",
                "material": "Al",
                "model": "LXZ1",
                "ohm_km_20": 0.1,
                "ohm_km_90": 0.13,
                "rate": 0,
                "reactance": 0,
                "size": 300,
                "tag": "ac_jb_cb_cable"
            },
            "ac_jb_pcu_cable": {
                "ac_voltage_um": 3000,
                "ac_voltage_uo": 1800,
                "architecture": "110",
                "armouring": "Armoured",
                "bending_radius": 847,
                "cores": 3,
                "currency": "USD",
                "data_sheet": "",
                "dc_voltage_um": 3000,
                "dc_voltage_uo": 1800,
                "diameter": 71,
                "equipment_name": "Prysmian-3C-Al-300.0mm²-XLPE-3000.0 kV DC / 3000.0 kV AC",
                "id": 9,
                "imp": 461,
                "insulation": "XLPE",
                "manufacturer": "Prysmian",
                "material": "Al",
                "model": "A2XRY 3x300",
                "ohm_km_20": 0.1,
                "ohm_km_90": 0.132,
                "rate": 2,
                "reactance": 0.062,
                "size": 300,
                "tag": "ac_jb_pcu_cable"
            },
            "dc_combiner_box": None,
            "dc_jb_pcu_cable": {
                "ac_voltage_um": 1100,
                "ac_voltage_uo": 1100,
                "architecture": "001",
                "armouring": "Armoured",
                "bending_radius": 478.8,
                "cores": 1,
                "currency": "USD",
                "data_sheet": "",
                "dc_voltage_um": 1800,
                "dc_voltage_uo": 1800,
                "diameter": 34.2,
                "equipment_name": "Kei-1C-Al-400.0mm²-XLPE-1800.0 kV DC / 1100.0 kV AC",
                "id": 8,
                "imp": 516,
                "insulation": "XLPE",
                "manufacturer": "Kei",
                "material": "Al",
                "model": "1-Core 400mm²",
                "ohm_km_20": 0.078,
                "ohm_km_90": 0.1,
                "rate": 2.5,
                "reactance": 0,
                "size": 400,
                "tag": "dc_jb_pcu_cable"
            },
            "pcu": None,
            "pts": {
                "ac_power": 9000,
                "architecture": "110",
                "currency": "USD",
                "data_sheet": "https://d11gctj5q8dkd4.cloudfront.net/power_transformer_stations/PowerTransformerStation_Huawei_JUPITER-3000K-9000K-H1.pdf",
                "equipment_name": "Huawei JUPITER-9000K-H1-30",
                "height": 2.896,
                "id": 22,
                "inputs": 30,
                "length": 2.438,
                "lv_voltage_max": 0.8,
                "lv_voltage_min": 0.8,
                "manufacturer": "Huawei",
                "model": "JUPITER-9000K-H1-30",
                "mv_voltage_max": 35,
                "mv_voltage_min": 10,
                "rate": 0,
                "tag": "junction_box",
                "weight": 28000,
                "width": 6.058
            },
            "string_cable": {
                "ac_voltage_um": 1000,
                "ac_voltage_uo": 600,
                "architecture": "111",
                "armouring": "Unarmoured",
                "bending_radius": 23.6,
                "cores": 1,
                "currency": "USD",
                "data_sheet": "https://d11gctj5q8dkd4.cloudfront.net/cables/Cable_Helukabel_SOLARFLEX-X-PV1-F.pdf",
                "dc_voltage_um": 1800,
                "dc_voltage_uo": 1800,
                "diameter": 5.9,
                "equipment_name": "Helukabel-1C-Cu-6.0mm²-XLPE-1800.0 kV DC / 1000.0 kV AC",
                "id": 4,
                "imp": 109.2,
                "insulation": "XLPE",
                "manufacturer": "Helukabel",
                "material": "Cu",
                "model": "SOLARFLEX-X PV1-F(6mm²)",
                "ohm_km_20": 3.39,
                "ohm_km_90": 0,
                "rate": 0,
                "reactance": 0,
                "size": 6,
                "tag": "string_cable"
            },
            "string_inverter": {
                "ac_current": 240.3,
                "ac_power_30": 330,
                "ac_power_40": 275,
                "ac_voltage": 800,
                "architecture": "110",
                "currency": "USD",
                "data_sheet": "https://d11gctj5q8dkd4.cloudfront.net/string_inverters/StringInverter_Huawei_SUN2000-330KTL-H2.pdf",
                "dc_current": 390,
                "dc_voltage": 1500,
                "efficiency": 0.99,
                "equipment_name": "Huawei SUN2000-330KTL-H2-28",
                "height": 0.732,
                "id": 14,
                "inputs": 28,
                "length": 0.395,
                "manufacturer": "Huawei",
                "model": "SUN2000-330KTL-H2-28",
                "rate": 0,
                "tag": "junction_box",
                "weight": 108,
                "width": 1.048
            },
            "trackers": {
                "tracker_a": {
                    "id": 95,
                    "modules_in_series": 28,
                    "module_gap": 0.02,
                    "module_layout": "1P",
                    "motor_gap": 0.5,
                    "name": "Tournee Tracker A Single-Row 1P 3S-28M",
                    "no_of_tables": 1,
                    "number_of_strings": 3,
                    "oem": None,
                    "piles": {
                        "drive": 10,
                        "non_drive": 9
                    },
                    "pv_module": {
                        "alpha_isc": -0.26,
                        "alpha_pmax": -0.3,
                        "alpha_voc": -0.26,
                        "architecture": None,
                        "bifaciality_factor": 0.8,
                        "cable": 4,
                        "compliance": None,
                        "country_exclusions": None,
                        "country_inclusions": None,
                        "currency": "USD",
                        "data_sheet": None,
                        "efficiency": 0.23017352830587134,
                        "equipment_name": "CanadianSolar CS7N-715TB-AG-715",
                        "fuse_max": 35,
                        "height": 0.033,
                        "id": 112,
                        "i_mp": 17.63,
                        "i_sc": 18.64,
                        "length": 2.384,
                        "manufacturer": "CanadianSolar",
                        "model": "CS7N-715TB-AG-715",
                        "modules_per_container": 700,
                        "power_peak": 715,
                        "power_tolerance_watts": 5,
                        "rate": 0,
                        "tag": "module",
                        "technology": "Mono",
                        "volt_imp": 715.778,
                        "v_mp": 40.6,
                        "v_oc": 48.5,
                        "weight": 37.8,
                        "width": 1.303
                    },
                    "tracker_length": 111.59199999999998,
                    "type": "Single-Row",
                    "user_tag": "tracker",
                    "wiring_config": "Daisy-Chain"
                },
                "tracker_b": {
                    "id": 96,
                    "modules_in_series": 28,
                    "module_gap": 0.02,
                    "module_layout": "1P",
                    "motor_gap": 0.5,
                    "name": "Tournee Tracker B Single-Row 1P 2S-28M",
                    "no_of_tables": 1,
                    "number_of_strings": 2,
                    "oem": None,
                    "piles": {
                        "drive": 10,
                        "non_drive": 9
                    },
                    "pv_module": {
                        "alpha_isc": -0.26,
                        "alpha_pmax": -0.3,
                        "alpha_voc": -0.26,
                        "architecture": None,
                        "bifaciality_factor": 0.8,
                        "cable": 4,
                        "compliance": None,
                        "country_exclusions": None,
                        "country_inclusions": None,
                        "currency": "USD",
                        "data_sheet": None,
                        "efficiency": 0.23017352830587134,
                        "equipment_name": "CanadianSolar CS7N-715TB-AG-715",
                        "fuse_max": 35,
                        "height": 0.033,
                        "id": 112,
                        "i_mp": 17.63,
                        "i_sc": 18.64,
                        "length": 2.384,
                        "manufacturer": "CanadianSolar",
                        "model": "CS7N-715TB-AG-715",
                        "modules_per_container": 700,
                        "power_peak": 715,
                        "power_tolerance_watts": 5,
                        "rate": 0,
                        "tag": "module",
                        "technology": "Mono",
                        "volt_imp": 715.778,
                        "v_mp": 40.6,
                        "v_oc": 48.5,
                        "weight": 37.8,
                        "width": 1.303
                    },
                    "tracker_length": 74.54799999999999,
                    "type": "Single-Row",
                    "user_tag": "tracker",
                    "wiring_config": "Daisy-Chain"
                },
                "tracker_c": {
                    "id": 97,
                    "modules_in_series": 28,
                    "module_gap": 0.02,
                    "module_layout": "1P",
                    "motor_gap": 0.5,
                    "name": "Tournee Tracker C Single-Row 1P 1S-28M",
                    "no_of_tables": 1,
                    "number_of_strings": 1,
                    "oem": None,
                    "piles": {
                        "drive": 10,
                        "non_drive": 9
                    },
                    "pv_module": {
                        "alpha_isc": -0.26,
                        "alpha_pmax": -0.3,
                        "alpha_voc": -0.26,
                        "architecture": None,
                        "bifaciality_factor": 0.8,
                        "cable": 4,
                        "compliance": None,
                        "country_exclusions": None,
                        "country_inclusions": None,
                        "currency": "USD",
                        "data_sheet": None,
                        "efficiency": 0.23017352830587134,
                        "equipment_name": "CanadianSolar CS7N-715TB-AG-715",
                        "fuse_max": 35,
                        "height": 0.033,
                        "id": 112,
                        "i_mp": 17.63,
                        "i_sc": 18.64,
                        "length": 2.384,
                        "manufacturer": "CanadianSolar",
                        "model": "CS7N-715TB-AG-715",
                        "modules_per_container": 700,
                        "power_peak": 715,
                        "power_tolerance_watts": 5,
                        "rate": 0,
                        "tag": "module",
                        "technology": "Mono",
                        "volt_imp": 715.778,
                        "v_mp": 40.6,
                        "v_oc": 48.5,
                        "weight": 37.8,
                        "width": 1.303
                    },
                    "tracker_length": 37.504,
                    "type": "Single-Row",
                    "user_tag": "tracker",
                    "wiring_config": "Daisy-Chain"
                }
            }
        },
        "build_config": {
            "cable_sizing": {
                "bedding_clearance": 0.05,
                "cable_depth": 0.5,
                "cable_spacing": 0.1,
                "max_cables": 5,
                "max_trench_width": 2,
                "min_cables": 3,
                "native_tr": 2,
                "soil_temp": 19,
                "trench_clearance_piles": 0.05
            },
            "calc_params": {
                "bend_correction": False,
                "precision": 3
            },
            "junction_boxes": {
                "jb_connect_height": 1.2,
                "symmetrical": True
            },
            "kml_record": {
                "altitude": 1632,
                "area": 3875381.6614550706,
                "average_temp": 15.48,
                "beam_irradiance": 252.95,
                "centroid": {
                    "x": 29.417352676391605,
                    "y": -26.75553585931409,
                    "z": 1632
                },
                "diffuse_irradiance": 63.71,
                "estimated_dc_capacity": 0,
                "horizontal_irradiance": 219.31,
                "max_temp": 32.42,
                "meteo_source": "PVGIS-ERA5",
                "min_design_temp": 0,
                "min_site_temp": -1.76,
                "min_temp": 0.66,
                "perimeter": 14125.376652861223,
                "radiation_source": "PVGIS-ERA5",
                "timezone": "UTC",
                "wind_speed_10m": 3.04
            },
            "project_details": {
                "client": "Wren",
                "company": "",
                "config_description": "",
                "description": "1",
                "location": "Åland Islands",
                "project_name": "1118WH - Terrain Time"
            },
            "pv_array_geometry": {
                "main_corridor_width": 20.08,
                "minor_corridor_width": 4.5,
                "module_connection_offset_y": 1.5,
                "north_south_tracker_spacing": 20,
                "pitch": 6.5,
                "table_height": 1.5
            },
            "routing": {
                "cables_per_conduit": 3,
                "corridor_offset": 1.5,
                "direct_to_jb": False,
                "down_pile_offset": 0.5,
                "in_block_trench": False,
                "jb_setback": 0.8,
                "minor_corridors": True,
                "seq": [
                    "pile",
                    "ground",
                    "trench"
                ],
                "trench_depth": 0.5,
                "trench_ignore_offset_rows": True,
                "trench_routing": "row_ends"
            },
            "site": {
                "ac_cable_variable_correction": 1,
                "architecture": "010",
                "code": "ESRI:102567",
                "combiner_prefix": "CB",
                "conduit_fixed_correction": 1,
                "conduit_variable_correction": 1,
                "dc_cable_variable_correction": 1,
                "frequency": 50,
                "grid_connection": "transmission",
                "inverter_prefix": "INV",
                "multi_process": False,
                "mv_voltage": 33,
                "orientation": "EW",
                "pcu_prefix": "PCU",
                "pf": 1,
                "projection": "Hartebeesthoek94 / Lo29 (E-N)",
                "reference": {
                    "x": 0,
                    "y": 0
                },
                "string_prefix": "S",
                "terrain": False
            },
            "sizing": {
                "ac_power_actual": 356400,
                "ac_power_target": 356400,
                "central_inverter_count": 0,
                "dc_ac_ratio_actual": 0.9234814814814815,
                "dc_ac_ratio_target": 0.9234814814814815,
                "dc_power_actual": 329128.8,
                "pcu_count": 0,
                "power_per_string": {
                    "tracker_a": 20.02,
                    "tracker_b": 20.02,
                    "tracker_c": 20.02
                },
                "power_per_tracker": {
                    "tracker_a": 60.06,
                    "tracker_b": 40.04,
                    "tracker_c": 20.02
                },
                "pts_count": 36,
                "string_count": {
                    "tracker_a": 15003,
                    "tracker_b": 786,
                    "tracker_c": 651
                },
                "string_inverter_count": 1080,
                "tracker_count": {
                    "tracker_a": 5001,
                    "tracker_b": 393,
                    "tracker_c": 651
                },
                "transformer_power_actual": 324000
            },
            "sorting": {
                "block": False,
                "even_inputs": True,
                "even_jbs": True,
                "exact_box_allocation": True,
                "fill": "center",
                "in_block": False,
                "in_block_loc": "row_end"
            }
        },
        "compute_status": "Failed",
        "created_on": "2026-02-12T09:18:40.768794",
        "iteration_description": "1",
        "project_id": "96b5d6ac01884c9f91b95201dbc90c5d",
        "project_state": "active",
        "run_type": "detailed",
        "tag": "1",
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


@pytest.fixture
def run_definition_multi_modules(run_definition_multi_tracker):
    run_definition_multi_tracker['build_catalogue']['trackers']['tracker_a']['pv_module'] = {
        "alpha_isc": -0.26,
        "alpha_pmax": -0.3,
        "alpha_voc": -0.26,
        "architecture": None,
        "bifaciality_factor": 0.8,
        "cable": 4,
        "compliance": None,
        "country_exclusions": None,
        "country_inclusions": None,
        "currency": "USD",
        "data_sheet": None,
        "efficiency": 0.23017352830587134,
        "equipment_name": "CanadianSolar CS7N-715TB-AG-715",
        "fuse_max": 35,
        "height": 0.033,
        "id": 112,
        "i_mp": 17.63,
        "i_sc": 18.64,
        "length": 2.384,
        "manufacturer": "CanadianSolar",
        "model": "Other model",
        "modules_per_container": 700,
        "power_peak": 715,
        "power_tolerance_watts": 5,
        "rate": 0,
        "tag": "module",
        "technology": "Mono",
        "volt_imp": 715.778,
        "v_mp": 40.6,
        "v_oc": 48.5,
        "weight": 37.8,
        "width": 1.303
    }
    return run_definition_multi_tracker


@pytest.fixture
def run_definition_multi_string_lengths(run_definition_multi_tracker):
    run_definition_multi_tracker['build_catalogue']['trackers']['tracker_a']['modules_in_series'] = 30
    return run_definition_multi_tracker


@pytest.fixture
def run_definition_central_inverter(run_definition_multi_tracker):
    run_definition_multi_tracker['build_catalogue']['dc_combiner_box'] = {
        "architecture": "001",
        "company_id": None,
        "currency": "USD",
        "data_sheet": "https://d11gctj5q8dkd4.cloudfront.net/dc_combiner_boxes/DcCombinerBox_Sungrow_PVS-16MH-18MH-20MH-24MH.pdf",
        "dc_input_current": 18.5,
        "dc_output_current": 370,
        "dc_voltage": 1500,
        "equipment_name": "Sungrow PVS-20MH-20",
        "height": 0.73,
        "id": 2,
        "inputs": 20,
        "length": 0.275,
        "manufacturer": "Sungrow",
        "model": "PVS-20MH-20",
        "rate": 0,
        "tag": "junction_box",
        "weight": 42,
        "width": 0.95
    }
    run_definition_multi_tracker['build_catalogue']['pcu'] = {
        "ac_current": 6616,
        "ac_inverter_current": 3308,
        "ac_inverter_power": 3125,
        "ac_power": 6250,
        "architecture": "001",
        "company_id": None,
        "currency": "USD",
        "data_sheet": "https://d11gctj5q8dkd4.cloudfront.net/central_inverters/CentralInverter_Sungrow_SG6250HV-SG6800HV.pdf",
        "dc_current": 7994,
        "dc_inverter_current": 3997,
        "dc_voltage": 1500,
        "efficiency": 0.99,
        "equipment_name": "Sungrow SG6250HV-MV-48",
        "height": 2.896,
        "id": 4,
        "inputs": 48,
        "inverter_count": 2,
        "length": 2.438,
        "lv_voltage_max": 0.6,
        "lv_voltage_min": 0.6,
        "manufacturer": "Sungrow",
        "model": "SG6250HV-MV-48",
        "mvac_current": 199,
        "mv_voltage_max": 35,
        "mv_voltage_min": 20,
        "rate": 0,
        "tag": "junction_box",
        "transformer_power": 6250,
        "weight": 29000,
        "width": 12.192
    }
    run_definition_multi_tracker['build_catalogue']['pts'] = None
    run_definition_multi_tracker['build_catalogue']['string_inverter'] = None
    run_definition_multi_tracker['build_config']['site']['architecture'] = '001'

    return run_definition_multi_tracker


@pytest.fixture
def project_information():
    return {
        'allocated_capacity': 30,
        'centroid': '-14.4404,34.6016',
        'client_id': 'f11b45e0-30a1-7058-a445-23df128adc66',
        'company_id': 'c6e3f970-d911-46f5-9b69-dbba35ee6f6e',
        'created_on': '2025-12-01T07:50:49.276048',
        'description': 'Golomoti',
        'is_marked_for_deletion': None,
        'location': 'Malawi',
        'project_id': '0b841d537bf2463f92f1334c6d65ced8',
        'project_name': 'Golomotis',
        'project_state': 'active',
        'requested_capacity': None,
        'utilised_capacity': 29260.0
    }


@pytest.fixture
def drawing_with_entities() -> Drawing:
    layers = ['Junction Boxes', 'Strings', 'MVS']
    drawing = ezdxf.new()

    entities: list[BlockLayout] = []
    for layer in layers:
        drawing.layers.new(layer)
        entities.append(drawing.blocks.new(layer))

    for block in entities:
        block.add_lwpolyline([(0, 0, 0), (0, 20, 0), (20, 20, 0), (20, 0, 0), (0, 0, 0)])

    return drawing


@pytest.fixture
def table_content() -> TitleSection:
    return [
        [
            {'type': CellType.HEADING, 'value': 'SYSTEM INFO'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'SYSTEM TYPE'}, {
            'type': CellType.TABLE_ITEM_VALUE, 'value': 'STRING INVERTER'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'SYSTEM VOLTAGE'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '1,500 V'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PV TABLE CONFIGURATION'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '1P'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PITCH'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '5.95 m'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'MODULES IN SERIES PER STRING'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '28'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'TOTAL NO. OF PV STRINGS'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '1,900'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'TOTAL NO. OF PV MODULES'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '53,200'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'TOTAL NO. OF STRING INVERTERS'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '100'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'TOTAL NO. OF PTSs'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '4'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PLANT AC POWER'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '35,200 kVA'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PLANT DC POWER'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '29,260 kWp'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'DC/AC RATIO'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '0.83'}
        ],
        [
            {'type': CellType.SEPERATOR, 'value': ''}
        ],
        [
            {'type': CellType.HEADING, 'value': 'EQUIPMENT INFO'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PV MODULE'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': 'TRINASOLAR TSM-DEG19RC.20-550'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PV MODULE POWER'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '550 Wp'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'PV MODULE DIMENSIONS'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '2.384 x 1.134 x 0.030 m'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'INVERTER MANUFACTURER'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': 'Sungrow'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'INVERTER MODEL'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': 'SG350HX-32'}
        ],
        [
            {'type': CellType.TABLE_ITEM_NAME, 'value': 'INVERTER RATING'},
            {'type': CellType.TABLE_ITEM_VALUE, 'value': '352 kW'}
        ],
        [
            {'type': CellType.SEPERATOR, 'value': ''}
        ]
    ]


@pytest.fixture
def title_content() -> TitleSection:
    return [
        [
            {'type': CellType.IMAGE, 'value': 'src/static/img/7SS032_AutoPVlogo_3-01.png'}
        ],
        [
            {'type': CellType.ITEM_NAME, 'value': 'SCALE'},
            {'type': CellType.ITEM_VALUE, 'value': 'NOT TO SCALE'},
            {'type': CellType.ITEM_NAME, 'value': 'SIZE'},
            {'type': CellType.ITEM_VALUE, 'value': 'A1'}
        ],
        [
            {'type': CellType.ITEM_NAME, 'value': 'DESCRIPTION'},
            {'type': CellType.ITEM_VALUE, 'value': 'Golomoti'}
        ],
        [
            {'type': CellType.ITEM_NAME, 'value': 'PROJECT'},
            {'type': CellType.ITEM_VALUE, 'value': 'Golomotis'}
        ],
        [
            {'type': CellType.ITEM_NAME, 'value': ':COMPANY'},
            {'type': CellType.ITEM_VALUE, 'value': 'Description'}
        ]
    ]


@pytest.fixture
def drawing():
    return ezdxf.new()


@pytest.fixture
def block_with_line(drawing):
    block = drawing.blocks.new('line_block')
    block.add_line((0, 0, 0), (10, 5, 0))
    return block


@pytest.fixture
def block_with_lwpolyline(drawing):
    block = drawing.blocks.new('poly_block')
    block.add_lwpolyline([(0, 0), (10, 0), (10, 8), (0, 8)])
    return block


@pytest.fixture
def block_with_circle(drawing):
    block = drawing.blocks.new('circle_block')
    block.add_circle(center=(5, 5, 0), radius=3)
    return block


@pytest.fixture
def empty_block(drawing):
    return drawing.blocks.new('empty_block')


@pytest.fixture
def legend_info(build_config_string_inverter, build_catalogue_string_inverter, project_information, drawing_with_entities):
    return LegendInfo(
        project_information=project_information,
        build_catalogue=build_catalogue_string_inverter,
        build_config=build_config_string_inverter,
        facility_model={},
        drawing=drawing_with_entities,
    )


@pytest.fixture
def legend_state():
    return {
        'JUNCTION BOX': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
            'dimensions': {'height': 0.361, 'width': 1.136},
            'layer': 'APV - Junction Box',
            'name': 'string_inverter'
        },
        'PILE': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=255, b=255), 'true_colour': 16777215},
            'dimensions': {'height': 0.3, 'width': 0.3},
            'layer': 'APV - Piles',
            'name': 'pile'
        },
        'PTS': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
            'dimensions': {'height': 2.438, 'width': 6.058},
            'layer': 'APV - PTS',
            'name': 'MVS 4-PCU04'
        },
        'PV STRING - TRACKER - ALT': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=0, b=255), 'true_colour': 255},
            'dimensions': {'height': 32.292, 'width': 2.384},
            'layer': 'APV - PV Strings -  tracker_alt',
            'name': 'string_tracker_alt_motor_gap'
        },
        'PV STRING - TRACKER - MAIN': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=0, b=255), 'true_colour': 255},
            'dimensions': {'height': 32.292, 'width': 2.384},
            'layer': 'APV - PV Strings -  tracker_main',
            'name': 'string_tracker_main_motor_gap'
        },
        'SUBSTATION': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=127, g=255, b=127), 'true_colour': 8388479},
            'dimensions': {'height': 50.0, 'width': 50.0},
            'layer': 'APV - Substation',
            'name': 'substation'
        },
        'TRACKERS TRACKER - ALT': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=255, b=255), 'true_colour': 65535},
            'dimensions': {'height': 65.604, 'width': 2.384},
            'layer': 'APV - Trackers tracker_alt',
            'name': 'tracker_alt'
        },
        'TRACKERS TRACKER - MAIN': {
            'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=255, b=255), 'true_colour': 65535},
            'dimensions': {'height': 97.916, 'width': 2.384},
            'layer': 'APV - Trackers tracker_main',
            'name': 'tracker_main'
        }
    }


@pytest.fixture
def rectangle_entity():
    return {
        'dimensions': {'height': 0.361, 'width': 1.136},
        'entities': 'LWPOLYLINE',
        'colours': {
            'aci_color': 7,
            'rgb': RGB(r=254, g=98, b=25),
            'true_colour': 16671257
        }
    }


@pytest.fixture
def legend_canvas_area():
    return CanvasArea(
        x0=0.825801373137026,
        y0=0.35347227599115294,
        width=0.04994090326447038,
        height=0.05049603942730759
    )


@pytest.fixture
def initial_state() -> State:
    return {
        'JUNCTION BOX': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
             'dimensions': {'height': 0.361, 'width': 1.136}, 'layer': 'APV - Junction Box',
             'name': 'string_inverter'}
        ],
        'PILE': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=255, b=255), 'true_colour': 16777215},
             'dimensions': {'height': 0.3, 'width': 0.3}, 'layer': 'APV - Piles', 'name': 'pile'}
        ],
        'PTS': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
             'dimensions': {'height': 2.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 1-PCU01'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
             'dimensions': {'height': 2.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 2-PCU02'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
             'dimensions': {'height': 2.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 3-PCU03'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
             'dimensions': {'height': 2.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 4-PCU04'}
        ],
        'PV STRING - TRACKER - ALT': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=0, b=255), 'true_colour': 255},
             'dimensions': {'height': 32.292, 'width': 2.384},
             'layer': 'APV - PV Strings -  tracker_alt', 'name': 'string_tracker_alt'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=0, b=255), 'true_colour': 255},
             'dimensions': {'height': 32.292, 'width': 2.384},
             'layer': 'APV - PV Strings -  tracker_alt',
             'name': 'string_tracker_alt_motor_gap'}
        ], 'PV STRING - TRACKER - MAIN': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=0, b=255), 'true_colour': 255},
             'dimensions': {'height': 32.292, 'width': 2.384}, 'layer': 'APV - PV Strings -  tracker_main',
             'name': 'string_tracker_main'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=0, b=255), 'true_colour': 255},
             'dimensions': {'height': 32.292, 'width': 2.384}, 'layer': 'APV - PV Strings -  tracker_main',
             'name': 'string_tracker_main_motor_gap'}
        ],
        'SUBSTATION': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=127, g=255, b=127), 'true_colour': 8388479},
             'dimensions': {'height': 50.0, 'width': 50.0}, 'layer': 'APV - Substation', 'name': 'substation'}
        ],
        'TRACKERS TRACKER - ALT': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=255, b=255), 'true_colour': 65535},
             'dimensions': {'height': 65.604, 'width': 2.384}, 'layer': 'APV - Trackers tracker_alt',
             'name': 'tracker_alt'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=255, b=255), 'true_colour': 65535},
             'dimensions': {'height': 65.604, 'width': 2.384}, 'layer': 'APV - Trackers tracker_alt',
             'name': 'tracker_alt'}
        ],
        'TRACKERS TRACKER - MAIN': [
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=255, b=255), 'true_colour': 65535},
             'dimensions': {'height': 97.916, 'width': 2.384}, 'layer': 'APV - Trackers tracker_main',
             'name': 'tracker_main'},
            {'colours': {'aci_color': 7, 'rgb': RGB(r=0, g=255, b=255), 'true_colour': 65535},
             'dimensions': {'height': 97.916, 'width': 2.384},
             'layer': 'APV - Trackers tracker_main', 'name': 'tracker_main'}
        ]
    }


@pytest.fixture
def initial_state_multi_mvs(initial_state):
    multi_mvs = [
        {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
         'dimensions': {'height': 2.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 1-PCU01'},
        {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
         'dimensions': {'height': 3.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 2-PCU02'},
        {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
         'dimensions': {'height': 4.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 3-PCU03'},
        {'colours': {'aci_color': 7, 'rgb': RGB(r=255, g=0, b=0), 'true_colour': 16711680},
         'dimensions': {'height': 5.438, 'width': 6.058}, 'layer': 'APV - PTS', 'name': 'MVS 4-PCU04'}
    ]
    initial_state['PTS'] = multi_mvs
    return initial_state
