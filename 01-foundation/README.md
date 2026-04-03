# Phần 1: Foundation — Gemma 4 Local Stack

> Bài 1: Thiết kế local AI architecture cho team dev
> Bài 2: Setup Gemma 4 với Ollama và Open WebUI trên Mac

## Kiến trúc 4 lớp

```
┌─────────────────────────────────────────────────┐
│  Client Layer                                    │
│  Web Chat │ VS Code Extension │ CLI │ API Client │
├─────────────────────────────────────────────────┤
│  Application Layer                               │
│  API Gateway │ Policy │ Logging │ Tracing        │
├─────────────────────────────────────────────────┤
│  Model Layer                                     │
│  Ollama Runtime │ Gemma 4 │ Fallback Models      │
├─────────────────────────────────────────────────┤
│  Knowledge Layer                                 │
│  Docs │ Embeddings │ Vector DB │ BM25 Index      │
└─────────────────────────────────────────────────┘
```

## Setup nhanh

```bash
# Cài Ollama
brew install ollama
brew services start ollama

# Kiểm tra
curl http://127.0.0.1:11434/api/tags

# Pull Gemma 4
ollama pull gemma4
ollama run gemma4

# Open WebUI qua Docker
docker run -d \
  --name open-webui \
  -p 3000:8080 \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  -v open-webui:/app/backend/data \
  --restart unless-stopped \
  ghcr.io/open-webui/open-webui:main
```

## Model Presets gợi ý

| Preset | Temperature | Mục đích |
|--------|------------|----------|
| Coding | 0.1–0.3 | Code generation, review |
| Summarization | 0.4–0.6 | Tóm tắt tài liệu |
| Extraction | 0.0–0.2 | Trích xuất JSON cố định |

## Monitoring cơ bản

```bash
# Kiểm tra RAM / swap
vm_stat | head -5
sysctl hw.memsize

# Kiểm tra Ollama health
curl -s http://127.0.0.1:11434/api/tags | python3 -m json.tool
```
