# Intelligent Job Recommendation Engine

An AI-powered job recommendation system that uses **semantic embeddings** and **priority filtering** to match students with relevant job opportunities.

Built as a final year project demonstrating NLP-based resume-job matching with automated application workflows.

## Features

- **Resume Parsing** — Upload a PDF resume or paste text; the system extracts and processes it
- **Semantic Matching** — Uses `all-MiniLM-L6-v2` sentence-transformer to generate 384-dim embeddings for resumes and job descriptions, then computes cosine similarity
- **Priority Ranking** — `priority = similarity + role_boost(0.1) + recency_boost(0.05)` with hard filters for category and location
- **Explainability** — Each recommendation shows matched skills between your resume and the job
- **Auto-Apply** — Enable automatic application for jobs above a configurable similarity threshold
- **Confirmation Mode** — Review and apply to jobs individually
- **Real-time Notifications** — Get notified when new matches are found or applications are submitted
- **Job Fetching** — Pull live remote jobs from the free Remotive API, plus 30 seeded mock jobs

## Tech Stack

| Layer    | Technology                                      |
|----------|------------------------------------------------|
| Backend  | Python, Flask, SQLite, SQLAlchemy              |
| NLP      | sentence-transformers (`all-MiniLM-L6-v2`), scikit-learn |
| Frontend | React (Vite), Tailwind CSS, React Router       |
| Auth     | JWT (flask-jwt-extended)                        |
| Job API  | Remotive API (free, no key)                     |

## Project Structure

```
JobRecommendationEngine/
├── backend/
│   ├── app.py                  # Flask app entry point
│   ├── config.py               # Configuration
│   ├── models.py               # Database models
│   ├── seed_data.py            # 30 mock jobs for demo
│   ├── requirements.txt
│   ├── routes/
│   │   ├── auth.py             # Register / Login
│   │   ├── profile.py          # Resume upload & preferences
│   │   ├── jobs.py             # Browse & fetch jobs
│   │   ├── recommendations.py  # AI-powered matching
│   │   └── applications.py     # Apply, save, notifications
│   ├── services/
│   │   ├── nlp_service.py      # Embeddings & text processing
│   │   ├── recommendation_engine.py  # Similarity + priority
│   │   └── job_fetcher.py      # Remotive API integration
│   └── tests/                  # pytest unit tests
├── frontend/
│   └── src/
│       ├── pages/              # Login, Register, Dashboard, Profile, Recommendations, Applications
│       ├── components/         # Navbar, JobCard, ProtectedRoute
│       ├── context/            # AuthContext
│       └── api/                # Axios setup
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.9+
- Node.js 18+
- pip and npm

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate          # Windows

# Install dependencies
pip install -r requirements.txt

# Run the server (seeds 30 mock jobs on first run)
python app.py
```

The backend runs at **http://localhost:5001** (port 5000 is often used by macOS AirPlay).

> Note: First run downloads the `all-MiniLM-L6-v2` model (~80MB) and generates embeddings for all seed jobs. This takes 1–2 minutes.

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server
npm run dev
```

The frontend runs at **http://localhost:3000** and proxies API calls to the backend.

## Demo Walkthrough

1. **Register** — Create an account at `/register`
2. **Upload Resume** — Go to Profile, upload a PDF or paste resume text
3. **Set Preferences** — Choose preferred roles, category, location
4. **View Recommendations** — See AI-matched jobs with similarity scores and matched skills
5. **Apply** — Click "Apply" on individual jobs, or enable auto-apply for high-match jobs
6. **Track** — View all applications and their status on the Applications page

## How the Recommendation Engine Works

```
User Resume → Text Extraction → Preprocessing → Embedding (384-dim)
                                                        ↓
Job Description → Preprocessing → Embedding (384-dim)  →  Cosine Similarity
                                                        ↓
                                               Priority Score Calculation
                                               (similarity + role_boost + recency_boost)
                                                        ↓
                                               Hard Filters (category, location)
                                                        ↓
                                               Top-N Recommendations
                                               + Matched Skills (explainability)
```

## Running Tests

```bash
cd backend
pytest tests/ -v
```

## API Endpoints

| Method | Endpoint                       | Description                    |
|--------|-------------------------------|--------------------------------|
| POST   | `/api/auth/register`          | Register a new user            |
| POST   | `/api/auth/login`             | Login and get JWT token        |
| GET    | `/api/profile/`               | Get user profile               |
| POST   | `/api/profile/resume`         | Upload resume (PDF or text)    |
| PUT    | `/api/profile/preferences`    | Update job preferences         |
| GET    | `/api/jobs/`                  | List all jobs (paginated)      |
| POST   | `/api/jobs/fetch`             | Fetch new jobs from Remotive   |
| GET    | `/api/recommendations/`      | Get personalized recommendations |
| POST   | `/api/applications/apply`     | Apply to a job (simulated)     |
| POST   | `/api/applications/save`      | Save a job for later           |
| GET    | `/api/applications/`          | List all applications          |
| GET    | `/api/applications/notifications` | Get notifications           |
| PUT    | `/api/applications/notifications/read` | Mark notifications read |
