import redis
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO

from app.config import Config

db = SQLAlchemy()
jwt = JWTManager()
socketio = SocketIO()
redis_client = redis.Redis.from_url(Config.REDIS_URL, decode_responses=True)
