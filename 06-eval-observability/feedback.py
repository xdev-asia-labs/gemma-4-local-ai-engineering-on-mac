"""User feedback logging."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

FEEDBACK_LOG = Path(__file__).parent / "results" / "feedback_log.jsonl"


FEEDBACK_TYPES = ["helpful", "not_helpful", "wrong_citation"]


def log_feedback(
    request_id: str,
    model: str,
    retrieved_docs: list[str],
    feedback_type: str,
    note: str = "",
):
    """
    Ghi nhận user feedback.

    Args:
        request_id: ID của request
        model: model đã dùng
        retrieved_docs: list doc_ids đã retrieve
        feedback_type: helpful | not_helpful | wrong_citation
        note: ghi chú thêm từ user
    """
    if feedback_type not in FEEDBACK_TYPES:
        raise ValueError(f"Invalid feedback type. Use: {FEEDBACK_TYPES}")

    entry = {
        "request_id": request_id,
        "model": model,
        "retrieval_count": len(retrieved_docs),
        "retrieved_docs": retrieved_docs,
        "feedback_type": feedback_type,
        "user_note": note,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    FEEDBACK_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(FEEDBACK_LOG, "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    logger.info(f"Feedback logged: {feedback_type} for {request_id}")


def get_feedback_stats() -> dict:
    """Thống kê feedback."""
    if not FEEDBACK_LOG.exists():
        return {"total": 0, "helpful": 0, "not_helpful": 0, "wrong_citation": 0}

    stats = {"total": 0, "helpful": 0, "not_helpful": 0, "wrong_citation": 0}

    with open(FEEDBACK_LOG) as f:
        for line in f:
            if line.strip():
                entry = json.loads(line)
                stats["total"] += 1
                ft = entry.get("feedback_type", "")
                if ft in stats:
                    stats[ft] += 1

    if stats["total"]:
        stats["helpful_rate"] = round(stats["helpful"] / stats["total"], 3)
    else:
        stats["helpful_rate"] = 0.0

    return stats
