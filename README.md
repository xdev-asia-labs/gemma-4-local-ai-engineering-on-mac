# Gemma 4 Local AI Engineering trên Mac

> Demo code cho series [Gemma 4 Local AI Engineering trên Mac](https://xdev.asia/series/gemma-4-local-ai-engineering-tren-mac) trên xDev.asia

Series thực chiến xây dựng local AI stack với Gemma 4 trên Apple Silicon theo chuẩn engineering. Từ setup Ollama, API integration, RAG pipeline, hybrid retrieval, đến observability và hardening cho môi trường nội bộ.

## Cấu trúc project

```
├── 01-foundation/           # Bài 1-2: Kiến trúc & Setup Ollama + Open WebUI
├── 02-api-gateway/          # Bài 3: FastAPI gateway cho Gemma 4
├── 03-prompt-contracts/     # Bài 4: Prompt contracts, JSON schema & regression test
├── 04-rag-pipeline/         # Bài 5: Ingestion, chunking, vector indexing
├── 05-hybrid-retrieval/     # Bài 6: BM25 + Vector + Reranker
├── 06-eval-observability/   # Bài 7: Eval framework, observability & SLO
├── 07-hardening/            # Bài 8: Security, PII, backup & go-live
└── infrastructure/          # Docker, monitoring configs
```

## Prerequisites

- Mac Apple Silicon (M1+), RAM khuyến nghị 24GB+
- Python 3.11+
- [Ollama](https://ollama.com) đã cài đặt
- Docker (cho Open WebUI và monitoring)

## Quick Start

```bash
# 1. Clone và setup
git clone https://github.com/xdev-asia-labs/gemma-4-local-ai-engineering-on-mac.git
cd gemma-4-local-ai-engineering-on-mac
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Pull model Gemma 4
ollama pull gemma4

# 3. Chạy API gateway
cd 02-api-gateway
uvicorn main:app --reload --port 8000

# 4. Chạy RAG pipeline
cd ../04-rag-pipeline
python ingest.py --docs-dir sample-docs/
```

## Bài viết liên quan

- [Gemma 4: Mô hình AI mở mạnh nhất Google](https://xdev.asia/blog/gemma-4-mo-hinh-ai-mo-manh-nhat-google-agentic-edge)

## License

MIT © [xDev.asia](https://xdev.asia)
