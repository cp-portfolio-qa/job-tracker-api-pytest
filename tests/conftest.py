import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()


@pytest.fixture(scope="session")
def base_url() -> str:
    url = os.getenv("BASE_URL", "http://localhost:3000")
    return url.rstrip("/")


@pytest.fixture(scope="session")
def api_session():
    session = requests.Session()
    session.headers.update({"Accept": "application/json"})
    yield session
    session.close()


@pytest.fixture(scope="session")
def authenticated_session(base_url: str):
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")

    if not username or not password:
        pytest.fail("ADMIN_USERNAME and ADMIN_PASSWORD must be set in .env")

    session = requests.Session()
    session.headers.update({"Accept": "application/json"})

    response = session.post(
        f"{base_url}/api/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200, (
        f"Authentication fixture failed ({response.status_code}): {response.text}"
    )

    # Support both JWT Bearer Token and cookie-based session authentication
    body = response.json()
    token = body.get("token") or body.get("accessToken")
    if token:
        session.headers.update({"Authorization": f"Bearer {token}"})

    yield session
    session.close()


@pytest.fixture(scope="function")
def created_company(authenticated_session, base_url: str):
    payload = {
        "name": "Acme QA Corp",
    }
    create_response = authenticated_session.post(
        f"{base_url}/api/companies", json=payload
    )
    assert create_response.status_code in (200, 201), (
        f"Setup failed creating company ({create_response.status_code}): {create_response.text}"
    )

    company = create_response.json()
    company_id = company.get("id")
    assert company_id is not None, f"Created company response missing 'id': {company}"

    yield company

    # Teardown: Remove the temporary company after the test completes
    delete_response = authenticated_session.delete(
        f"{base_url}/api/companies/{company_id}"
    )
    assert delete_response.status_code in (200, 204, 404)


@pytest.fixture(scope="function")
def created_application(authenticated_session, base_url: str, created_company):
    payload = {
        "company_id": created_company["id"],
        "job_title": "QA Automation Engineer",
    }
    create_response = authenticated_session.post(
        f"{base_url}/api/applications", json=payload
    )
    assert create_response.status_code in (200, 201), (
        f"Setup failed creating application ({create_response.status_code}): {create_response.text}"
    )

    application = create_response.json()
    app_id = application.get("id")
    assert app_id is not None, f"Created application response missing 'id': {application}"

    # Yield the newly created application dictionary to the test
    yield application

    # Teardown: Always runs after the test finishes (even if assertions fail)
    # Accept 404 in case the test itself deleted the record
    delete_response = authenticated_session.delete(
        f"{base_url}/api/applications/{app_id}"
    )
    assert delete_response.status_code in (200, 204, 404)