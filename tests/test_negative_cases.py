from typing import Any
import pytest

from clients.applications_client import ApplicationsClient
from clients.companies_client import CompaniesClient

pytestmark = pytest.mark.regression


@pytest.mark.parametrize(
    "invalid_payload",
    [
        pytest.param({}, id="missing_name"),
        pytest.param({"name": None}, id="null_name"),
        pytest.param({"name": ""}, id="empty_string_name"),
        pytest.param({"name": "   "}, id="whitespace_only_name"),
        pytest.param({"name": 12345}, id="numeric_name"),
    ],
)
def test_create_company_with_invalid_name_returns_400(
    companies_client: CompaniesClient, invalid_payload: dict[str, Any]
):
    """Equivalence Partitioning: invalid company names must return 400 Bad Request."""
    response = companies_client.create_company(invalid_payload)

    assert response.status_code == 400
    body = response.json()
    assert "error" in body and len(body["error"]) > 0


def test_create_duplicate_company_returns_409(
    companies_client: CompaniesClient, created_company: dict[str, Any]
):
    """Business Rule: duplicate company names must be rejected with 409 Conflict."""
    duplicate_payload = {
        "name": created_company["name"],
        "industry": "Duplicate Industry",
    }
    response = companies_client.create_company(duplicate_payload)

    assert response.status_code == 409
    body = response.json()
    assert "already exists" in body["error"].lower()


def test_delete_company_with_existing_applications_returns_409(
    companies_client: CompaniesClient,
    created_company: dict[str, Any],
    created_application: dict[str, Any],
):
    """Referential Integrity: deleting a company with linked applications returns 409."""
    assert created_application["company_id"] == created_company["id"]

    response = companies_client.delete_company(created_company["id"])

    assert response.status_code == 409
    body = response.json()
    assert "existing applications" in body["error"].lower()


@pytest.mark.parametrize(
    "field_overrides",
    [
        pytest.param({"job_title": None}, id="missing_job_title"),
        pytest.param({"job_title": "   "}, id="blank_job_title"),
        pytest.param({"work_mode": "Spaceship"}, id="invalid_work_mode"),
        pytest.param({"score": -1}, id="score_below_lower_bound"),
        pytest.param({"score": 101}, id="score_above_upper_bound"),
        pytest.param({"current_status": "UnknownStage"}, id="invalid_status"),
        pytest.param({"company_id": 999999}, id="nonexistent_company_id"),
    ],
)
def test_create_application_with_invalid_payload_returns_400(
    applications_client: ApplicationsClient,
    created_company: dict[str, Any],
    field_overrides: dict[str, Any],
):
    """Equivalence Partitioning & BVA: invalid application fields must return 400."""
    payload: dict[str, Any] = {
        "company_id": created_company["id"],
        "job_title": "QA Engineer",
    }
    payload.update(field_overrides)

    response = applications_client.create_application(payload)

    assert response.status_code == 400
    body = response.json()
    assert "error" in body and len(body["error"]) > 0


@pytest.mark.parametrize(
    "invalid_id",
    [
        pytest.param(0, id="zero_id_boundary"),
        pytest.param(-1, id="negative_id_boundary"),
    ],
)
def test_get_application_with_boundary_invalid_ids_returns_400(
    applications_client: ApplicationsClient, invalid_id: int
):
    """Boundary Value Analysis: IDs below minimum valid positive integer (1) return 400."""
    response = applications_client.get_application(invalid_id)

    assert response.status_code == 400
    body = response.json()
    assert "invalid application id" in body["error"].lower()


def test_nonexistent_application_operations_return_404(
    applications_client: ApplicationsClient, created_company: dict[str, Any]
):
    """Resource Not Found: GET, PUT, and DELETE on unknown ID 999999 must return 404."""
    nonexistent_id = 999999

    get_res = applications_client.get_application(nonexistent_id)
    assert get_res.status_code == 404
    assert "not found" in get_res.json()["error"].lower()

    put_res = applications_client.update_application(
        nonexistent_id,
        {"company_id": created_company["id"], "job_title": "Ghost Role"},
    )
    assert put_res.status_code == 404
    assert "not found" in put_res.json()["error"].lower()

    del_res = applications_client.delete_application(nonexistent_id)
    assert del_res.status_code == 404
    assert "not found" in del_res.json()["error"].lower()