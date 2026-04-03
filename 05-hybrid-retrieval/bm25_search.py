"""BM25 lexical search."""

import logging
from rank_bm25 import BM25Okapi

logger = logging.getLogger(__name__)


class BM25Index:
    """BM25 index cho lexical search."""

    def __init__(self):
        self.corpus = []
        self.doc_ids = []
        self.bm25 = None

    def build(self, documents: list[dict]):
        """
        Build BM25 index từ documents.

        Args:
            documents: list of {"id": str, "content": str, ...}
        """
        self.corpus = [doc["content"].lower().split() for doc in documents]
        self.doc_ids = [doc["id"] for doc in documents]
        self.bm25 = BM25Okapi(self.corpus)
        logger.info(f"Built BM25 index with {len(self.corpus)} documents")

    def search(self, query: str, top_k: int = 20) -> list[str]:
        """
        Tìm top_k doc_ids theo BM25 score.

        Returns:
            list of doc_ids sorted by relevance
        """
        if not self.bm25:
            return []

        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)

        # Rank by score descending
        ranked = sorted(
            zip(self.doc_ids, scores),
            key=lambda x: x[1],
            reverse=True,
        )

        return [doc_id for doc_id, score in ranked[:top_k] if score > 0]
