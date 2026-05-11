import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Candidate
from app.schemas import CandidateListItem

router = APIRouter(tags=["candidates"])


@router.get("/candidates", response_model=List[CandidateListItem])
async def list_candidates(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).order_by(desc(Candidate.total_score)).all()
    items = []
    for rank, candidate in enumerate(candidates, start=1):
        report = json.loads(candidate.report_json)
        items.append(CandidateListItem(
            id=candidate.id,
            rank=rank,
            name=candidate.name,
            email=candidate.email,
            total_score=candidate.total_score,
            recommendation=candidate.recommendation,
            score_breakdown=report["score_breakdown"],
            created_at=candidate.created_at,
        ))
    return items


@router.get("/candidate/{candidate_id}")
async def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return {
        "id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "total_score": candidate.total_score,
        "recommendation": candidate.recommendation,
        "created_at": candidate.created_at,
        "report": json.loads(candidate.report_json),
        "overrides": [
            {
                "old_score": override.old_score,
                "new_score": override.new_score,
                "reason": override.reason,
                "timestamp": override.timestamp,
            }
            for override in candidate.overrides
        ],
    }
