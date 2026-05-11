from __future__ import annotations

import json
from pathlib import Path
from html import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.config import get_settings
from app.schemas import CandidateReport


settings = get_settings()


def write_json_report(candidate_id: int, report: CandidateReport) -> Path:
    path = Path(settings.report_dir) / f"candidate_{candidate_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return path


def write_pdf_report(candidate_id: int, report: CandidateReport) -> Path:
    path = Path(settings.report_dir) / f"candidate_{candidate_id}.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=letter)
    rows = [["Category", "Score", "Explanation"]]
    data = report.score_breakdown.model_dump()
    for key, value in data.items():
        if key == "semantic_similarity":
            continue
        rows.append([key.replace("_", " ").title(), value["score"], value["explanation"]])
    score_table = Table(rows, colWidths=[140, 60, 300])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f2a44")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story = [
        Paragraph("AI Resume Shortlisting Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Candidate: {report.candidate.name}", styles["Heading2"]),
        Paragraph(f"Recommendation: {report.recommendation}", styles["Normal"]),
        Paragraph(f"Total Score: {report.total_score}/100", styles["Normal"]),
        Spacer(1, 12),
        score_table,
        Spacer(1, 12),
        Paragraph(report.ai_explanation, styles["BodyText"]),
    ]
    doc.build(story)
    return path


def report_from_json(raw: str) -> CandidateReport:
    return CandidateReport.model_validate(json.loads(raw))


def build_shortlist_payload(candidates: list) -> dict:
    rows = []
    for rank, candidate in enumerate(candidates, start=1):
        report = CandidateReport.model_validate(json.loads(candidate.report_json))
        breakdown = report.score_breakdown
        rows.append({
            "rank": rank,
            "candidate_id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
            "weighted_total": candidate.total_score,
            "recommendation": candidate.recommendation,
            "dimensions": {
                "skills_match": _dimension_payload(breakdown.skills_match, 30),
                "experience_relevance": _dimension_payload(breakdown.experience_relevance, 25),
                "education_certifications": _dimension_payload(breakdown.education_certifications, 15),
                "projects_portfolio": _dimension_payload(breakdown.projects_portfolio, 20),
                "communication_quality": _dimension_payload(breakdown.communication_quality, 10),
            },
            "semantic_similarity": breakdown.semantic_similarity,
            "overall_justification": report.ai_explanation,
            "hr_notes": [
                {
                    "old_score": override.old_score,
                    "new_score": override.new_score,
                    "reason": override.reason,
                    "timestamp": override.timestamp.isoformat(),
                }
                for override in candidate.overrides
            ],
        })
    return {
        "title": "AI Enablement Intern - Shortlist Report",
        "total_candidates": len(rows),
        "shortlisted": sum(1 for row in rows if row["recommendation"] == "Hire"),
        "ranked_candidates": rows,
    }


def write_shortlist_json(candidates: list) -> Path:
    payload = build_shortlist_payload(candidates)
    path = Path(settings.report_dir) / "shortlist_report.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def write_shortlist_html(candidates: list) -> Path:
    payload = build_shortlist_payload(candidates)
    rows = []
    for row in payload["ranked_candidates"]:
        dimension_lines = "".join(
            f"<li><strong>{escape(name.replace('_', ' ').title())}</strong>: {value['score']}/10, weighted {value['weighted_score']}. {escape(value['justification'])}</li>"
            for name, value in row["dimensions"].items()
        )
        rows.append(
            f"<tr><td>{row['rank']}</td><td>{escape(row['name'])}<br><small>{escape(row['email'] or '')}</small></td>"
            f"<td>{row['weighted_total']}%</td><td>{escape(row['recommendation'])}</td><td><ul>{dimension_lines}</ul></td>"
            f"<td>{escape(row['overall_justification'])}</td></tr>"
        )
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{escape(payload['title'])}</title>
<style>
body{{font-family:Arial,sans-serif;color:#172033;margin:32px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{border:1px solid #d8dee8;padding:10px;vertical-align:top}}th{{background:#0f2a44;color:white;text-align:left}}
.summary{{display:flex;gap:32px;margin:16px 0 24px}}.metric{{border:1px solid #d8dee8;border-radius:8px;padding:14px 18px}}
ul{{margin:0;padding-left:18px}}
</style></head><body>
<h1>{escape(payload['title'])}</h1>
<div class="summary"><div class="metric"><strong>{payload['total_candidates']}</strong><br>Total Candidates</div><div class="metric"><strong>{payload['shortlisted']}</strong><br>Shortlisted</div></div>
<table><thead><tr><th>Rank</th><th>Candidate</th><th>Weighted Total</th><th>Recommendation</th><th>Dimension Scores & Justifications</th><th>Overall Justification</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></body></html>"""
    path = Path(settings.report_dir) / "shortlist_report.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return path


def write_shortlist_pdf(candidates: list) -> Path:
    payload = build_shortlist_payload(candidates)
    path = Path(settings.report_dir) / "shortlist_report.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=landscape(letter))
    summary_rows = [["Rank", "Candidate", "Total", "Skills", "Experience", "Education", "Projects", "Communication", "Recommendation"]]
    for row in payload["ranked_candidates"]:
        dimensions = row["dimensions"]
        summary_rows.append([
            row["rank"],
            row["name"],
            f"{row['weighted_total']}%",
            dimensions["skills_match"]["score"],
            dimensions["experience_relevance"]["score"],
            dimensions["education_certifications"]["score"],
            dimensions["projects_portfolio"]["score"],
            dimensions["communication_quality"]["score"],
            row["recommendation"],
        ])
    table = Table(summary_rows, repeatRows=1)
    table.setStyle(_table_style())
    story = [
        Paragraph(payload["title"], styles["Title"]),
        Paragraph(f"Total Candidates: {payload['total_candidates']} | Shortlisted: {payload['shortlisted']}", styles["Normal"]),
        Spacer(1, 12),
        table,
        PageBreak(),
        Paragraph("Dimension-Level Justifications", styles["Heading1"]),
    ]
    for row in payload["ranked_candidates"]:
        story.extend([
            Spacer(1, 10),
            Paragraph(f"#{row['rank']} {row['name']} - {row['weighted_total']}% - {row['recommendation']}", styles["Heading2"]),
        ])
        detail_rows = [["Dimension", "Score", "Weight", "Weighted", "One-Line Justification"]]
        for name, value in row["dimensions"].items():
            detail_rows.append([name.replace("_", " ").title(), value["score"], f"{value['weight']}%", value["weighted_score"], value["justification"]])
        detail_table = Table(detail_rows, colWidths=[130, 50, 55, 65, 430], repeatRows=1)
        detail_table.setStyle(_table_style())
        story.append(detail_table)
    doc.build(story)
    return path


def _dimension_payload(category, weight: int) -> dict:
    return {
        "score": category.score,
        "weight": weight,
        "weighted_score": round(category.score * weight, 2),
        "justification": category.explanation,
    }


def _table_style() -> TableStyle:
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.black),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d4d4d4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ])
