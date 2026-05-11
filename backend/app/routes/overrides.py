import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Candidate, Override
from app.schemas import DecisionRequest, FlagRequest, OverrideRequest, OverrideResponse
from app.schemas import CandidateReport
from app.services.reporting import write_json_report, write_pdf_report
from app.services.scoring import recommendation_for_score

router = APIRouter(tags=["overrides"])


@router.post("/override-score", response_model=OverrideResponse)
async def override_score(payload: OverrideRequest, db: Session = Depends(get_db)):
    candidate = db.get(Candidate, payload.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    old_score = candidate.total_score
    candidate.total_score = payload.new_score
    candidate.recommendation = recommendation_for_score(payload.new_score)
    report = json.loads(candidate.report_json)
    report["total_score"] = payload.new_score
    report["recommendation"] = candidate.recommendation
    report["ai_explanation"] += f" HR override applied: {payload.reason}"
    candidate.report_json = json.dumps(report)
    db.add(Override(candidate_id=candidate.id, old_score=old_score, new_score=payload.new_score, reason=payload.reason))
    db.commit()
    updated_report = CandidateReport.model_validate(report)
    write_json_report(candidate.id, updated_report)
    write_pdf_report(candidate.id, updated_report)
    return OverrideResponse(
        candidate_id=candidate.id,
        old_score=old_score,
        new_score=payload.new_score,
        recommendation=candidate.recommendation,
        reason=payload.reason,
    )


@router.post("/flag-candidate")
async def flag_candidate(payload: FlagRequest, db: Session = Depends(get_db)):
    candidate = db.get(Candidate, payload.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    db.add(Override(
        candidate_id=candidate.id,
        old_score=candidate.total_score,
        new_score=candidate.total_score,
        reason=f"FLAGGED: {payload.reason}",
    ))
    report = json.loads(candidate.report_json)
    report["ai_explanation"] += f" HR flag added: {payload.reason}"
    candidate.report_json = json.dumps(report)
    db.commit()
    return {"candidate_id": candidate.id, "flagged": True, "reason": payload.reason}


@router.post("/candidate-decision")
async def candidate_decision(payload: DecisionRequest, db: Session = Depends(get_db)):
    candidate = db.get(Candidate, payload.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    old_recommendation = candidate.recommendation
    candidate.recommendation = payload.decision
    report = json.loads(candidate.report_json)
    report["recommendation"] = payload.decision
    reason = payload.reason or f"HR decision changed from {old_recommendation} to {payload.decision}."
    report["ai_explanation"] += f" HR decision: {reason}"
    candidate.report_json = json.dumps(report)
    db.add(Override(
        candidate_id=candidate.id,
        old_score=candidate.total_score,
        new_score=candidate.total_score,
        reason=f"DECISION: {reason}",
    ))
    db.commit()
    return {"candidate_id": candidate.id, "recommendation": candidate.recommendation, "reason": reason}
