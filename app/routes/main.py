"""Page d'accueil publique et sonde de santé."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, render_template

from app.services import room_service, stats_service
from database.database import get_db

bp = Blueprint("main", __name__)


@bp.get("/")
def home():
    salles = room_service.list_available_rooms()
    return render_template(
        "main/home.html",
        salles=salles[:3],
        total_salles_disponibles=len(salles),
        indicateurs=stats_service.public_summary(),
    )


@bp.get("/healthz")
def health():
    """Sonde de disponibilité pour la supervision et les hébergeurs."""
    try:
        get_db().execute("SELECT 1").fetchone()
    except Exception:  # pragma: no cover - défense en profondeur
        current_app.logger.exception("Sonde de santé : base de données inaccessible")
        response = jsonify({"status": "error", "database": "error"})
        response.status_code = 503
        response.headers["Cache-Control"] = "no-store"
        return response

    response = jsonify({"status": "ok", "database": "ok"})
    response.headers["Cache-Control"] = "no-store"
    return response
