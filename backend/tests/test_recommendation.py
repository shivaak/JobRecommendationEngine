import numpy as np
from datetime import datetime, timedelta
from unittest.mock import MagicMock

from services.recommendation_engine import (
    compute_similarity,
    compute_priority_score,
    filter_jobs,
)


def test_cosine_similarity_identical():
    v = np.random.rand(384).astype(np.float32)
    score = compute_similarity(v, v)
    assert abs(score - 1.0) < 0.001


def test_cosine_similarity_range():
    a = np.random.rand(384).astype(np.float32)
    b = np.random.rand(384).astype(np.float32)
    score = compute_similarity(a, b)
    assert -1.0 <= score <= 1.0


def test_priority_score_with_role_boost():
    job = MagicMock()
    job.title = "Senior Python Developer"
    job.posted_at = datetime.utcnow() - timedelta(days=30)

    prefs = {"preferred_roles": ["Python Developer"]}
    score = compute_priority_score(0.5, job, prefs)
    assert score == 0.6  # 0.5 + 0.1 role boost


def test_priority_score_with_recency_boost():
    job = MagicMock()
    job.title = "Data Analyst"
    job.posted_at = datetime.utcnow() - timedelta(days=2)

    prefs = {"preferred_roles": []}
    score = compute_priority_score(0.5, job, prefs)
    assert score == 0.55  # 0.5 + 0.05 recency boost


def test_priority_score_capped_at_one():
    job = MagicMock()
    job.title = "Python Developer"
    job.posted_at = datetime.utcnow()

    prefs = {"preferred_roles": ["Python"]}
    score = compute_priority_score(0.95, job, prefs)
    assert score == 1.0


def test_filter_by_category():
    job_sw = MagicMock()
    job_sw.category = "Software Development"
    job_sw.location = "Remote"

    job_data = MagicMock()
    job_data.category = "Data"
    job_data.location = "Remote"

    prefs = {"preferred_category": "Software", "preferred_location": ""}
    result = filter_jobs([job_sw, job_data], prefs)
    assert len(result) == 1
    assert result[0].category == "Software Development"


def test_filter_by_location_includes_remote():
    job_ny = MagicMock()
    job_ny.category = ""
    job_ny.location = "New York, USA"

    job_remote = MagicMock()
    job_remote.category = ""
    job_remote.location = "Remote"

    prefs = {"preferred_category": "", "preferred_location": "London"}
    result = filter_jobs([job_ny, job_remote], prefs)
    assert len(result) == 1
    assert result[0].location == "Remote"
