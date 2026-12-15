from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def error(msg, code=400):
    return jsonify({"error": msg}), code


def roles_required(*roles):
    """Dekorator: ruta je dostupna samo korisnicima sa jednom od zadatih uloga."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            if get_jwt().get("role") not in roles:
                return error("Nemate pristup", 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator
