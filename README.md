# Job Tracker API Test Automation Framework

Automated REST API test suite built with **Python**, **Pytest**, and **Requests** to validate the Job Application Tracker backend service.

## Tech Stack

- **Language:** Python 3.12+
- **Test Runner:** Pytest
- **HTTP Client:** Requests (`requests.Session`)
- **Configuration:** `python-dotenv`

## Project Structure

```text
job-tracker-api-pytest/
├── tests/
│   ├── conftest.py              # Session & function-scoped fixtures (auth, setup, LIFO teardown)
│   ├── test_smoke.py            # Authentication and core availability checks
│   └── test_applications.py     # CRUD lifecycle tests for /api/applications
├── .env.example                 # Environment variables template
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Setup & Execution

1. **Start the target backend with an isolated SQLite database (PowerShell):**
   ```powershell
   $env:DB_PATH="./data/job-tracker-test.sqlite"
   npm start
   ```

2. **Create and activate a Python virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Copy `.env.example` to `.env` and set your local target URL and credentials:
   ```powershell
   Copy-Item .env.example .env
   ```

5. **Run the test suite:**
   ```powershell
   pytest -v
   ```

## Architecture Highlights

- **Session Reuse (`scope="session"`):** `api_session` and `authenticated_session` share underlying TCP connections and inject JWT Bearer credentials once per test run.
- **Test Isolation & LIFO Teardown (`scope="function"`):** Resource fixtures (`created_company`, `created_application`) provision isolated records before each test and clean them up in reverse dependency order upon completion.