"""Full hybrid retrieval pipeline: BM25 + Vector + RRF + Reranker."""

import argparse
import logging
import sys
from pathlib import Path

# Add parent for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "04-rag-pipeline"))

from bm25_search import BM25Index
from rrf_fusion import rrf_fuse
from reranker import should_use_reranker, rerank

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


# Retrieval config
RETRIEVAL_PARAMS = {
    "bm25_top_k": 20,
    "vector_top_k": 20,
    "rrf_k": 60,
    "reranker_top_k": 5,
    "use_reranker": True,
}


def hybrid_search(
    query: str,
    bm25_index: BM25Index,
    documents: list[dict],
    top_k: int = 5,
) -> list[dict]:
    """
    Full pipeline:
    1. BM25 → top 20
    2. Vector → top 20
    3. RRF fusion
    4. Conditional reranker → top 5
    """
    # Step 1: BM25 lexical search
    bm25_results = bm25_index.search(query, top_k=RETRIEVAL_PARAMS["bm25_top_k"])
    logger.info(f"BM25: {len(bm25_results)} results")

    # Step 2: Vector search (import from rag pipeline)
    try:
        from embedding import embed_texts
        from vector_store import query_similar

        query_emb = embed_texts([query])[0]
        vector_hits = query_similar(query_emb, top_k=RETRIEVAL_PARAMS["vector_top_k"])
        vector_results = [h["id"] for h in vector_hits]
        vector_scores = [1 - h["distance"] for h in vector_hits]
    except Exception as e:
        logger.warning(f"Vector search failed: {e}. Using BM25 only.")
        vector_results = []
        vector_scores = []

    logger.info(f"Vector: {len(vector_results)} results")

    # Step 3: RRF fusion
    fused = rrf_fuse(
        [bm25_results, vector_results],
        k=RETRIEVAL_PARAMS["rrf_k"],
    )
    fused_ids = [doc_id for doc_id, _ in fused[:25]]
    logger.info(f"RRF fused: {len(fused_ids)} candidates")

    # Step 4: Resolve full documents
    doc_map = {d["id"]: d for d in documents}
    candidates = [doc_map[did] for did in fused_ids if did in doc_map]

    # Step 5: Conditional reranker
    if RETRIEVAL_PARAMS["use_reranker"] and should_use_reranker(query, vector_scores):
        logger.info("Applying reranker...")
        candidates = rerank(query, candidates, top_k=top_k)
    else:
        candidates = candidates[:top_k]

    return candidates


def build_rag_prompt(context_chunks: list[dict], query: str) -> str:
    """Build prompt có guardrails."""
    system = (
        "You are a helpful assistant. Answer strictly based on the provided context.\n\n"
        "INSTRUCTIONS:\n"
        "1. Answer ONLY using the context provided\n"
        "2. If context insufficient, respond: \"Không đủ dữ liệu trong knowledge base\"\n"
        "3. Always cite source as [doc_id — section]\n"
        "4. Do NOT make assumptions beyond context\n\n"
        "CONTEXT:\n"
    )

    for chunk in context_chunks:
        doc_id = chunk.get("doc_id", chunk.get("id", "unknown"))
        section = chunk.get("section", chunk.get("metadata", {}).get("section", ""))
        content = chunk.get("content", "")
        system += f"\n[{doc_id}][{section}]\n{content}\n---"

    return f"{system}\n\nQuestion: {query}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hybrid Retrieval Pipeline")
    parser.add_argument("query", type=str, help="Câu hỏi tìm kiếm")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    # Demo với mock data
    demo_docs = [
        {"id": "doc1", "content": "PostgreSQL backup sử dụng pg_dump cho logical backup"},
        {"id": "doc2", "content": "WAL archiving cho phép Point-in-Time Recovery"},
        {"id": "doc3", "content": "pg_basebackup tạo physical backup cho replication"},
    ]

    bm25 = BM25Index()
    bm25.build(demo_docs)

    results = hybrid_search(args.query, bm25, demo_docs, top_k=args.top_k)

    print(f"\n=== Top {len(results)} results ===")
    for i, r in enumerate(results, 1):
        score = r.get("rerank_score", "N/A")
        print(f"[{i}] {r['id']}: {r['content'][:100]}... (score: {score})")

    prompt = build_rag_prompt(results, args.query)
    print(f"\n=== Generated Prompt (first 500 chars) ===")
    print(prompt[:500])
