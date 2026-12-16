"""Accès SQL aux réservations et aux statistiques associées."""

from __future__ import annotations

import sqlite3
from typing import Any

from app.models.reservation import Reservation
from database.database import get_db

_DETAIL_SELECT = """
    SELECT r.*,
           s.nom AS salle_nom,
           s.localisation AS salle_localisation,
           u.nom AS utilisateur_nom,
           u.email AS utilisateur_email
    FROM reservations AS r
    JOIN salles AS s ON s.id = r.salle_id
    JOIN utilisateurs AS u ON u.id = r.utilisateur_id
"""


def _connection(connection: sqlite3.Connection | None = None) -> sqlite3.Connection:
    return connection if connection is not None else get_db()


def create(
    utilisateur_id: int,
    salle_id: int,
    date_reservation: str,
    heure_debut: str,
    heure_fin: str,
    connection: sqlite3.Connection | None = None,
) -> int:
    cursor = _connection(connection).execute(
        """
        INSERT INTO reservations
            (utilisateur_id, salle_id, date_reservation, heure_debut, heure_fin)
        VALUES (?, ?, ?, ?, ?)
        """,
        (utilisateur_id, salle_id, date_reservation, heure_debut, heure_fin),
    )
    return int(cursor.lastrowid)


def get_by_id(
    reservation_id: int,
    connection: sqlite3.Connection | None = None,
) -> Reservation | None:
    row = _connection(connection).execute(
        _DETAIL_SELECT + " WHERE r.id = ?",
        (reservation_id,),
    ).fetchone()
    return Reservation.from_row(row) if row else None


def list_for_user(
    user_id: int,
    connection: sqlite3.Connection | None = None,
) -> list[Reservation]:
    rows = _connection(connection).execute(
        _DETAIL_SELECT
        + """
        WHERE r.utilisateur_id = ?
        ORDER BY r.date_reservation ASC, r.heure_debut ASC
        """,
        (user_id,),
    ).fetchall()
    return [Reservation.from_row(row) for row in rows]


def list_all(
    filters: dict[str, Any] | None = None,
    connection: sqlite3.Connection | None = None,
) -> list[Reservation]:
    filters = filters or {}
    clauses: list[str] = []
    params: list[Any] = []

    if filters.get("date"):
        clauses.append("r.date_reservation = ?")
        params.append(filters["date"])
    if filters.get("salle_id"):
        clauses.append("r.salle_id = ?")
        params.append(filters["salle_id"])
    if filters.get("statut"):
        clauses.append("r.statut = ?")
        params.append(filters["statut"])

    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    query = (
        _DETAIL_SELECT
        + where
        + " ORDER BY r.date_reservation DESC, r.heure_debut DESC"
    )
    rows = _connection(connection).execute(query, params).fetchall()
    return [Reservation.from_row(row) for row in rows]


def list_upcoming(
    today: str,
    now_time: str,
    limit: int = 8,
    connection: sqlite3.Connection | None = None,
) -> list[Reservation]:
    rows = _connection(connection).execute(
        _DETAIL_SELECT
        + """
        WHERE r.statut = 'confirmee'
          AND (
              r.date_reservation > ?
              OR (r.date_reservation = ? AND r.heure_debut >= ?)
          )
        ORDER BY r.date_reservation ASC, r.heure_debut ASC
        LIMIT ?
        """,
        (today, today, now_time, limit),
    ).fetchall()
    return [Reservation.from_row(row) for row in rows]


def list_for_date(
    jour: str,
    connection: sqlite3.Connection | None = None,
) -> list[Reservation]:
    rows = _connection(connection).execute(
        _DETAIL_SELECT
        + " WHERE r.date_reservation = ? ORDER BY r.heure_debut ASC",
        (jour,),
    ).fetchall()
    return [Reservation.from_row(row) for row in rows]


def has_overlap(
    salle_id: int,
    date_reservation: str,
    heure_debut: str,
    heure_fin: str,
    exclude_id: int | None = None,
    connection: sqlite3.Connection | None = None,
) -> bool:
    """Détecte un chevauchement strict avec une réservation confirmée."""
    query = """
        SELECT 1
        FROM reservations
        WHERE salle_id = ?
          AND date_reservation = ?
          AND statut = 'confirmee'
          AND heure_debut < ?
          AND heure_fin > ?
    """
    params: list[Any] = [salle_id, date_reservation, heure_fin, heure_debut]
    if exclude_id is not None:
        query += " AND id <> ?"
        params.append(exclude_id)
    query += " LIMIT 1"
    row = _connection(connection).execute(query, params).fetchone()
    return row is not None


def count_active_for_room(
    salle_id: int,
    today: str,
    now_time: str,
    connection: sqlite3.Connection | None = None,
) -> int:
    row = _connection(connection).execute(
        """
        SELECT COUNT(*) AS total
        FROM reservations
        WHERE salle_id = ?
          AND statut = 'confirmee'
          AND (
              date_reservation > ?
              OR (date_reservation = ? AND heure_fin > ?)
          )
        """,
        (salle_id, today, today, now_time),
    ).fetchone()
    return int(row["total"])


def cancel(
    reservation_id: int,
    connection: sqlite3.Connection | None = None,
) -> int:
    cursor = _connection(connection).execute(
        """
        UPDATE reservations
        SET statut = 'annulee'
        WHERE id = ? AND statut = 'confirmee'
        """,
        (reservation_id,),
    )
    return cursor.rowcount


def booked_slots(
    salle_id: int,
    date_reservation: str,
    connection: sqlite3.Connection | None = None,
) -> list[dict[str, str]]:
    rows = _connection(connection).execute(
        """
        SELECT heure_debut, heure_fin
        FROM reservations
        WHERE salle_id = ?
          AND date_reservation = ?
          AND statut = 'confirmee'
        ORDER BY heure_debut ASC
        """,
        (salle_id, date_reservation),
    ).fetchall()
    return [
        {"debut": row["heure_debut"], "fin": row["heure_fin"]} for row in rows
    ]


def count_all(connection: sqlite3.Connection | None = None) -> int:
    row = _connection(connection).execute(
        "SELECT COUNT(*) AS total FROM reservations"
    ).fetchone()
    return int(row["total"])


def count_by_status(
    statut: str,
    connection: sqlite3.Connection | None = None,
) -> int:
    row = _connection(connection).execute(
        "SELECT COUNT(*) AS total FROM reservations WHERE statut = ?",
        (statut,),
    ).fetchone()
    return int(row["total"])


def count_upcoming(
    today: str,
    now_time: str,
    connection: sqlite3.Connection | None = None,
) -> int:
    row = _connection(connection).execute(
        """
        SELECT COUNT(*) AS total
        FROM reservations
        WHERE statut = 'confirmee'
          AND (
              date_reservation > ?
              OR (date_reservation = ? AND heure_debut >= ?)
          )
        """,
        (today, today, now_time),
    ).fetchone()
    return int(row["total"])


def room_usage_stats(
    connection: sqlite3.Connection | None = None,
) -> list[dict[str, Any]]:
    """Nombre de réservations confirmées et durée réservée par salle."""
    minutes_expression = """
        (CAST(substr(r.heure_fin, 1, 2) AS INTEGER) * 60
         + CAST(substr(r.heure_fin, 4, 2) AS INTEGER))
        - (CAST(substr(r.heure_debut, 1, 2) AS INTEGER) * 60
           + CAST(substr(r.heure_debut, 4, 2) AS INTEGER))
    """
    rows = _connection(connection).execute(
        f"""
        SELECT s.id, s.nom, s.capacite, s.localisation, s.statut,
               SUM(CASE WHEN r.statut = 'confirmee' THEN 1 ELSE 0 END)
                   AS reservations_confirmees,
               COALESCE(SUM(
                   CASE WHEN r.statut = 'confirmee' THEN {minutes_expression}
                        ELSE 0 END
               ), 0) AS minutes_reservees
        FROM salles AS s
        LEFT JOIN reservations AS r ON r.salle_id = s.id
        GROUP BY s.id
        ORDER BY minutes_reservees DESC, s.nom COLLATE NOCASE ASC
        """
    ).fetchall()
    return [
        {
            "id": int(row["id"]),
            "nom": row["nom"],
            "capacite": int(row["capacite"]),
            "localisation": row["localisation"],
            "statut": row["statut"],
            "reservations_confirmees": int(row["reservations_confirmees"] or 0),
            "minutes_reservees": int(row["minutes_reservees"] or 0),
        }
        for row in rows
    ]
