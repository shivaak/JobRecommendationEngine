"""
Integration tests for the recommendation engine.

These tests use the real SentenceTransformer model (not mocks) to verify
that the full recommendation pipeline produces correct results with known
inputs. Tests cover semantic ordering, hard filters, priority boosts,
explainability, preference sensitivity, and edge cases.
"""

import json
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import MagicMock

from services.nlp_service import generate_embedding, embedding_to_bytes
from services.recommendation_engine import get_recommendations


PYTHON_RESUME = (
    "Experienced Python Backend Developer with 3 years of experience "
    "building web applications using Python, Flask, Django, and REST APIs. "
    "Proficient in PostgreSQL, Redis, Docker, and AWS. Strong understanding "
    "of microservices architecture, test-driven development, and CI/CD pipelines."
)

MARKETING_RESUME = (
    "Digital marketing specialist with 5 years of experience in SEO, "
    "social media marketing, content writing, Google Analytics, and email "
    "campaigns. Skilled in content strategy, copywriting, and brand management."
)


def _make_user(resume_text, preferences=None):
    """Create a mock User with real embeddings from the sentence transformer."""
    user = MagicMock()
    user.resume_text = resume_text
    embedding = generate_embedding(resume_text)
    user.resume_embedding = embedding_to_bytes(embedding)
    user.get_preferences.return_value = preferences or {}
    return user


def _make_job(id, title, company, description, category, location, skills,
              job_type="Full-time", days_ago=15):
    """Create a mock Job with real embeddings from the sentence transformer."""
    job = MagicMock()
    job.id = id
    job.title = title
    job.company = company
    job.description = description
    job.category = category
    job.location = location
    job.job_type = job_type
    job.skills = skills
    job.url = f"https://example.com/jobs/{id}"
    job.posted_at = datetime.utcnow() - timedelta(days=days_ago)

    embed_text = f"{title} {description} {skills}"
    embedding = generate_embedding(embed_text)
    job.embedding = embedding_to_bytes(embedding)
    return job


PYTHON_JOB = lambda: _make_job(
    id=1,
    title="Backend Python Developer",
    company="TechCorp",
    description=(
        "Build and maintain backend services using Python, Flask, Django, "
        "REST APIs, PostgreSQL, and Redis. Experience with Docker and CI/CD."
    ),
    category="Software Development",
    location="Remote",
    skills="python, flask, django, postgresql, redis, docker, rest api",
)

REACT_JOB = lambda: _make_job(
    id=2,
    title="Frontend React Developer",
    company="WebStudio",
    description=(
        "Build modern web applications using React, TypeScript, Tailwind CSS, "
        "and Redux. Experience with Next.js and RESTful API integration."
    ),
    category="Software Development",
    location="New York, USA",
    skills="react, javascript, typescript, tailwind css, redux, html, css",
)

MARKETING_JOB = lambda: _make_job(
    id=3,
    title="Digital Marketing Manager",
    company="GrowthHack",
    description=(
        "Lead digital marketing campaigns. Experience with SEO, social media, "
        "email campaigns, Google Analytics, and content strategy."
    ),
    category="Marketing",
    location="Remote",
    skills="marketing, seo, social media, google analytics, content writing",
)

DATA_SCIENCE_JOB = lambda: _make_job(
    id=4,
    title="Data Scientist",
    company="DataMinds",
    description=(
        "Analyze datasets and build predictive models using Python, pandas, "
        "scikit-learn, and machine learning. Experience with TensorFlow."
    ),
    category="Data",
    location="Remote",
    skills="python, pandas, scikit-learn, machine learning, tensorflow, sql",
)

DEVOPS_JOB = lambda: _make_job(
    id=5,
    title="DevOps Engineer",
    company="CloudNine",
    description=(
        "Manage cloud infrastructure and CI/CD pipelines. Experience with "
        "AWS, Docker, Kubernetes, Terraform, and Jenkins."
    ),
    category="Software Development",
    location="London, UK",
    skills="aws, docker, kubernetes, terraform, jenkins, linux, python, ci/cd",
)


# ---------------------------------------------------------------------------
# Test 1: Semantic relevance ordering
# ---------------------------------------------------------------------------
def test_semantic_relevance_ordering():
    """Python resume should rank Python job highest, then related SW jobs,
    with Marketing job lowest."""
    user = _make_user(PYTHON_RESUME)
    jobs = [PYTHON_JOB(), REACT_JOB(), MARKETING_JOB(), DATA_SCIENCE_JOB()]

    recs = get_recommendations(user, jobs, top_n=10)

    titles = [r["title"] for r in recs]
    scores = {r["title"]: r["similarity_score"] for r in recs}

    assert titles[0] == "Backend Python Developer", (
        f"Expected Python job first, got {titles[0]}"
    )
    assert scores["Backend Python Developer"] > scores["Digital Marketing Manager"], (
        "Python job should score higher than Marketing job"
    )
    assert scores["Backend Python Developer"] > scores["Frontend React Developer"], (
        "Python job should score higher than React job"
    )


# ---------------------------------------------------------------------------
# Test 2: Category hard filter
# ---------------------------------------------------------------------------
def test_category_hard_filter():
    """Setting preferred_category='Data' should exclude Software and Marketing jobs."""
    user = _make_user(PYTHON_RESUME, preferences={
        "preferred_category": "Data",
        "preferred_location": "",
        "preferred_roles": [],
    })
    jobs = [PYTHON_JOB(), REACT_JOB(), MARKETING_JOB(), DATA_SCIENCE_JOB()]

    recs = get_recommendations(user, jobs, top_n=10)

    categories = {r["category"] for r in recs}
    assert categories == {"Data"}, (
        f"Expected only Data category, got {categories}"
    )
    assert len(recs) == 1
    assert recs[0]["title"] == "Data Scientist"


# ---------------------------------------------------------------------------
# Test 3: Location hard filter with remote inclusion
# ---------------------------------------------------------------------------
def test_location_filter_includes_remote():
    """Setting preferred_location='London' should return London jobs AND Remote jobs."""
    user = _make_user(PYTHON_RESUME, preferences={
        "preferred_category": "",
        "preferred_location": "London",
        "preferred_roles": [],
    })
    python_job = PYTHON_JOB()    # Remote
    react_job = REACT_JOB()      # New York, USA
    devops_job = DEVOPS_JOB()    # London, UK
    marketing_job = MARKETING_JOB()  # Remote

    jobs = [python_job, react_job, devops_job, marketing_job]
    recs = get_recommendations(user, jobs, top_n=10)

    locations = {r["location"] for r in recs}
    assert "New York, USA" not in locations, (
        "New York jobs should be filtered out for London preference"
    )
    for rec in recs:
        loc = rec["location"].lower()
        assert "london" in loc or "remote" in loc, (
            f"Unexpected location: {rec['location']}"
        )


# ---------------------------------------------------------------------------
# Test 4: Role boost
# ---------------------------------------------------------------------------
def test_role_boost_increases_priority():
    """A job whose title matches preferred_roles should get a +10 priority bump."""
    user_with_role_pref = _make_user(PYTHON_RESUME, preferences={
        "preferred_category": "",
        "preferred_location": "",
        "preferred_roles": ["Python Developer"],
    })
    user_without_role_pref = _make_user(PYTHON_RESUME, preferences={
        "preferred_category": "",
        "preferred_location": "",
        "preferred_roles": [],
    })

    jobs_a = [PYTHON_JOB(), REACT_JOB()]
    jobs_b = [PYTHON_JOB(), REACT_JOB()]

    recs_with = get_recommendations(user_with_role_pref, jobs_a, top_n=10)
    recs_without = get_recommendations(user_without_role_pref, jobs_b, top_n=10)

    python_with = next(r for r in recs_with if r["title"] == "Backend Python Developer")
    python_without = next(r for r in recs_without if r["title"] == "Backend Python Developer")

    boost = python_with["priority_score"] - python_without["priority_score"]
    assert 9.5 <= boost <= 10.5, (
        f"Expected ~10 point priority boost, got {boost}"
    )


# ---------------------------------------------------------------------------
# Test 5: Recency boost
# ---------------------------------------------------------------------------
def test_recency_boost():
    """A job posted within 7 days should get +5 priority over an older identical job."""
    user = _make_user(PYTHON_RESUME)

    recent_job = _make_job(
        id=10,
        title="Backend Python Developer",
        company="RecentCorp",
        description=(
            "Build backend services using Python, Flask, Django, REST APIs, "
            "PostgreSQL, and Redis. Docker and CI/CD experience required."
        ),
        category="Software Development",
        location="Remote",
        skills="python, flask, django, postgresql, redis, docker, rest api",
        days_ago=2,
    )
    old_job = _make_job(
        id=11,
        title="Backend Python Developer",
        company="OldCorp",
        description=(
            "Build backend services using Python, Flask, Django, REST APIs, "
            "PostgreSQL, and Redis. Docker and CI/CD experience required."
        ),
        category="Software Development",
        location="Remote",
        skills="python, flask, django, postgresql, redis, docker, rest api",
        days_ago=20,
    )

    recs = get_recommendations(user, [recent_job, old_job], top_n=10)

    recent_rec = next(r for r in recs if r["company"] == "RecentCorp")
    old_rec = next(r for r in recs if r["company"] == "OldCorp")

    assert recent_rec["similarity_score"] == old_rec["similarity_score"], (
        "Identical descriptions should have equal similarity scores"
    )

    boost = recent_rec["priority_score"] - old_rec["priority_score"]
    assert 4.5 <= boost <= 5.5, (
        f"Expected ~5 point recency boost, got {boost}"
    )


# ---------------------------------------------------------------------------
# Test 6: Matched skills explainability
# ---------------------------------------------------------------------------
def test_matched_skills_explainability():
    """Matched skills should be the intersection of user resume skills and job skills."""
    resume = (
        "Python developer experienced with flask, docker, and postgresql. "
        "Built REST APIs and microservices."
    )
    user = _make_user(resume)

    job = _make_job(
        id=20,
        title="Web Developer",
        company="TestCo",
        description="Build web apps with Python and Flask. Deploy with React and AWS.",
        category="Software Development",
        location="Remote",
        skills="python, flask, react, aws",
    )

    recs = get_recommendations(user, [job], top_n=10)
    assert len(recs) == 1

    matched = set(recs[0]["matched_skills"])
    assert "python" in matched, "python is in both resume and job"
    assert "flask" in matched, "flask is in both resume and job"
    assert "react" not in matched, "react is only in the job, not the resume"


# ---------------------------------------------------------------------------
# Test 7: Preference changes alter results
# ---------------------------------------------------------------------------
def test_preference_changes_alter_results():
    """Changing category preference should produce different recommendation sets."""
    jobs = [PYTHON_JOB(), REACT_JOB(), MARKETING_JOB(), DATA_SCIENCE_JOB()]

    user_sw = _make_user(PYTHON_RESUME, preferences={
        "preferred_category": "Software",
        "preferred_location": "",
        "preferred_roles": [],
    })
    user_data = _make_user(PYTHON_RESUME, preferences={
        "preferred_category": "Data",
        "preferred_location": "",
        "preferred_roles": [],
    })

    recs_sw = get_recommendations(user_sw, jobs, top_n=10)
    recs_data = get_recommendations(user_data, jobs, top_n=10)

    titles_sw = {r["title"] for r in recs_sw}
    titles_data = {r["title"] for r in recs_data}

    assert titles_sw != titles_data, (
        "Different category preferences should produce different results"
    )
    assert "Data Scientist" not in titles_sw, (
        "Data Scientist should not appear under Software category filter"
    )
    assert "Data Scientist" in titles_data, (
        "Data Scientist should appear under Data category filter"
    )


# ---------------------------------------------------------------------------
# Test 8: Empty resume returns no recommendations
# ---------------------------------------------------------------------------
def test_empty_resume_returns_no_recommendations():
    """A user with no resume embedding should get an empty recommendation list."""
    user = MagicMock()
    user.resume_embedding = None
    user.resume_text = ""
    user.get_preferences.return_value = {}

    jobs = [PYTHON_JOB(), REACT_JOB()]
    recs = get_recommendations(user, jobs, top_n=10)

    assert recs == [], f"Expected empty list, got {len(recs)} recommendations"
