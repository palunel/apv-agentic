from autopv_yield import YieldDetailedReportInputV2, YieldConceptReportInputV2

from src.constants import EnergyYield
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version
from src.yield_report.yield_report_model import YieldReportModel


class YieldReportModelFactory:
    def __init__(self, run_definition, yield_type):
        self._run_definition = run_definition
        self._yield_type = yield_type

    def make(self):
        if self._yield_type == EnergyYield.DETAILED.value:
            return self._create_detailed_yield_model()
        if self._yield_type == EnergyYield.CONCEPT.value:
            return self._create_concept_yield_model()
        else:
            raise ValueError(f"Unsupported yield type: {self._yield_type}. The yield report model could not be created.")

    def _create_detailed_yield_model(self):
        model_versions = {
            'v1.0.0': YieldDetailedReportInputV2
        }
        facility_model_keys = [EnergyYield.DETAILED.value]
        facility_model = get_facility_model(self._run_definition['run_id'], facility_model_keys)
        version_tag, model_name = get_model_version(model_versions, facility_model)
        return YieldReportModel(facility_model.get(EnergyYield.DETAILED.value), self._run_definition, version_tag).make()

    def _create_concept_yield_model(self):
        model_versions = {
            'v1.0.0': YieldConceptReportInputV2
        }
        facility_model_keys = [EnergyYield.CONCEPT.value]
        facility_model = get_facility_model(self._run_definition['run_id'], facility_model_keys)
        version_tag, model_name = get_model_version(model_versions, facility_model)
        return YieldReportModel(facility_model.get(EnergyYield.CONCEPT.value), self._run_definition, version_tag).make()
