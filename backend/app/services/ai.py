from __future__ import annotations

import json
import logging
import re
from typing import List, Optional, Type, TypeVar

import requests
from pydantic import BaseModel

from app.config import get_settings
from app.schemas import CandidateProfile, JobDescription
from app.utils.security import sanitize_for_ai


T = TypeVar("T", bound=BaseModel)
settings = get_settings()
logger = logging.getLogger(__name__)


JD_PROMPT = """Extract a structured job description from the text below.
Return only valid JSON matching this schema:
{
  "required_skills": ["string"],
  "preferred_skills": ["string"],
  "experience_required": "string",
  "education": "string",
  "certifications": ["string"],
  "communication": "string"
}
Text:
{text}
"""

RESUME_PROMPT = """Extract a structured candidate profile from the resume below.
Return only valid JSON matching this schema:
{
  "name": "string",
  "email": "email or null",
  "phone": "string or null",
  "linkedin_url": "string or null",
  "skills": ["string"],
  "experience": "string",
  "education": "string",
  "certifications": ["string"],
  "projects": ["string"],
  "linkedin_summary": "string",
  "communication_quality_summary": "string"
}
Text:
{text}
"""


def ai_status() -> dict:
    return {
        "gemini_configured": bool(settings.gemini_api_key),
        "model": settings.gemini_model,
        "embedding_model": settings.gemini_embedding_model,
    }


def parse_job_description(text: str) -> JobDescription:
    return _generate_json(_with_text(JD_PROMPT, sanitize_for_ai(text)), JobDescription) or _heuristic_jd(text)


def parse_resume(text: str) -> CandidateProfile:
    return _generate_json(_with_text(RESUME_PROMPT, sanitize_for_ai(text)), CandidateProfile) or _heuristic_resume(text)


def _with_text(template: str, text: str) -> str:
    return template.replace("{text}", text)


def _generate_json(prompt: str, schema: Type[T]) -> Optional[T]:
    if not settings.gemini_api_key:
        return None
    try:
        text = _gemini_generate(prompt)
        payload = _extract_json(text)
        return schema.model_validate(payload)
    except Exception as exc:
        logger.warning("Gemini structured extraction failed; using fallback parser. Reason: %s", exc)
        return None


def _gemini_generate(prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    response = requests.post(
        url,
        params={"key": settings.gemini_api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json",
            },
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _extract_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("No JSON object returned")
        return json.loads(match.group(0))


def _keyword_hits(text: str) -> List[str]:
    keywords = [
        "python", "react", "fastapi", "sql", "machine learning", "ai", "nlp", "langchain",
        "tensorflow", "pytorch", "excel", "communication", "leadership", "aws", "docker",
        "javascript", "typescript", "data analysis", "api", "git",
    ]
    lower = text.lower()
    return sorted({keyword.title() for keyword in keywords if keyword in lower})


def _heuristic_jd(text: str) -> JobDescription:
    skills = _keyword_hits(text)
    certs = re.findall(r"(?:certified|certification in)\s+([A-Za-z0-9 +#.-]+)", text, flags=re.I)
    exp = re.search(r"(\d+\+?\s*(?:years|yrs)[^.,\n]*)", text, flags=re.I)
    return JobDescription(
        required_skills=skills[:8],
        preferred_skills=skills[8:],
        experience_required=exp.group(1) if exp else "Not specified",
        education="Degree or equivalent experience",
        certifications=[cert.strip() for cert in certs[:5]],
        communication="Clear written and verbal communication",
    )


def _heuristic_resume(text: str) -> CandidateProfile:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone_match = re.search(r"\+?\d[\d\s().-]{7,}\d", text)
    linkedin_match = re.search(r"https?://(?:www\.)?linkedin\.com/[^\s)]+", text, flags=re.I)
    name = lines[0][:80] if lines else "Unknown Candidate"
    return CandidateProfile(
        name=name,
        email=email_match.group(0) if email_match else None,
        phone=phone_match.group(0) if phone_match else None,
        linkedin_url=linkedin_match.group(0) if linkedin_match else None,
        skills=_keyword_hits(text),
        experience=" ".join(lines[:8])[:700],
        education="; ".join(line for line in lines if "degree" in line.lower() or "university" in line.lower())[:300],
        certifications=re.findall(r"(?:certified|certification)\s+([A-Za-z0-9 +#.-]+)", text, flags=re.I)[:5],
        projects=[line for line in lines if "project" in line.lower()][:5],
        linkedin_summary=_linkedin_summary(lines),
        communication_quality_summary="Resume text is readable and structured." if len(lines) > 5 else "Limited evidence available.",
    )


def _linkedin_summary(lines: List[str]) -> str:
    linked_lines = [line for line in lines if "linkedin" in line.lower() or "profile" in line.lower()]
    return " ".join(linked_lines)[:500]
