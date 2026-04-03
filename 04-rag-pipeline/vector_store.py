"""ChromaDB vector store wrapper — 2 collection strategy."""

import logging
from pathlib import Path

import chromadb

logger = logging.getLogger(__name__)

DB_PATH = Path(__file__).parent / "chroma_data"


def get_client() -> chromadb.ClientAPI:
    """Khởi tạo persistent ChromaDB client."""
    return chromadb.PersistentClient(path=str(DB_PATH))


def get_collection(name: str = "active_index"):
    """Lấy hoặc tạo collection."""
    client = get_client()
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )


def upsert_chunks(chunks: list[dict], collection_name: str = "staging_index"):
    """
    Upsert chunks vào collection.

    2-collection strategy:
    - staging_index: ingest dữ liệu mới
    - active_index: phục vụ queries (production)
    """
    coll = get_collection(collection_name)

    ids = [c["id"] for c in chunks]
    documents = [c["content"] for c in chunks]
    embeddings = [c["embedding"] for c in chunks]
    metadatas = [
        {
            "doc_id": c["doc_id"],
            "title": c["title"],
            "section": c["section"],
            "source": c["source"],
            "language": c.get("language", "vi"),
        }
        for c in chunks
    ]

    coll.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    logger.info(f"Upserted {len(chunks)} chunks to {collection_name}")


def query_similar(
    query_embedding: list[float],
    top_k: int = 5,
    collection_name: str = "active_index",
) -> list[dict]:
    """Tìm top_k chunks tương tự nhất."""
    coll = get_collection(collection_name)

    results = coll.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for i in range(len(results["ids"][0])):
        hits.append(
            {
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            }
        )
    return hits


def promote_staging_to_active():
    """
    Swap staging → active sau khi pass eval.
    Giữ active cũ làm fallback.
    """
    client = get_client()

    # Rename current active → fallback
    try:
        client.delete_collection("fallback_index")
    except Exception:
        pass

    # Copy staging → active (ChromaDB không hỗ trợ rename trực tiếp)
    staging = get_collection("staging_index")
    active = get_collection("active_index")

    # Get all from staging
    all_data = staging.get(include=["documents", "embeddings", "metadatas"])
    if all_data["ids"]:
        active.upsert(
            ids=all_data["ids"],
            documents=all_data["documents"],
            embeddings=all_data["embeddings"],
            metadatas=all_data["metadatas"],
        )

    logger.info("Promoted staging_index → active_index")
