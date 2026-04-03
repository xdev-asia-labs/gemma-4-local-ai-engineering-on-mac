"""PII Detection — phát hiện và mask thông tin nhạy cảm trước khi gửi tới model."""

import re
import logging

logger = logging.getLogger(__name__)

PII_PATTERNS = {
    "email": r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    "phone": r"\+?[\d\s\-\(\)]{10,}",
    "ssn": r"\d{3}-\d{2}-\d{4}",
    "card": r"\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}",
    "git_token": r"ghp_[a-zA-Z0-9]{36}",
    "cmnd": r"\d{9}|\d{12}",  # CMND/CCCD Việt Nam
}


def detect_pii(text: str) -> list[dict]:
    """
    Phát hiện PII trong text.

    Returns:
        list of {"type": str, "value": str, "start": int, "end": int}
    """
    detections = []
    for pii_type, pattern in PII_PATTERNS.items():
        for match in re.finditer(pattern, text):
            detections.append(
                {
                    "type": pii_type,
                    "value": match.group(),
                    "start": match.start(),
                    "end": match.end(),
                }
            )
    return detections


def mask_pii(text: str) -> tuple[str, list[str]]:
    """
    Mask PII trong text trước khi gửi tới model.

    Returns:
        (masked_text, list of detected PII types)
    """
    detected_types = set()
    masked = text

    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, masked):
            detected_types.add(pii_type)
            masked = re.sub(pattern, f"[{pii_type.upper()}]", masked)

    if detected_types:
        logger.warning(f"PII detected and masked: {detected_types}")

    return masked, list(detected_types)


def check_prompt(user_prompt: str) -> tuple[str, list[str]]:
    """
    Kiểm tra và mask PII trong user prompt trước khi gửi tới model.

    Returns:
        (safe_prompt, detected_pii_types)
    """
    return mask_pii(user_prompt)


# ─── Demo ─────────────────────────────────────────────
if __name__ == "__main__":
    test_inputs = [
        "Email anh Duy là duy@example.com, số điện thoại +84 912 345 678",
        "CCCD: 012345678901, thẻ visa 4532-1234-5678-9012",
        "Token GitHub: ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghij",
        "Nội dung bình thường không có thông tin nhạy cảm.",
    ]

    for text in test_inputs:
        masked, types = mask_pii(text)
        print(f"Original:  {text}")
        print(f"Masked:    {masked}")
        print(f"Detected:  {types}")
        print()
