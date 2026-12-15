# Vlasnik: Član 1
# Admin: lista/brisanje korisnika, zahtevi za autora, statistika, PDF izveštaj
from flask import Blueprint

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")
