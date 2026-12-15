from flask import Flask
from flask_cors import CORS
from werkzeug.security import generate_password_hash

from app.config import Config
from app.extensions import db, jwt


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, origins=[app.config["CLIENT_URL"]])

    db.init_app(app)
    jwt.init_app(app)

    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.admin import admin_bp
    from app.routes.trails import trails_bp
    from app.routes.completions import completions_bp
    from app.routes.social import social_bp
    from app.routes.notifications import notifications_bp
    for bp in (auth_bp, users_bp, admin_bp, trails_bp, completions_bp, social_bp, notifications_bp):
        app.register_blueprint(bp)

    with app.app_context():
        from app.models import User
        db.create_all()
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
