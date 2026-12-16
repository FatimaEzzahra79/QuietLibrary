"""Tableau de bord étudiant."""

from __future__ import annotations

from datetime import date

from flask import Blueprint, g, render_template

from app.security import student_required
from app.services import room_service, stats_service

bp = Blueprint("student", __name__)


@bp.get("/tableau-de-bord")
@student_required
def dashboard():
    donnees = stats_service.student_dashboard(g.user.id)
    salles_disponibles = room_service.list_available_rooms()
    return render_template(
        "student/dashboard.html",
        a_venir=donnees["a_venir"],
        historique=donnees["historique"][:3],
        stats=donnees["stats"],
        prochaine=donnees["prochaine"],
        salles=salles_disponibles[:3],
        nombre_salles_disponibles=len(salles_disponibles),
        aujourd_hui=date.today(),
    )
