import redis
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

from app.config import Config

db = SQLAlchemy()
jwt = JWTManager()
redis_client = redis.Redis.from_url(Config.REDIS_URL, decode_responses=True)
