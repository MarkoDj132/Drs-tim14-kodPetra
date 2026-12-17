import os
import time

from flask import Flask, send_from_directory
from flask_cors import CORS
from sqlalchemy.exc import OperationalError
from werkzeug.security import generate_password_hash

from app.config import Config
from app.extensions import db, jwt, socketio


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, origins=[app.config["CLIENT_URL"]])

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db.init_app(app)
    jwt.init_app(app)
    socketio.init_app(app, async_mode="threading", cors_allowed_origins=app.config["CLIENT_URL"],
                      message_queue=app.config["SOCKETIO_MESSAGE_QUEUE"])

    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.admin import admin_bp
    from app.routes.trails import trails_bp
    from app.routes.completions import completions_bp
    from app.routes.social import social_bp
    from app.routes.notifications import notifications_bp
    from app import sockets  # noqa: F401  (registruje Socket.IO događaje)
    for bp in (auth_bp, users_bp, admin_bp, trails_bp, completions_bp, social_bp, notifications_bp):
        app.register_blueprint(bp)

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    with app.app_context():
        from app.models import User
        for attempt in range(10):  # baza (npr. u Docker-u) može da se podiže sporije od Engine-a
            try:
                db.create_all()
                break
            except OperationalError:
                if attempt == 9:
                    raise
                print("Baza nije spremna, pokušavam ponovo...", flush=True)
                time.sleep(3)
        seed_admin(app, User)
    return app


def seed_admin(app, User):
    """Pravi admina pri prvom pokretanju (admin se ne registruje kroz API)."""
    if User.query.filter_by(role="admin").first():
        return
    from datetime import date
    db.session.add(User(
        first_name="Admin", last_name="Admin", email=app.config["ADMIN_EMAIL"],
        password_hash=generate_password_hash(app.config["ADMIN_PASSWORD"]),
        birth_date=date(1990, 1, 1), gender="M", country="Srbija",
        street="Admin", number="1", role="admin"))
    db.session.commit()
