from unittest.mock import patch, Mock
import pytest
from httpx import ASGITransport, AsyncClient
from api import app


@pytest.fixture
def mock_dc_schedule_section():
    return {
        'dc_headers': ['dc_header'],
        'dc_cables': {
            'test': {
                "bending_radius": 5.5,
                "block_id": "50",
                "buried_length": 10.3,
                "cable_v_drop": 2.7,
                "circuit_percentage_v_drop": 4.6,
                "circuit_v_drop": 8.9,
                "destination": "A",
                "id": "25",
                "junction_box": "J2",
                "length": 30.1,
                "manufacturer": "Company B",
                "model": "Model Y",
                "neg_length": -7.8,
                "no": 4,
                "outside_diameter": 0.9,
                "pos_length": 15.6,
                "power_loss_percentage": 3.2,
                "power_loss_w": 12.5,
                "resistance_90": 1.8,
                "size": 7,
                "string": "D",
                "string_imp": 3,
                "vmp": 10.4
            }
        }
    }


@pytest.fixture
def mock_ac_schedule_section():
    return {
        'ac_headers': ['ac_cables'],
        'ac_cables': {
            'test': {
                "bending_radius": 5.5,
                "block_id": "50",
                "cable_v_drop": 2.7,
                "circuit_percentage_v_drop": 4.6,
                "circuit_v_drop": 8.9,
                "destination": "A",
                "id": "25",
                "junction_box": "J2",
                "length": 30.1,
                "manufacturer": "Company B",
                "model": "Model Y",
                "outside_diameter": 0.9,
                "power_loss_percentage": 3.2,
                "power_loss_w": 12.5,
                "resistance_90": 1.8,
                "size": 7,
            }
        }
    }


@pytest.fixture
def mock_jb_schedule_section():
    return {
        'headers': ['ac_cables'],
        'junction_boxes': {
            'test': {
                'ac_power': 0,
                'block_id': 0,
                'dc_power': 0,
                'input_sources': ['1'],
                'inputs': 0,
                'jb_id': '0',
                'box_type': '0',
                'x': '0',
                'y': '0',
                'z': '0'
            }
        }
    }


@pytest.fixture
async def get_dc_cable_schedule_client(override_dependencies, override_with_correct_company_id_from_project_id,
                                       mock_run_definition_request, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.DcCableScheduleModel") as MockReportModel,
          patch("src.routers.DcCableScheduleReportBuilder") as MockReportWriter,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_model_instance = MockReportModel
        mock_model_instance.make = ''
        MockReportWriter.return_value = ''
        send_report.return_value = {"download_url": "s3-download-url"}

        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def get_ac_cable_schedule_client(override_dependencies, override_with_correct_company_id_from_project_id,
                                       mock_run_definition_request, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.AcCableScheduleModel") as MockReportModel,
          patch("src.routers.AcCableScheduleReportBuilder") as MockReportWriter,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_model_instance = MockReportModel
        mock_model_instance.make = ''
        MockReportWriter.return_value = ''
        send_report.return_value = {"download_url": "s3-download-url"}

        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client


@pytest.fixture
async def get_jb_schedule_client(override_dependencies, override_with_correct_company_id_from_project_id,
                                 mock_run_definition_request, project_mock_data):
    transport = ASGITransport(app)
    with (patch("src.routers.JunctionBoxScheduleModel") as MockReportModel,
          patch("src.routers.JunctionBoxScheduleReportBuilder") as MockReportWriter,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        mock_model_instance = MockReportModel
        mock_model_instance.make = ''
        MockReportWriter.return_value = ''
        send_report.return_value = {"download_url": "s3-download-url"}

        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client
