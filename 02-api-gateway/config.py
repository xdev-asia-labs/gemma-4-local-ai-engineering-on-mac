"""Gemma 4 API Gateway — Cấu hình runtime."""

import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gemma4")
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "gemma4:2b")

# Policy
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "90"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
MAX_PROMPT_LENGTH = int(os.getenv("MAX_PROMPT_LENGTH", "10000"))
RATE_LIMIT_RPM = int(os.getenv("RATE_LIMIT_RPM", "60"))

# Allowed models whitelist (mở rộng qua env ALLOWED_MODELS)
_extra = set(filter(None, os.getenv("ALLOWED_MODELS", "").split(",")))
ALLOWED_MODELS = {"gemma4", "gemma4:2b", "gemma4:9b"} | _extra

# API Keys (in production, use a secrets manager)
API_KEYS = set(filter(None, os.getenv("API_KEYS", "").split(",")))
