"""Regression tests cho prompt contracts."""

import json
import pytest
from prompt_runner import validate_output


# ─── Schema Validation Tests ─────────────────────────

class TestActionItemSchema:
    """Test JSON schema validation cho action items output."""

    def test_valid_output(self):
        output = json.dumps({
            "summary": "3 action items từ sprint planning",
            "items": [
                {"task": "Setup PostgreSQL backup", "owner": "Duy", "deadline": "2026-04-10"},
                {"task": "Review code module auth", "owner": "Mai"},
            ],
        })
        result = validate_output(output)
        assert result["valid"] is True
        assert len(result["errors"]) == 0

    def test_empty_items_valid(self):
        output = json.dumps({
            "summary": "Không có action items cụ thể trong cuộc họp",
            "items": [],
        })
        result = validate_output(output)
        assert result["valid"] is True

    def test_missing_required_field(self):
        output = json.dumps({
            "summary": "Test",
            "items": [{"task": "Do something"}],  # missing owner
        })
        result = validate_output(output)
        assert result["valid"] is False
        assert any("owner" in e for e in result["errors"])

    def test_invalid_json(self):
        result = validate_output("not a json {{{")
        assert result["valid"] is False
        assert result["data"] is None

    def test_extra_fields_rejected(self):
        output = json.dumps({
            "summary": "Test",
            "items": [],
            "extra_field": "should fail",
        })
        result = validate_output(output)
        assert result["valid"] is False

    def test_unassigned_owner(self):
        output = json.dumps({
            "summary": "Owner không rõ",
            "items": [
                {"task": "Review API design", "owner": "Unassigned"},
            ],
        })
        result = validate_output(output)
        assert result["valid"] is True
        assert result["data"]["items"][0]["owner"] == "Unassigned"
