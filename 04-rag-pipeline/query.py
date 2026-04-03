"""Query interface cho RAG pipeline."""

import argparse
import logging

from embedding import embed_texts
from vector_store import query_similar

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def search(query: str, top_k: int = 5) -> list[dict]:
    """Vector search cho một câu query."""
    query_emb = embed_texts([query])[0]
    results = query_similar(query_emb, top_k=top_k)
    return results


def format_results(results: list[dict]) -> str:
    """Format kết quả tìm kiếm."""
    if not results:
        return "Không tìm thấy kết quả."

    output = []
    for i, r in enumerate(results, 1):
        meta = r["metadata"]
        output.append(
            f"[{i}] {meta['doc_id']} — {meta['section']}\n"
            f"    Score: {1 - r['distance']:.3f}\n"
            f"    Source: {meta['source']}\n"
            f"    {r['content'][:200]}...\n"
        )
    return "\n".join(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Query RAG pipeline")
    parser.add_argument("query", type=str, help="Câu hỏi tìm kiếm")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    results = search(args.query, top_k=args.top_k)
    print(format_results(results))
