"""RAG route — retrieval + generation."""

import time
from fastapi import APIRouter, Request
from models.schemas import RAGRequest, RAGResponse
from utils.ollama_client import generate

router = APIRouter()


def build_rag_prompt(context_chunks: list[dict], query: str) -> str:
    """Build prompt với context từ retrieval, có guardrails."""
    system = (
        "You are a helpful assistant. Answer strictly based on the provided context.\n\n"
        "INSTRUCTIONS:\n"
        "1. Answer ONLY using the context provided\n"
        "2. If context insufficient, respond: \"Không đủ dữ liệu trong knowledge base\"\n"
        "3. Always cite source as [doc_id — section]\n"
        "4. Do NOT make assumptions or infer beyond context\n\n"
        "CONTEXT:\n"
    )

    for chunk in context_chunks:
        system += (
            f"\n[{chunk['doc_id']}][{chunk['section']}]\n"
            f"{chunk['content']}\n---"
        )

    return f"{system}\n\nQuestion: {query}"


@router.post("/rag", response_model=RAGResponse)
async def rag_query(req: RAGRequest, request: Request):
    """
    RAG endpoint — tìm context rồi gọi Gemma 4.

    Placeholder: thay retrieval thật ở 04-rag-pipeline.
    """
    request_id = getattr(request.state, "request_id", "unknown")
    start = time.time()

    # TODO: thay bằng hybrid retrieval thật (xem 05-hybrid-retrieval/)
    mock_chunks = [
        {
            "doc_id": "demo-doc-01",
            "section": "Overview",
            "content": (
                "Đây là nội dung mẫu. Thay bằng retrieval pipeline thật "
                "sau khi hoàn thành bài 5 và 6."
            ),
        }
    ]

    prompt = build_rag_prompt(mock_chunks, req.query)
    result = await generate(prompt=prompt, model=req.model)

    latency_ms = (time.time() - start) * 1000

    return RAGResponse(
        answer=result.get("response", ""),
        model=req.model,
        latency_ms=round(latency_ms, 2),
        citations=[
            {"doc_id": c["doc_id"], "section": c["section"]}
            for c in mock_chunks
        ],
        retrieval_count=len(mock_chunks),
        request_id=request_id,
    )
