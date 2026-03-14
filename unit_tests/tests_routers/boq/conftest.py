from unittest.mock import patch, Mock

import pytest
from httpx import ASGITransport, AsyncClient

from api import app


@pytest.fixture
def mock_boq_section():
    return {
        'project_id': '456',
        'tag': 'test',
        'iteration_description': 'test',
        'build_config': {},
        'build_catalogue': {},
        'yield_config': {}
    }


@pytest.fixture
async def get_boq_report_correct_company_id_client(override_dependencies,
                                                   override_with_correct_company_id_from_project_id,
                                                   mock_run_definition_request, mock_report_builder, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.BoqReportBuilderFactory") as MockReportBuilderFactory,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_streaming_report", new_callable=Mock()) as send_streaming_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_instance = MockReportBuilderFactory
        mock_instance.make.return_value = mock_report_builder
        mock_report_builder.make.return_value = ''
        send_streaming_report.return_value = {"download_url": "s3-download-url"}

        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def get_boq_report_incorrect_company_id_client(override_dependencies,
                                                     override_with_incorrect_company_id_from_project_id,
                                                     mock_run_definition_request, mock_report_builder, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.BoqReportBuilderFactory") as MockReportBuilderFactory,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_streaming_report", new_callable=Mock()) as send_streaming_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_instance = MockReportBuilderFactory
        mock_instance.make.return_value = mock_report_builder
        mock_report_builder.make.return_value = ''
        send_streaming_report.return_value = "send_report"

        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client
