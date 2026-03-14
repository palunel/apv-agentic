from autopv_compute_core import DesignSummaryReportInputV3, DesignSummaryReportInputV2

from src.design_summary_report.design_summary_model import DesignSummaryModel
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version


class DesignSummaryReportBuilder:
    def __init__(self, run_definition):
        self._run_definition = run_definition
        run_id = self._run_definition['run_id']
        facility_model_keys = ['facility', 'blocks']
        self._facility_model = get_facility_model(run_id, facility_model_keys)

        self._model_versions = {
            'v1.0.1': DesignSummaryReportInputV3,
            'v1.0.0': DesignSummaryReportInputV2
        }

    def make(self):
        version_tag, model_name = get_model_version(self._model_versions, self._facility_model)
        return DesignSummaryModel(self._run_definition, self._facility_model, version_tag).make()
