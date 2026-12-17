# Slanje real-time događaja klijentima.
#   emit_to_user(user_id, "naziv_dogadjaja", {...})   -> jednom korisniku
#   emit_to_admins("naziv_dogadjaja", {...})          -> svim adminima
# Iz zasebnog procesa (worker) koristiti worker_emitter():
#   worker_emitter().emit("naziv", {...}, to="user:%d" % user_id)
from flask_socketio import SocketIO

from app.config import Config
from app.extensions import socketio


def emit_to_user(user_id, event, data):
    socketio.emit(event, data, to="user:%d" % user_id)


def emit_to_admins(event, data):
    socketio.emit(event, data, to="admins")


def worker_emitter():
    return SocketIO(message_queue=Config.REDIS_URL)
