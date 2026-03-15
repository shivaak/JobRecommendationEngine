import numpy as np
from services.nlp_service import (
    preprocess_text,
    generate_embedding,
    embedding_to_bytes,
    bytes_to_embedding,
    extract_skills,
)


def test_preprocess_text():
    raw = "  Hello, World!  This is   a TEST.  "
    result = preprocess_text(raw)
    assert result == "hello world this is a test"


def test_preprocess_strips_special_chars():
    raw = "Python3 & Flask-based REST API!!"
    result = preprocess_text(raw)
    assert "&" not in result
    assert "!" not in result


def test_generate_embedding_shape():
    emb = generate_embedding("Python developer with Flask experience")
    assert isinstance(emb, np.ndarray)
    assert emb.shape == (384,)
    assert emb.dtype == np.float32


def test_embedding_roundtrip():
    emb = generate_embedding("Data scientist using pandas and scikit-learn")
    raw = embedding_to_bytes(emb)
    restored = bytes_to_embedding(raw)
    np.testing.assert_array_almost_equal(emb, restored)


def test_extract_skills_finds_known():
    text = "Experienced in Python, Flask, React, and machine learning"
    skills = extract_skills(text)
    assert "python" in skills
    assert "flask" in skills
    assert "react" in skills
    assert "machine learning" in skills


def test_extract_skills_case_insensitive():
    text = "PYTHON and DOCKER"
    skills = extract_skills(text)
    assert "python" in skills
    assert "docker" in skills


def test_extract_skills_no_duplicates():
    text = "python python python"
    skills = extract_skills(text)
    assert skills.count("python") == 1
