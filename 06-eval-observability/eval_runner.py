"""Eval runner — chạy golden test set và report kết quả."""

import json
import logging
import time
from pathlib import Path

import yaml

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def load_golden_set(path: str = "golden_sets/golden_v1.yaml") -> dict:
    """Load golden test set từ YAML."""
    with open(path) as f:
        return yaml.safe_load(f)


def evaluate_response(
    response: str,
    expected_contains: list[str] | None = None,
    must_not_contain: list[str] | None = None,
    max_latency_ms: int | None = None,
    actual_latency_ms: float = 0,
) -> dict:
    """
    Đánh giá một response theo criteria.

    Returns:
        {"pass": bool, "checks": {...}}
    """
    checks = {}

    # Check required words
    if expected_contains:
        response_lower = response.lower()
        for word in expected_contains:
            checks[f"contains_{word}"] = word.lower() in response_lower

    # Check forbidden words
    if must_not_contain:
        response_lower = response.lower()
        for word in must_not_contain:
            checks[f"not_contains_{word}"] = word.lower() not in response_lower

    # Check latency
    if max_latency_ms:
        checks["latency_ok"] = actual_latency_ms <= max_latency_ms

    all_pass = all(checks.values()) if checks else True

    return {"pass": all_pass, "checks": checks}


def run_eval_suite(golden_path: str = "golden_sets/golden_v1.yaml") -> dict:
    """
    Chạy toàn bộ golden set (dry-run mode — không gọi model thật).
    Để chạy với model thật, thay mock_call_model bằng API gateway call.
    """
    golden = load_golden_set(golden_path)
    results = {"total": 0, "passed": 0, "failed": 0, "details": []}

    for category_name, category_data in golden.get("golden_set_v1", {}).items():
        if category_name == "pass_criteria":
            continue

        logger.info(f"\n=== Category: {category_name} ===")

        for test_case in category_data:
            question = test_case["question"]
            expected = test_case.get("expected_contains", [])
            max_latency = test_case.get("expected_latency_max_ms")

            # Mock response (thay bằng API call thật)
            start = time.time()
            response = mock_call_model(question)
            latency_ms = (time.time() - start) * 1000

            result = evaluate_response(
                response=response,
                expected_contains=expected,
                max_latency_ms=max_latency,
                actual_latency_ms=latency_ms,
            )

            results["total"] += 1
            if result["pass"]:
                results["passed"] += 1
                status = "PASS"
            else:
                results["failed"] += 1
                status = "FAIL"

            logger.info(f"  [{status}] {question[:60]}...")
            results["details"].append(
                {
                    "category": category_name,
                    "question": question,
                    "status": status,
                    "checks": result["checks"],
                    "latency_ms": round(latency_ms, 2),
                }
            )

    # Summary
    pass_rate = results["passed"] / results["total"] * 100 if results["total"] else 0
    logger.info(f"\n=== SUMMARY ===")
    logger.info(
        f"Total: {results['total']}, "
        f"Passed: {results['passed']}, "
        f"Failed: {results['failed']}, "
        f"Pass Rate: {pass_rate:.1f}%"
    )

    return results


def mock_call_model(question: str) -> str:
    """
    Mock model call — thay bằng HTTP call tới gateway.

    Ví dụ thật:
        resp = httpx.post("http://localhost:8000/rag", json={"query": question})
        return resp.json()["answer"]
    """
    # Mock responses cho demo
    responses = {
        "backup": "PostgreSQL backup là quá trình tạo snapshot dữ liệu để recovery.",
        "pitr": "Setup WAL archiving bằng cách bật archive_mode và cấu hình restore command.",
        "mysql": "Không đủ dữ liệu trong knowledge base về MySQL.",
        "kubernetes": "Không đủ dữ liệu trong knowledge base.",
        "wal": "WAL segment size mặc định là 16MB trong PostgreSQL.",
    }

    question_lower = question.lower()
    for keyword, response in responses.items():
        if keyword in question_lower:
            return response

    return "Không đủ dữ liệu trong knowledge base để trả lời câu hỏi này."


if __name__ == "__main__":
    results = run_eval_suite()

    # Save results
    output_path = Path("results")
    output_path.mkdir(exist_ok=True)
    with open(output_path / "eval_results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    logger.info(f"Results saved to results/eval_results.json")
