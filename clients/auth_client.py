import requests
from clients.base_client import BaseClient


class AuthClient(BaseClient):
    """API client for health check and /api/auth endpoints."""

    def health_check(self) -> requests.Response:
        return self.get("/api/health")

    def login(self, username: str, password: str) -> requests.Response:
        return self.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )

    def get_me(self) -> requests.Response:
        return self.get("/api/auth/me")

    def logout(self) -> requests.Response:
        return self.post("/api/auth/logout")

    def change_password(
        self, current_password: str, new_password: str
    ) -> requests.Response:
        return self.post(
            "/api/auth/change-password",
            json={
                "current_password": current_password,
                "new_password": new_password,
            },
        )