from autopv_compute_core import GisScheduleReportInputV2, GisScheduleReportInputV3

from src.gis_report.gis_schedule import GisSchedule
from src.storage import get_facility_model
from src.utils.model_validation import get_model_version


class GisScheduleBuilder:
    def __init__(self, run_definition, with_offset):
        self._run_definition = run_definition
        self._run_id = run_definition['run_id']
        facility_model_keys = ['ac_cables', 'dc_cables', 'mvs', 'junction_boxes', 'tables', 'strings', 'input_groups', 'blocks', 'trenches']
        self._facility_model = get_facility_model(self._run_id, facility_model_keys)
        self._with_offset = with_offset
        self._model_versions = {
            'v1.0.1': GisScheduleReportInputV3,
            'v1.0.0': GisScheduleReportInputV2
        }

    def make(self, file_name):
        version_tag, model_name = get_model_version(self._model_versions, self._facility_model)
        return GisSchedule(self._run_definition, self._facility_model, self._with_offset, file_name, version_tag)
