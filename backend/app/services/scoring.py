from __future__ import annotations

import json
from typing import Optional

import requests

from app.config import get_settings
from app.schemas import CandidateProfile, CandidateReport, CategoryScore, JobDescription, ScoreBreakdown
from app.services.embeddings import semantic_similarity


settings = get_settings()
WEIGHTS = {
    "skills_match": 0.30,
    "experience_relevance": 0.25,
    "education_certifications": 0.15,
    "projects_portfolio": 0.20,
    "communication_quality": 0.10,
}


def score_candidate(jd: JobDescription, jd_text: str, profile: CandidateProfile, resume_text: str) -> CandidateReport:
    semantic = semantic_similarity(jd_text, resume_text).similarity
    breakdown = _ai_score_breakdown(jd, profile, semantic) or _fallback_score_breakdown(jd, profile, semantic)
    total = _weighted_total(breakdown)
    total = round(total * 0.85 + (semantic * 100) * 0.15, 2)
    recommendation = recommendation_for_score(total)
    explanation = (
        f"{profile.name} is a {recommendation} recommendation with {total}/100. "
        f"Strongest area: {_best_category(breakdown)}. Semantic JD fit: {round(semantic * 100, 1)}%."
    )
    if profile.linkedin_url or profile.linkedin_summary:
        explanation += " LinkedIn evidence was included in the shortlist decision."
    return CandidateReport(
        candidate=profile,
        score_breakdown=breakdown,
        total_score=total,
        recommendation=recommendation,
        ai_explanation=explanation,
        confidence=0.78 if semantic > 0.45 else 0.62,
    )


def _fallback_score_breakdown(jd: JobDescription, profile: CandidateProfile, semantic: float) -> ScoreBreakdown:
    required = {skill.lower() for skill in jd.required_skills}
    candidate_skills = {skill.lower() for skill in profile.skills}
    matched = required & candidate_skills
    skills_score = 10 if not required else round((len(matched) / len(required)) * 10, 1)

    experience_score = _contains_score(profile.experience, jd.experience_required, default=6.5)
    education_score = min(10, _text_presence(profile.education) + len(profile.certifications) * 1.5)
    linkedin_bonus = 1.0 if profile.linkedin_url or profile.linkedin_summary else 0.0
    project_score = min(10, len(profile.projects) * 2.5 + _contains_score(" ".join(profile.projects), " ".join(jd.required_skills), 3) + linkedin_bonus)
    communication_score = 8 if len(profile.communication_quality_summary) > 25 else 5

    breakdown = ScoreBreakdown(
        skills_match=CategoryScore(score=skills_score, explanation=f"Matched {len(matched)} of {len(required)} required skills."),
        experience_relevance=CategoryScore(score=experience_score, explanation="Experience was compared against the JD requirements and resume evidence."),
        education_certifications=CategoryScore(score=education_score, explanation="Education and certifications were scored from extracted credentials."),
        projects_portfolio=CategoryScore(score=project_score, explanation="Projects were scored for quantity and relevance to required skills."),
        communication_quality=CategoryScore(score=communication_score, explanation=profile.communication_quality_summary or "No clear communication evidence."),
        semantic_similarity=round(semantic, 3),
    )
    return breakdown


def _ai_score_breakdown(jd: JobDescription, profile: CandidateProfile, semantic: float) -> Optional[ScoreBreakdown]:
    if not settings.gemini_api_key:
        return None
    prompt = f"""Score this candidate against the job description.
Return only valid JSON with this exact shape:
{{
  "skills_match": {{"score": 0-10, "explanation": "short evidence-based explanation"}},
  "experience_relevance": {{"score": 0-10, "explanation": "short evidence-based explanation"}},
  "education_certifications": {{"score": 0-10, "explanation": "short evidence-based explanation"}},
  "projects_portfolio": {{"score": 0-10, "explanation": "short evidence-based explanation"}},
  "communication_quality": {{"score": 0-10, "explanation": "short evidence-based explanation"}},
  "semantic_similarity": {round(semantic, 3)}
}}
Use only the provided evidence. Do not invent credentials.
Job description JSON: {jd.model_dump_json()}
Candidate profile JSON: {profile.model_dump_json()}
"""
    try:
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
        text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        payload = json.loads(text)
        payload["semantic_similarity"] = round(semantic, 3)
        return ScoreBreakdown.model_validate(payload)
    except Exception:
        return None


def recommendation_for_score(score: float) -> str:
    if score >= 80:
        return "Hire"
    if score >= 60:
        return "Review"
    return "No Hire"


def _weighted_total(breakdown: ScoreBreakdown) -> float:
    return (
        breakdown.skills_match.score * 10 * WEIGHTS["skills_match"]
        + breakdown.experience_relevance.score * 10 * WEIGHTS["experience_relevance"]
        + breakdown.education_certifications.score * 10 * WEIGHTS["education_certifications"]
        + breakdown.projects_portfolio.score * 10 * WEIGHTS["projects_portfolio"]
        + breakdown.communication_quality.score * 10 * WEIGHTS["communication_quality"]
    )


def _contains_score(source: str, target: str, default: float) -> float:
    if not source:
        return 3
    target_terms = {word.lower().strip(".,:;()") for word in target.split() if len(word) > 3}
    if not target_terms:
        return default
    hits = sum(1 for word in target_terms if word in source.lower())
    return round(min(10, default + hits), 1)


def _text_presence(value: str) -> float:
    return 6 if value and len(value) > 10 else 3


def _best_category(breakdown: ScoreBreakdown) -> str:
    values = {
        "skills": breakdown.skills_match.score,
        "experience": breakdown.experience_relevance.score,
        "education/certifications": breakdown.education_certifications.score,
        "projects": breakdown.projects_portfolio.score,
        "communication": breakdown.communication_quality.score,
    }
    return max(values, key=values.get)
