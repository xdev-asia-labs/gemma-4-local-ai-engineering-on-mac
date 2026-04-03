"""Reranker — cross-encoder scoring cho top candidates."""

import logging

logger = logging.getLogger(__name__)


def should_use_reranker(query: str, top_k_scores: list[float]) -> bool:
    """
    Heuristics quyết định có dùng reranker không.
    Reranker có latency overhead (~500ms), dùng có điều kiện.
    """
    # H1: Query dài → cần reranker
    if len(query.split()) > 15:
        return True

    # H2: Score gap nhỏ → uncertainty cao → cần reranker
    if len(top_k_scores) > 1:
        gap = top_k_scores[0] - top_k_scores[-1]
        if gap < 0.3:
            return True

    return True  # Default: dùng reranker


def rerank(
    query: str,
    candidates: list[dict],
    top_k: int = 5,
    model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
) -> list[dict]:
    """
    Rerank candidates bằng cross-encoder.

    Args:
        query: câu hỏi
        candidates: list of {"id", "content", ...}
        top_k: số kết quả trả về
        model_name: cross-encoder model

    Returns:
        top_k candidates sorted by reranker score
    """
    try:
        from sentence_transformers import CrossEncoder

        model = CrossEncoder(model_name)
    except ImportError:
        logger.warning("sentence-transformers chưa cài. Skip reranking.")
        return candidates[:top_k]

    pairs = [(query, c["content"]) for c in candidates]
    scores = model.predict(pairs)

    # Gắn score vào candidates
    for candidate, score in zip(candidates, scores):
        candidate["rerank_score"] = float(score)

    # Sort by reranker score
    ranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)

    return ranked[:top_k]
