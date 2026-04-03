"""API Key authentication middleware."""

import logging
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from config import API_KEYS

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Kiểm tra API key trong header Authorization.
    Bỏ qua nếu API_KEYS chưa cấu hình (dev mode).
    """

    async def dispatch(self, request: Request, call_next):
        # Skip auth cho health check
        if request.url.path in ("/health", "/docs", "/openapi.json"):
            return await call_next(request)

        # Skip nếu chưa cấu hình API keys (dev mode)
        if not API_KEYS:
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing API key")

        api_key = auth_header.removeprefix("Bearer ")
        if api_key not in API_KEYS:
            logger.warning(f"Invalid API key attempt from {request.client.host}")
            raise HTTPException(status_code=403, detail="Invalid API key")

        return await call_next(request)
