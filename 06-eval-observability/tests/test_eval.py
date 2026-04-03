"""Tests cho eval framework."""

import pytest
from eval_runner import evaluate_response


class TestEvalResponse:
    def test_pass_with_expected_words(self):
        result = evaluate_response(
            response="PostgreSQL backup tạo snapshot dữ liệu",
            expected_contains=["backup", "snapshot"],
        )
        assert result["pass"] is True

    def test_fail_missing_word(self):
        result = evaluate_response(
            response="PostgreSQL có nhiều tính năng",
            expected_contains=["backup"],
        )
        assert result["pass"] is False

    def test_latency_pass(self):
        result = evaluate_response(
            response="OK",
            max_latency_ms=3000,
            actual_latency_ms=1500,
        )
        assert result["pass"] is True
        assert result["checks"]["latency_ok"] is True

    def test_latency_fail(self):
        result = evaluate_response(
            response="OK",
            max_latency_ms=1000,
            actual_latency_ms=2500,
        )
        assert result["pass"] is False

    def test_must_not_contain(self):
        result = evaluate_response(
            response="Không đủ dữ liệu",
            must_not_contain=["MySQL", "Oracle"],
        )
        assert result["pass"] is True

    def test_empty_criteria_passes(self):
        result = evaluate_response(response="Any response")
        assert result["pass"] is True
