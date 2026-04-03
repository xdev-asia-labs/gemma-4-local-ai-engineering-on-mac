"""Fallback strategy khi primary model timeout/lỗi."""

import logging
from config import FALLBACK_MODEL

logger = logging.getLogger(__name__)


class FallbackResult:
    def __init__(self, answer: str, model: str, degraded: bool = False):
        self.answer = answer
        self.model = model
        self.degraded = degraded


async def with_fallback(primary_fn, fallback_fn=None) -> FallbackResult:
    """
    Thử primary function trước, nếu lỗi thì chuyển sang fallback model.

    Flow:
    1. Gọi primary model → trả kết quả bình thường
    2. Primary timeout/lỗi → gọi fallback model (lighter)
    3. Cả hai lỗi → trả thông báo degraded
    """
    try:
        result = await primary_fn()
        return FallbackResult(
            answer=result.get("response", ""),
            model=result.get("model", "unknown"),
        )
    except Exception as primary_err:
        logger.warning(f"Primary model failed: {primary_err}. Trying fallback...")

        if fallback_fn:
            try:
                result = await fallback_fn()
                return FallbackResult(
                    answer=result.get("response", ""),
                    model=FALLBACK_MODEL,
                    degraded=True,
                )
            except Exception as fallback_err:
                logger.error(f"Fallback also failed: {fallback_err}")

        return FallbackResult(
            answer="Service tạm thời không khả dụng. Vui lòng thử lại sau.",
            model="none",
            degraded=True,
        )
