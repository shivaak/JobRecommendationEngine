from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Application, Job, Notification

applications_bp = Blueprint("applications", __name__)


@applications_bp.route("/", methods=["GET"])
@jwt_required()
def list_applications():
    user_id = int(get_jwt_identity())
    apps = (
        Application.query
        .filter_by(user_id=user_id)
        .order_by(Application.applied_at.desc())
        .all()
    )

    result = []
    for app in apps:
        job = Job.query.get(app.job_id)
        result.append({
            "id": app.id,
            "job_id": app.job_id,
            "title": job.title if job else "Unknown",
            "company": job.company if job else "Unknown",
            "location": job.location if job else "",
            "url": job.url if job else "",
            "status": app.status,
            "similarity_score": app.similarity_score,
            "applied_at": app.applied_at.isoformat(),
        })

    return jsonify({"applications": result, "total": len(result)})


@applications_bp.route("/apply", methods=["POST"])
@jwt_required()
def apply_to_job():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    job_id = data.get("job_id")
    similarity_score = data.get("similarity_score", 0)

    if not job_id:
        return jsonify({"error": "job_id is required"}), 400

    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    if Application.query.filter_by(user_id=user_id, job_id=job_id).first():
        return jsonify({"error": "Already applied to this job"}), 409

    app = Application(
        user_id=user_id,
        job_id=job_id,
        status="applied",
        similarity_score=similarity_score,
    )
    db.session.add(app)

    notif = Notification(
        user_id=user_id,
        message=f"Successfully applied to {job.title} at {job.company}",
    )
    db.session.add(notif)
    db.session.commit()

    return jsonify({
        "message": f"Applied to {job.title}",
        "application_id": app.id,
    }), 201


@applications_bp.route("/save", methods=["POST"])
@jwt_required()
def save_job():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    job_id = data.get("job_id")
    similarity_score = data.get("similarity_score", 0)

    if not job_id:
        return jsonify({"error": "job_id is required"}), 400

    existing = Application.query.filter_by(user_id=user_id, job_id=job_id).first()
    if existing:
        existing.status = "saved"
        db.session.commit()
        return jsonify({"message": "Job saved"})

    app = Application(
        user_id=user_id,
        job_id=job_id,
        status="saved",
        similarity_score=similarity_score,
    )
    db.session.add(app)
    db.session.commit()
    return jsonify({"message": "Job saved", "application_id": app.id}), 201


# ---- Notifications ----

@applications_bp.route("/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
    user_id = int(get_jwt_identity())
    notifications = (
        Notification.query
        .filter_by(user_id=user_id)
        .order_by(Notification.created_at.desc())
        .limit(20)
        .all()
    )

    result = [{
        "id": n.id,
        "message": n.message,
        "is_read": n.is_read,
        "created_at": n.created_at.isoformat(),
    } for n in notifications]

    unread = Notification.query.filter_by(user_id=user_id, is_read=False).count()
    return jsonify({"notifications": result, "unread_count": unread})


@applications_bp.route("/notifications/read", methods=["PUT"])
@jwt_required()
def mark_notifications_read():
    user_id = int(get_jwt_identity())
    Notification.query.filter_by(
        user_id=user_id, is_read=False
    ).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read"})
