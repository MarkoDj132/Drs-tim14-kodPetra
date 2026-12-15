# Vlasnik: Član 2
# Ocene, komentari, omiljene, praćenje staza, javni profil autora
from flask import Blueprint

social_bp = Blueprint("social", __name__, url_prefix="/api/social")
