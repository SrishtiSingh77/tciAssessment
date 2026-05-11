from __future__ import annotations

import json
from typing import List

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.storage import save_upload_batch

router = APIRouter(tags=["uploads"])


@router.post("/upload")
async def upload_files(
    jd_text: str = Form(...),
    resumes: List[UploadFile] = File(...),
    linkedin_profiles: str = Form("[]"),
):
    try:
        parsed_linkedin = json.loads(linkedin_profiles)
        manifest = await save_upload_batch(jd_text, resumes, parsed_linkedin)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="LinkedIn profiles must be valid JSON") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"message": "Files uploaded", **manifest}
