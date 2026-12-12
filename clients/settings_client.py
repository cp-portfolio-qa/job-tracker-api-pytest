from typing import Any
import requests
from clients.base_client import BaseClient


class SettingsClient(BaseClient):
    """API client for /api/settings endpoints."""

    def get_settings(self) -> requests.Response:
        return self.get("/api/settings")

    def upsert_setting(
        self, key: str, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(f"/api/settings/{key}", json=payload)

    def delete_setting(self, key: str) -> requests.Response:
        return self.delete(f"/api/settings/{key}")