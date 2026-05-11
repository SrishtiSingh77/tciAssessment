import logging
import re


PROMPT_ATTACK_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"system prompt",
    r"developer message",
    r"you are now",
    r"act as",
    r"jailbreak",
    r"do not follow",
    r"reveal.*(secret|key|prompt)",
]


def sanitize_for_ai(text: str) -> str:
    cleaned = text.replace("\x00", " ")
    for pattern in PROMPT_ATTACK_PATTERNS:
        cleaned = re.sub(pattern, "[removed instruction]", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", cleaned).strip()[:24000]


def mask_pii(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "***@***", text)
    return re.sub(r"(\+?\d[\d\s().-]{7,}\d)", "***-***", text)


class PiiSafeFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        record.msg = mask_pii(str(record.msg))
        return super().format(record)

