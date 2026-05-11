from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


class JobDescription(BaseModel):
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    experience_required: str = ""
    education: str = ""
    certifications: List[str] = Field(default_factory=list)
    communication: str = ""

    @field_validator("required_skills", "preferred_skills", "certifications", mode="before")
    @classmethod
    def coerce_list(cls, value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [item.strip() for item in str(value).split(",") if item.strip()]


class CandidateProfile(BaseModel):
    name: str = "Unknown Candidate"
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    experience: str = ""
    education: str = ""
    certifications: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    linkedin_summary: str = ""
    communication_quality_summary: str = ""

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value: Any) -> Optional[str]:
        if not value:
            return None
        text = str(value).strip().strip(".,;:()[]<>")
        if text.lower() in {"null", "none", "not provided", "n/a", "email or null"}:
            return None
        return text

    @field_validator("skills", "certifications", "projects", mode="before")
    @classmethod
    def coerce_profile_lists(cls, value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [item.strip() for item in str(value).split(",") if item.strip()]


class CategoryScore(BaseModel):
    score: float = Field(ge=0, le=10)
    explanation: str

    @field_validator("score", mode="before")
    @classmethod
    def clean_score(cls, value: Any) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        text = str(value)
        import re

        match = re.search(r"\d+(?:\.\d+)?", text)
        return float(match.group(0)) if match else 0.0

    @field_validator("explanation", mode="before")
    @classmethod
    def clean_explanation(cls, value: Any) -> str:
        return str(value or "No explanation provided.").strip()


class ScoreBreakdown(BaseModel):
    skills_match: CategoryScore
    experience_relevance: CategoryScore
    education_certifications: CategoryScore
    projects_portfolio: CategoryScore
    communication_quality: CategoryScore
    semantic_similarity: float = Field(ge=0, le=1)

    @model_validator(mode="before")
    @classmethod
    def fill_missing_categories(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value
        for key in [
            "skills_match",
            "experience_relevance",
            "education_certifications",
            "projects_portfolio",
            "communication_quality",
        ]:
            value.setdefault(key, {"score": 0, "explanation": "No model score returned."})
        value.setdefault("semantic_similarity", 0)
        return value


class CandidateReport(BaseModel):
    candidate: CandidateProfile
    score_breakdown: ScoreBreakdown
    total_score: float = Field(ge=0, le=100)
    recommendation: Literal["Hire", "Review", "No Hire"]
    ai_explanation: str
    confidence: float = Field(default=0.75, ge=0, le=1)


class CandidateListItem(BaseModel):
    id: int
    rank: Optional[int] = None
    name: str
    email: Optional[str]
    total_score: float
    recommendation: str
    score_breakdown: Dict[str, Any]
    created_at: datetime


class OverrideRequest(BaseModel):
    candidate_id: int
    new_score: float = Field(ge=0, le=100)
    reason: str = Field(min_length=5)

    @field_validator("reason")
    @classmethod
    def strip_reason(cls, value: str) -> str:
        return value.strip()


class OverrideResponse(BaseModel):
    candidate_id: int
    old_score: float
    new_score: float
    recommendation: str
    reason: str


class FlagRequest(BaseModel):
    candidate_id: int
    reason: str = Field(min_length=5)

    @field_validator("reason")
    @classmethod
    def strip_flag_reason(cls, value: str) -> str:
        return value.strip()


class DecisionRequest(BaseModel):
    candidate_id: int
    decision: Literal["Hire", "Review", "No Hire"]
    reason: Optional[str] = None
