"""Gemma 4 API Gateway — FastAPI application."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.chat import router as chat_router
from routes.rag import router as rag_router
from middleware.auth import AuthMiddleware
from middleware.logging_mw import LoggingMiddleware
from utils.ollama_client import health_check, list_models
from models.schemas import HealthResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)

app = FastAPI(
    title="Gemma 4 Local AI Gateway",
    description="API Gateway cho Gemma 4 chạy local qua Ollama",
    version="1.0.0",
)

# Middleware (order matters — outermost first)
app.add_middleware(LoggingMiddleware)
app.add_middleware(AuthMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(chat_router, tags=["Chat"])
app.include_router(rag_router, tags=["RAG"])


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health():
    """Health check — kiểm tra Ollama connection và models."""
    connected = await health_check()
    models = await list_models() if connected else []
    return HealthResponse(
        status="ok" if connected else "degraded",
        ollama_connected=connected,
        models_available=models,
    )
