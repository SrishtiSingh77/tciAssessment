import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routes import analyze, candidates, overrides, reports, upload
from app.utils.security import PiiSafeFormatter


settings = get_settings()
Base.metadata.create_all(bind=engine)

handler = logging.StreamHandler()
handler.setFormatter(PiiSafeFormatter("%(levelname)s:%(name)s:%(message)s"))
logging.basicConfig(level=logging.INFO, handlers=[handler])

app = FastAPI(title="AI Resume & LinkedIn Shortlisting Agent", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(analyze.router)
app.include_router(candidates.router)
app.include_router(overrides.router)
app.include_router(reports.router)


@app.get("/health")
async def health():
    return {"status": "ok"}

