"""Metrics collection cho GenAI stack."""

import time
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class RequestMetrics:
    """Metrics cho một request."""

    request_id: str
    endpoint: str
    model: str
    latency_ms: float = 0
    prompt_tokens_est: int = 0
    status: str = "success"
    retrieval_hit_count: int = 0
    fallback_triggered: bool = False
    timestamp: str = ""


@dataclass
class QualityMetrics:
    """Quality metrics aggregate."""

    groundedness: float = 0.0       # % claims dựa trên context
    citation_accuracy: float = 0.0  # % citation đúng doc_id
    hallucination_rate: float = 0.0  # ngược groundedness


@dataclass
class RetrievalMetrics:
    """Retrieval performance metrics."""

    recall_at_k: float = 0.0  # k=5
    hit_rate: float = 0.0
    mrr: float = 0.0          # mean reciprocal rank


@dataclass
class MetricsCollector:
    """Thu thập và aggregate metrics."""

    requests: list[RequestMetrics] = field(default_factory=list)

    def record(self, metrics: RequestMetrics):
        self.requests.append(metrics)

    def latency_percentiles(self) -> dict:
        """Tính p50, p95, p99 latency."""
        if not self.requests:
            return {"p50": 0, "p95": 0, "p99": 0}

        latencies = sorted(r.latency_ms for r in self.requests)
        n = len(latencies)

        return {
            "p50": latencies[int(n * 0.5)],
            "p95": latencies[int(n * 0.95)],
            "p99": latencies[int(n * 0.99)],
        }

    def error_rate(self) -> float:
        """Tỷ lệ lỗi."""
        if not self.requests:
            return 0.0
        errors = sum(1 for r in self.requests if r.status != "success")
        return errors / len(self.requests)

    def fallback_rate(self) -> float:
        """Tỷ lệ fallback."""
        if not self.requests:
            return 0.0
        fallbacks = sum(1 for r in self.requests if r.fallback_triggered)
        return fallbacks / len(self.requests)

    def summary(self) -> dict:
        """Tổng hợp metrics."""
        percentiles = self.latency_percentiles()
        return {
            "total_requests": len(self.requests),
            "latency": percentiles,
            "error_rate": round(self.error_rate(), 4),
            "fallback_rate": round(self.fallback_rate(), 4),
        }


# SLO definitions
SLO = {
    "availability": {
        "uptime_monthly": 0.995,         # 99.5%
        "p95_latency_ms": 3000,
        "citation_accuracy_min": 0.90,
    },
    "quality": {
        "groundedness_min": 0.85,
        "citation_accuracy_min": 0.90,
        "fallback_rate_max": 0.12,
    },
    "operational": {
        "p50_latency_ms": 1200,
        "p95_latency_ms": 2800,
        "error_budget_incidents_month": 2,
    },
}


def check_slo_compliance(metrics_summary: dict) -> dict:
    """Kiểm tra metrics có đạt SLO không."""
    violations = []

    p95 = metrics_summary["latency"]["p95"]
    if p95 > SLO["availability"]["p95_latency_ms"]:
        violations.append(f"p95 latency {p95}ms > {SLO['availability']['p95_latency_ms']}ms")

    if metrics_summary["error_rate"] > 0.005:
        violations.append(f"Error rate {metrics_summary['error_rate']} > 0.5%")

    if metrics_summary["fallback_rate"] > SLO["quality"]["fallback_rate_max"]:
        violations.append(
            f"Fallback rate {metrics_summary['fallback_rate']} > {SLO['quality']['fallback_rate_max']}"
        )

    return {
        "compliant": len(violations) == 0,
        "violations": violations,
    }
