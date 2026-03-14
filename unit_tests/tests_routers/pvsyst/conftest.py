from unittest.mock import patch, Mock

import pytest
from httpx import ASGITransport, AsyncClient

from api import app


@pytest.fixture()
def definition():
    return {
        'build_catalogue': {
            'tracker':
                {'id': 20,
                 'model': 'generic', 'module_gap': 0.02,
                 'module_layout': '1P', 'modules_in_series': 25, 'motor_gap': 0.5,
                 'name': '100mtracker Single-Row 1P 3S-25M', 'no_of_tables': 1,
                 'number_of_strings': 3,
                 'piles': {'drive': 10, 'non_drive': 9},
                 'pv_module': {'alpha_isc': 0.04, 'alpha_pmax': -0.34, 'alpha_voc': -0.25,
                               'bifaciality_factor': 0.7,
                               'cable': 4, 'company_id': None, 'currency': 'USD',
                               'data_sheet': 'https://d11gctj5q8dkd4.cloudfront.net/modules/Module_Risen_RSM132-8-BMDG-640W-665W.pdf',
                               'efficiency': 0.208,
                               'equipment_name': 'Risen RSM132-8-645BMDG-645', 'fuse_max': 35,
                               'height': 0.035, 'i_mp': 17.12, 'i_sc': 18.13, 'id': 50,
                               'length': 2.348,
                               'manufacturer': 'Risen', 'model': 'RSM132-8-645BMDG-645',
                               'modules_per_container': 558,
                               'power_peak': 645, 'power_tolerance_percentage': 0.03,
                               'power_tolerance_watts': None,
                               'rate': 0, 'tag': 'module', 'technology': 'Mono', 'v_mp': 37.69,
                               'v_oc': 45.29,
                               'volt_imp': 645.2528, 'weight': 41, 'width': 1.303},
                 'tracker_length': 99.68499999999999,
                 'type': 'Single-Row', 'user_tag': 'tracker', 'wiring_config': 'Daisy-Chain'}
        }
    }


@pytest.fixture
async def get_pvsyst_client(
        override_dependencies, mock_run_definition_request, mock_report_builder,
        override_with_correct_company_id_from_project_id, definition, project_mock_data
):
    transport = ASGITransport(app)
    with (patch("src.routers.ColladaBuilder") as MockColladaReportBuilder,
          patch("src.routers.get_run_definition", new_callable=Mock()) as get_run_definition,
          patch("src.routers.get_project", new_callable=Mock()) as get_project,
          patch("src.routers.get_layout", new_callable=Mock()) as get_layout,
          patch("src.routers.adapt_definition", new_callable=Mock()) as adapt_definition,
          patch("src.routers.send_report", new_callable=Mock()) as send_report):
        mock_instance = MockColladaReportBuilder.return_value
        mock_instance.make.return_value = mock_report_builder
        get_run_definition.return_value = mock_run_definition_request
        get_project.return_value = project_mock_data
        get_layout.return_value = {}, ''
        adapt_definition.return_value = {}
        mock_report_builder.make.return_value = Mock()
        send_report.return_value = {"download_url": "s3-download-url"}
        async with AsyncClient(transport=transport, base_url='http://testserver') as client:
            yield client
