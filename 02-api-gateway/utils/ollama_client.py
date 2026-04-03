"""Ollama HTTP client với timeout và retry."""

import httpx
import logging
from config import OLLAMA_BASE_URL, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


async def generate(
    prompt: str,
    model: str = "gemma4",
    timeout: int = REQUEST_TIMEOUT,
    temperature: float = 0.7,
    max_tokens: int = 2048,
) -> dict:
    """Gọi Ollama /api/generate (non-streaming)."""
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
            },
        )
        resp.raise_for_status()
        return resp.json()


async def list_models() -> list[str]:
    """Lấy danh sách models đã pull."""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            resp.raise_for_status()
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception as e:
        logger.error(f"Cannot list models: {e}")
        return []


async def health_check() -> bool:
    """Kiểm tra Ollama có chạy không."""
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return resp.status_code == 200
    except Exception:
        return False
