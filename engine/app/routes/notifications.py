# Vlasnik: Član 2
# Lista obaveštenja (upozorenja o nevremenu i dr.)
from flask import Blueprint

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")
