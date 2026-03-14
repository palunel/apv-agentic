from typing import Annotated

from autopv_auth.authentication import authentication
from autopv_auth.authorisation import authorisation, Grants, Access
from autopv_logger.errors.errors import AutopvError
from autopv_reports.models import PreSignedURLResponse
from boto3 import client
from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import Response, FileResponse

from src.boq_report.boq_report_builder_factory import BoqReportBuilderFactory
from src.constants import EnergyYield, DesignType, Architecture, EnergyYieldHourly
from src.design_summary_report.design_summary_download import DesignSummaryDownload
from src.design_summary_report.design_summary_report_builder import DesignSummaryReportBuilder
from src.drawings.general_arrangement.factories import GaReportFactory
from src.gis_report.gis_schedule_builder import GisScheduleBuilder
from src.models import PvSystQueryParams, HeadQueryParams, LayoutQueryParams, LayoutOffsetQueryParams
from src.pvsyst.collada_builder import ColladaBuilder
from src.pvsyst.definition_adapters import adapt_definition
from src.schedule_reports.ac_cable_schedule_model import AcCableScheduleModel
from src.schedule_reports.dc_cable_schedule_model import DcCableScheduleModel
from src.schedule_reports.junction_box_schedule_model import JunctionBoxScheduleModel
from src.schedule_reports.schedule_builders.ac_cable_schedule_report_builder import AcCableScheduleReportBuilder
from src.schedule_reports.schedule_builders.dc_cable_schedule_report_builder import DcCableScheduleReportBuilder
from src.schedule_reports.schedule_builders.junction_box_schedule_report_builder import JunctionBoxScheduleReportBuilder
from src.error_handler import handle_exception
from src.file_manager import send_report, send_streaming_report, get_report_file_name, report_names
from src.projects_client import get_run_definition, get_company_id_from_project_id, get_user_token, get_project
from src.storage import get_layout, item_exists, REGION
from src.yield_report.yield_hourly_download import YieldHourlyDownload
from src.yield_report.yield_hourly_model_factory import YieldHourlyModelFactory
from src.yield_report.yield_report_download import YieldReportDownload
from src.yield_report.yield_report_model_factory import YieldReportModelFactory

SCOPE = 'reports:reports'

reports_router = APIRouter(prefix="/reports", tags=["Reports"], dependencies=[Depends(authentication)])


def get_head_query_params(query_params: HeadQueryParams = Depends()):
    return query_params


def get_download_query_params(query_params: LayoutQueryParams = Depends()):
    return query_params


def get_download_offset_query_params(query_params: LayoutOffsetQueryParams = Depends()):
    return query_params


def get_pvsyst_query_params(query_params: PvSystQueryParams = Depends()):
    return query_params


head_query_params = Annotated[HeadQueryParams, Depends(get_head_query_params)]
download_query_params = Annotated[LayoutQueryParams, Depends(get_download_query_params)]
download_offset_query_params = Annotated[LayoutOffsetQueryParams, Depends(get_download_offset_query_params)]
pvsyst_query_params = Annotated[PvSystQueryParams, Depends(get_pvsyst_query_params)]


@reports_router.get("/boq", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def create_boq_report(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        project_information = get_project(query_params.project_id, user_token)
        report_builder = BoqReportBuilderFactory(run_definition, query_params.download, DesignType.DETAILED.value,
                                                 project_information=project_information).make()
        if query_params.download:
            filename = get_report_file_name(project_information, run_definition, report_names.boq.name,
                                            report_names.boq.extension)
            return send_streaming_report(report_builder, filename, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Detailed BoQ cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/concept_boq", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def create_concept_boq_report(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        project_information = get_project(query_params.project_id, user_token)
        report_builder = BoqReportBuilderFactory(run_definition, query_params.download, DesignType.CONCEPT.value,
                                                 project_information=project_information).make()
        if query_params.download:
            filename = get_report_file_name(project_information, run_definition, report_names.concept_boq.name,
                                            report_names.concept_boq.extension)
            return send_streaming_report(report_builder, filename, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Concept BoQ cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/dxf_report", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def create_dxf_report(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    return await generate_dxf_report(query_params, user_token, DesignType.DETAILED.value)


@reports_router.get("/auto_layout_report", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def create_concept_dxf_report(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    return await generate_dxf_report(query_params, user_token, DesignType.CONCEPT.value)


async def generate_dxf_report(query_params: LayoutQueryParams, user_token: str, run_type: str):
    try:
        fmt = 'pdf' if query_params.pdf else 'dxf'
        ga_reports = {
            'pdf': {
                DesignType.CONCEPT.value: report_names.ga_concept_drawing_pdf,
                DesignType.DETAILED.value: report_names.ga_detailed_drawing_pdf,
            },
            'dxf': {
                DesignType.CONCEPT.value: report_names.ga_concept_drawing_dxf,
                DesignType.DETAILED.value: report_names.ga_detailed_drawing_dxf
            }
        }
        include_image = query_params.image if query_params.pdf else False
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        project_information = get_project(query_params.project_id, user_token)
        dxf_report_builder = GaReportFactory(
            run_definition, project_information.model_dump(), run_type, pdf=query_params.pdf,
            include_image=include_image
        ).make()
        file_name = get_report_file_name(
            project_information, run_definition, ga_reports[fmt][run_type].name, ga_reports[fmt][run_type].extension
        )
        return send_report(dxf_report_builder, file_name, query_params.run_id)
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/accableschedule", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_ac_cable_schedule(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        project_information = get_project(query_params.project_id, user_token)
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        if run_definition.get('build_config', {}).get('site', {}).get('architecture') == Architecture.DCDC.value:
            return Response(status_code=status.HTTP_400_BAD_REQUEST,
                            content='The AC Cable Schedule is not available for Central Inverter Architecture.')
        schedule_model = AcCableScheduleModel(run_definition).make()
        if query_params.download:
            schedule_writer = AcCableScheduleReportBuilder(run_definition, schedule_model)
            file_name = get_report_file_name(project_information, run_definition, report_names.ac_cable_schedule.name,
                                             report_names.ac_cable_schedule.extension)
            return send_report(schedule_writer, file_name, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The AC Cable Schedule cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/dccableschedule", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_dc_cable_schedule(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        project_information = get_project(query_params.project_id, user_token)
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        schedule_model = DcCableScheduleModel(run_definition).make()
        if query_params.download:
            schedule_writer = DcCableScheduleReportBuilder(run_definition, schedule_model)
            file_name = get_report_file_name(project_information, run_definition, report_names.dc_cable_schedule.name,
                                             report_names.dc_cable_schedule.extension)
            return send_report(schedule_writer, file_name, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The DC Cable Schedule cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/jbschedule", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_jb_schedule(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        project_information = get_project(query_params.project_id, user_token)
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        schedule_model = JunctionBoxScheduleModel(run_definition).make()
        if query_params.download:
            schedule_writer = JunctionBoxScheduleReportBuilder(run_definition, schedule_model)
            file_name = get_report_file_name(project_information, run_definition, report_names.jb_schedule.name,
                                             report_names.jb_schedule.extension)
            return send_report(schedule_writer, file_name, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Junction Box Schedule cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/gis_schedule", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_gis_schedule(
        request: Request,
        query_params: download_offset_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        project_information = get_project(query_params.project_id, user_token)
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)

        file_name = get_report_file_name(project_information, run_definition, report_names.wkt_schedule.name,
                                         report_names.wkt_schedule.extension)
        gis_schedule = GisScheduleBuilder(run_definition, query_params.with_offset).make(file_name)
        return send_report(gis_schedule, file_name, query_params.run_id)
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/design_summary", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_design_summary(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        design_summary_model = DesignSummaryReportBuilder(run_definition).make()
        project_information = get_project(query_params.project_id, user_token)
        if query_params.download:
            buffer = DesignSummaryDownload(run_definition["build_config"], design_summary_model,
                                           run_definition.get('tag', ''), project_information)
            file_name = get_report_file_name(project_information, run_definition, report_names.design_summary.name,
                                             report_names.design_summary.extension)
            return send_streaming_report(buffer, file_name, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Design Summary cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/concept_energy_yield", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_concept_yield(request: Request, query_params: download_query_params, user_token=Depends(get_user_token),
                            company_id=Depends(get_company_id_from_project_id)):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        yield_model = YieldReportModelFactory(run_definition, EnergyYield.CONCEPT.value).make()
        project_information = get_project(query_params.project_id, user_token)

        if query_params.download:
            filename = get_report_file_name(project_information, run_definition, report_names.concept_yield.name,
                                            report_names.concept_yield.extension)
            yield_writer = YieldReportDownload(yield_model, run_definition, DesignType.CONCEPT.value,
                                               project_information)
            return send_report(yield_writer, filename, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Concept Energy Yield Report cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/detailed_energy_yield", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_detailed_yield(
        request: Request,
        query_params: download_query_params,
        user_token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        yield_model = YieldReportModelFactory(run_definition, EnergyYield.DETAILED.value).make()
        project_information = get_project(query_params.project_id, user_token)
        if query_params.download:
            filename = get_report_file_name(project_information, run_definition, report_names.detailed_yield.name,
                                            report_names.detailed_yield.extension)
            yield_writer = YieldReportDownload(yield_model, run_definition, DesignType.DETAILED.value,
                                               project_information)
            return send_report(yield_writer, filename, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Detailed Energy Yield Report cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/concept_energy_yield_hourly", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_concept_yield_hourly(request: Request, query_params: download_query_params,
                                   user_token=Depends(get_user_token),
                                   company_id=Depends(get_company_id_from_project_id)):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        project_definition = get_project(query_params.project_id, user_token)
        yield_hourly_model = YieldHourlyModelFactory(run_definition, project_definition,
                                                     EnergyYieldHourly.CONCEPT.value).make()
        if query_params.download:
            filename = get_report_file_name(project_definition, run_definition, report_names.concept_yield_hourly.name,
                                            report_names.concept_yield_hourly.extension)
            yield_hourly_writer = YieldHourlyDownload(yield_hourly_model)
            return send_report(yield_hourly_writer, filename, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Concept Energy Yield Hourly Report cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get("/detailed_energy_yield_hourly", response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_detailed_yield_hourly(request: Request, query_params: download_query_params,
                                    user_token=Depends(get_user_token),
                                    company_id=Depends(get_company_id_from_project_id)):
    try:
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, user_token)
        project_definition = get_project(query_params.project_id, user_token)
        yield_hourly_model = YieldHourlyModelFactory(run_definition, project_definition,
                                                     EnergyYieldHourly.DETAILED.value).make()
        if query_params.download:
            filename = get_report_file_name(project_definition, run_definition, report_names.detailed_yield_hourly.name,
                                            report_names.detailed_yield_hourly.extension)
            yield_hourly_writer = YieldHourlyDownload(yield_hourly_model)
            return send_report(yield_hourly_writer, filename, query_params.run_id)
        return Response(status_code=status.HTTP_501_NOT_IMPLEMENTED,
                        content='The Detailed Energy Yield Hourly Report cannot be viewed, only downloaded.')
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.head("/concept_energy_yield_hourly")
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def has_concept_yield_hourly(request: Request, query_params: head_query_params,
                                   user_token=Depends(get_user_token),
                                   company_id=Depends(get_company_id_from_project_id)):
    try:
        s3_client = client('s3', region_name=REGION)
        has_hourly_yield = item_exists(query_params.run_id, EnergyYieldHourly.CONCEPT.value, s3_client)
        if has_hourly_yield:
            return Response(status_code=status.HTTP_200_OK)
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.head("/detailed_energy_yield_hourly")
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def has_detailed_yield_hourly(request: Request, query_params: head_query_params,
                                    user_token=Depends(get_user_token),
                                    company_id=Depends(get_company_id_from_project_id)):
    try:
        s3_client = client('s3', region_name=REGION)
        has_hourly_yield = item_exists(query_params.run_id, EnergyYieldHourly.DETAILED.value, s3_client)
        if has_hourly_yield:
            return Response(status_code=status.HTTP_200_OK)
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)


@reports_router.get(path='/pvsyst', response_model=PreSignedURLResponse)
@authorisation(scope=SCOPE, access=Access.READ, grants=[Grants.ALL, Grants.COMPANY])
async def get_pvsyst_export(
        request: Request,
        query_params: pvsyst_query_params,
        token=Depends(get_user_token),
        company_id=Depends(get_company_id_from_project_id)
) -> FileResponse:
    try:
        project_information = get_project(query_params.project_id, token)
        run_definition = get_run_definition(query_params.run_id, query_params.project_id, token)
        layout, version_tag = get_layout(query_params.run_id)
        definition = adapt_definition(run_definition, layout)

        file_name = get_report_file_name(project_information, run_definition, report_names.pvsyst_export.name,
                                         report_names.pvsyst_export.extension)
        builder = ColladaBuilder(definition=definition, unit=query_params.unit, version_tag=version_tag,
                                 force_width=query_params.force_width)
        return send_report(builder, file_name, query_params.run_id)

    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=query_params.run_id,
                         status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=query_params.run_id, status=status.HTTP_400_BAD_REQUEST)
