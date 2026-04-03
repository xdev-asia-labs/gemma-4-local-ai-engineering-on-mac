"""Batch embedding với caching theo content hash."""

import hashlib
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

CACHE_DIR = Path(__file__).parent / ".embedding_cache"


def content_hash(text: str) -> str:
    """SHA-256 hash của content để cache."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def get_cached(text: str) -> list[float] | None:
    """Lấy embedding từ cache nếu có."""
    CACHE_DIR.mkdir(exist_ok=True)
    cache_file = CACHE_DIR / f"{content_hash(text)}.json"
    if cache_file.exists():
        with open(cache_file) as f:
            return json.load(f)
    return None


def set_cache(text: str, embedding: list[float]):
    """Lưu embedding vào cache."""
    CACHE_DIR.mkdir(exist_ok=True)
    cache_file = CACHE_DIR / f"{content_hash(text)}.json"
    with open(cache_file, "w") as f:
        json.dump(embedding, f)


def embed_texts(texts: list[str], batch_size: int = 32) -> list[list[float]]:
    """
    Embed danh sách texts, có cache.
    Sử dụng sentence-transformers cho tiếng Việt.
    """
    try:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("all-MiniLM-L6-v2")
    except ImportError:
        logger.warning(
            "sentence-transformers chưa cài. Dùng Ollama embedding fallback."
        )
        return _embed_via_ollama(texts)

    results = []
    uncached_indices = []
    uncached_texts = []

    # Check cache
    for i, text in enumerate(texts):
        cached = get_cached(text)
        if cached:
            results.append((i, cached))
        else:
            uncached_indices.append(i)
            uncached_texts.append(text)

    logger.info(
        f"Embedding: {len(texts)} total, {len(uncached_texts)} uncached"
    )

    # Embed uncached in batches
    if uncached_texts:
        for start in range(0, len(uncached_texts), batch_size):
            batch = uncached_texts[start : start + batch_size]
            embeddings = model.encode(batch).tolist()
            for j, emb in enumerate(embeddings):
                idx = uncached_indices[start + j]
                results.append((idx, emb))
                set_cache(batch[j], emb)

    # Sort by original index
    results.sort(key=lambda x: x[0])
    return [emb for _, emb in results]


def _embed_via_ollama(texts: list[str]) -> list[list[float]]:
    """Fallback: dùng Ollama embedding API."""
    import httpx

    embeddings = []
    for text in texts:
        resp = httpx.post(
            "http://127.0.0.1:11434/api/embed",
            json={"model": "gemma4", "input": text},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        embeddings.append(data["embeddings"][0])

    return embeddings
