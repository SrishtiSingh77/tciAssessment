import hashlib
from dataclasses import dataclass

import numpy as np
import requests

from app.config import get_settings


settings = get_settings()


@dataclass
class SemanticMatch:
    similarity: float


def semantic_similarity(jd_text: str, candidate_text: str) -> SemanticMatch:
    jd_vec = _embed(jd_text)
    candidate_vec = _embed(candidate_text)
    denom = float(np.linalg.norm(jd_vec) * np.linalg.norm(candidate_vec))
    score = 0.0 if denom == 0 else float(np.dot(jd_vec, candidate_vec) / denom)
    return SemanticMatch(similarity=max(0.0, min(1.0, (score + 1) / 2)))


def _embed(text: str) -> np.ndarray:
    if settings.gemini_api_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/{settings.gemini_embedding_model}:embedContent"
            response = requests.post(
                url,
                params={"key": settings.gemini_api_key},
                json={"content": {"parts": [{"text": text[:8000]}]}},
                timeout=60,
            )
            response.raise_for_status()
            return np.array(response.json()["embedding"]["values"], dtype=np.float32)
        except Exception:
            return _local_hash_embedding(text)
    return _local_hash_embedding(text)


def _local_hash_embedding(text: str, dimensions: int = 384) -> np.ndarray:
    vector = np.zeros(dimensions, dtype=np.float32)
    for token in text.lower().split():
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:2], "big") % dimensions
        vector[index] += 1
    return vector
