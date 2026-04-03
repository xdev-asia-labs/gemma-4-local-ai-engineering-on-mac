"""Chạy prompt contract và validate output theo JSON schema."""

import json
import logging
from pathlib import Path

import jsonschema

logger = logging.getLogger(__name__)

CONTRACTS_DIR = Path(__file__).parent / "contracts"
SCHEMAS_DIR = Path(__file__).parent / "schemas"


def load_contract(contract_id: str) -> dict:
    """Load prompt contract từ file."""
    path = CONTRACTS_DIR / f"{contract_id}.json"
    with open(path) as f:
        return json.load(f)


def load_schema(schema_name: str) -> dict:
    """Load JSON schema từ file."""
    path = SCHEMAS_DIR / f"{schema_name}.json"
    with open(path) as f:
        return json.load(f)


def build_prompt(contract: dict, user_input: str) -> str:
    """Build prompt từ contract template + input."""
    schema = load_schema("action_items_schema")
    template = contract["prompt_template"]
    return template.format(
        schema=json.dumps(schema, indent=2),
        input=user_input,
    )


def validate_output(output_text: str, schema_name: str = "action_items_schema") -> dict:
    """
    Parse JSON output và validate theo schema.
    Returns: {"valid": bool, "data": dict|None, "errors": list}
    """
    schema = load_schema(schema_name)

    try:
        data = json.loads(output_text)
    except json.JSONDecodeError as e:
        return {"valid": False, "data": None, "errors": [f"Invalid JSON: {e}"]}

    errors = []
    validator = jsonschema.Draft7Validator(schema)
    for error in validator.iter_errors(data):
        errors.append(f"{error.json_path}: {error.message}")

    return {
        "valid": len(errors) == 0,
        "data": data,
        "errors": errors,
    }


def classify_error(output_text: str, expected: dict) -> str:
    """
    Phân loại lỗi output:
    - format_error: JSON không hợp lệ
    - grounding_error: Nội dung không dựa trên context
    - instruction_error: Vi phạm constraints
    """
    result = validate_output(output_text)

    if not result["valid"] and result["data"] is None:
        return "format_error"

    if result["data"]:
        # Kiểm tra có invent tasks không
        for item in result["data"].get("items", []):
            task = item.get("task", "").lower()
            if any(word in task for word in ["assume", "giả sử", "có thể"]):
                return "grounding_error"

    return "pass" if result["valid"] else "instruction_error"
