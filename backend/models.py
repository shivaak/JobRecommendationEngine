from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    resume_text = db.Column(db.Text, default="")
    resume_embedding = db.Column(db.LargeBinary, nullable=True)
    preferences = db.Column(db.Text, default="{}")
    auto_apply = db.Column(db.Boolean, default=False)
    auto_apply_threshold = db.Column(db.Float, default=0.7)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="user", lazy=True)
    notifications = db.relationship("Notification", backref="user", lazy=True)

    def get_preferences(self):
        return json.loads(self.preferences) if self.preferences else {}

    def set_preferences(self, prefs):
        self.preferences = json.dumps(prefs)


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), default="")
    location = db.Column(db.String(200), default="Remote")
    job_type = db.Column(db.String(50), default="Full-time")
    url = db.Column(db.String(500), default="")
    source = db.Column(db.String(50), default="seed")
    skills = db.Column(db.Text, default="")
    embedding = db.Column(db.LargeBinary, nullable=True)
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="job", lazy=True)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    status = db.Column(db.String(20), default="applied")
    similarity_score = db.Column(db.Float, default=0.0)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
