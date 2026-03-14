from unittest.mock import patch, Mock

import pytest
from httpx import ASGITransport, AsyncClient

from api import app


@pytest.fixture
def mock_design_summary_output():
    return {
        'block_tags': {},
        'block_values': {},
        'electrical_details': {},
        'equipment_details': [],
        'routing_config': [],
        'site_config': []
    }


@pytest.fixture
async def get_design_summary_correct_company_id_client(override_dependencies,
                                                       override_with_correct_company_id_from_project_id,
                                                       mock_run_definition_request, mock_design_summary_output, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.DesignSummaryReportBuilder") as MockDesignSummaryBuilder,
          patch("src.routers.DesignSummaryDownload") as MockDesignSummaryDownload,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_streaming_report", new_callable=Mock()) as send_streaming_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_builder_instance = MockDesignSummaryBuilder
        mock_builder_instance._facility_model = {}
        mock_builder_instance.make = ''
        MockDesignSummaryDownload.return_value = ''
        send_streaming_report.return_value = {"download_url": "s3-download-url"}
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def get_design_summary_incorrect_company_id_client(override_dependencies,
                                                         override_with_incorrect_company_id_from_project_id,
                                                         mock_run_definition_request, mock_design_summary_output, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.DesignSummaryReportBuilder") as MockDesignSummaryBuilder,
          patch("src.routers.DesignSummaryDownload") as MockDesignSummaryDownload,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_streaming_report", new_callable=Mock()) as send_streaming_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_builder_instance = MockDesignSummaryBuilder
        mock_builder_instance._facility_model = {}
        mock_builder_instance.make = ''
        MockDesignSummaryDownload.return_value = ''
        send_streaming_report.return_value = "send_report"
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client
