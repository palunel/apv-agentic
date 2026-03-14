from collections import defaultdict

import yaml
from autopv_compute_core import DcCableScheduleReportInputV2, DcCableScheduleReportInputV3

from src.constants import DC_SCHEDULE_TEMPLATES, CableTags
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version, get_template_version


class DcCableScheduleModel:

    def __init__(self, run_definition):
        facility_model_keys = ['dc_cables', 'junction_boxes', 'mvs', 'strings']
        self._facility_model = get_facility_model(run_definition['run_id'], facility_model_keys)
        self._cables = self._facility_model.get('dc_cables')
        self._junction_boxes = self._facility_model.get('junction_boxes') | self._facility_model.get('mvs')
        self._strings = self._facility_model.get('strings')
        self._build_catalogue = run_definition["build_catalogue"]
        self._architecture = run_definition["build_config"]['site']['architecture']

        self._model_versions = {
            'v1.1.0': DcCableScheduleReportInputV3,
            'v1.0.0': DcCableScheduleReportInputV2
        }
        self._template_versions = {
            't1.1.0': [DcCableScheduleReportInputV3.__name__],
            't1.0.0': [DcCableScheduleReportInputV2.__name__]
        }

    def make(self):
        version_tag, model_name = get_model_version(self._model_versions, self._facility_model)
        template_version = get_template_version(model_name, self._template_versions)
        template = self._get_template(template_version)
        cables = self._get_cable_parameters()
        return {'dc_headers': template, 'dc_cables': cables, 'version_tag': version_tag}

    def _get_template(self, version_tag):
        template_filepath = DC_SCHEDULE_TEMPLATES[self._architecture].format(**{'version_tag': version_tag})
        with open(template_filepath, "r") as f:
            return yaml.safe_load(f)

    def _get_cable_parameters(self):
        """
        This method is used for all report versions. All attributes are added to the cable object. If an attribute
        does not exist for a specific data version, it will be set to none and ignored by the schema template.
        """
        cables = defaultdict(list)
        for cable in self._cables.values():
            cable_type = 'dc_string_cable' if cable['tag'] == 'string_cable' else 'dc_subarray_cable'
            cables[cable_type].append({
            # Common fields
                'number': None,
                'id': cable.get('id'),
                'source': cable.get('start_node'),
                'destination': cable.get('end_node'),
                'manufacturer': self._get_build_catalogue_item(cable['tag'], 'manufacturer'),
                'model': self._get_build_catalogue_item(cable['tag'], 'model'),
                'block_id': cable.get('block_id'),
                'size': self._get_build_catalogue_item(cable['tag'], 'size'),
                'outside_diameter': self._get_build_catalogue_item(cable['tag'], 'diameter'),
                'bending_radius': self._get_build_catalogue_item(cable['tag'], 'bending_radius'),
                'pos_length': cable.get('pos_length'),
                'neg_length': cable.get('neg_length'),
                'vmp': self._get_data_model_item(cable['start_node'], 'vmp', cable),
                'imp': self._get_data_model_item(cable['start_node'], 'imp', cable),
                'resistance_90': cable.get('resistance_90'),
            # v1.1.0 fields
                'cores': self._get_build_catalogue_item(cable['tag'], 'cores'),
                'circuit_length': cable.get('circuit_length'),
                'buried_circuit_length': cable.get('buried_circuit_length'),
                'string_power': self._get_data_model_item(cable['start_node'], 'dc_power', cable),
                'circuit_volt_drop': cable.get('circuit_volt_drop'),
                'circuit_volt_drop_percent': cable.get('circuit_volt_drop_percent'),
                'dc_circuit_volt_drop': cable.get('dc_circuit_volt_drop'),
                'dc_circuit_volt_drop_percent': cable.get('dc_circuit_volt_drop_percent'),
                'subarray_circuit_volt_drop': cable.get('subarray_circuit_volt_drop'),
                'subarray_circuit_volt_drop_percent': cable.get('subarray_circuit_volt_drop_percent'),
                'circuit_power_loss': cable.get('circuit_power_loss'),
                'circuit_power_loss_percent': cable.get('circuit_power_loss_percent'),
                'strings_in_subarray_circuit': self._get_data_model_item(cable['start_node'], 'inputs_utilised', cable),
            # v1.0.0 fields
                'length': cable.get('length'),
                'power_loss': cable.get('power_loss'),
                'power_loss_percent': cable.get('power_loss_percent'),
                'volt_drop': cable.get('volt_drop'),
                'volt_drop_percent': cable.get('volt_drop_percent'),
            })
        return cables

    def _get_build_catalogue_item(self, component_tag, component_property):
        return self._build_catalogue.get(component_tag, {}).get(component_property)

    def _get_data_model_item(self, node, component_property, cable):
        if cable.get('tag') == CableTags.STRING_CABLE.value:
            return self._strings.get(node, {}).get(component_property)
        return self._junction_boxes.get(node, {}).get(component_property)
