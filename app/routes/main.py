"""Page d'accueil publique."""

from __future__ import annotations

from flask import Blueprint, render_template

from app.services import room_service, stats_service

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
