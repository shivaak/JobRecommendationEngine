import os
from datetime import timedelta

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from models import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(
        seconds=app.config.get("JWT_ACCESS_TOKEN_EXPIRES", 86400)
    )

    CORS(app)
    db.init_app(app)
    JWTManager(app)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(Config.BASE_DIR, "instance"), exist_ok=True)

    from routes.auth import auth_bp
    from routes.profile import profile_bp
    from routes.jobs import jobs_bp
    from routes.recommendations import recommendations_bp
    from routes.applications import applications_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(profile_bp, url_prefix="/api/profile")
    app.register_blueprint(jobs_bp, url_prefix="/api/jobs")
    app.register_blueprint(recommendations_bp, url_prefix="/api/recommendations")
    app.register_blueprint(applications_bp, url_prefix="/api/applications")

    with app.app_context():
        db.create_all()

        from seed_data import seed_jobs
        seed_jobs()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5001)
