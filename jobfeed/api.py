"""HTTP API for the job feed. Run: uvicorn jobfeed.api:app --reload  (docs at /docs)."""
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from jobfeed.feed import load, search

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
JOBS = load(os.environ.get("JOBS_PATH") or str(DEFAULT_PATH))  # loaded once at start-up

app = FastAPI(title="jobfeed", description="Fresher job feed")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Jobs filtered by city and title substring `q`, newest first. `fresher_only` accepts true/false/1/0."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
