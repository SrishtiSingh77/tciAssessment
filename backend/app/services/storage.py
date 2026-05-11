from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4

from fastapi import UploadFile

from app.config import get_settings
from app.services.parsers import SUPPORTED_EXTENSIONS


settings = get_settings()


async def save_upload_batch(jd_text: str, resumes: List[UploadFile], linkedin_profiles: Optional[List[Dict]] = None) -> dict:
    batch_id = uuid4().hex
    batch_dir = Path(settings.upload_dir) / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    jd_path = batch_dir / "jd.txt"
    jd_path.write_text(jd_text, encoding="utf-8")
    resume_paths = []
    resume_files = []
    for index, resume in enumerate(resumes, start=1):
        saved = await _save_file(resume, batch_dir, f"resume_{index}")
        resume_paths.append(saved)
        resume_files.append({"name": resume.filename, "path": str(saved)})

    manifest = {
        "batch_id": batch_id,
        "jd_path": str(jd_path),
        "resume_paths": [str(path) for path in resume_paths],
        "resume_files": resume_files,
        "linkedin_profiles": linkedin_profiles or [],
    }
    (batch_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def load_manifest(batch_id: str) -> dict:
    manifest_path = Path(settings.upload_dir) / batch_id / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError("Upload batch not found")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


async def _save_file(upload: UploadFile, directory: Path, stem: str) -> Path:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"{upload.filename} is not supported")
    target = directory / f"{stem}{suffix}"
    with target.open("wb") as buffer:
        shutil.copyfileobj(upload.file, buffer)
    return target
