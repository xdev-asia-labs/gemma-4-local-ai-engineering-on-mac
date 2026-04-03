# Phần 2: API Gateway cho Gemma 4

> Bài 3: Xây API gateway cho Gemma 4 và policy tầng ứng dụng

FastAPI gateway tích hợp Ollama, có timeout, retry, fallback, structured logging.

## Chạy

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Endpoints

| Method | Path | Mô tả |
|--------|------|--------|
| POST | `/chat` | Chat cơ bản (không RAG) |
| POST | `/rag` | Q&A có retrieval |
| GET | `/health` | Health check |

## Cấu trúc

```
02-api-gateway/
├── main.py              # FastAPI app + CORS
├── config.py            # Cấu hình runtime
├── models/
│   └── schemas.py       # Pydantic request/response
├── routes/
│   ├── chat.py          # Chat endpoint
│   └── rag.py           # RAG endpoint
├── middleware/
│   ├── auth.py          # API key xác thực
│   └── logging_mw.py    # Request/response logging
└── utils/
    ├── ollama_client.py # Gọi Ollama API
    ├── retry.py         # Retry logic
    └── fallback.py      # Fallback strategy
```
