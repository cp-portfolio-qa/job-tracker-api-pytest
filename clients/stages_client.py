from typing import Any
import requests
from clients.base_client import BaseClient


class StagesClient(BaseClient):
    """API client for nested /api/applications/{application_id}/stages endpoints."""

    def list_stages(self, application_id: int) -> requests.Response:
        return self.get(f"/api/applications/{application_id}/stages")

    def create_stage(
        self, application_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.post(f"/api/applications/{application_id}/stages", json=payload)

    def update_stage(
        self, application_id: int, stage_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(
            f"/api/applications/{application_id}/stages/{stage_id}",
            json=payload,
        )

    def delete_stage(
        self, application_id: int, stage_id: int
    ) -> requests.Response:
        return self.delete(
            f"/api/applications/{application_id}/stages/{stage_id}"
        )