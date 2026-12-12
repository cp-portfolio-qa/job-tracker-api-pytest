from typing import Any
import requests
from clients.base_client import BaseClient

class AdminClient(BaseClient):
    """API client for /api/admin/users endpoints."""

    def list_users(self) -> requests.Response:
        return self.get("/api/admin/users")

    def create_user(self, payload: dict[str, Any]) -> requests.Response:
        return self.post("/api/admin/users", json=payload)

    def update_user(
        self, user_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(f"/api/admin/users/{user_id}", json=payload)

    def update_user_status(
        self, user_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.patch(f"/api/admin/users/{user_id}/status", json=payload)

    def delete_user(self, user_id: int) -> requests.Response:
        return self.delete(f"/api/admin/users/{user_id}")

