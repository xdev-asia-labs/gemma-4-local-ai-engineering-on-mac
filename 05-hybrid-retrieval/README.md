# Phần 5: Hybrid Retrieval — BM25 + Vector + Reranker

> Bài 6: Hybrid Retrieval — BM25 + Vector + Reranker

Kết hợp lexical (BM25) và semantic (vector) retrieval bằng RRF, thêm reranker tăng precision.

## Pipeline

```
Query
  ├── BM25 lexical search → top 20
  ├── Vector semantic search → top 20
  └── RRF Fusion → top 25
        └── Reranker → top 5 contexts
              └── Prompt + Gemma 4 → Answer
```

## Chạy

```bash
python pipeline.py "Cách setup WAL archiving?"
```
