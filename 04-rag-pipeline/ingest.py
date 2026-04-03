"""Ingest documents → chunk → embed → store."""

import argparse
import hashlib
import logging
from pathlib import Path

from chunking import chunk_document
from embedding import embed_texts
from vector_store import upsert_chunks

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def generate_doc_id(filepath: str) -> str:
    """Tạo doc_id từ filepath."""
    return hashlib.md5(filepath.encode()).hexdigest()[:12]


def ingest_markdown(filepath: Path) -> list[dict]:
    """Đọc một file Markdown, chunk, embed và trả list chunks."""
    text = filepath.read_text(encoding="utf-8")
    doc_id = generate_doc_id(str(filepath))

    logger.info(f"Processing: {filepath.name} (doc_id={doc_id})")

    # Chunk
    chunks = chunk_document(text, doc_id=doc_id, source=str(filepath))
    logger.info(f"  → {len(chunks)} chunks")

    if not chunks:
        return []

    # Embed
    texts = [c.content for c in chunks]
    embeddings = embed_texts(texts)

    # Prepare for vector store
    results = []
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        results.append(
            {
                "id": f"{doc_id}_chunk_{i:03d}",
                "content": chunk.content,
                "embedding": emb,
                "doc_id": chunk.doc_id,
                "title": chunk.title,
                "section": chunk.section,
                "source": chunk.source,
                "language": chunk.language,
            }
        )

    return results


def ingest_directory(docs_dir: Path):
    """Ingest toàn bộ .md files trong thư mục."""
    md_files = sorted(docs_dir.glob("**/*.md"))
    logger.info(f"Found {len(md_files)} Markdown files in {docs_dir}")

    all_chunks = []
    for filepath in md_files:
        chunks = ingest_markdown(filepath)
        all_chunks.extend(chunks)

    if all_chunks:
        upsert_chunks(all_chunks, collection_name="staging_index")
        logger.info(f"Total: {len(all_chunks)} chunks ingested to staging_index")
    else:
        logger.warning("No chunks to ingest")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest documents to vector store")
    parser.add_argument("--docs-dir", type=str, default="sample-docs", help="Thư mục chứa documents")
    args = parser.parse_args()

    ingest_directory(Path(args.docs_dir))
