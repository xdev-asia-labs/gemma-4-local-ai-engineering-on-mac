"""Reciprocal Rank Fusion — kết hợp kết quả từ nhiều retrievers."""


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """
    Fuse multiple ranking lists bằng Reciprocal Rank Fusion.

    RRF formula: score(doc) = Σ 1 / (k + rank_i)

    Args:
        rankings: list of ranked doc_id lists từ các retrievers
        k: RRF parameter (thường là 60)

    Returns:
        list of (doc_id, score) sorted by score descending
    """
    scores: dict[str, float] = {}

    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            if doc_id not in scores:
                scores[doc_id] = 0.0
            scores[doc_id] += 1.0 / (k + rank)

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return ranked
