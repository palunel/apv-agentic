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
async def get_dxf_correct_company_id_client(override_dependencies, override_with_correct_company_id_from_project_id,
                                            mock_run_definition_request, mock_report_builder, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.GaReportFactory") as MockDxfReportBuilderFactory,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        mock_instance = MockDxfReportBuilderFactory.return_value
        mock_instance.make.return_value = mock_report_builder
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        send_report.return_value = {"download_url": "s3-download-url"}
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def get_dxf_incorrect_company_id_client(override_dependencies, override_with_incorrect_company_id_from_project_id,
                                              mock_run_definition_request, mock_report_builder):
    transport = ASGITransport(app)
    with (patch("src.routers.GaReportFactory") as MockDxfReportBuilderFactory,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition):
        mock_instance = MockDxfReportBuilderFactory.return_value
        mock_instance.make.return_value = mock_report_builder
        get_run_definition.return_value = mock_run_definition_request
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client
