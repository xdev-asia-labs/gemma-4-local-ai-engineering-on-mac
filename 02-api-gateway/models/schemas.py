"""Pydantic schemas cho request/response."""

from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    prompt: str = Field(..., max_length=10000, description="User prompt")
    model: str = Field(default="gemma4", description="Model name")
    timeout: int = Field(default=90, ge=5, le=300, description="Timeout giây")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=1, le=8192)


class ChatResponse(BaseModel):
    answer: str
    model: str
    latency_ms: float
    degraded_mode: bool = False
    request_id: str


class RAGRequest(BaseModel):
    query: str = Field(..., max_length=5000)
    model: str = Field(default="gemma4")
    top_k: int = Field(default=5, ge=1, le=20)


class RAGResponse(BaseModel):
    answer: str
    model: str
    latency_ms: float
    citations: list[dict] = []
    retrieval_count: int = 0
    request_id: str


class HealthResponse(BaseModel):
    status: str
    ollama_connected: bool
    models_available: list[str] = []
