"""Connexion SQLite, transactions et initialisation du schéma.

La couche données ne contient aucune règle métier : elle expose uniquement
des fonctions techniques de connexion et d'exécution du schéma.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from flask import current_app, g

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def connect_database(database_path: str | Path) -> sqlite3.Connection:
    """Ouvre une connexion SQLite configurée.

    ``isolation_level=None`` active le mode autocommit : les écritures
    sensibles sont explicitement encadrées par ``transaction()``.
    """
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        str(path),
        timeout=5.0,
        isolation_level=None,
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")
    if str(path) != ":memory:":
        # WAL améliore la concurrence lecture/écriture ; synchronous=NORMAL
        # reste sûr en mode WAL pour une application de ce volume.
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = NORMAL")
    return connection


def get_db() -> sqlite3.Connection:
    """Retourne la connexion SQLite liée à la requête Flask courante."""
    if "db" not in g:
        g.db = connect_database(current_app.config["DATABASE"])
    return g.db


def close_db(exception: BaseException | None = None) -> None:
    """Ferme proprement la connexion en fin de requête."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


@contextmanager
def transaction() -> Iterator[sqlite3.Connection]:
    """Encadre une écriture dans une transaction verrouillante.

    ``BEGIN IMMEDIATE`` prend immédiatement le verrou d'écriture SQLite.
    Deux demandes de réservation concurrentes sont donc sérialisées : la
    seconde voit la première une fois celle-ci terminée.
    """
    connection = get_db()
    try:
        connection.execute("BEGIN IMMEDIATE")
        yield connection
    except Exception:
        connection.execute("ROLLBACK")
        raise
    else:
        connection.execute("COMMIT")


def init_db(application=None) -> None:
    """Crée les tables, index et triggers si nécessaire."""
    if application is None:
        application = current_app

    database_path = Path(application.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    connection = connect_database(database_path)
    try:
        connection.executescript(schema_sql)
    finally:
        connection.close()


def init_app(app) -> None:
    """Branche la fermeture de connexion au cycle de vie de Flask."""
    app.teardown_appcontext(close_db)
