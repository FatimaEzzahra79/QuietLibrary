"""Service des réservations : disponibilité, conflits et annulation."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import Any, Mapping

from flask import current_app

from app.models.exceptions import (
    BusinessError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.models.reservation import Reservation
from app.repositories import reservation_repository, room_repository
from app.validators import validate_availability_query, validate_reservation_filters
from app.validators import validate_reservation_form
from database.database import transaction

CONFLICT_MESSAGE = (
    "Cette salle est déjà réservée sur ce créneau. "
    "Choisissez un autre horaire ou une autre salle."
)


def _library_hours() -> tuple[str, str]:
    return (
        current_app.config["LIBRARY_OPENING_TIME"],
        current_app.config["LIBRARY_CLOSING_TIME"],
    )


def create_reservation(user_id: int, form: Mapping[str, Any]) -> Reservation:
    """Crée une réservation après vérification complète des règles métier.

    Le contrôle de conflit et l'insertion ont lieu dans la même transaction
    ``BEGIN IMMEDIATE``. Le trigger SQLite constitue la dernière barrière
    contre deux réservations strictement simultanées.
    """
    opening, closing = _library_hours()
    data = validate_reservation_form(form, opening=opening, closing=closing)

    with transaction() as connection:
        room = room_repository.get_by_id(data["salle_id"], connection)
        if room is None:
            raise NotFoundError("La salle sélectionnée est introuvable.")
        if not room.is_available:
            raise BusinessError(
                "Cette salle est actuellement indisponible et ne peut pas "
                "être réservée. Choisissez une autre salle."
            )

        if reservation_repository.has_overlap(
            salle_id=data["salle_id"],
            date_reservation=data["date_reservation"],
            heure_debut=data["heure_debut"],
            heure_fin=data["heure_fin"],
            connection=connection,
        ):
            raise ConflictError(CONFLICT_MESSAGE)

        try:
            reservation_id = reservation_repository.create(
                utilisateur_id=user_id,
                salle_id=data["salle_id"],
                date_reservation=data["date_reservation"],
                heure_debut=data["heure_debut"],
                heure_fin=data["heure_fin"],
                connection=connection,
            )
        except sqlite3.IntegrityError as exc:
            if "CONFLIT_RESERVATION" in str(exc):
                raise ConflictError(CONFLICT_MESSAGE) from exc
            raise BusinessError(
                "La réservation n'a pas pu être enregistrée. "
                "Vérifiez les informations saisies."
            ) from exc

        reservation = reservation_repository.get_by_id(
            reservation_id, connection
        )

    if reservation is None:  # pragma: no cover - défense en profondeur
        raise NotFoundError("La réservation créée est introuvable.")
    return reservation


def get_reservation_for_user(
    reservation_id: int,
    user_id: int,
) -> Reservation:
    """Retourne une réservation en garantissant qu'elle appartient à l'étudiant."""
    reservation = reservation_repository.get_by_id(reservation_id)
    if reservation is None or reservation.utilisateur_id != user_id:
        raise NotFoundError("La réservation demandée est introuvable.")
    return reservation


def list_reservations_for_user(user_id: int) -> list[Reservation]:
    return reservation_repository.list_for_user(user_id)


def cancel_reservation(
    reservation_id: int,
    *,
    user_id: int | None = None,
    as_admin: bool = False,
) -> Reservation:
    """Annule une réservation future et non encore commencée."""
    with transaction() as connection:
        reservation = reservation_repository.get_by_id(
            reservation_id, connection
        )
        if reservation is None:
            raise NotFoundError("La réservation demandée est introuvable.")
        if not as_admin and reservation.utilisateur_id != user_id:
            # On ne révèle pas l'existence d'une réservation d'un autre étudiant.
            raise NotFoundError("La réservation demandée est introuvable.")
        if reservation.is_cancelled:
            raise BusinessError("Cette réservation est déjà annulée.")
        if reservation.has_started:
            raise BusinessError(
                "Il n'est plus possible d'annuler une réservation déjà commencée."
            )

        updated = reservation_repository.cancel(reservation_id, connection)
        if updated == 0:
            raise BusinessError("Cette réservation est déjà annulée.")

        reservation = reservation_repository.get_by_id(
            reservation_id, connection
        )

    if reservation is None:  # pragma: no cover - défense en profondeur
        raise NotFoundError("La réservation annulée est introuvable.")
    return reservation


def search_reservations(
    raw_filters: Mapping[str, Any] | None = None,
) -> tuple[list[Reservation], dict[str, Any]]:
    """Retourne toutes les réservations filtrées (espace administrateur)."""
    filters = validate_reservation_filters(raw_filters or {})
    return reservation_repository.list_all(filters), filters


def check_availability(query: Mapping[str, Any]) -> dict[str, Any]:
    """Calcule la disponibilité d'une salle pour une date et un créneau.

    Sans horaires, la réponse liste seulement les créneaux déjà occupés.
    """
    opening, closing = _library_hours()
    data = validate_availability_query(query, opening=opening, closing=closing)

    room = room_repository.get_by_id(data["salle_id"])
    if room is None:
        raise NotFoundError("La salle demandée est introuvable.")

    booked = reservation_repository.booked_slots(
        data["salle_id"], data["date_reservation"]
    )
    result: dict[str, Any] = {
        "salle": {"id": room.id, "nom": room.nom, "statut": room.statut},
        "date": data["date_reservation"],
        "debut": data["heure_debut"],
        "fin": data["heure_fin"],
        "disponible": None,
        "message": "",
        "creneaux_occupes": booked,
    }

    if not room.is_available:
        result["disponible"] = False
        result["message"] = (
            "Cette salle est indisponible et ne peut pas être réservée."
        )
        return result

    if not data["heure_debut"] or not data["heure_fin"]:
        result["message"] = (
            "Sélectionnez un créneau pour vérifier sa disponibilité. "
            "Les créneaux déjà occupés sont affichés ci-dessous."
        )
        return result

    debut_datetime = datetime.combine(
        date.fromisoformat(data["date_reservation"]),
        datetime.strptime(data["heure_debut"], "%H:%M").time(),
    )
    if debut_datetime <= datetime.now():
        result["disponible"] = False
        result["message"] = "Ce créneau est déjà passé et ne peut plus être réservé."
        return result

    if reservation_repository.has_overlap(
        salle_id=data["salle_id"],
        date_reservation=data["date_reservation"],
        heure_debut=data["heure_debut"],
        heure_fin=data["heure_fin"],
    ):
        result["disponible"] = False
        result["message"] = CONFLICT_MESSAGE
        return result

    result["disponible"] = True
    result["message"] = (
        "Ce créneau est disponible. Vous pouvez poursuivre la réservation."
    )
    return result
