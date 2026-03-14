from collections import defaultdict

import yaml
from autopv_compute_core import JbScheduleReportInputV2, JbScheduleReportInputV3, JbScheduleReportInputV4

from src.constants import JB_SCHEDULE_TEMPLATES
from src.models import PointModel
from src.report_utils import text_to_values
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version, get_template_version


class JunctionBoxScheduleModel:

    def __init__(self, run_definition):
        facility_model_keys = ['junction_boxes', 'mvs']
        self._facility_model = get_facility_model(run_definition['run_id'], facility_model_keys)
        self._architecture = run_definition["build_config"]['site']['architecture']
        self._collectors = self._facility_model.get('junction_boxes') | self._facility_model.get('mvs')

        self._model_versions = {
            'v1.2.1': JbScheduleReportInputV4,
            'v1.1.0': JbScheduleReportInputV3,
            'v1.0.0': JbScheduleReportInputV2
        }
        self._template_versions = {
            't1.1.0': [
                JbScheduleReportInputV3.__name__,
                JbScheduleReportInputV4.__name__
            ],
            't1.0.0': [
                JbScheduleReportInputV2.__name__
            ]
        }

    def make(self):
        version_tag, model_name = get_model_version(self._model_versions, self._facility_model)
        template_version = get_template_version(model_name, self._template_versions)
        template = self._get_template(template_version)
        self._update_headers(template)
        junction_boxes = self._get_jb_parameters()
        return {'jb_headers': template, 'junction_boxes': junction_boxes, 'version_tag': version_tag}

    def _get_template(self, version_tag):
        template_filepath = JB_SCHEDULE_TEMPLATES[self._architecture].format(**{'version_tag': version_tag})
        with open(template_filepath, "r") as f:
            return yaml.safe_load(f)

    def _update_headers(self, template):
        collector_inputs = self._get_max_inputs_utilised_by_tag()
        for collector_type, max_inputs in collector_inputs.items():
            for input_number in range(max_inputs):
                template[collector_type].append({
                    'hook': f'input_{input_number + 1}',
                    'description': f'Input {input_number + 1}'
                })

    def _get_max_inputs_utilised_by_tag(self):
        collector_inputs = defaultdict(int)
        for collector in self._collectors.values():
            if not collector.get('inputs_utilised'):
                collector['inputs_utilised'] = len(collector.get('input_sources', []))
            collector_inputs[collector['tag']] = max(collector_inputs[collector['tag']], collector['inputs_utilised'])
        return collector_inputs

    def _get_jb_parameters(self):
        """
        This method is used for all report versions. All attributes are added to the junction box object. If an
        attribute does not exist for a specific data version, it will be set to none and ignored by the schema template.
        """
        collectors = defaultdict(list)
        for collector_values in self._collectors.values():
            anchor_point = PointModel(**text_to_values(collector_values['anchor_point']))
            collector = {
                'number': None,
                'x': anchor_point.x,
                'y': anchor_point.y,
                'z': anchor_point.z,
                'dc_power': collector_values.get('dc_power'),
                'ac_power': collector_values.get('ac_power'),
                'id': collector_values.get('id'),
                'block_id': collector_values.get('block_id'),
                'inputs_utilised': collector_values.get('inputs_utilised'),
            }
            for input_number, input_source in enumerate(collector_values.get('input_sources', [])):
                collector.update({f'input_{input_number + 1}': input_source})

            collectors[collector_values['tag']].append(collector)

        return collectors
