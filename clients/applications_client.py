from typing import Any
import requests
from clients.base_client import BaseClient


class ApplicationsClient(BaseClient):
    """API client for /api/applications endpoints."""

    def list_applications(
        self, params: dict[str, Any] | None = None
    ) -> requests.Response:
        return self.get("/api/applications", params=params)

    def create_application(self, payload: dict[str, Any]) -> requests.Response:
        return self.post("/api/applications", json=payload)

    def get_application(self, application_id: int) -> requests.Response:
        return self.get(f"/api/applications/{application_id}")

    def update_application(
        self, application_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(f"/api/applications/{application_id}", json=payload)

    def delete_application(self, application_id: int) -> requests.Response:
        return self.delete(f"/api/applications/{application_id}")