from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from models import Job
from services.job_fetcher import fetch_and_store_jobs

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/", methods=["GET"])
@jwt_required()
def list_jobs():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    category = request.args.get("category", "")
    search = request.args.get("search", "")

    query = Job.query
    if category:
        query = query.filter(Job.category.ilike(f"%{category}%"))
    if search:
        query = query.filter(
            Job.title.ilike(f"%{search}%") | Job.description.ilike(f"%{search}%")
        )

    query = query.order_by(Job.posted_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    jobs = [{
        "id": j.id,
        "title": j.title,
        "company": j.company,
        "description": j.description[:300],
        "category": j.category,
        "location": j.location,
        "job_type": j.job_type,
        "url": j.url,
        "source": j.source,
        "skills": j.skills,
        "posted_at": j.posted_at.isoformat() if j.posted_at else None,
    } for j in paginated.items]

    return jsonify({
        "jobs": jobs,
        "total": paginated.total,
        "page": page,
        "pages": paginated.pages,
    })


@jobs_bp.route("/fetch", methods=["POST"])
@jwt_required()
def fetch_jobs():
    """Trigger fetching new jobs from Remotive API."""
    count = fetch_and_store_jobs()
    return jsonify({"message": f"Fetched and stored {count} new jobs"})
