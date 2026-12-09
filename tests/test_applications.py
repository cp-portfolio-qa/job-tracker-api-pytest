def test_create_application_returns_201(
    authenticated_session, base_url, created_company
):
    payload = {
        "company_id": created_company["id"],
        "job_title": "Junior QA Analyst",
    }
    response = authenticated_session.post(f"{base_url}/api/applications", json=payload)

    assert response.status_code in (200, 201), (
        f"Expected 200 or 201, got ({response.status_code}): {response.text}"
    )
    body = response.json()
    assert body["company_id"] == payload["company_id"]
    assert body["job_title"] == payload["job_title"]
    assert "id" in body

    # Manual cleanup since this test directly exercises the POST endpoint
    cleanup = authenticated_session.delete(f"{base_url}/api/applications/{body['id']}")
    assert cleanup.status_code in (200, 204)


def test_get_application_by_id_returns_200(
    authenticated_session, base_url, created_application
):
    app_id = created_application["id"]
    response = authenticated_session.get(f"{base_url}/api/applications/{app_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == app_id
    assert body["company_id"] == created_application["company_id"]


def test_update_application_returns_200(
    authenticated_session, base_url, created_application
):
    app_id = created_application["id"]
    updated_payload = {
        "company_id": created_application["company_id"],
        "job_title": "Senior QA Automation Engineer",
        "current_status": "Interview",
    }
    response = authenticated_session.put(
        f"{base_url}/api/applications/{app_id}", json=updated_payload
    )

    assert response.status_code == 200
    body = response.json()
    assert body["job_title"] == updated_payload["job_title"]
    assert body["current_status"] == "Interview"

    # Confirm the update persisted in SQLite
    get_response = authenticated_session.get(f"{base_url}/api/applications/{app_id}")
    assert get_response.status_code == 200
    persisted = get_response.json()
    assert persisted["job_title"] == updated_payload["job_title"]
    assert persisted["current_status"] == "Interview"


def test_delete_application_removes_record(
    authenticated_session, base_url, created_application
):
    app_id = created_application["id"]
    delete_response = authenticated_session.delete(
        f"{base_url}/api/applications/{app_id}"
    )
    assert delete_response.status_code in (200, 204)

    # Verify the record no longer exists in SQLite
    get_response = authenticated_session.get(f"{base_url}/api/applications/{app_id}")
    assert get_response.status_code == 404