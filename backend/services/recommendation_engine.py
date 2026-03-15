from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from datetime import datetime, timedelta

from services.nlp_service import bytes_to_embedding, extract_skills


def compute_similarity(resume_embedding, job_embedding):
    """Cosine similarity between two embedding vectors."""
    r = resume_embedding.reshape(1, -1)
    j = job_embedding.reshape(1, -1)
    return float(cosine_similarity(r, j)[0][0])


def compute_priority_score(similarity, job, user_preferences):
    """
    priority = similarity + role_match_boost(0.1) + recency_boost(0.05)
    Capped at 1.0.
    """
    score = similarity

    preferred_roles = user_preferences.get("preferred_roles", [])
    if preferred_roles:
        title_lower = job.title.lower()
        for role in preferred_roles:
            if role.lower() in title_lower:
                score += 0.1
                break

    if job.posted_at and job.posted_at >= datetime.utcnow() - timedelta(days=7):
        score += 0.05

    return min(score, 1.0)


def filter_jobs(jobs, preferences):
    """Apply hard filters: category and location."""
    filtered = jobs

    category = preferences.get("preferred_category", "")
    if category:
        filtered = [
            j for j in filtered
            if category.lower() in (j.category or "").lower()
        ]

    location = preferences.get("preferred_location", "")
    if location:
        filtered = [
            j for j in filtered
            if location.lower() in (j.location or "").lower()
            or "remote" in (j.location or "").lower()
        ]

    return filtered


def get_recommendations(user, jobs, top_n=20):
    """Return the top-N job recommendations for a user with explainability."""
    if not user.resume_embedding:
        return []

    resume_emb = bytes_to_embedding(user.resume_embedding)
    preferences = user.get_preferences()

    filtered_jobs = filter_jobs(jobs, preferences)

    user_skills = extract_skills(user.resume_text or "")

    recommendations = []
    for job in filtered_jobs:
        if not job.embedding:
            continue

        job_emb = bytes_to_embedding(job.embedding)
        similarity = compute_similarity(resume_emb, job_emb)
        priority = compute_priority_score(similarity, job, preferences)

        job_text = f"{job.title} {job.description} {job.skills}"
        job_skills = extract_skills(job_text)
        matched_skills = list(set(user_skills) & set(job_skills))

        recommendations.append({
            "job_id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "category": job.category,
            "job_type": job.job_type,
            "url": job.url,
            "description": (
                job.description[:300] + "..."
                if len(job.description) > 300
                else job.description
            ),
            "similarity_score": round(similarity * 100, 1),
            "priority_score": round(priority * 100, 1),
            "matched_skills": matched_skills,
            "posted_at": job.posted_at.isoformat() if job.posted_at else None,
        })

    recommendations.sort(key=lambda x: x["priority_score"], reverse=True)
    return recommendations[:top_n]
