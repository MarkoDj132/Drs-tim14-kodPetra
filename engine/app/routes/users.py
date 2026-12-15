# Vlasnik: Član 1
# Profil korisnika, izmena podataka, slika profila, zahtev za ulogu autora
from flask import Blueprint

users_bp = Blueprint("users", __name__, url_prefix="/api/users")
