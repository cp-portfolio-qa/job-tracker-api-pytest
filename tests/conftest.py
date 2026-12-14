import os
import uuid
import pytest
import requests
from dotenv import load_dotenv

from clients.admin_client import AdminClient
from clients.applications_client import ApplicationsClient
from clients.auth_client import AuthClient
from clients.companies_client import CompaniesClient
from clients.contacts_client import ContactsClient
from clients.documents_client import DocumentsClient
from clients.job_categories_client import JobCategoriesClient
from clients.settings_client import SettingsClient
from clients.stages_client import StagesClient
from clients.stats_client import StatsClient

load_dotenv()


@pytest.fixture(scope="session")
def base_url() -> str:
    url = os.getenv("BASE_URL")
    assert url, "BASE_URL environment variable is not set"
    return url.rstrip("/")


@pytest.fixture(scope="session")
def admin_credentials() -> dict[str, str]:
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")
    assert username and password, "Admin credentials must be set in .env"
    return {"username": username, "password": password}


@pytest.fixture(scope="session")
def api_session():
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    yield session
    session.close()


@pytest.fixture(scope="session")
def public_auth_client(api_session, base_url: str) -> AuthClient:
    return AuthClient(api_session, base_url)


@pytest.fixture(scope="session")
def authenticated_session(public_auth_client: AuthClient, admin_credentials: dict[str, str]):
    response = public_auth_client.login(
        username=admin_credentials["username"],
        password=admin_credentials["password"],
    )
    assert response.status_code == 200, (
        f"Authentication setup failed ({response.status_code}): {response.text}"
    )
    token = response.json().get("token")
    assert token, "JWT token missing from login response"

    auth_session = requests.Session()
    auth_session.headers.update(
        {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        }
    )
    yield auth_session
    auth_session.close()


@pytest.fixture(scope="session")
def auth_client(authenticated_session, base_url: str) -> AuthClient:
    return AuthClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def admin_client(authenticated_session, base_url: str) -> AdminClient:
    return AdminClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def companies_client(authenticated_session, base_url: str) -> CompaniesClient:
    return CompaniesClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def job_categories_client(authenticated_session, base_url: str) -> JobCategoriesClient:
    return JobCategoriesClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def applications_client(authenticated_session, base_url: str) -> ApplicationsClient:
    return ApplicationsClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def stages_client(authenticated_session, base_url: str) -> StagesClient:
    return StagesClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def contacts_client(authenticated_session, base_url: str) -> ContactsClient:
    return ContactsClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def documents_client(authenticated_session, base_url: str) -> DocumentsClient:
    return DocumentsClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def settings_client(authenticated_session, base_url: str) -> SettingsClient:
    return SettingsClient(authenticated_session, base_url)


@pytest.fixture(scope="session")
def stats_client(authenticated_session, base_url: str) -> StatsClient:
    return StatsClient(authenticated_session, base_url)


@pytest.fixture(scope="function")
def created_company(companies_client: CompaniesClient):
    unique_suffix = uuid.uuid4().hex[:8]
    payload = {
        "name": f"Acme QA Corp {unique_suffix}",
        "industry": "Software Testing",
        "location": "Longueuil, QC",
    }
    create_response = companies_client.create_company(payload)
    assert create_response.status_code in (200, 201), (
        f"Setup failed creating company ({create_response.status_code}): {create_response.text}"
    )

    company = create_response.json()
    company_id = company.get("id")
    assert company_id is not None, f"Created company response missing 'id': {company}"

    yield company

    delete_response = companies_client.delete_company(company_id)
    assert delete_response.status_code in (200, 204, 404)


@pytest.fixture(scope="function")
def created_application(applications_client: ApplicationsClient, created_company):
    payload = {
        "company_id": created_company["id"],
        "job_title": "QA Automation Engineer",
    }
    create_response = applications_client.create_application(payload)
    assert create_response.status_code in (200, 201), (
        f"Setup failed creating application ({create_response.status_code}): {create_response.text}"
    )

    application = create_response.json()
    app_id = application.get("id")
    assert app_id is not None, f"Created application response missing 'id': {application}"

    yield application

    delete_response = applications_client.delete_application(app_id)
    assert delete_response.status_code in (200, 204, 404)


@pytest.fixture(scope="function")
def standard_user(admin_client: AdminClient, base_url: str):
    """Creates a temporary non-admin user, completes initial password change, and cleans up."""
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"qa_user_{unique_suffix}"
    temp_password = "TempPass@2026!"
    new_password = "NewUserPass@2026!"

    create_res = admin_client.create_user(
        {
            "username": username,
            "temporary_password": temp_password,
            "role": "user",
        }
    )
    assert create_res.status_code in (200, 201), (
        f"Setup failed creating standard user ({create_res.status_code}): {create_res.text}"
    )
    user_data = create_res.json()
    user_id = user_data["id"]

    user_session = requests.Session()
    user_session.headers.update({"Content-Type": "application/json"})

    try:
        user_auth = AuthClient(user_session, base_url)
        login_res = user_auth.login(username, temp_password)
        assert login_res.status_code == 200, f"Standard user login failed: {login_res.text}"
        temp_token = login_res.json()["token"]
        user_session.headers.update({"Authorization": f"Bearer {temp_token}"})

        change_res = user_auth.change_password(temp_password, new_password)
        assert change_res.status_code == 200, (
            f"Standard user password change failed ({change_res.status_code}): {change_res.text}"
        )

        relogin_res = user_auth.login(username, new_password)
        assert relogin_res.status_code == 200
        active_token = relogin_res.json()["token"]
        user_session.headers.update({"Authorization": f"Bearer {active_token}"})

        yield {
            "id": user_id,
            "username": username,
            "password": new_password,
            "session": user_session,
            "auth_client": AuthClient(user_session, base_url),
            "admin_client": AdminClient(user_session, base_url),
            "companies_client": CompaniesClient(user_session, base_url),
            "applications_client": ApplicationsClient(user_session, base_url),
        }
    finally:
        user_session.close()
        del_res = admin_client.delete_user(user_id)
        assert del_res.status_code in (200, 204, 404)