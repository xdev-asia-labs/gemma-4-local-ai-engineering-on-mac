.PHONY: setup ollama webui gateway rag eval test clean

# ─── Setup ───────────────────────────────────────────
setup:
	python -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

ollama:
	brew install ollama
	brew services start ollama
	ollama pull gemma4

webui:
	docker run -d \
		--name open-webui \
		-p 3000:8080 \
		-e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
		-v open-webui:/app/backend/data \
		--restart unless-stopped \
		ghcr.io/open-webui/open-webui:main

# ─── Services ────────────────────────────────────────
gateway:
	cd 02-api-gateway && uvicorn main:app --reload --port 8000

rag-ingest:
	cd 04-rag-pipeline && python ingest.py --docs-dir sample-docs/

# ─── Testing ─────────────────────────────────────────
test:
	pytest 03-prompt-contracts/tests/ -v
	pytest 06-eval-observability/tests/ -v

eval:
	cd 06-eval-observability && python eval_runner.py

# ─── Infrastructure ──────────────────────────────────
monitoring-up:
	docker compose -f infrastructure/docker/docker-compose.yml up -d

monitoring-down:
	docker compose -f infrastructure/docker/docker-compose.yml down

# ─── Cleanup ─────────────────────────────────────────
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .venv chroma_data vector_store
