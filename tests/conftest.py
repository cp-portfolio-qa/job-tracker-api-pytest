import os
import pytest
import requests
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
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

    body = response.json()
    token = body.get("token") or body.get("accessToken")

    if token:
        session.headers.update({"Authorization": f"Bearer {token}"})

    yield session
    session.close()

    
    

    



