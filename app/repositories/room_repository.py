"""Accès SQL aux salles."""

from __future__ import annotations

import sqlite3
from typing import Any

from app.models.room import Room
from database.database import get_db


def _connection(connection: sqlite3.Connection | None = None) -> sqlite3.Connection:
    return connection if connection is not None else get_db()


def create(
    data: dict[str, Any],
    connection: sqlite3.Connection | None = None,
) -> int:
    cursor = _connection(connection).execute(
        """
        INSERT INTO salles (nom, capacite, localisation, description, statut)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            data["nom"],
            data["capacite"],
            data["localisation"],
            data["description"],
            data["statut"],
        ),
    )
    return int(cursor.lastrowid)


def update(
    room_id: int,
    data: dict[str, Any],
    connection: sqlite3.Connection | None = None,
) -> int:
    cursor = _connection(connection).execute(
        """
        UPDATE salles
        SET nom = ?, capacite = ?, localisation = ?, description = ?, statut = ?
        WHERE id = ?
        """,
        (
            data["nom"],
            data["capacite"],
            data["localisation"],
            data["description"],
            data["statut"],
            room_id,
        ),
    )
    return cursor.rowcount


def delete(
    room_id: int,
    connection: sqlite3.Connection | None = None,
) -> int:
    cursor = _connection(connection).execute(
        "DELETE FROM salles WHERE id = ?",
        (room_id,),
    )
    return cursor.rowcount


def get_by_id(
    room_id: int,
    connection: sqlite3.Connection | None = None,
) -> Room | None:
    row = _connection(connection).execute(
        "SELECT * FROM salles WHERE id = ?",
        (room_id,),
    ).fetchone()
    return Room.from_row(row) if row else None


def get_by_name(
    nom: str,
    connection: sqlite3.Connection | None = None,
) -> Room | None:
    row = _connection(connection).execute(
        "SELECT * FROM salles WHERE nom = ? COLLATE NOCASE",
        (nom,),
    ).fetchone()
    return Room.from_row(row) if row else None


def list_all(connection: sqlite3.Connection | None = None) -> list[Room]:
    rows = _connection(connection).execute(
        "SELECT * FROM salles ORDER BY nom COLLATE NOCASE ASC"
    ).fetchall()
    return [Room.from_row(row) for row in rows]


def list_available(connection: sqlite3.Connection | None = None) -> list[Room]:
    rows = _connection(connection).execute(
        """
        SELECT * FROM salles
        WHERE statut = 'disponible'
        ORDER BY capacite ASC, nom COLLATE NOCASE ASC
        """
    ).fetchall()
    return [Room.from_row(row) for row in rows]


def list_with_active_counts(
    today: str,
    now_time: str,
    connection: sqlite3.Connection | None = None,
) -> list[Room]:
    """Liste toutes les salles avec le nombre de réservations encore actives."""
    rows = _connection(connection).execute(
        """
        SELECT s.*,
               (
                   SELECT COUNT(*)
                   FROM reservations AS r
                   WHERE r.salle_id = s.id
                     AND r.statut = 'confirmee'
                     AND (
                         r.date_reservation > ?
                         OR (r.date_reservation = ? AND r.heure_fin > ?)
                     )
               ) AS reservations_actives
        FROM salles AS s
        ORDER BY s.nom COLLATE NOCASE ASC
        """,
        (today, today, now_time),
    ).fetchall()
    return [Room.from_row(row) for row in rows]


def count_all(connection: sqlite3.Connection | None = None) -> int:
    row = _connection(connection).execute(
        "SELECT COUNT(*) AS total FROM salles"
    ).fetchone()
    return int(row["total"])


def count_available(connection: sqlite3.Connection | None = None) -> int:
    row = _connection(connection).execute(
        "SELECT COUNT(*) AS total FROM salles WHERE statut = 'disponible'"
    ).fetchone()
    return int(row["total"])
