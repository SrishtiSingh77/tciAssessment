from pathlib import Path
import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import Candidate
from app.services.reporting import build_shortlist_payload, write_shortlist_html, write_shortlist_json, write_shortlist_pdf

router = APIRouter(tags=["reports"])
settings = get_settings()


@router.get("/report/pdf/{candidate_id}")
async def pdf_report(candidate_id: int, db: Session = Depends(get_db)):
    if not db.get(Candidate, candidate_id):
        raise HTTPException(status_code=404, detail="Candidate not found")
    path = Path(settings.report_dir) / f"candidate_{candidate_id}.pdf"
    if not path.exists():
        raise HTTPException(status_code=404, detail="PDF report not generated")
    return FileResponse(path, media_type="application/pdf", filename=path.name)


@router.get("/report/json/{candidate_id}")
async def json_report(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return JSONResponse(content={"id": candidate.id, "report": json.loads(candidate.report_json)})


@router.get("/report/shortlist/json")
async def shortlist_json_report(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).order_by(desc(Candidate.total_score)).all()
    write_shortlist_json(candidates)
    return JSONResponse(content=build_shortlist_payload(candidates))


@router.get("/report/shortlist/pdf")
async def shortlist_pdf_report(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).order_by(desc(Candidate.total_score)).all()
    if not candidates:
        raise HTTPException(status_code=404, detail="No candidates available for report")
    path = write_shortlist_pdf(candidates)
    return FileResponse(path, media_type="application/pdf", filename=path.name)


@router.get("/report/shortlist/html")
async def shortlist_html_report(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).order_by(desc(Candidate.total_score)).all()
    if not candidates:
        raise HTTPException(status_code=404, detail="No candidates available for report")
    path = write_shortlist_html(candidates)
    return FileResponse(path, media_type="text/html", filename=path.name)
