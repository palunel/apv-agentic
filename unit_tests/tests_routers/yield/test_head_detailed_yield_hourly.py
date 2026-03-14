import pytest
from fastapi import status


class TestHeadDetailedYieldHourly:
    @pytest.mark.asyncio
    async def test_head_detailed_yield_hourly_with_all_claim_without_correct_scope_invalid_scope_returns_403(
            self, head_yield_hourly_client, users_read_all_header):
        response = await head_yield_hourly_client.head(
            "reports/detailed_energy_yield_hourly?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=users_read_all_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_head_detailed_yield_hourly_with_all_claim_returns_200(
            self, head_yield_hourly_client, reports_read_all_header):
        response = await head_yield_hourly_client.head(
            "reports/detailed_energy_yield_hourly?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_all_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_head_detailed_yield_hourly_with_company_claim_with_correct_company_id_returns_200(
            self, head_yield_hourly_client, reports_read_company_header, override_with_correct_company_id_from_project_id):
        response = await head_yield_hourly_client.head(
            "reports/detailed_energy_yield_hourly?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_head_detailed_yield_hourly_with_company_claim_with_incorrect_company_id_returns_403(
            self, head_yield_hourly_client, reports_read_company_header, override_with_incorrect_company_id_from_project_id):
        response = await head_yield_hourly_client.head(
            "reports/detailed_energy_yield_hourly?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_head_detailed_yield_hourly_with_all_claim_and_not_item_exists_returns_404(
            self, head_yield_hourly_client_not_item_exists, reports_read_all_header):
        response = await head_yield_hourly_client_not_item_exists.head(
            "reports/detailed_energy_yield_hourly?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_all_header
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_head_detailed_yield_hourly_with_company_claim_with_correct_company_id_and_not_item_exists_returns_404(
            self, head_yield_hourly_client_not_item_exists, reports_read_company_header, override_with_correct_company_id_from_project_id):
        response = await head_yield_hourly_client_not_item_exists.head(
            "reports/detailed_energy_yield_hourly?project_id=p&run_id=e79f354408aa4f11af38779946f15ce2",
            headers=reports_read_company_header
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
