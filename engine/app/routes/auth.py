import re
from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import (create_access_token, get_jwt, get_jwt_identity,
                                jwt_required)
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, jwt, redis_client
from app.models import User
from app.utils import error

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
REGISTER_FIELDS = ["first_name", "last_name", "email", "password", "birth_date",
                   "gender", "country", "street", "number"]


@jwt.token_in_blocklist_loader
def is_token_blacklisted(jwt_header, jwt_payload):
    return redis_client.exists("blacklist:" + jwt_payload["jti"]) == 1


@jwt.unauthorized_loader
def missing_token(reason):
    return error("Potrebna je prijava", 401)


@jwt.invalid_token_loader
def invalid_token(reason):
    return error("Neispravan token", 401)


@jwt.expired_token_loader
def expired_token(jwt_header, jwt_payload):
    return error("Sesija je istekla, prijavite se ponovo", 401)


@jwt.revoked_token_loader
def revoked_token(jwt_header, jwt_payload):
    return error("Token više ne važi (odjavljeni ste)", 401)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    missing = [f for f in REGISTER_FIELDS if not str(data.get(f, "")).strip()]
    if missing:
        return error("Nedostaju polja: " + ", ".join(missing))

    email = data["email"].strip().lower()
    if not EMAIL_RE.match(email):
        return error("Neispravan email")
    if len(data["password"]) < 8:
        return error("Lozinka mora imati bar 8 karaktera")
    try:
        birth_date = datetime.strptime(data["birth_date"], "%Y-%m-%d").date()
    except ValueError:
        return error("Datum rođenja mora biti u formatu YYYY-MM-DD")
    if birth_date >= datetime.utcnow().date():
        return error("Datum rođenja mora biti u prošlosti")
    if User.query.filter_by(email=email).first():
        return error("Korisnik sa tim emailom već postoji", 409)

    user = User(
        first_name=data["first_name"].strip(), last_name=data["last_name"].strip(),
        email=email, password_hash=generate_password_hash(data["password"]),
        birth_date=birth_date, gender=data["gender"], country=data["country"].strip(),
        street=data["street"].strip(), number=str(data["number"]).strip(), role="planinar")
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if not email or not password:
        return error("Email i lozinka su obavezni")

    # Blokada: brojač neuspešnih pokušaja u Redis-u (TTL 15 min)
    key = "login_fail:" + email
    fails = int(redis_client.get(key) or 0)
    if fails >= current_app.config["MAX_FAILED_LOGINS"]:
        minutes = max(redis_client.ttl(key), 0) // 60 + 1
        return error("Previše neuspešnih pokušaja. Pokušajte ponovo za ~%d min." % minutes, 429)

    user = User.query.filter_by(email=email).first()
    if user is None or not check_password_hash(user.password_hash, password):
        # TTL se postavlja pri prvom neuspehu; blokada traje 15 min od tog trenutka
        if redis_client.incr(key) == 1:
            redis_client.expire(key, current_app.config["LOCK_SECONDS"])
        return error("Pogrešan email ili lozinka", 401)

    redis_client.delete(key)
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": user.to_dict()})


@auth_bp.post("/logout")
@jwt_required()
def logout():
    # Token ide na crnu listu do svog isteka
    payload = get_jwt()
    ttl = int(payload["exp"] - datetime.now(timezone.utc).timestamp())
    if ttl > 0:
        redis_client.setex("blacklist:" + payload["jti"], ttl, "1")
    return jsonify({"message": "Uspešno ste se odjavili"})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if user is None:
        return error("Korisnik ne postoji", 404)
    return jsonify(user.to_dict())
