# AI Resume & LinkedIn Shortlisting Agent

A full-stack AI-powered HR screening dashboard for an AI Enablement Internship assignment. The app accepts a pasted job description, multiple resumes, and optional LinkedIn profile evidence, extracts structured candidate information, compares each candidate against the JD, generates explainable rubric scores, ranks candidates, supports HR score overrides, and exports PDF/JSON reports.

## Architecture

```text
frontend/                 React + Vite + Tailwind dashboard
backend/                  FastAPI API server
  app/
    routes/               Upload, analysis, candidate, override, report APIs
    services/             Parsing, Gemini extraction, embeddings, scoring, reporting
    utils/                Security helpers for prompt/PII mitigation
    models.py             SQLite ORM models
    schemas.py            Pydantic structured outputs
```
<img width="641" height="1024" alt="image" src="https://github.com/user-attachments/assets/ccbbf1d2-a5e7-42e2-abab-ba76a961648c" />

## Tech Stack

- Frontend: React, Vite, TailwindCSS, shadcn-style UI primitives, Recharts, Axios
- Backend: FastAPI, Python, Pydantic, SQLAlchemy, PyMuPDF, python-docx, ReportLab
- AI: Gemini API with JSON-only prompts, Google Generative AI embeddings
- Vector matching: Gemini embeddings when configured, local deterministic fallback for demos
- Database: SQLite

## Gemini Model Justification

The backend defaults to `gemini-1.5-pro` because the assignment explicitly allows it and it is strong for structured extraction, rubric reasoning, and long resume/JD context. The model is configured with low temperature and JSON response mode to reduce hallucinations and keep outputs schema-valid. Embeddings use `models/text-embedding-004` by default.

If no Gemini key is configured, the app uses deterministic heuristic extraction and hash embeddings so reviewers can still run the full flow locally.

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

On Windows you can also run:

```powershell
cd backend
.\run_backend.ps1
```

Or with Docker:

```bash
cd backend
docker compose up --build
```

Set `GEMINI_API_KEY` in `backend/.env` for AI extraction and Google embeddings.

Do not paste the Gemini API key into the frontend or commit it to Git. Keep it only in `backend/.env`:

```env
GEMINI_API_KEY=your_real_key_here
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend expects the backend at `http://localhost:8000`. Override with:

```bash
VITE_API_URL=http://localhost:8000 npm run dev
```
## Features
Core Functionality
Resume Parsing

Multi-format support for PDF and DOCX files
Extraction of personal information, skills, work experience, education, and projects
AI-powered text understanding using Google Gemini 2.5 Flash
Automatic data validation and structuring
Resume Analysis

Overall quality scoring based on multiple factors
Skills assessment against industry standards
Readability analysis using Flesch Reading Ease
Grammar and language quality checking
Identification of matched and missing skills
AI-Powered Suggestions

Personalized improvement recommendations
Content enhancement suggestions
Skills gap identification
Formatting and structure improvements
ATS optimization tips
Job Matching

Create and manage job postings
Automatic skill-based matching
Compatibility score calculation
Missing skills identification
Analytics Dashboard

Platform-wide statistics
Top skills analysis
Average resume scores
Trend visualization
Web Interface
The ResumeHub frontend provides an intuitive, modern interface with:

Drag-and-drop resume upload
Real-time processing progress
Resume library management
Interactive analysis visualization
AI suggestions display
Comprehensive analytics dashboard
Technology Stack
## Backend
Framework: FastAPI (modern, high-performance Python web framework)
AI/ML: Google Gemini API (advanced language understanding)
NLP: spaCy (natural language processing)
Grammar: LanguageTool Python (grammar and style checking)
Readability: textstat (readability metrics)
Database: SQLAlchemy ORM with SQLite
Validation: Pydantic (data validation and serialization)
Document Processing: PyMuPDF (PDF), python-docx (DOCX)
Server: Uvicorn (ASGI server)
## Frontend
Framework: React 18 (component-based UI)
Styling: Tailwind CSS (utility-first CSS framework)
Build: Babel Standalone (in-browser JSX transformation)
Icons: Custom SVG components
## Database Schema
Resume (main entity)
PersonalInfo (one-to-one)
Skills (many-to-many)
WorkExperience (one-to-many)
Projects (one-to-many)
Education (one-to-many)
ResumeScore (one-to-one)
JobPosting (independent entity)
ResumeJobMatch (many-to-many relationship)
## API Endpoints

- `POST /upload` accepts pasted `jd_text`, multiple `resumes`, and optional `linkedin_profiles` JSON
- `POST /analyze` analyzes an uploaded batch by `batch_id`
- `GET /candidates` returns ranked candidates
- `GET /candidate/{id}` returns candidate details
- `POST /override-score` stores HR score override and reason
- `GET /report/pdf/{id}` downloads a PDF report
- `GET /report/json/{id}` downloads a JSON report
- `GET /health` health check

## LinkedIn Shortlisting

The dashboard includes a LinkedIn evidence section. Add each candidate's LinkedIn URL and paste profile content such as About, Experience, Skills, Projects, certifications, or recruiter notes. Rows are matched to resumes by order, so profile row 1 augments resume 1. This evidence is combined with the parsed resume before extraction, semantic matching, and rubric scoring.

The app does not scrape LinkedIn directly because that would require authentication and may violate LinkedIn's terms. It supports recruiter-provided LinkedIn URLs and copied profile evidence, which is safer and assignment-ready.

## Scoring Rubric

- Skills Match: 30%
- Experience Relevance: 25%
- Education & Certifications: 15%
- Projects/Portfolio: 20%
- Communication Quality: 10%

Recommendations:

- `80+`: Hire
- `60-79`: Review
- `<60`: No Hire

## Security Mitigations

- Prompt injection protection strips common malicious instructions before model calls.
- API keys are loaded from `.env` and never hardcoded.
- Logs use a PII-safe formatter that masks emails and phone numbers.
- Gemini prompts demand JSON-only output.
- Pydantic validates all extracted JD, resume, and report structures.
- Low-temperature deterministic generation reduces hallucination risk.
- Local fallback keeps demos functional without exposing credentials.

## Screenshots

Add screenshots after running the app:

- `screenshots/dashboard.png`
- `screenshots/candidates.png`
- `screenshots/candidate-details.png`
- `screenshots/reports.png`

## Future Improvements

- Add authentication and role-based HR access.
- Store original files in encrypted object storage.
- Add Celery/RQ background jobs for large resume batches.
- Add FAISS persistence and nearest-neighbor search UI.
- Add human feedback loops to calibrate rubric scores.
- Add audit export for override history.
