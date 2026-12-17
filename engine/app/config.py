import os
from datetime import timedelta


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root:root@localhost:3307/planinarenje")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-promeni-me")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    # Redis kao message queue: omogućava da i zasebni procesi (worker) šalju WebSocket događaje
    SOCKETIO_MESSAGE_QUEUE = os.getenv("SOCKETIO_MESSAGE_QUEUE", REDIS_URL) or None
    CLIENT_URL = os.getenv("CLIENT_URL", "http://localhost:5173")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@planinarenje.rs")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin123!")

    MAX_FAILED_LOGINS = 3
    LOCK_SECONDS = 15 * 60
    UPLOAD_FOLDER = os.getenv(
        "UPLOAD_FOLDER", os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads"))
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # najviše 5 MB po zahtevu

    # SMTP (ako SMTP_HOST nije zadat, imejlovi se samo ispisuju u konzoli workera)
    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM = os.getenv("SMTP_FROM", "planinarenje@localhost")
