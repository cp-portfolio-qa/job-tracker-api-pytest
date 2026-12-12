from typing import Any
import requests
from clients.base_client import BaseClient


class StatsClient(BaseClient):
    """API client for /api/stats endpoint."""

    def get_stats(
        self, params: dict[str, Any] | None = None
    ) -> requests.Response:
        return self.get("/api/stats", params=params)