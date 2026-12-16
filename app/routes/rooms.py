"""Consultation publique des salles."""

from __future__ import annotations

from flask import Blueprint, render_template

from app.services import room_service

bp = Blueprint("rooms", __name__)


@bp.get("/salles")
def index():
    toutes_les_salles = room_service.list_rooms()
    disponibles = [salle for salle in toutes_les_salles if salle.is_available]
    indisponibles = [salle for salle in toutes_les_salles if not salle.is_available]
    return render_template(
        "rooms/index.html",
        salles=disponibles,
        salles_indisponibles=indisponibles,
        total=toutes_les_salles,
    )


@bp.get("/salles/<int:room_id>")
def detail(room_id: int):
    salle = room_service.get_room(room_id)
    return render_template("rooms/detail.html", salle=salle)
