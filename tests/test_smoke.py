import requests

BASE_URL = "http://localhost:3000"

def test_login_withPvalid_credentials_returns_200():
    payload = {
        "username": "admin",
        "password": "87654321"
    }

    response = requests.post(f"{BASE_URL}/api/auth/login", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body is not None

def test_login_with_invalid_credentials_returns_401():
    payload = {
        "username": "admin",
        "password": "InvalidPassword123!"        
    }

    response = requests.post(f"{BASE_URL}/api/auth/login", json=payload)
    assert response.status_code == 401
