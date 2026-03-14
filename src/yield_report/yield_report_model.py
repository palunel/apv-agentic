import yaml

from src.utils.model_validation import get_architecture_name
from src.constants import CENTRAL_ARCH, MULTI_TRACKER_KEY, YIELD_TEMPLATE
from src.report_utils import format_round, comma_format


class YieldReportModel:
    def __init__(self, yield_results, run_definition, version_tag):
        self.config = run_definition['build_config']
        self.catalogue = run_definition['build_catalogue']
        self.yield_config = run_definition['yield_config']
        self._architecture = run_definition['build_config']['site']['architecture']
        self._version_tag = version_tag
        self._yield_output = yield_results.get('yield_output', {})
        self._yield_monthly = yield_results.get('yield_monthly', {})
        with open(YIELD_TEMPLATE, "r") as f:
            self._template = yaml.safe_load(f)
            self._insert_tracker_mode_lines(tracker_modes=self.catalogue.get('trackers').keys())
            if self._architecture == CENTRAL_ARCH:
                del self._template['string_inverter']
                del self._template['pts']
            else:
                del self._template['pcu']

    def make(self):
        model = ([self._get_site_parameters(), self._get_system_parameters(), self._get_module()]
                 + self._get_arch_equipment() + [self._get_models(), self._get_collection_losses(),
                                                 self._get_system_losses(), self._get_results(),
                                                 self._get_accumulated_results(),
                                                 self._get_combined_losses(), self._get_losses_diagram_data()])
        for table in model:
            self._assign_quantities(self._template, table)
        return self._template | {'version_tag': self._version_tag}

    def _assign_quantities(self, template, table):
        parameter = list(table.keys())[0]
        for key, value in template[parameter]['lines'].items():
            template[parameter]['lines'][key]['quantity'] = table[parameter][key]
        return template

    def _get_site_parameters(self):
        kml_record = self.config.get('kml_record')
        return {
            'site_parameters': {
                'latitude': f'{kml_record.get('centroid', {}).get('y'):.6f}',
                'longitude': f'{kml_record.get('centroid', {}).get('x'):.6f}',
                'altitude': self._yield_output.get('altitude'),
                'projection': self.config.get('site', {}).get('projection', ''),
                'timezone': self._yield_output.get('timezone'),
                'max_temp': format_round(self._yield_output.get('max_temp')),
                'min_temp': format_round(self._yield_output.get('min_temp')),
                'average_temp': f"{self._yield_output.get('average_temp'):.2f}",
                'solar_source': self._yield_output.get('radiation_db'),
                'tmy_years': self._yield_output.get('tmy_min_max'),
            }
        }

    def _get_system_parameters(self):
        pv_array = self.config.get('pv_array_geometry')
        site = self.config.get('site')
        system = self.yield_config.get('system')
        trackers = self.catalogue.get('trackers')

        modules = {}
        bifaciality_factors = {'bifaciality_factor': ''}

        for tracker_mode, data in trackers.items():
            module = data.get("pv_module")
            modules[tracker_mode] = module
            bifaciality_factors[f'bifaciality_factor_{tracker_mode}'] = format_round(
                module.get('bifaciality_factor')) if module else None

        tracker_widths = {'width': ''} | {f'width_{tracker_mode}': format_round(layout_span) for tracker_mode, layout_span in
                                          self._yield_output.get('layout_spans').items()}
        gcrs = {'gcr': ''} | {f'gcr_{tracker_mode}': format_round(gcr) for tracker_mode, gcr in
                              self._yield_output.get('gcrs').items()}

        system_parameters = {'system_parameters':
                                 {'architecture': get_architecture_name(self._architecture),
                                  'dc_ac_ratio': format_round(self.config.get('sizing', {}).get('dc_ac_ratio_actual')),
                                  'pitch': f"{pv_array.get('pitch'):.2f}"}
                             }
        tracker_parameters = {
            'height': format_round(pv_array.get('table_height')),
            'mv_voltage': site.get('mv_voltage'),
            'albedo': f"{system.get('albedo'):.3f}",
            'axis_tilt': format_round(system.get('axis_tilt', 0)),
            'axis_azimuth': format_round(system.get('axis_azimuth')),
            'backtracking': system.get('backtrack'),
            'max_angle': f'+/-{system.get('max_angle')}'
        }
        system_parameters['system_parameters'] |= gcrs
        system_parameters['system_parameters'] |= tracker_widths
        system_parameters['system_parameters'] |= tracker_parameters
        system_parameters['system_parameters'] |= bifaciality_factors
        return system_parameters

    def _get_module(self):
        trackers = self.catalogue.get('trackers')
        sizing = (self.config.get('sizing', {}))
        string_counts = {'string_count': ''} | {f'string_count_{tracker_mode}': f'{count:,}' for tracker_mode, count in
                                                sizing.get('string_count', {}).items()}

        modules = {}
        modules_in_series = {'modules_in_series': ''}
        manufacturers = {'manufacturer': ''}
        models = {'model': ''}
        powers = {'power': ''}
        module_counts = {'module_count': ''}

        for tracker_mode, tracker in trackers.items():
            module = tracker.get('pv_module')
            modules[tracker_mode] = module
            modules_in_series[f'modules_in_series_{tracker_mode}'] = tracker.get('modules_in_series', 0)

            manufacturers[f'manufacturer_{tracker_mode}'] = module.get('manufacturer')
            models[f'model_{tracker_mode}'] = module.get('model')
            powers[f'power_{tracker_mode}'] = format_round(module.get('power_peak'))

            count = sizing.get('string_count', {}).get(tracker_mode, 0) * tracker.get('modules_in_series', 0)
            module_counts[f'module_count_{tracker_mode}'] = f'{count:,}'

        return {
            'module': manufacturers | models | powers | modules_in_series | string_counts | module_counts | {
                'total_power': f'{self._yield_output.get('total_nominal_power', 0) / 1e3:,g}',
            }
        }

    def _get_arch_equipment(self):
        if self._architecture == CENTRAL_ARCH:
            return [self._get_pcu()]
        return [self._get_string_inverter(), self._get_pts()]

    def _get_string_inverter(self):
        string_inverter = self.catalogue.get('string_inverter')
        ac_power = string_inverter.get('ac_power_30', 0)
        inverter_count = self.config.get('sizing', {}).get('string_inverter_count', 0)
        return {
            'string_inverter': {
                'manufacturer': string_inverter.get('manufacturer'),
                'model': string_inverter.get('model'),
                'power': f'{ac_power:,}',
                'inverter_count': f'{inverter_count:,}',
                'total_power': f'{inverter_count * ac_power:,g}',
            }
        }

    def _get_pts(self):
        pts = self.catalogue['pts']
        ac_power = pts.get('ac_power', 0)
        pts_count = self.config.get('sizing', {}).get('pts_count', 0)
        return {
            'pts': {
                'manufacturer': pts.get('manufacturer'),
                'model': pts.get('model'),
                'power': f'{ac_power:,}',
                'pts_count': f'{pts_count:,}',
                'total_power': f'{pts_count * ac_power:,g}',
            }
        }

    def _get_pcu(self):
        pcu = self.catalogue.get('pcu')
        inverter_count = self.config.get('sizing', {}).get('central_inverter_count', 0)
        pcu_count = self.config.get('sizing', {}).get('pcu_count', 0)
        return {
            'pcu': {
                'manufacturer': pcu.get('manufacturer'),
                'model': pcu.get('model'),
                'inverters_per_pcu': pcu.get('inverter_count'),
                'inverter_power': f'{pcu.get('ac_inverter_power'):,}',
                'inverter_count': f'{inverter_count:,}',
                'total_inverter_power': f'{inverter_count * pcu.get('ac_inverter_power', 0):,g}',
                'pcu_power': f'{pcu.get('ac_power', 0):,}',
                'pcu_count': f'{pcu_count:,}',
                'total_pcu_power': f'{pcu_count * pcu.get('ac_power', 0):,g}',
            }
        }

    def _get_models(self):
        return {
            'models': {
                'transposition_monofacial': self._yield_output.get('transposition_model_monofacial'),
                'transposition_bifacial': self._yield_output.get('transposition_model_bifacial'),
                'iam': self._yield_output.get('iam_model'),
                'temperature': self._yield_output.get('temp_model'),
                'dc': self._yield_output.get('dc_model'),
                'ac': self._yield_output.get('ac_model'),
                'losses': self._yield_output.get('losses_model'),
            }
        }

    def _get_collection_losses(self):
        return {
            'collection_losses': {
                'shading': f'{self._yield_output.get('shading_losses', 0):.3f}',
                'iam': format_round(self._yield_output.get('iam_losses', 0)),
                'soiling': f'{self._yield_output.get('soiling_losses', 0):.3f}',
                'snow': f'{self._yield_output.get('snow_losses', 0):.3f}',
                'degradation': f'{self._yield_output.get('degradation_losses', 0):.3f}',
                'temperature': format_round(self._yield_output.get('temp_losses', 0)),
                'quality': f'+{self._yield_output.get('nameplate_rating_losses', 0):.3f}',
                'lid': f'{self._yield_output.get('lid_losses', 0):.3f}',
                'mismatch': f'{self._yield_output.get('mismatch_losses', 0):.3f}',
                'connections': f'{self._yield_output.get('connections_losses', 0):.3f}',
                'dc_wiring': f'{self._yield_output.get('dc_wiring_losses', 0):.3f}',
                'availability': f'{self._yield_output.get('availability_losses', 0):.3f}',
            }
        }

    def _get_system_losses(self):
        return {
            'system_losses': {
                'inverter_losses': f'{self._yield_output.get('inverter_losses', 0):.3f}',
                'ac_wiring': f'{self._yield_output.get('ac_wiring_losses', 0):.3f}',
                'mv_line': f'{self._yield_output.get('mv_line_losses', 0):.3f}',
                'transformer_constant': f'{self._yield_output.get('transformer_constant_losses', 0):.3f}',
                'transformer_resistive': f'{self._yield_output.get('transformer_resistive_losses', 0):.3f}',
            }
        }

    def _get_results(self):
        return {
            'results': {
                'annual_energy_production': comma_format(
                    format_round(self._yield_output.get('annual_energy_production') / 1e6)),
                'specific_production': comma_format(format_round(self._yield_output.get('specific_production'))),
                'performance_ratio': f"{self._yield_output.get('performance_ratio'):.3f}",
            }
        }

    def _get_accumulated_results(self):
        return {
            'accumulated_results': {
                'temp_air': self._yield_monthly.get('temp_air'),
                'ghi': self._yield_monthly.get('ghi'),
                'dni': self._yield_monthly.get('dni'),
                'dhi': self._yield_monthly.get('dhi'),
                'g_poa': self._yield_monthly.get('g_poa'),
                'g_eff': self._yield_monthly.get('g_eff'),
                'energy_array': self._yield_monthly.get('array_virtual_energy'),
                'energy_grid': self._yield_monthly.get('active_grid_energy'),
                'performance_ratio': self._yield_monthly.get('performance_ratio'),
            }
        }

    def _get_combined_losses(self):
        return {
            'combined_losses': {
                'collection_losses': self._yield_output.get('collection_losses'),
                'system_losses': self._yield_output.get('system_losses'),
            }
        }

    def _get_losses_diagram_data(self):
        return {
            'losses_diagram': {
                'array_nominal_energy': self._yield_output.get('array_nominal_energy') / 1e6,
                'iam': self._yield_output.get('iam_losses'),
                'soiling': self._yield_output.get('soiling_losses'),
                'snow': self._yield_output.get('snow_losses'),
                'shading': self._yield_output.get('shading_losses'),
                'temperature': self._yield_output.get('temp_losses'),
                'degradation': self._yield_output.get('degradation_losses'),
                'mismatch': self._yield_output.get('mismatch_losses'),
                'connections': self._yield_output.get('connections_losses'),
                'dc_wiring': self._yield_output.get('dc_wiring_losses'),
                'lid': self._yield_output.get('lid_losses'),
                'quality': self._yield_output.get('nameplate_rating_losses'),
                'availability': self._yield_output.get('availability_losses'),
                'array_virtual_energy': self._yield_output.get('array_virtual_energy') / 1e6,
                'inverter': self._yield_output.get('inverter_losses'),
                'available_inverter_energy': self._yield_output.get('available_inverter_energy') / 1e6,
                'ac_wiring': self._yield_output.get('ac_wiring_losses'),
                'mv_line': self._yield_output.get('mv_line_losses'),
                'transformer_constant': self._yield_output.get('transformer_constant_losses'),
                'transformer_resistive': self._yield_output.get('transformer_resistive_losses'),
                'annual_energy_production': self._yield_output.get('annual_energy_production') / 1e6,
            }
        }

    def _insert_tracker_mode_lines(self, tracker_modes: list[str]):
        for section in self._template.values():
            template_items = list(section['lines'].items())
            for key, line in section['lines'].items():
                if MULTI_TRACKER_KEY in line:
                    index = [template_item[0] for template_item in template_items].index(key)
                    content = section['lines'][key]
                    if content.get('unit'):
                        content['description'] = f'{content["description"]} ({content["unit"]})'
                    for tracker_mode in tracker_modes:
                        tracker_mode_content = content.copy()
                        tracker_mode_content['description'] = f'→ {tracker_mode}'
                        del tracker_mode_content[MULTI_TRACKER_KEY]
                        del tracker_mode_content['unit']
                        template_items.insert(index + 1, (f'{key}_{tracker_mode}', tracker_mode_content))
                        index += 1
            section['lines'] = dict(template_items)
