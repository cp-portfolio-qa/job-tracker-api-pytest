# Job Tracker API Test Automation Framework (`pytest`)

![API Test Suite Validation CI](https://github.com/cp-portfolio-qa/job-tracker-api-pytest/actions/workflows/api-tests.yml/badge.svg)

A portfolio-ready **black-box REST API test automation framework** built with Python, Pytest, `requests`, and `jsonschema` to validate the **Job Application Tracker** backend API strictly over HTTP—without inspecting source code or accessing the underlying database directly.

---

## Overview & Design Principles

* **Strict black-box testing:** Interacts exclusively with HTTP endpoints using environment-driven configuration (`BASE_URL` and admin credentials).
* **3-layer architecture:** Separates HTTP transport/resource clients (`clients/`), JSON Schema contracts (`schemas/`), and test orchestration/assertions (`tests/`).
* **Contract validation:** Verifies response shapes and data types using `jsonschema` alongside HTTP status codes and business rules.
* **Security & isolation coverage:** Exercises authentication boundaries (`401`), pending password-change and inactive-account enforcement (`403`), RBAC admin restrictions (`403`), admin self-protection (`400`), and cross-user IDOR isolation.
* **Test data hygiene:** Uses fixtures and cleanup logic intended to run against an isolated non-production test database.
* **Marker-driven execution:** Enforces `--strict-markers` in `pytest.ini` to run targeted subsets (`smoke`, `security`, `e2e`, or full `regression`).
* **Self-contained HTML reports:** Generates shareable, on-demand execution reports with `pytest-html` (excluded from Git via `.gitignore`).

---

## Tech Stack

| Component | Version / Detail |
| :--- | :--- |
| **Python** | `3.12` in CI (`ubuntu-latest`); verified locally on `3.15.2` (Windows) |
| **Pytest** | `9.2.0` (`--strict-markers`) |
| **HTTP Client** | `requests` (`2.34.2`) |
| **Schema Validation** | `jsonschema` (`4.26.0`) |
| **Environment Config** | `python-dotenv` (`1.2.4`) |
| **HTML Reporting** | `pytest-html` (see `requirements.txt`) |
| **CI/CD** | GitHub Actions (`API Test Suite Validation CI`) |

---

## Project Structure

```text
job-tracker-api-pytest/
├── .github/
│   └── workflows/
│       └── api-tests.yml                  # Validation-only CI pipeline
├── clients/                               # Layer 1: HTTP API client wrappers
│   ├── __init__.py
│   ├── base_client.py
│   ├── auth_client.py
│   ├── admin_client.py
│   ├── applications_client.py
│   ├── companies_client.py
│   ├── contacts_client.py
│   ├── documents_client.py
│   ├── job_categories_client.py
│   ├── settings_client.py
│   ├── stages_client.py
│   └── stats_client.py
├── schemas/                               # Layer 2: JSON Schema contracts & validator
│   ├── __init__.py
│   ├── application_schema.py
│   ├── secondary_schemas.py
│   └── validator.py
├── tests/                                 # Layer 3: Fixtures & black-box test suites
│   ├── conftest.py
│   ├── test_smoke.py
│   ├── test_applications.py
│   ├── test_secondary_resources.py
│   ├── test_negative_cases.py
│   ├── test_security_and_rbac.py
│   └── test_e2e-subresource-workflows.py
├── .env.example                           # Environment variable template
├── .gitignore                             # Excludes .env, .venv, caches, and reports/
├── pytest.ini                             # Pytest paths, strict markers, descriptions
├── requirements.txt                       # Pinned Python dependencies
└── README.md
```

*(Note: Local `.env` credentials and generated `reports/` artifacts are excluded by `.gitignore`.)*

---

## Test Suite Coverage (42 Collected Items)

| Test Module | Markers | Collected Items | Scope |
| :--- | :--- | :---: | :--- |
| `tests/test_smoke.py` | `smoke`, `regression` | 3 | Valid login (`200`), invalid login (`401`), authenticated applications fetch |
| `tests/test_applications.py` | `regression` | 4 | Full CRUD lifecycle for applications (`201`, `200`, update, delete) |
| `tests/test_secondary_resources.py` | `regression` | 5 | Schema validation for admin users, job categories, settings, stats, and application sub-resources |
| `tests/test_negative_cases.py` | `regression` | 17 | Invalid names/payloads (`400`), duplicate company & delete conflict (`409`), boundary invalid IDs (`400`), nonexistent resources (`404`) |
| `tests/test_security_and_rbac.py` | `security`, `regression` | 8 | Unauthenticated access (`401`), pending password change (`403`), inactive user (`403`), standard user vs admin endpoints (`403`), admin self-demotion/deactivation guard (`400`), cross-user IDOR isolation |
| `tests/test_e2e-subresource-workflows.py` | `e2e`, `regression` | 5 | End-to-end CRUD lifecycles for stages, contacts, link documents (+ download guard), file upload/download/delete, and `/api/stats` KPI reflection |
| **Total** | **`regression`** | **42** | **Full black-box API suite** |

---

## Prerequisites & Setup

> **Note on the System Under Test (SUT):** The Job Application Tracker backend lives in a separate **private repository** and is not bundled here. You can clone this repository to inspect the framework architecture and run static validation / `--collect-only` checks immediately. Running live HTTP tests requires an active, isolated instance of the compatible backend API.

### 1. Clone the repository & install dependencies

```bash
git clone [https://github.com/cp-portfolio-qa/job-tracker-api-pytest.git](https://github.com/cp-portfolio-qa/job-tracker-api-pytest.git)
cd job-tracker-api-pytest
python -m venv .venv
```

Activate the virtual environment:

* **PowerShell (Windows):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
* **Bash / Zsh (macOS / Linux):**
  ```bash
  source .venv/bin/activate
  ```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and populate the values for your isolated test environment (do not commit `.env`):

```env
BASE_URL=http://localhost:3000
ADMIN_USERNAME=<your_test_admin_username>
ADMIN_PASSWORD=<your_test_admin_password>
```

*(Ensure `BASE_URL` matches the path format expected by `.env.example`.)*

---

## Running Tests & HTML Reports

### Dry-run validation (no live server required)

```bash
python -m compileall -q clients schemas tests
pytest --collect-only -q
pytest -m smoke --collect-only -q
pytest -m security --collect-only -q
pytest -m e2e --collect-only -q
pytest -m regression --collect-only -q
```

### Live execution against an isolated test API

Always point the backend server at a dedicated **test database** before running the suite, as tests create and clean up users, companies, applications, sub-resources, and uploaded test documents.

```bash
pytest -m smoke -v          # 3 critical-path checks
pytest -m security -v       # 8 auth, RBAC, and IDOR checks
pytest -m e2e -v            # 5 end-to-end lifecycle workflows
pytest -m "not e2e" -v      # 37 items excluding E2E workflows
pytest -m regression -v     # All 42 items
```

### Generating a self-contained HTML report

```bash
pytest -m regression -v --html=reports/report.html --self-contained-html
```

On Windows PowerShell, open the report with:

```powershell
Start-Process reports\report.html
```

---

## CI/CD Pipeline (`API Test Suite Validation CI`)

The GitHub Actions workflow in `.github/workflows/api-tests.yml` runs automatically on `push` and `pull_request` to `main`, and can also be triggered manually via `workflow_dispatch`, using minimal `contents: read` permissions on `ubuntu-latest` (Python `3.12`).

* **What CI validates:**
  * Clean dependency installation from `requirements.txt` on Linux.
  * Python syntax compilation across `clients/`, `schemas/`, and `tests/`.
  * Test discovery and `--strict-markers` compliance across all marker subsets (`smoke`, `security`, `e2e`, `regression`).
* **What CI intentionally does not run:**
  * Because the backend repository is private and no staging URL is exposed publicly, CI does **not** send live HTTP requests or assert runtime API responses. It performs **structural integrity validation only**; full functional execution of the 42 tests and HTML report generation run against a live isolated backend instance.

---

## License

This test automation framework is licensed under the [MIT License](LICENSE).

*(Note: This license covers the `job-tracker-api-pytest` framework only and does not apply to the separate private Job Application Tracker backend.)*