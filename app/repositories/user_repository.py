"""Accès SQL aux comptes utilisateurs."""

from __future__ import annotations

import sqlite3

from app.models.user import User
from database.database import get_db


def _connection(connection: sqlite3.Connection | None = None) -> sqlite3.Connection:
    return connection if connection is not None else get_db()


def create(
    nom: str,
    email: str,
    mot_de_passe_hash: str,
    role: str = "etudiant",
    connection: sqlite3.Connection | None = None,
) -> int:
    cursor = _connection(connection).execute(
        """
        INSERT INTO utilisateurs (nom, email, mot_de_passe, role)
        VALUES (?, ?, ?, ?)
        """,
        (nom, email.lower(), mot_de_passe_hash, role),
    )
    return int(cursor.lastrowid)


def get_by_id(
    user_id: int,
    connection: sqlite3.Connection | None = None,
) -> User | None:
    row = _connection(connection).execute(
        "SELECT * FROM utilisateurs WHERE id = ?",
        (user_id,),
    ).fetchone()
    return User.from_row(row) if row else None


def update_password(
    user_id: int,
    mot_de_passe_hash: str,
    connection: sqlite3.Connection | None = None,
) -> bool:
    """Met à jour le hash du mot de passe et indique si la ligne existe."""
    cursor = _connection(connection).execute(
        "UPDATE utilisateurs SET mot_de_passe = ? WHERE id = ?",
        (mot_de_passe_hash, user_id),
    )
    return cursor.rowcount > 0


def get_by_email(
    email: str,
    connection: sqlite3.Connection | None = None,
) -> User | None:
    row = _connection(connection).execute(
        "SELECT * FROM utilisateurs WHERE email = ? COLLATE NOCASE",
        (email.lower(),),
    ).fetchone()
    return User.from_row(row) if row else None


def list_students(connection: sqlite3.Connection | None = None) -> list[User]:
    """Liste les étudiants avec le nombre de réservations et la dernière date."""
    rows = _connection(connection).execute(
        """
        SELECT u.*,
               COUNT(r.id) AS reservations_count,
               MAX(r.date_reservation) AS derniere_reservation
        FROM utilisateurs AS u
        LEFT JOIN reservations AS r ON r.utilisateur_id = u.id
        WHERE u.role = 'etudiant'
        GROUP BY u.id
        ORDER BY u.nom COLLATE NOCASE ASC
        """
    ).fetchall()
    return [User.from_row(row) for row in rows]


def count_students(connection: sqlite3.Connection | None = None) -> int:
    row = _connection(connection).execute(
        "SELECT COUNT(*) AS total FROM utilisateurs WHERE role = 'etudiant'"
    ).fetchone()
    return int(row["total"])
