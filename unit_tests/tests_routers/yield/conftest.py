from unittest.mock import patch, Mock
import pytest
from httpx import ASGITransport, AsyncClient
from api import app


@pytest.fixture
async def get_yield_client(override_dependencies, mock_run_definition_request, yield_results, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.YieldReportModelFactory") as MockYieldReportBuilder,
          patch("src.routers.YieldReportDownload") as MockReportDownload,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_instance = MockYieldReportBuilder.return_value
        mock_instance.make.return_value = ''
        MockReportDownload.return_value = ''
        send_report.return_value = {"download_url": "s3-download-url"}
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def get_yield_hourly_client(override_dependencies, mock_run_definition_request, yield_results, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.YieldHourlyModelFactory") as MockYieldHourlyBuilder,
          patch("src.routers.YieldHourlyDownload") as MockHourlyDownload,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_instance = MockYieldHourlyBuilder.return_value
        mock_instance.make.return_value = ''
        MockHourlyDownload.return_value = ''
        send_report.return_value = {"download_url": "s3-download-url"}
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def head_yield_hourly_client(override_dependencies):
    transport = ASGITransport(app)
    with (patch("src.routers.client", new_callable=Mock()) as s3_client,
          patch("src.routers.item_exists", new_callable=Mock()) as item_exists):
        s3_client.return_value = ''
        item_exists.return_value = True
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def head_yield_hourly_client_not_item_exists(override_dependencies):
    transport = ASGITransport(app)
    with (patch("src.routers.client", new_callable=Mock()) as s3_client,
          patch("src.routers.item_exists", new_callable=Mock()) as item_exists):
        s3_client.return_value = ''
        item_exists.return_value = False
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client
