from __future__ import annotations

from pathlib import Path
from typing import List

import fitz
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_pdf_text(path)
    if suffix == ".docx":
        return extract_docx_text(path)
    if suffix == ".txt":
        return path.read_text(encoding="utf-8", errors="ignore")
    raise ValueError(f"Unsupported file type: {suffix}")


def extract_pdf_text(path: Path) -> str:
    chunks: List[str] = []
    with fitz.open(path) as pdf:
        for page in pdf:
            chunks.append(page.get_text("text"))
    return "\n".join(chunks).strip()


def extract_docx_text(path: Path) -> str:
    document = Document(path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()
