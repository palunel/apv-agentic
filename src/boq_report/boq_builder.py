import yaml
from autopv_compute_core import BoqDetailedReportInputV2, BoqDetailedReportInputV3
from autopv_precompute import BoqConceptReportInputV2

from src.boq_report.boq_concept_data_converter import convert_sizing_to_concept_facility
from src.boq_report.boq_report import BoqReport
from src.constants import BOQ_TEMPLATES, DesignType
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version


class BoqReportBuilder:
    def __init__(self, run_definition, run_type):
        self.template = self._get_template(run_definition, run_type)
        self.facility, self.blocks = self._get_facility_and_blocks(run_type, run_definition)
        self.build_catalogue = run_definition.get('build_catalogue', {})

    def _get_facility_and_blocks(self, run_type, run_definition):
        if run_type == DesignType.DETAILED.value:
            return self._get_detailed_facility_blocks(run_definition)
        return self._get_concept_facility_blocks(run_definition)

    def _get_detailed_facility_blocks(self, run_definition):
        model_versions = {
            'v1.0.1': BoqDetailedReportInputV3,
            'v1.0.0': BoqDetailedReportInputV2
        }
        facility_model_keys = ['facility', 'blocks']
        facility_model = get_facility_model(run_definition['run_id'], facility_model_keys)
        self.version_tag, _ = get_model_version(model_versions, facility_model)
        facility = facility_model.get('facility')
        blocks = facility_model.get('blocks')
        return facility, blocks

    def _get_concept_facility_blocks(self, run_definition):
        model_versions = {
            'v1.0.0': BoqConceptReportInputV2
        }
        facility_model_keys = ['sizing']
        facility_model = get_facility_model(run_definition['run_id'], facility_model_keys)
        self.version_tag, _ = get_model_version(model_versions, facility_model)
        facility = convert_sizing_to_concept_facility(run_definition['build_config'], facility_model.get('sizing'))
        blocks = None
        return facility, blocks

    def _get_template(self, run_definition, run_type):
        architecture = run_definition["build_config"]['site']['architecture']
        template_filepath = BOQ_TEMPLATES[run_type][architecture]
        with open(template_filepath, "r") as f:
            return yaml.safe_load(f)

    def make(self):
        return BoqReport(self.template, self.facility, self.blocks, self.build_catalogue)
