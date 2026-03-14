from autopv_projects import ProjectInformationResponse

from src.boq_report.boq_builder import BoqReportBuilder
from src.boq_report.concept_boq_report_download import ConceptBoqReportDownload
from src.boq_report.detailed_boq_report_download import DetailedBoqReportDownloadBuilder
from src.constants import DesignType


class BoqReportBuilderFactory:
    def __init__(self, run_definition, download, run_type, project_information: ProjectInformationResponse):
        self._run_definition = run_definition
        self._download = download
        self._run_type = run_type
        self._project_information = project_information

    def make(self):
        if self._run_type == DesignType.CONCEPT.value:
            return self._make_concept_design_builder()
        return self._make_detailed_design_builder()

    def _make_concept_design_builder(self):
        boq_report_builder = BoqReportBuilder(self._run_definition, DesignType.CONCEPT.value)
        if self._download:
            boq_model = boq_report_builder.make()
            return ConceptBoqReportDownload(build_config=self._run_definition["build_config"], boq_model=boq_model,
                                            version_tag=boq_report_builder.version_tag,
                                            project_information=self._project_information)
        return boq_report_builder

    def _make_detailed_design_builder(self):
        boq_report_builder = BoqReportBuilder(self._run_definition, DesignType.DETAILED.value)
        if self._download:
            boq_model = boq_report_builder.make()
            return DetailedBoqReportDownloadBuilder(build_config=self._run_definition["build_config"],
                                                    boq_model=boq_model, version_tag=boq_report_builder.version_tag,
                                                    project_information=self._project_information)
        return boq_report_builder
