# WebSocket (Socket.IO). Klijent se konektuje sa: io(URL, { auth: { token: "<JWT>" } })
# Svaki korisnik ulazi u sobu "user:<id>", a admin i u sobu "admins".
from flask_jwt_extended import decode_token
from flask_socketio import join_room

from app.extensions import db, redis_client, socketio
from app.models import User


@socketio.on("connect")
def on_connect(auth):
    try:
        payload = decode_token((auth or {}).get("token"))
    except Exception:
        return False  # odbij konekciju bez ispravnog tokena
    if redis_client.exists("blacklist:" + payload["jti"]):
        return False
    user = db.session.get(User, int(payload["sub"]))
    if user is None:
        return False
    join_room("user:%d" % user.id)
    if user.role == "admin":
        join_room("admins")
