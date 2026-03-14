import pytest
from fastapi import status

class TestGetAutoLayout:
    @pytest.mark.asyncio
    async def test_get_auto_layout_with_all_claim_without_correct_scope_invalid_scope_returns_403(
            self, get_dxf_correct_company_id_client,
            users_read_all_header
    ):
        response = await get_dxf_correct_company_id_client.get(
            "reports/auto_layout_report?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=users_read_all_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json()['detail'] == "Insufficient scope"

    @pytest.mark.asyncio
    async def test_get_auto_layout_with_all_claim_returns_200(
            self, get_dxf_correct_company_id_client,
            reports_read_all_header
    ):
        response = await get_dxf_correct_company_id_client.get(
            "reports/auto_layout_report?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_all_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_auto_layout_with_company_claim_with_correct_company_id_returns_200(
            self, get_dxf_correct_company_id_client,
            reports_read_company_header
    ):
        response = await get_dxf_correct_company_id_client.get(
            "reports/auto_layout_report?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_auto_layout_with_company_claim_with_incorrect_company_id_returns_403(
            self, get_dxf_incorrect_company_id_client,
            reports_read_company_header
    ):
        response = await get_dxf_incorrect_company_id_client.get(
            "reports/auto_layout_report?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json()['detail'] == "Invalid claims"
