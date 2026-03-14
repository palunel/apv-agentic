import openpyxl

from src.constants import SCHEDULE_CELL_REF, AcCableScheduleSheetReferences, ScheduleTitles
from src.schedule_reports.schedule_builders.schedule_report_builder import ScheduleReportBuilder


class AcCableScheduleReportBuilder(ScheduleReportBuilder):
    def __init__(self, run_definition, model):
        super().__init__(run_definition)
        self._architecture = run_definition["build_config"]['site']['architecture']
        self._model = model
        self._version_tag = model.get('version_tag')
        self._sheet_refs = [sheet_ref for sheet_ref in AcCableScheduleSheetReferences if sheet_ref.name in self._model['ac_headers'].keys()]

    def make(self, file_name):
        workbook = openpyxl.Workbook()

        for sheet_number, sheet_ref in enumerate(self._sheet_refs):
            header_elements = self._model['ac_headers'][sheet_ref.name]
            components = self._model['ac_cables'][sheet_ref.name]
            header = self._get_header(header_elements)
            sheet = self._activate_sheet(workbook, sheet_number, sheet_ref)
            self._initialise_sheet(sheet, header, ScheduleTitles.AC_CABLE_SCHEDULE.value, self._version_tag)
            self._write_component_schedule(sheet, SCHEDULE_CELL_REF, components, header_elements)
            self._format_schedule_report(sheet)
        workbook.save(file_name)