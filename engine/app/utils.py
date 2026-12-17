import os
import uuid
from functools import wraps

from flask import current_app, jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models import User

ALLOWED_IMAGES = {"png", "jpg", "jpeg", "gif", "webp"}


def error(msg, code=400):
    return jsonify({"error": msg}), code


def current_user():
    """Ulogovani korisnik iz baze (potrebno je @jwt_required())."""
    return db.session.get(User, int(get_jwt_identity()))


def roles_required(*roles):
    """Ruta je dostupna samo korisnicima sa jednom od zadatih uloga.
    Uloga se čita iz baze (ne iz tokena), pa važi odmah po odobravanju zahteva."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = current_user()
            if user is None:
                return error("Korisnik ne postoji", 401)
            if user.role not in roles:
                return error("Nemate pristup", 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def save_image(file):
    """Čuva sliku u uploads/ i vraća ime fajla (ili None ako tip nije dozvoljen)."""
    name = file.filename or ""
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in ALLOWED_IMAGES:
        return None
    filename = uuid.uuid4().hex + "." + ext
    file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
    return filename
