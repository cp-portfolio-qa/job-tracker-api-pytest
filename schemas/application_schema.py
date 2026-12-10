from typing import Any

APPLICATION_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "JobApplication",
    "type": "object",
    "required": [
        "id",
        "company_id",
        "job_title",
        "current_status",        
    ],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "company_id": {"type": "integer", "minimum": 1},
        "job_title": {"type": "string", "minLength": 1},
        "current_status": {"type": "string", "minLength": 1},
        "job_url": {"type": ["string", "null"]},
        "location": {"type": ["string", "null"]},
        "salary_range": {"type": ["string", "null"]},
        "notes": {"type": ["string", "null"]},
        "applied_date": {"type": ["string", "null"]},
        "created_at": {"type": ["string", "null"]},
        "updated_at": {"type": ["string", "null"]},        
    },
}