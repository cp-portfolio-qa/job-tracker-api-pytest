from clients.admin_client import AdminClient
from clients.contacts_client import ContactsClient
from clients.documents_client import DocumentsClient
from clients.job_categories_client import JobCategoriesClient
from clients.settings_client import SettingsClient
from clients.stages_client import StagesClient
from clients.stats_client import StatsClient
from schemas.secondary_schemas import (
    JOB_CATEGORIES_LIST_SCHEMA,
    SETTINGS_SCHEMA,
    STATS_SCHEMA,
    SUBRESOURCE_LIST_SCHEMA,
    USERS_LIST_SCHEMA,
)
from schemas.validator import validate_schema

import pytest
pytestmark = pytest.mark.regression


def test_list_admin_users_returns_200_and_valid_schema(admin_client: AdminClient):
    response = admin_client.list_users()
    assert response.status_code == 200
    body = response.json()
    validate_schema(body, USERS_LIST_SCHEMA)
    assert len(body) >= 1


def test_list_job_categories_returns_200_and_valid_schema(
    job_categories_client: JobCategoriesClient,
):
    response = job_categories_client.list_categories()
    assert response.status_code == 200
    validate_schema(response.json(), JOB_CATEGORIES_LIST_SCHEMA)


def test_get_settings_returns_200_and_valid_schema(settings_client: SettingsClient):
    response = settings_client.get_settings()
    assert response.status_code == 200
    validate_schema(response.json(), SETTINGS_SCHEMA)


def test_get_stats_returns_200_and_valid_schema(stats_client: StatsClient):
    response = stats_client.get_stats()
    assert response.status_code == 200
    validate_schema(response.json(), STATS_SCHEMA)


def test_list_application_subresources_return_200_and_valid_schemas(
    stages_client: StagesClient,
    contacts_client: ContactsClient,
    documents_client: DocumentsClient,
    created_application,
):
    app_id = created_application["id"]

    stages_response = stages_client.list_stages(app_id)
    assert stages_response.status_code == 200
    validate_schema(stages_response.json(), SUBRESOURCE_LIST_SCHEMA)

    contacts_response = contacts_client.list_contacts(app_id)
    assert contacts_response.status_code == 200
    validate_schema(contacts_response.json(), SUBRESOURCE_LIST_SCHEMA)

    documents_response = documents_client.list_documents(app_id)
    assert documents_response.status_code == 200
    validate_schema(documents_response.json(), SUBRESOURCE_LIST_SCHEMA)