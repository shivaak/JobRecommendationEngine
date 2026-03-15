import re
import requests
from datetime import datetime

from models import db, Job
from services.nlp_service import generate_embedding, embedding_to_bytes

REMOTIVE_API_URL = "https://remotive.com/api/remote-jobs"


def fetch_remotive_jobs(category=None, limit=50):
    """Fetch jobs from the free Remotive API (no key needed)."""
    params = {"limit": limit}
    if category:
        params["category"] = category

    try:
        resp = requests.get(REMOTIVE_API_URL, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json().get("jobs", [])
    except Exception as e:
        print(f"Remotive API error: {e}")
        return []


def _clean_html(text):
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def save_remotive_jobs(jobs_data):
    """Parse Remotive JSON and save to DB, skipping duplicates."""
    saved = 0
    for item in jobs_data:
        exists = Job.query.filter_by(
            title=item.get("title", ""),
            company=item.get("company_name", ""),
            source="remotive",
        ).first()
        if exists:
            continue

        desc = _clean_html(item.get("description", ""))[:5000]

        job = Job(
            title=item.get("title", ""),
            company=item.get("company_name", ""),
            description=desc,
            category=item.get("category", ""),
            location=item.get("candidate_required_location", "Remote"),
            job_type=item.get("job_type", "Full-time"),
            url=item.get("url", ""),
            source="remotive",
            skills=", ".join(item.get("tags", [])),
            posted_at=datetime.utcnow(),
        )

        embed_text = f"{job.title} {job.company} {desc[:1000]} {job.skills}"
        embedding = generate_embedding(embed_text)
        job.embedding = embedding_to_bytes(embedding)

        db.session.add(job)
        saved += 1

    db.session.commit()
    return saved


def fetch_and_store_jobs():
    """Fetch from multiple Remotive categories and store."""
    categories = ["software-dev", "data", "design", "marketing"]
    total = 0
    for cat in categories:
        jobs = fetch_remotive_jobs(category=cat, limit=15)
        total += save_remotive_jobs(jobs)
    return total
