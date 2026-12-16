"""Service de synthèse et de statistiques pour les tableaux de bord."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from app.repositories import reservation_repository, room_repository, user_repository
from app.services import auth_service


def public_summary() -> dict[str, int]:
    """Quelques indicateurs réels affichés sur la page d'accueil."""
    return {
        "salles_disponibles": room_repository.count_available(),
        "reservations_confirmees": reservation_repository.count_by_status(
            "confirmee"
        ),
        "etudiants": user_repository.count_students(),
    }


def student_dashboard(user_id: int) -> dict[str, Any]:
    """Prépare les données du tableau de bord d'un étudiant."""
    reservations = reservation_repository.list_for_user(user_id)
    upcoming = sorted(
        (reservation for reservation in reservations if reservation.is_upcoming),
        key=lambda reservation: (
            reservation.date_reservation,
            reservation.heure_debut,
        ),
    )
    history = sorted(
        (reservation for reservation in reservations if not reservation.is_upcoming),
        key=lambda reservation: (
            reservation.date_reservation,
            reservation.heure_debut,
        ),
        reverse=True,
    )

    stats = {
        "total": len(reservations),
        "a_venir": len(upcoming),
        "confirmees": sum(1 for item in reservations if item.is_confirmed),
        "annulees": sum(1 for item in reservations if item.is_cancelled),
    }
    return {
        "reservations": reservations,
        "a_venir": upcoming,
        "historique": history,
        "stats": stats,
        "prochaine": upcoming[0] if upcoming else None,
    }


def admin_dashboard() -> dict[str, Any]:
    """Prépare les indicateurs et statistiques de l'administration."""
    aujourd_hui = date.today().isoformat()
    maintenant = datetime.now().strftime("%H:%M")

    total_reservations = reservation_repository.count_all()
    confirmees = reservation_repository.count_by_status("confirmee")
    annulees = reservation_repository.count_by_status("annulee")
    a_venir = reservation_repository.count_upcoming(aujourd_hui, maintenant)

    usage = reservation_repository.room_usage_stats()
    duree_max = max((ligne["minutes_reservees"] for ligne in usage), default=0)
    for ligne in usage:
        if duree_max > 0 and ligne["minutes_reservees"] > 0:
            pourcentage = round(ligne["minutes_reservees"] / duree_max * 100)
            ligne["utilisation_pct"] = max(3, min(100, pourcentage))
        else:
            ligne["utilisation_pct"] = 0

    return {
        "total_salles": room_repository.count_all(),
        "salles_disponibles": room_repository.count_available(),
        "total_etudiants": auth_service.count_students(),
        "total_reservations": total_reservations,
        "reservations_confirmees": confirmees,
        "reservations_annulees": annulees,
        "reservations_a_venir": a_venir,
        "reservations_du_jour": reservation_repository.list_for_date(aujourd_hui),
        "prochaines_reservations": reservation_repository.list_upcoming(
            aujourd_hui, maintenant, limit=8
        ),
        "usage_salles": usage,
        "aujourd_hui": aujourd_hui,
    }
