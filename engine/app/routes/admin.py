# Vlasnik: Član 1
# Admin: lista/brisanje korisnika, zahtevi za autora, statistika, PDF izveštaj
import os
import tempfile
from datetime import datetime
from multiprocessing import Process

from flask import Blueprint, current_app, jsonify, request, send_file

from app.extensions import db
from app.mail import send_email
from app.models import RoleRequest, Trail, User
from app.realtime import emit_to_user
from app.routes.users import role_request_to_dict
from app.utils import current_user, error, roles_required
from workers.pdf_worker import build_report

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/users")
@roles_required("admin")
def list_users():
    return jsonify([u.to_dict() for u in User.query.order_by(User.id).all()])


@admin_bp.delete("/users/<int:user_id>")
@roles_required("admin")
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return error("Korisnik ne postoji", 404)
    if user.id == current_user().id:
        return error("Ne možete obrisati sopstveni nalog")
    db.session.delete(user)  # povezani podaci se brišu preko ON DELETE CASCADE
    db.session.commit()
    return jsonify({"message": "Nalog je obrisan"})


@admin_bp.get("/role-requests")
@roles_required("admin")
def list_role_requests():
    status = request.args.get("status")  # npr. ?status=pending
    query = RoleRequest.query
    if status:
        query = query.filter_by(status=status)
    return jsonify([role_request_to_dict(r) for r in query.order_by(RoleRequest.id.desc()).all()])


def decide(req_id, status, reason=None):
    req = db.session.get(RoleRequest, req_id)
    if req is None:
        return error("Zahtev ne postoji", 404)
    if req.status != "pending":
        return error("Zahtev je već obrađen", 409)
    req.status = status
    req.reason = reason
    req.decided_at = datetime.utcnow()
    if status == "approved":
        req.user.role = "autor"
    db.session.commit()
    if status == "approved":
        body = "Vaš zahtev za ulogu autora je odobren. Sada možete postavljati planinarske staze."
    else:
        body = "Vaš zahtev za ulogu autora je odbijen.\nRazlog: " + reason
    send_email(req.user.email, "Zahtev za ulogu autora", body)
    data = role_request_to_dict(req)
    emit_to_user(req.user_id, "role_request_decided", data)
    return jsonify(data)


@admin_bp.post("/role-requests/<int:req_id>/approve")
@roles_required("admin")
def approve(req_id):
    return decide(req_id, "approved")


@admin_bp.post("/role-requests/<int:req_id>/reject")
@roles_required("admin")
def reject(req_id):
    reason = str((request.get_json(silent=True) or {}).get("reason", "")).strip()
    if not reason:
        return error("Razlog odbijanja je obavezan")
    return decide(req_id, "rejected", reason)


@admin_bp.get("/stats")
@roles_required("admin")
def stats():
    return jsonify({
        "planinari": User.query.filter_by(role="planinar").count(),
        "autori": User.query.filter_by(role="autor").count(),
        "staze": Trail.query.count(),
    })


@admin_bp.get("/report")
@roles_required("admin")
def report():
    """PDF izveštaj; generiše se u zasebnom procesu."""
    path = os.path.join(tempfile.gettempdir(), "izvestaj-%s.pdf" % datetime.utcnow().strftime("%Y%m%d%H%M%S%f"))
    proc = Process(target=build_report, args=(current_app.config["SQLALCHEMY_DATABASE_URI"], path))
    proc.start()
    proc.join(30)
    if proc.is_alive():
        proc.terminate()
        return error("Generisanje izveštaja traje predugo", 504)
    if proc.exitcode != 0 or not os.path.exists(path):
        return error("Greška pri generisanju izveštaja", 500)
    return send_file(path, mimetype="application/pdf", as_attachment=True, download_name="izvestaj.pdf")
