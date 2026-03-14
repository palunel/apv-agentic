from collections import defaultdict

import yaml
from autopv_compute_core import AcCableScheduleReportInput, AcCableScheduleReportInputV2

from src.storage import get_facility_model
from src.utils.model_validation import get_model_version, get_template_version
from src.constants import Architecture, AC_SCHEDULE_TEMPLATES, CableTags


class AcCableScheduleModel:

    def __init__(self, run_definition):
        facility_model_keys = ['ac_cables', 'junction_boxes']
        self._facility_model = get_facility_model(run_definition['run_id'], facility_model_keys)
        self._cables = self._facility_model.get('ac_cables')
        self._junction_boxes = self._facility_model.get('junction_boxes')
        self._build_catalogue = run_definition["build_catalogue"]
        self._architecture = run_definition["build_config"]['site']['architecture']

        self._model_versions = {
            'v1.1.0': AcCableScheduleReportInputV2,
            'v1.0.0': AcCableScheduleReportInput
        }
        self._template_versions = {
            't1.1.0': [AcCableScheduleReportInputV2.__name__],
            't1.0.0': [AcCableScheduleReportInput.__name__]
        }

    def make(self):
        version_tag, model_name = get_model_version(self._model_versions, self._facility_model)
        template_version = get_template_version(model_name, self._template_versions)
        template = self._get_template(template_version)
        cables = self._get_cable_parameters()
        return {'ac_headers': template, 'ac_cables': cables, 'version_tag': version_tag}

    def _get_template(self, version_tag):
        template_filepath = AC_SCHEDULE_TEMPLATES[self._architecture].format(**{'version_tag': version_tag})
        with open(template_filepath, "r") as f:
            return yaml.safe_load(f)

    def _get_cable_parameters(self):
        """
        This method is used for all report versions. All attributes are added to the cable object. If an attribute
        does not exist for a specific data version, it will be set to none and ignored by the schema template.
        """
        cables = defaultdict(list)
        for cable in self._cables.values():
            cable_type = self._get_cable_type(cable)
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
                'cable_length': cable.get('length'),
                'resistance_90': cable.get('resistance_90'),
                'impedance': cable.get('impedance'),
            # v1.1.0 fields
                'cores': self._get_build_catalogue_item(cable['tag'], 'cores'),
                'circuit_length': cable.get('circuit_length'),
                'buried_circuit_length': cable.get('buried_circuit_length'),
                'power': self._get_data_model_item(cable['start_node'], 'ac_power'),
                'voltage': self._get_data_model_item(cable['start_node'], 'ac_voltage'),
                'current': cable.get('current'),
                'circuit_volt_drop': cable.get('circuit_volt_drop'),
                'circuit_volt_drop_percent': cable.get('circuit_volt_drop_percent'),
                'ac_circuit_volt_drop': cable.get('ac_circuit_volt_drop'),
                'ac_circuit_volt_drop_percent': cable.get('ac_circuit_volt_drop_percent'),
                'circuit_power_loss': cable.get('circuit_power_loss'),
                'circuit_power_loss_percent': cable.get('circuit_power_loss_percent'),
                'subarray_circuit_volt_drop': cable.get('subarray_circuit_volt_drop'),
                'subarray_circuit_volt_drop_percent': cable.get('subarray_circuit_volt_drop_percent'),
                'inverters_in_subarray_circuit': self._get_data_model_item(cable['start_node'], 'inputs_utilised'),
            # v1.0.0 fields
                'power_loss': cable.get('power_loss'),
                'power_loss_percent': cable.get('power_loss_percent'),
                'volt_drop': cable.get('volt_drop'),
                'volt_drop_percent': cable.get('volt_drop_percent'),
            })
        return cables

    def _get_cable_type(self, cable):
        if cable.get('tag') == CableTags.AC_JB_PCU_CABLE.value:
            if self._architecture == Architecture.DCACAC.value:
                return 'ac_subarray_cable'
        return 'ac_string_cable'

    def _get_build_catalogue_item(self, component_tag, component_property):
        return self._build_catalogue.get(component_tag, {}).get(component_property)

    def _get_data_model_item(self, node, component_property):
        return self._junction_boxes.get(node, {}).get(component_property)
