from typing import Any
import requests
from clients.base_client import BaseClient


class ContactsClient(BaseClient):
    """API client for nested /api/applications/{application_id}/contacts endpoints."""

    def list_contacts(self, application_id: int) -> requests.Response:
        return self.get(f"/api/applications/{application_id}/contacts")

    def create_contact(
        self, application_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.post(
            f"/api/applications/{application_id}/contacts", json=payload
        )

    def update_contact(
        self, application_id: int, contact_id: int, payload: dict[str, Any]
    ) -> requests.Response:
        return self.put(
            f"/api/applications/{application_id}/contacts/{contact_id}",
            json=payload,
        )

    def delete_contact(
        self, application_id: int, contact_id: int
    ) -> requests.Response:
        return self.delete(
            f"/api/applications/{application_id}/contacts/{contact_id}"
        )