import io

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, User
from services.nlp_service import (
    extract_text_from_pdf,
    generate_embedding,
    embedding_to_bytes,
)

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/", methods=["GET"])
@jwt_required()
def get_profile():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "resume_text": user.resume_text or "",
        "has_resume": bool(user.resume_embedding),
        "preferences": user.get_preferences(),
        "auto_apply": user.auto_apply,
        "auto_apply_threshold": user.auto_apply_threshold,
    })


@profile_bp.route("/resume", methods=["POST"])
@jwt_required()
def upload_resume():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "User not found"}), 404

    resume_text = ""

    if "resume" in request.files:
        f = request.files["resume"]
        if not f.filename.lower().endswith(".pdf"):
            return jsonify({"error": "Only PDF files are supported"}), 400
        resume_text = extract_text_from_pdf(io.BytesIO(f.read()))
    elif request.is_json and request.json.get("resume_text"):
        resume_text = request.json["resume_text"]
    else:
        return jsonify({"error": "No resume provided"}), 400

    if not resume_text.strip():
        return jsonify({"error": "Could not extract text from resume"}), 400

    user.resume_text = resume_text
    embedding = generate_embedding(resume_text)
    user.resume_embedding = embedding_to_bytes(embedding)
    db.session.commit()

    return jsonify({
        "message": "Resume uploaded successfully",
        "resume_text_preview": resume_text[:500],
    })


@profile_bp.route("/preferences", methods=["PUT"])
@jwt_required()
def update_preferences():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json()
    prefs = {
        "preferred_roles": data.get("preferred_roles", []),
        "preferred_category": data.get("preferred_category", ""),
        "preferred_location": data.get("preferred_location", ""),
        "skills": data.get("skills", []),
    }
    user.set_preferences(prefs)
    user.auto_apply = data.get("auto_apply", False)
    user.auto_apply_threshold = data.get("auto_apply_threshold", 0.7)
    db.session.commit()

    return jsonify({"message": "Preferences updated", "preferences": prefs})
