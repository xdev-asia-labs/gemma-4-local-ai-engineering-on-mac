"""Chat route — gọi Gemma 4 qua Ollama."""

import time
from fastapi import APIRouter, Request, HTTPException
from models.schemas import ChatRequest, ChatResponse
from utils.ollama_client import generate
from utils.retry import with_retry
from utils.fallback import with_fallback
from config import ALLOWED_MODELS, FALLBACK_MODEL

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, request: Request):
    """
    Chat endpoint — gọi Gemma 4, có retry + fallback.

    Policy:
    - Model phải nằm trong whitelist
    - Timeout mặc định 90s
    - Retry tối đa 3 lần
    - Fallback sang model nhẹ nếu primary lỗi
    """
    if req.model not in ALLOWED_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Model '{req.model}' not allowed. Use: {ALLOWED_MODELS}",
        )

    request_id = getattr(request.state, "request_id", "unknown")
    start = time.time()

    result = await with_fallback(
        primary_fn=lambda: with_retry(
            lambda: generate(
                prompt=req.prompt,
                model=req.model,
                timeout=req.timeout,
                temperature=req.temperature,
                max_tokens=req.max_tokens,
            )
        ),
        fallback_fn=lambda: generate(
            prompt=req.prompt,
            model=FALLBACK_MODEL,
            timeout=req.timeout,
        ),
    )

    latency_ms = (time.time() - start) * 1000

    return ChatResponse(
        answer=result.answer,
        model=result.model,
        latency_ms=round(latency_ms, 2),
        degraded_mode=result.degraded,
        request_id=request_id,
    )
