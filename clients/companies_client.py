from typing import Any
import requests
from clients.base_client import BaseClient


class CompaniesClient(BaseClient):
    """API client for /api/companies endpoints."""

    def list_companies(self) -> requests.Response:
        return self.get("/api/companies")

    def create_company(self, payload: dict[str, Any]) -> requests.Response:
        return self.post("/api/companies", json=payload)

    def update_company(
        self, company_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(f"/api/companies/{company_id}", json=payload)

    def delete_company(self, company_id: int) -> requests.Response:
        return self.delete(f"/api/companies/{company_id}")