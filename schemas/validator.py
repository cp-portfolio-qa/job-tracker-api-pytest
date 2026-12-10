from typing import Any
import pytest
from jsonschema import ValidationError, validate

def validate_schema(instance: dict[str, Any] | list[Any], schema: dict[str,Any]) -> None:
    """Validate a JSON payload against a JSON Schema definition."""
    try:
        validate(instance=instance, schema=schema)
    except ValidationError as exc:
        pytest.fail(f"JSON Schema validation failed {exc.json_path}: {exc.message}")
    