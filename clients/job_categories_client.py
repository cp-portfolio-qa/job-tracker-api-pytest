from typing import Any
import requests
from clients.base_client import BaseClient


class JobCategoriesClient(BaseClient):
    """API client for /api/job-categories endpoints."""

    def list_categories(self) -> requests.Response:
        return self.get("/api/job-categories")

    def create_category(self, payload: dict[str, Any]) -> requests.Response:
        return self.post("/api/job-categories", json=payload)

    def update_category(
        self, category_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(f"/api/job-categories/{category_id}", json=payload)

    def delete_category(self, category_id: int) -> requests.Response:
        return self.delete(f"/api/job-categories/{category_id}")