import os

import pytest
pytestmark = [pytest.mark.smoke, pytest.mark.regression]


def test_login_with_valid_credentials_returns_200(api_session, base_url):
    payload = {
        "username": os.getenv("ADMIN_USERNAME"),
        "password": os.getenv("ADMIN_PASSWORD"),
    }
    response = api_session.post(f"{base_url}/api/auth/login", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body is not None

def test_login_with_invalid_credentials_returns_401(api_session, base_url):
    payload = {
        "username": os.getenv("ADMIN_USERNAME"),
        "password": "InvalidPassword123!"        
    }

    response = api_session.post(f"{base_url}/api/auth/login", json=payload)
    assert response.status_code == 401

def test_authenticated_user_can_fetch_applications(authenticated_session, base_url):
    response = authenticated_session.get(f"{base_url}/api/applications")

    assert response.status_code == 200
    

    
