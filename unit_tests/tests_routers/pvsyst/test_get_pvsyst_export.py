import pytest
from fastapi import status


class TestGetPvsystExport:

    @pytest.mark.asyncio
    async def test_get_pvsyst_export_when_called_no_credentials_returns_401(self, get_pvsyst_client,
                                                                              users_read_all_header):
        response = await get_pvsyst_client.get(
            "reports/pvsyst?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers={}
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_pvsyst_export_when_called_users_read_all_returns_403(self, get_pvsyst_client,
                                                                              users_read_all_header):
        response = await get_pvsyst_client.get(
            "reports/pvsyst?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=users_read_all_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json()['detail'] == 'Insufficient scope'

    @pytest.mark.asyncio
    async def test_get_pvsyst_export_when_called_all_read_all_returns_success(
            self, get_pvsyst_client, reports_read_all_header
    ):
        response = await get_pvsyst_client.get(
            "reports/pvsyst?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_all_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_pvsyst_export_when_called_company_read_all_returns_success(
            self, get_pvsyst_client, reports_read_company_header
    ):
        response = await get_pvsyst_client.get(
            "reports/pvsyst?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_200_OK
