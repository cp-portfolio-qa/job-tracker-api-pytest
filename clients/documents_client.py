from typing import Any
import requests
from clients.base_client import BaseClient


class DocumentsClient(BaseClient):
    """API client for nested /api/applications/{application_id}/documents endpoints."""

    def list_documents(self, application_id: int) -> requests.Response:
        return self.get(f"/api/applications/{application_id}/documents")

    def create_document(
        self, application_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.post(
            f"/api/applications/{application_id}/documents", json=payload
        )

    def download_document(
        self, application_id: int, doc_id: int
    ) -> requests.Response:
        return self.get(
            f"/api/applications/{application_id}/documents/{doc_id}/download"
        )

    def delete_document(
        self, application_id: int, doc_id: int
    ) -> requests.Response:
        return self.delete(
            f"/api/applications/{application_id}/documents/{doc_id}"
        )