# Vlasnik: Član 1
# Profil korisnika, izmena podataka, slika profila, zahtev za ulogu autora
from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.realtime import emit_to_admins
from app.models import RoleRequest, User
from app.routes.auth import EMAIL_RE
from app.utils import current_user, error, save_image

users_bp = Blueprint("users", __name__, url_prefix="/api/users")

TEXT_FIELDS = ["first_name", "last_name", "gender", "country", "street", "number"]


@users_bp.put("/me")
@jwt_required()
def update_me():
    user = current_user()
    data = request.get_json(silent=True) or {}

    for f in TEXT_FIELDS:
        if f in data:
            value = str(data[f]).strip()
            if not value:
                return error("Polje '%s' ne sme biti prazno" % f)
            setattr(user, f, value)

    if "email" in data:
        email = str(data["email"]).strip().lower()
        if not EMAIL_RE.match(email):
            return error("Neispravan email")
        other = User.query.filter_by(email=email).first()
        if other and other.id != user.id:
            return error("Email je već zauzet", 409)
        user.email = email

    if "birth_date" in data:
        try:
            birth_date = datetime.strptime(data["birth_date"], "%Y-%m-%d").date()
        except ValueError:
            return error("Datum rođenja mora biti u formatu YYYY-MM-DD")
        if birth_date >= datetime.utcnow().date():
            return error("Datum rođenja mora biti u prošlosti")
        user.birth_date = birth_date

    if data.get("password"):
        if len(data["password"]) < 8:
            return error("Lozinka mora imati bar 8 karaktera")
        user.password_hash = generate_password_hash(data["password"])

    db.session.commit()
    return jsonify(user.to_dict())


@users_bp.post("/me/image")
@jwt_required()
def upload_image():
    file = request.files.get("image")
    if file is None:
        return error("Nedostaje fajl 'image'")
    filename = save_image(file)
    if filename is None:
        return error("Dozvoljeni formati: png, jpg, jpeg, gif, webp")
    user = current_user()
    user.image = filename
    db.session.commit()
    return jsonify(user.to_dict())


@users_bp.post("/me/role-request")
@jwt_required()
def create_role_request():
    user = current_user()
    if user.role != "planinar":
        return error("Zahtev mogu poslati samo korisnici sa ulogom planinar")
    if RoleRequest.query.filter_by(user_id=user.id, status="pending").first():
        return error("Već imate zahtev na čekanju", 409)
    req = RoleRequest(user_id=user.id)
    db.session.add(req)
    db.session.commit()
    emit_to_admins("role_request_created", role_request_to_dict(req))
    return jsonify(role_request_to_dict(req)), 201


@users_bp.get("/me/role-request")
@jwt_required()
def my_role_request():
    """Poslednji zahtev korisnika (status i razlog odbijanja ako postoji)."""
    req = (RoleRequest.query.filter_by(user_id=current_user().id)
           .order_by(RoleRequest.id.desc()).first())
    return jsonify(role_request_to_dict(req) if req else None)


def role_request_to_dict(req):
    return {"id": req.id, "user_id": req.user_id, "status": req.status,
            "reason": req.reason, "created_at": req.created_at.isoformat(),
            "user": req.user.to_dict() if req.user else None}
