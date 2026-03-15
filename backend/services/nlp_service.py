from sentence_transformers import SentenceTransformer
import numpy as np
import PyPDF2
import re

_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def extract_text_from_pdf(pdf_file):
    """Extract text from a PDF file-like object."""
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def preprocess_text(text):
    """Lowercase, strip special chars, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def generate_embedding(text):
    """Generate a 384-dim embedding vector for the given text."""
    processed = preprocess_text(text)
    model = get_model()
    embedding = model.encode(processed, convert_to_numpy=True)
    return embedding.astype(np.float32)


def embedding_to_bytes(embedding):
    return embedding.tobytes()


def bytes_to_embedding(data):
    return np.frombuffer(data, dtype=np.float32)


COMMON_SKILLS = [
    "python", "javascript", "java", "c++", "c#", "ruby", "go", "rust",
    "swift", "typescript", "php", "sql", "html", "css", "react", "angular",
    "vue", "node.js", "nodejs", "express", "django", "flask", "spring",
    "rails", "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "machine learning", "deep learning", "nlp", "data science", "ai",
    "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn",
    "git", "linux", "agile", "scrum", "rest api", "graphql",
    "mongodb", "postgresql", "mysql", "redis", "elasticsearch",
    "figma", "photoshop", "illustrator", "ui/ux", "ux design", "ui design",
    "project management", "communication", "leadership", "teamwork",
    "data analysis", "excel", "tableau", "power bi", "statistics",
    "marketing", "seo", "content writing", "social media",
    "devops", "ci/cd", "jenkins", "github actions",
    "blockchain", "web3", "solidity",
    "mobile development", "android", "ios", "flutter", "react native",
]


def extract_skills(text):
    """Find known skills mentioned in text."""
    text_lower = text.lower()
    found = [skill for skill in COMMON_SKILLS if skill in text_lower]
    return list(set(found))
