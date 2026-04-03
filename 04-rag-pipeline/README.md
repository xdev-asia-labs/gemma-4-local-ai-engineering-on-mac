# Phần 4: RAG Pipeline — Ingestion, Chunking, Vector Indexing

> Bài 5: Ingestion, chunking và vector indexing cho tiếng Việt

Pipeline xử lý tài liệu Markdown/PDF, chunk theo cấu trúc, embedding và lưu vào vector DB.

## Chạy

```bash
# Ingest sample docs
python ingest.py --docs-dir sample-docs/

# Query thử
python query.py "PostgreSQL backup là gì?"
```

## Cấu trúc

```
04-rag-pipeline/
├── ingest.py           # Entry point — ingest documents
├── chunking.py         # Semantic chunking theo heading
├── embedding.py        # Batch embedding với cache
├── vector_store.py     # ChromaDB wrapper
├── query.py            # Query interface
└── sample-docs/        # Tài liệu mẫu
    └── postgresql-backup.md
```
