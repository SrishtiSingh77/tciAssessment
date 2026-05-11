import json
from pathlib import Path
from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Candidate
from app.services.ai import ai_status, parse_job_description, parse_resume
from app.services.parsers import extract_text
from app.services.reporting import write_json_report, write_pdf_report
from app.services.scoring import score_candidate
from app.services.storage import load_manifest
from app.utils.security import sanitize_for_ai

router = APIRouter(tags=["analysis"])


class AnalyzeRequest(BaseModel):
    batch_id: str


@router.get("/ai-status")
async def get_ai_status():
    return ai_status()


@router.post("/analyze")
async def analyze_batch(payload: AnalyzeRequest, db: Session = Depends(get_db)):
    started = perf_counter()
    try:
        manifest = load_manifest(payload.batch_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Upload batch not found") from exc

    try:
        jd_text = sanitize_for_ai(extract_text(Path(manifest["jd_path"])))
        jd = parse_job_description(jd_text)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not parse job description: {exc}") from exc
    created = []
    linkedin_profiles = manifest.get("linkedin_profiles", [])
    for index, resume_path in enumerate(manifest["resume_paths"]):
        try:
            resume_text = sanitize_for_ai(extract_text(Path(resume_path)))
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Could not parse resume {Path(resume_path).name}: {exc}") from exc
        linkedin_profile = linkedin_profiles[index] if index < len(linkedin_profiles) else {}
        linkedin_text = sanitize_for_ai(linkedin_profile.get("text", ""))
        linkedin_url = linkedin_profile.get("url") or None
        combined_text = resume_text
        if linkedin_text or linkedin_url:
            combined_text = (
                f"{resume_text}\n\nLinkedIn Profile URL: {linkedin_url or 'Not provided'}\n"
                f"LinkedIn Evidence:\n{linkedin_text}"
            )
        profile = parse_resume(combined_text)
        profile.linkedin_url = linkedin_url or profile.linkedin_url
        profile.linkedin_summary = linkedin_text[:600] if linkedin_text else profile.linkedin_summary
        report = score_candidate(jd, jd_text, profile, combined_text)
        candidate = Candidate(
            name=report.candidate.name,
            email=str(report.candidate.email) if report.candidate.email else None,
            total_score=report.total_score,
            recommendation=report.recommendation,
            extracted_json=report.candidate.model_dump_json(),
            report_json=report.model_dump_json(),
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
        write_json_report(candidate.id, report)
        write_pdf_report(candidate.id, report)
        created.append({"id": candidate.id, "name": candidate.name, "total_score": candidate.total_score})

    return {
        "message": "Analysis complete",
        "job_description": jd.model_dump(),
        "candidates": created,
        "processing_time_seconds": round(perf_counter() - started, 2),
    }
