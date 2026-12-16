"""Service de gestion des salles."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import Any, Mapping

from app.models.exceptions import BusinessError, NotFoundError, ValidationError
from app.models.room import Room
from app.repositories import reservation_repository, room_repository
from app.validators import validate_room_form
from database.database import transaction


def list_rooms() -> list[Room]:
    return room_repository.list_all()


def list_available_rooms() -> list[Room]:
    return room_repository.list_available()


def get_room(room_id: int) -> Room:
    room = room_repository.get_by_id(room_id)
    if room is None:
        raise NotFoundError("La salle demandée est introuvable.")
    return room


def count_rooms() -> int:
    return room_repository.count_all()


def count_available_rooms() -> int:
    return room_repository.count_available()


def list_rooms_for_admin() -> list[Room]:
    """Liste les salles avec leurs réservations encore actives."""
    aujourd_hui = date.today().isoformat()
    maintenant = datetime.now().strftime("%H:%M")
    return room_repository.list_with_active_counts(aujourd_hui, maintenant)


def create_room(form: Mapping[str, Any]) -> Room:
    data = validate_room_form(form)

    with transaction() as connection:
        if room_repository.get_by_name(data["nom"], connection):
            raise ValidationError("Une salle porte déjà ce nom.")

        try:
            room_id = room_repository.create(data, connection)
        except sqlite3.IntegrityError as exc:
            raise ValidationError("Une salle porte déjà ce nom.") from exc

        room = room_repository.get_by_id(room_id, connection)

    if room is None:  # pragma: no cover - défense en profondeur
        raise NotFoundError("La salle créée est introuvable.")
    return room


def update_room(room_id: int, form: Mapping[str, Any]) -> Room:
    data = validate_room_form(form)

    with transaction() as connection:
        existing = room_repository.get_by_id(room_id, connection)
        if existing is None:
            raise NotFoundError("La salle demandée est introuvable.")

        homonyme = room_repository.get_by_name(data["nom"], connection)
        if homonyme is not None and homonyme.id != room_id:
            raise ValidationError("Une autre salle porte déjà ce nom.")

        try:
            room_repository.update(room_id, data, connection)
        except sqlite3.IntegrityError as exc:
            raise ValidationError("Une autre salle porte déjà ce nom.") from exc

        room = room_repository.get_by_id(room_id, connection)

    if room is None:  # pragma: no cover - défense en profondeur
        raise NotFoundError("La salle modifiée est introuvable.")
    return room


def delete_room(room_id: int) -> None:
    """Supprime une salle uniquement si aucune réservation n'est encore active."""
    aujourd_hui = date.today().isoformat()
    maintenant = datetime.now().strftime("%H:%M")

    with transaction() as connection:
        room = room_repository.get_by_id(room_id, connection)
        if room is None:
            raise NotFoundError("La salle demandée est introuvable.")

        active = reservation_repository.count_active_for_room(
            room_id, aujourd_hui, maintenant, connection
        )
        if active > 0:
            raise BusinessError(
                "Impossible de supprimer cette salle : elle possède "
                f"{active} réservation(s) encore active(s). "
                "Annulez-les d'abord ou marquez la salle comme indisponible."
            )

        # Les réservations annulées ou passées sont supprimées en cascade.
        room_repository.delete(room_id, connection)
