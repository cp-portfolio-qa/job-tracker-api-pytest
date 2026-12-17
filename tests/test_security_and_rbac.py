import uuid
from typing import Any
import pytest
import requests

pytestmark = [pytest.mark.security, pytest.mark.regression]

from clients.admin_client import AdminClient
from clients.applications_client import ApplicationsClient
from clients.auth_client import AuthClient
from clients.companies_client import CompaniesClient


@pytest.mark.parametrize(
    ("auth_header", "expected_error_fragment"),
    [
        pytest.param(None, "authentication required", id="missing_auth_header"),
        pytest.param("Bearer ", "authentication required", id="empty_bearer_token"),
        pytest.param(
            "Bearer invalid.jwt.token",
            "invalid or expired token",
            id="malformed_jwt_token",
        ),
    ],
)
def test_protected_endpoint_rejects_unauthenticated_requests_with_401(
    base_url: str, auth_header: str | None, expected_error_fragment: str
):
    """Authentication Boundary: missing or invalid tokens must return 401 Unauthorized."""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    if auth_header is not None:
        session.headers.update({"Authorization": auth_header})

    try:
        client = CompaniesClient(session, base_url)
        response = client.list_companies()

        assert response.status_code == 401
        assert expected_error_fragment in response.json()["error"].lower()
    finally:
        session.close()


def test_user_with_pending_password_change_gets_403_on_business_routes(
    admin_client: AdminClient, base_url: str
):
    """Account Lifecycle: user with temporary password is blocked (403) until password change."""
    username = f"pending_pwd_{uuid.uuid4().hex[:8]}"
    temp_password = "TempPass@2026!"

    create_res = admin_client.create_user(
        {
            "username": username,
            "temporary_password": temp_password,
            "role": "user",
        }
    )
    assert create_res.status_code in (200, 201)
    user_id = create_res.json()["id"]

    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})

    try:
        auth = AuthClient(session, base_url)
        login_res = auth.login(username, temp_password)
        assert login_res.status_code == 200
        token = login_res.json()["token"]
        session.headers.update({"Authorization": f"Bearer {token}"})

        companies = CompaniesClient(session, base_url)
        response = companies.list_companies()

        assert response.status_code == 403
        assert "password change required" in response.json()["error"].lower()
    finally:
        session.close()
        admin_client.delete_user(user_id)


def test_inactive_user_gets_403_on_protected_routes(
    admin_client: AdminClient, standard_user: dict[str, Any]
):
    """Account Status: deactivated user must be blocked with 403 Account is inactive."""
    deactivate_res = admin_client.update_user_status(
        standard_user["id"], {"is_active": False}
    )
    assert deactivate_res.status_code == 200

    response = standard_user["companies_client"].list_companies()

    assert response.status_code == 403
    assert "inactive" in response.json()["error"].lower()


def test_standard_user_cannot_access_admin_endpoints_returns_403(
    standard_user: dict[str, Any],
):
    """RBAC: non-admin user must receive 403 Forbidden on /api/admin/users routes."""
    user_admin_client: AdminClient = standard_user["admin_client"]

    list_res = user_admin_client.list_users()
    assert list_res.status_code == 403
    assert "admin access required" in list_res.json()["error"].lower()

    create_res = user_admin_client.create_user(
        {
            "username": f"unauthorized_{uuid.uuid4().hex[:6]}",
            "temporary_password": "TempPass@2026!",
            "role": "user",
        }
    )
    assert create_res.status_code == 403
    assert "admin access required" in create_res.json()["error"].lower()


def test_admin_cannot_demote_or_deactivate_own_account_returns_400(
    auth_client: AuthClient, admin_client: AdminClient
):
    """Admin Safeguard: administrators cannot demote or deactivate themselves."""
    me_res = auth_client.get_me()
    assert me_res.status_code == 200
    my_id = me_res.json()["id"]

    demote_res = admin_client.update_user(my_id, {"role": "user"})
    assert demote_res.status_code == 400
    assert "cannot demote" in demote_res.json()["error"].lower()

    deactivate_res = admin_client.update_user_status(my_id, {"is_active": False})
    assert deactivate_res.status_code == 400
    assert "cannot deactivate" in deactivate_res.json()["error"].lower()


def test_cross_user_data_isolation_prevents_idor_access(
    standard_user: dict[str, Any],
    applications_client: ApplicationsClient,
    created_company: dict[str, Any],
    created_application: dict[str, Any],
):
    """Multi-Tenant Isolation (IDOR): user B cannot view, modify, or delete user A's records."""
    user_companies: CompaniesClient = standard_user["companies_client"]
    user_applications: ApplicationsClient = standard_user["applications_client"]

    get_app_res = user_applications.get_application(created_application["id"])
    assert get_app_res.status_code == 404

    del_app_res = user_applications.delete_application(created_application["id"])
    assert del_app_res.status_code == 404

    upd_comp_res = user_companies.update_company(
        created_company["id"], {"name": "Hijacked Corp"}
    )
    assert upd_comp_res.status_code == 404

    del_comp_res = user_companies.delete_company(created_company["id"])
    assert del_comp_res.status_code == 404

    # Verify admin's original application remains intact
    verify_res = applications_client.get_application(created_application["id"])
    assert verify_res.status_code == 200