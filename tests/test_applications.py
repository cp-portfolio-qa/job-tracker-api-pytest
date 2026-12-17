from clients.applications_client import ApplicationsClient
from schemas.application_schema import APPLICATION_SCHEMA
from schemas.validator import validate_schema


import pytest
pytestmark = pytest.mark.regression


def test_create_application_returns_201(
    applications_client: ApplicationsClient, created_company
):
    payload = {
        "company_id": created_company["id"],
        "job_title": "Junior QA Analyst",
    }
    response = applications_client.create_application(payload)

    assert response.status_code in (200, 201), (
        f"Expected 200 or 201, got ({response.status_code}): {response.text}"
    )
    body = response.json()
    validate_schema(body, APPLICATION_SCHEMA)
    assert body["company_id"] == payload["company_id"]
    assert body["job_title"] == payload["job_title"]

    # Manual cleanup since this test directly exercises the POST endpoint
    cleanup = applications_client.delete_application(body["id"])
    assert cleanup.status_code in (200, 204)


def test_get_application_by_id_returns_200(
    applications_client: ApplicationsClient, created_application
):
    app_id = created_application["id"]
    response = applications_client.get_application(app_id)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, APPLICATION_SCHEMA)
    assert body["id"] == app_id
    assert body["company_id"] == created_application["company_id"]


def test_update_application_returns_200(
    applications_client: ApplicationsClient, created_application
):
    app_id = created_application["id"]
    updated_payload = {
        "company_id": created_application["company_id"],
        "job_title": "Senior QA Automation Engineer",
        "current_status": "Interview",
    }
    response = applications_client.update_application(app_id, updated_payload)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, APPLICATION_SCHEMA)
    assert body["job_title"] == updated_payload["job_title"]
    assert body["current_status"] == "Interview"

    # Confirm the update persisted in SQLite
    get_response = applications_client.get_application(app_id)
    assert get_response.status_code == 200
    persisted = get_response.json()
    validate_schema(persisted, APPLICATION_SCHEMA)
    assert persisted["job_title"] == updated_payload["job_title"]
    assert persisted["current_status"] == "Interview"


def test_delete_application_removes_record(
    applications_client: ApplicationsClient, created_application
):
    app_id = created_application["id"]
    delete_response = applications_client.delete_application(app_id)
    assert delete_response.status_code in (200, 204)

    # Verify the record no longer exists in SQLite
    get_response = applications_client.get_application(app_id)
    assert get_response.status_code == 404