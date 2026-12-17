import base64
import uuid
from typing import Any

from clients.applications_client import ApplicationsClient
from clients.companies_client import CompaniesClient
from clients.contacts_client import ContactsClient
from clients.documents_client import DocumentsClient
from clients.stages_client import StagesClient
from clients.stats_client import StatsClient

import pytest
pytestmark = [pytest.mark.e2e, pytest.mark.regression]


def test_application_stages_full_crud_lifecycle(
    stages_client: StagesClient, created_application: dict[str, Any]
):
    """E2E Workflow: create, list, update, and delete an interview stage on an application."""
    app_id = created_application["id"]

    # 1. Create stage
    create_payload = {
        "stage_name": "Technical Interview",
        "stage_date": "2026-12-20",
        "outcome": "Pending",
        "notes": "API & Playwright automation live coding",
    }
    create_res = stages_client.create_stage(app_id, create_payload)
    assert create_res.status_code == 201
    created_stage = create_res.json()
    stage_id = created_stage["id"]
    assert created_stage["stage_name"] == "Technical Interview"

    # 2. Verify stage appears in application stages list via HTTP GET
    list_res = stages_client.list_stages(app_id)
    assert list_res.status_code == 200
    stage_ids = [item["id"] for item in list_res.json()]
    assert stage_id in stage_ids

    # 3. Update stage outcome and notes
    update_payload = {
        "outcome": "Passed",
        "notes": "Strong architecture and ISTQB knowledge",
    }
    update_res = stages_client.update_stage(app_id, stage_id, update_payload)
    assert update_res.status_code == 200
    updated_stage = update_res.json()
    assert updated_stage["outcome"] == "Passed"
    assert updated_stage["notes"] == "Strong architecture and ISTQB knowledge"

    # 4. Delete stage and confirm removal via subsequent HTTP GET
    delete_res = stages_client.delete_stage(app_id, stage_id)
    assert delete_res.status_code == 204

    after_list_res = stages_client.list_stages(app_id)
    assert after_list_res.status_code == 200
    assert stage_id not in [item["id"] for item in after_list_res.json()]


def test_application_contacts_full_crud_lifecycle(
    contacts_client: ContactsClient, created_application: dict[str, Any]
):
    """E2E Workflow: create, list, update, and delete a recruiter contact on an application."""
    app_id = created_application["id"]

    # 1. Create contact
    create_payload = {
        "name": "Marie Tremblay",
        "email": "marie.tremblay@example.ca",
        "phone": "514-555-0199",
        "role_title": "Technical Recruiter",
    }
    create_res = contacts_client.create_contact(app_id, create_payload)
    assert create_res.status_code == 201
    created_contact = create_res.json()
    contact_id = created_contact["id"]
    assert created_contact["name"] == "Marie Tremblay"

    # 2. List contacts
    list_res = contacts_client.list_contacts(app_id)
    assert list_res.status_code == 200
    assert contact_id in [item["id"] for item in list_res.json()]

    # 3. Update contact role_title
    update_res = contacts_client.update_contact(
        app_id,
        contact_id,
        {"role_title": "Lead Talent Acquisition Partner"},
    )
    assert update_res.status_code == 200
    assert update_res.json()["role_title"] == "Lead Talent Acquisition Partner"

    # 4. Delete contact and verify removal
    delete_res = contacts_client.delete_contact(app_id, contact_id)
    assert delete_res.status_code == 204

    after_list_res = contacts_client.list_contacts(app_id)
    assert after_list_res.status_code == 200
    assert contact_id not in [item["id"] for item in after_list_res.json()]


def test_application_link_document_lifecycle_and_download_guard(
    documents_client: DocumentsClient, created_application: dict[str, Any]
):
    """E2E Workflow: attach external link document, verify download guard (400), and delete."""
    app_id = created_application["id"]

    create_payload = {
        "doc_type": "Portfolio",
        "storage_type": "link",
        "title": "Pytest API Automation Framework",
        "url": "https://github.com/droidbox78/job-tracker-api-pytest",
    }
    create_res = documents_client.create_document(app_id, create_payload)
    assert create_res.status_code == 201
    doc = create_res.json()
    doc_id = doc["id"]
    assert doc["storage_type"] == "link"

    # Link documents are not downloadable files -> must return 400
    download_res = documents_client.download_document(app_id, doc_id)
    assert download_res.status_code == 400
    assert "not a downloadable file" in download_res.json()["error"].lower()

    # Delete link document
    delete_res = documents_client.delete_document(app_id, doc_id)
    assert delete_res.status_code == 204


def test_application_file_document_upload_download_and_delete_lifecycle(
    documents_client: DocumentsClient, created_application: dict[str, Any]
):
    """E2E Workflow: upload base64 file, verify binary download & headers, then delete."""
    app_id = created_application["id"]
    raw_content = b"Senior QA Automation Engineer - Pytest & Playwright Portfolio"
    encoded_content = base64.b64encode(raw_content).decode("ascii")

    create_payload = {
        "doc_type": "CV / Resume",
        "storage_type": "file",
        "title": "QA Automation Resume",
        "file_name": "qa_resume.txt",
        "mime_type": "text/plain",
        "file_content_base64": encoded_content,
    }
    create_res = documents_client.create_document(app_id, create_payload)
    assert create_res.status_code == 201
    doc = create_res.json()
    doc_id = doc["id"]
    assert doc["storage_type"] == "file"
    assert doc["file_name"] == "qa_resume.txt"
    assert doc["file_size"] == len(raw_content)

    # Download file and verify binary stream + HTTP security headers
    download_res = documents_client.download_document(app_id, doc_id)
    assert download_res.status_code == 200
    assert download_res.content == raw_content
    assert download_res.headers.get("X-Content-Type-Options") == "nosniff"
    assert "attachment" in download_res.headers.get("Content-Disposition", "").lower()

    # Delete file document and verify removal via list endpoint
    delete_res = documents_client.delete_document(app_id, doc_id)
    assert delete_res.status_code == 204

    list_res = documents_client.list_documents(app_id)
    assert list_res.status_code == 200
    assert doc_id not in [item["id"] for item in list_res.json()]


def test_stats_kpis_reflect_application_lifecycle(
    stats_client: StatsClient,
    companies_client: CompaniesClient,
    applications_client: ApplicationsClient,
):
    """Analytics Consistency: /api/stats total_applications increments and decrements dynamically."""
    initial_res = stats_client.get_stats()
    assert initial_res.status_code == 200
    initial_total = initial_res.json()["kpis"]["total_applications"]

    comp_res = companies_client.create_company(
        {"name": f"Stats Probe Corp {uuid.uuid4().hex[:8]}"}
    )
    assert comp_res.status_code in (200, 201)
    company_id = comp_res.json()["id"]
    app_id = None

    try:
        app_res = applications_client.create_application(
            {"company_id": company_id, "job_title": "QA Lead"}
        )
        assert app_res.status_code in (200, 201)
        app_id = app_res.json()["id"]

        after_create_res = stats_client.get_stats()
        assert after_create_res.status_code == 200
        assert after_create_res.json()["kpis"]["total_applications"] == initial_total + 1

        del_app_res = applications_client.delete_application(app_id)
        assert del_app_res.status_code in (200, 204)
        app_id = None

        after_delete_res = stats_client.get_stats()
        assert after_delete_res.status_code == 200
        assert after_delete_res.json()["kpis"]["total_applications"] == initial_total
    finally:
        if app_id is not None:
            applications_client.delete_application(app_id)
        companies_client.delete_company(company_id)