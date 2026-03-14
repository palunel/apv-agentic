import pytest
from fastapi import status

class TestGetDesignSummary:
    @pytest.mark.asyncio
    async def test_get_design_summary_with_all_claim_without_correct_scope_invalid_scope_returns_403(
            self, get_design_summary_correct_company_id_client,
            users_read_all_header
    ):
        response = await get_design_summary_correct_company_id_client.get(
            "reports/design_summary?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2&download=true",
            headers=users_read_all_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json()['detail'] == "Insufficient scope"

    @pytest.mark.asyncio
    async def test_get_design_summary_with_all_claim_returns_200(
            self, get_design_summary_correct_company_id_client,
            reports_read_all_header
    ):
        response = await get_design_summary_correct_company_id_client.get(
            "reports/design_summary?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2&download=true",
            headers=reports_read_all_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_design_summary_with_company_claim_with_correct_company_id_returns_200(
            self, get_design_summary_correct_company_id_client,
            reports_read_company_header
    ):
        response = await get_design_summary_correct_company_id_client.get(
            "reports/design_summary?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2&download=true",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_design_summary_with_company_claim_with_incorrect_company_id_returns_403(
            self, get_design_summary_incorrect_company_id_client,
            reports_read_company_header
    ):
        response = await get_design_summary_incorrect_company_id_client.get(
            "reports/design_summary?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2&download=true",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json()['detail'] == "Invalid claims"

    @pytest.mark.asyncio
    async def test_get_design_summary_with_company_claim_with_download_false_returns_501(
            self, get_design_summary_correct_company_id_client,
            reports_read_company_header
    ):
        response = await get_design_summary_correct_company_id_client.get(
            "reports/design_summary?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2&download=false",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_501_NOT_IMPLEMENTED