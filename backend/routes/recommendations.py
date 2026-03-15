from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, User, Job, Application, Notification
from services.recommendation_engine import get_recommendations

recommendations_bp = Blueprint("recommendations", __name__)


@recommendations_bp.route("/", methods=["GET"])
@jwt_required()
def recommend():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "User not found"}), 404

    if not user.resume_embedding:
        return jsonify({"error": "Please upload your resume first"}), 400

    top_n = request.args.get("top_n", 20, type=int)
    jobs = Job.query.all()

    recommendations = get_recommendations(user, jobs, top_n=top_n)

    applied_ids = {
        a.job_id for a in Application.query.filter_by(user_id=user.id).all()
    }
    for rec in recommendations:
        rec["already_applied"] = rec["job_id"] in applied_ids

    # Auto-apply when enabled
    if user.auto_apply:
        threshold = user.auto_apply_threshold * 100
        for rec in recommendations:
            if rec["similarity_score"] >= threshold and not rec["already_applied"]:
                app = Application(
                    user_id=user.id,
                    job_id=rec["job_id"],
                    status="applied",
                    similarity_score=rec["similarity_score"],
                )
                db.session.add(app)

                notif = Notification(
                    user_id=user.id,
                    message=(
                        f"Auto-applied to {rec['title']} at {rec['company']} "
                        f"(Score: {rec['similarity_score']}%)"
                    ),
                )
                db.session.add(notif)
                rec["already_applied"] = True

        db.session.commit()

    return jsonify({
        "recommendations": recommendations,
        "total": len(recommendations),
    })
