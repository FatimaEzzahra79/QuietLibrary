"""Données de démonstration réalistes pour QuietLibrary.

Les comptes créés ici sont strictement destinés au développement local.
Ils sont documentés dans le README et ne doivent jamais être utilisés en
production.
"""

from __future__ import annotations

import argparse
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash

from database.database import SCHEMA_PATH, connect_database

DEMO_ADMIN_EMAIL = "admin@quietlibrary.fr"
DEMO_ADMIN_PASSWORD = "Admin123!"
DEMO_STUDENT_EMAIL = "etudiant@quietlibrary.fr"
DEMO_STUDENT_PASSWORD = "Etudiant123!"


def _create_user(
    connection: sqlite3.Connection,
    nom: str,
    email: str,
    password: str,
    role: str,
) -> int:
    cursor = connection.execute(
        """
        INSERT INTO utilisateurs (nom, email, mot_de_passe, role)
        VALUES (?, ?, ?, ?)
        """,
        (nom, email.lower(), generate_password_hash(password), role),
    )
    return int(cursor.lastrowid)


def _create_room(
    connection: sqlite3.Connection,
    nom: str,
    capacite: int,
    localisation: str,
    description: str,
    statut: str = "disponible",
) -> int:
    cursor = connection.execute(
        """
        INSERT INTO salles (nom, capacite, localisation, description, statut)
        VALUES (?, ?, ?, ?, ?)
        """,
        (nom, capacite, localisation, description, statut),
    )
    return int(cursor.lastrowid)


def _create_reservation(
    connection: sqlite3.Connection,
    utilisateur_id: int,
    salle_id: int,
    date_reservation: str,
    heure_debut: str,
    heure_fin: str,
    statut: str = "confirmee",
) -> int:
    cursor = connection.execute(
        """
        INSERT INTO reservations
            (utilisateur_id, salle_id, date_reservation,
             heure_debut, heure_fin, statut)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            utilisateur_id,
            salle_id,
            date_reservation,
            heure_debut,
            heure_fin,
            statut,
        ),
    )
    return int(cursor.lastrowid)


def ensure_schema(database_path: str | Path) -> None:
    """Crée le schéma s'il n'existe pas (utile en exécution autonome)."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    connection = connect_database(database_path)
    try:
        connection.executescript(schema_sql)
    finally:
        connection.close()


def seed_demo_data(
    database_path: str | Path,
    force: bool = False,
) -> bool:
    """Insère les données de démonstration.

    Retourne ``False`` si la base contient déjà des utilisateurs et que
    ``force`` est faux. ``force=True`` réinitialise toutes les tables.
    """
    ensure_schema(database_path)
    connection = connect_database(database_path)
    try:
        existing = connection.execute(
            "SELECT COUNT(*) AS total FROM utilisateurs"
        ).fetchone()["total"]
        if existing and not force:
            return False

        connection.execute("BEGIN IMMEDIATE")
        try:
            if force:
                connection.execute("DELETE FROM reservations")
                connection.execute("DELETE FROM salles")
                connection.execute("DELETE FROM utilisateurs")
                connection.execute(
                    "DELETE FROM sqlite_sequence "
                    "WHERE name IN ('reservations', 'salles', 'utilisateurs')"
                )

            admin_id = _create_user(
                connection,
                "Admin QuietLibrary",
                DEMO_ADMIN_EMAIL,
                DEMO_ADMIN_PASSWORD,
                "administrateur",
            )
            lina_id = _create_user(
                connection,
                "Lina Moreau",
                DEMO_STUDENT_EMAIL,
                DEMO_STUDENT_PASSWORD,
                "etudiant",
            )
            alice_id = _create_user(
                connection,
                "Alice Martin",
                "alice.martin@universite.fr",
                "Etudiant123!",
                "etudiant",
            )
            karim_id = _create_user(
                connection,
                "Karim Benali",
                "karim.benali@universite.fr",
                "Etudiant123!",
                "etudiant",
            )

            _create_room(
                connection,
                "Salle Silencieuse",
                4,
                "Bâtiment A — 1er étage",
                "Petite salle calme idéale pour une révision individuelle "
                "ou un travail en binôme. Tableau blanc et prises électriques.",
            )
            _create_room(
                connection,
                "Salle Lumière",
                6,
                "Bâtiment A — 2e étage",
                "Salle lumineuse ouvrant sur le patio, équipée d'un grand "
                "tableau et d'un écran partagé pour les exposés.",
            )
            _create_room(
                connection,
                "Atelier Descartes",
                8,
                "Bâtiment B — Rez-de-chaussée",
                "Espace modulable pour les travaux de groupe. Tables "
                "déplaçables, tableau blanc et accès direct au hall.",
            )
            _create_room(
                connection,
                "Espace Curie",
                10,
                "Bâtiment B — 1er étage",
                "Grande salle de travail collectif, adaptée aux projets "
                "d'équipe et aux séances de tutorat.",
            )
            _create_room(
                connection,
                "Cabine Focus",
                2,
                "Bâtiment A — 2e étage",
                "Cabine insonorisée pour les visioconférences et le travail "
                "nécessitant une concentration totale.",
            )
            _create_room(
                connection,
                "Salle Turing",
                12,
                "Bâtiment C — 2e étage",
                "Grande salle informatique actuellement fermée pour la "
                "rénovation du mobilier et des équipements.",
                statut="indisponible",
            )

            aujourd_hui = date.today()

            def jour(decalage: int) -> str:
                return (aujourd_hui + timedelta(days=decalage)).isoformat()

            # Réservations à venir.
            _create_reservation(connection, lina_id, 1, jour(1), "09:00", "10:30")
            _create_reservation(connection, alice_id, 1, jour(1), "11:00", "12:00")
            _create_reservation(connection, karim_id, 2, jour(1), "14:00", "16:00")
            _create_reservation(connection, lina_id, 5, jour(1), "16:00", "17:00")
            _create_reservation(connection, lina_id, 2, jour(2), "09:00", "11:00")
            _create_reservation(connection, alice_id, 4, jour(2), "13:30", "15:00")
            _create_reservation(connection, alice_id, 3, jour(4), "10:00", "12:00")
            # Réservation annulée : elle ne bloque pas le créneau.
            _create_reservation(
                connection, karim_id, 3, jour(3), "15:00", "17:00", "annulee"
            )
            # Historique, utile pour les statistiques.
            _create_reservation(connection, lina_id, 1, jour(-2), "10:00", "11:00")
            _create_reservation(connection, karim_id, 2, jour(-5), "14:00", "15:30")

            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise
    finally:
        connection.close()

    return True


def main() -> None:
    from config import Config

    parser = argparse.ArgumentParser(
        description="Initialise et alimente la base QuietLibrary."
    )
    parser.add_argument(
        "--database",
        default=Config.DATABASE,
        help="Chemin de la base SQLite (par défaut : instance/quietlibrary.db).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Supprime les données existantes puis recrée la démonstration.",
    )
    args = parser.parse_args()

    ensure_schema(args.database)
    created = seed_demo_data(args.database, force=args.force)
    if created:
        print(f"Base de démonstration initialisée : {args.database}")
        print(f"Administrateur : {DEMO_ADMIN_EMAIL} / {DEMO_ADMIN_PASSWORD}")
        print(f"Étudiant       : {DEMO_STUDENT_EMAIL} / {DEMO_STUDENT_PASSWORD}")
        print(f"Date de génération : {datetime.now():%d/%m/%Y %H:%M}")
    else:
        print(
            "La base contient déjà des utilisateurs. "
            "Utilisez --force pour la réinitialiser."
        )


if __name__ == "__main__":
    main()
