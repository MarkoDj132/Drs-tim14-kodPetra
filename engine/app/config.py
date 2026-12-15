import os
from datetime import timedelta


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root:root@localhost:3307/planinarenje")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-promeni-me")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CLIENT_URL = os.getenv("CLIENT_URL", "http://localhost:5173")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@planinarenje.rs")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin123!")

    MAX_FAILED_LOGINS = 3
    LOCK_SECONDS = 15 * 60
