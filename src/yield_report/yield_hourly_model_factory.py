from autopv_yield import YieldHourlyDetailedReportInput, YieldHourlyConceptReportInput

from src.constants import EnergyYieldHourly
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version
from src.yield_report.yield_hourly_model import YieldHourlyModel


class YieldHourlyModelFactory:
    def __init__(self, run_definition, project_definition, yield_hourly_type):
        self._run_definition = run_definition
        self._project_definition = project_definition
        self._yield_hourly_type = yield_hourly_type

    def make(self):
        if self._yield_hourly_type == EnergyYieldHourly.DETAILED.value:
            return self._create_detailed_yield_model()
        if self._yield_hourly_type == EnergyYieldHourly.CONCEPT.value:
            return self._create_concept_yield_model()
        else:
            raise ValueError(f"Unsupported yield type: {self._yield_hourly_type}. The hourly yield report model could not be created.")

    def _create_detailed_yield_model(self):
        model_versions = {
            'v1.0.0': YieldHourlyDetailedReportInput
        }
        facility_model_keys = [self._yield_hourly_type]
        facility_model = get_facility_model(self._run_definition['run_id'], facility_model_keys)
        version_tag, model_name = get_model_version(model_versions, facility_model)
        return YieldHourlyModel(self._run_definition, self._project_definition, facility_model.get(self._yield_hourly_type), version_tag).make()

    def _create_concept_yield_model(self):
        model_versions = {
            'v1.0.0': YieldHourlyConceptReportInput
        }
        facility_model_keys = [self._yield_hourly_type]
        facility_model = get_facility_model(self._run_definition['run_id'], facility_model_keys)
        version_tag, model_name = get_model_version(model_versions, facility_model)
        return YieldHourlyModel(self._run_definition, self._project_definition, facility_model.get(self._yield_hourly_type), version_tag).make()
