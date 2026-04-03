#!/usr/bin/env bash
# Setup Ollama + Gemma 4 + Open WebUI trên macOS Apple Silicon
set -euo pipefail

echo "=== Gemma 4 Local AI Stack Setup ==="

# ─── 1. Ollama ────────────────────────────────────────
if ! command -v ollama &>/dev/null; then
    echo "📦 Cài đặt Ollama..."
    brew install ollama
else
    echo "✅ Ollama đã cài đặt: $(ollama --version)"
fi

echo "🚀 Khởi động Ollama service..."
brew services start ollama 2>/dev/null || true

# Chờ Ollama sẵn sàng
echo "⏳ Chờ Ollama API..."
for i in $(seq 1 30); do
    if curl -s http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
        echo "✅ Ollama API sẵn sàng"
        break
    fi
    sleep 1
done

# ─── 2. Pull Gemma 4 ──────────────────────────────────
echo "📥 Pull model Gemma 4..."
ollama pull gemma4

echo "📋 Danh sách models:"
ollama list

# ─── 3. Open WebUI (Docker) ───────────────────────────
if command -v docker &>/dev/null; then
    echo "🐳 Khởi động Open WebUI..."
    docker rm -f open-webui 2>/dev/null || true
    docker run -d \
        --name open-webui \
        -p 3000:8080 \
        -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
        -v open-webui:/app/backend/data \
        --restart unless-stopped \
        ghcr.io/open-webui/open-webui:main
    echo "✅ Open WebUI: http://localhost:3000"
else
    echo "⚠️  Docker chưa cài. Bỏ qua Open WebUI."
fi

# ─── 4. Verify ────────────────────────────────────────
echo ""
echo "=== Verification ==="
echo "Ollama API: $(curl -s http://127.0.0.1:11434/api/tags | python3 -c 'import sys,json; d=json.load(sys.stdin); print(f"{len(d.get(\"models\",[]))} models loaded")' 2>/dev/null || echo 'N/A')"
echo ""
echo "🎉 Setup hoàn tất!"
echo "  - Chat trực tiếp: ollama run gemma4"
echo "  - Open WebUI:     http://localhost:3000"
echo "  - API endpoint:   http://127.0.0.1:11434/api/generate"
