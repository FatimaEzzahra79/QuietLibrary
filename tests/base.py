"""Socle commun des tests : application isolée et données de test."""

from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date, timedelta
from typing import Any

from werkzeug.security import generate_password_hash

from app import create_app
from app.repositories import reservation_repository, room_repository, user_repository
from database.database import get_db, transaction


def future_date(days: int = 10) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def past_date(days: int = 2) -> str:
    return (date.today() - timedelta(days=days)).isoformat()


class QuietLibraryTestCase(unittest.TestCase):
    """Prépare une base SQLite temporaire et des comptes pour chaque test."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "test_quietlibrary.db")
        self.app = create_app(
            {
                "TESTING": True,
                "DEBUG": False,
                "DATABASE": self.database_path,
                "AUTO_SEED_DEMO_DATA": False,
                "CSRF_ENABLED": False,
                "LOG_LEVEL": "ERROR",
                "SECRET_KEY": "secret-de-test-quietlibrary",
            }
        )
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()

        self.admin = self.create_user(
            "Administratrice Test",
            "admin@test.fr",
            "AdminTest123!",
            "administrateur",
        )
        self.student = self.create_user(
            "Étudiante Test",
            "etudiante@test.fr",
            "Etudiante123!",
            "etudiant",
        )
        self.other_student = self.create_user(
            "Autre Étudiant",
            "autre@test.fr",
            "Autre12345!",
            "etudiant",
        )
        self.room = self.create_room(
            "Salle Test",
            4,
            "Bâtiment de test — 1er étage",
            "Une salle paisible utilisée pour les tests automatisés.",
        )

    def tearDown(self) -> None:
        self.app_context.pop()
        self.temp_dir.cleanup()

    # ------------------------------------------------------------------
    # Fabriques de données
    # ------------------------------------------------------------------

    def create_user(
        self,
        nom: str,
        email: str,
        password: str,
        role: str = "etudiant",
    ):
        with transaction() as connection:
            user_id = user_repository.create(
                nom=nom,
                email=email,
                mot_de_passe_hash=generate_password_hash(password),
                role=role,
                connection=connection,
            )
        user = user_repository.get_by_id(user_id)
        assert user is not None
        return user

    def create_room(
        self,
        nom: str = "Salle Test",
        capacite: int = 4,
        localisation: str = "Bâtiment de test — 1er étage",
        description: str = "Salle de test.",
        statut: str = "disponible",
    ):
        with transaction() as connection:
            room_id = room_repository.create(
                {
                    "nom": nom,
                    "capacite": capacite,
                    "localisation": localisation,
                    "description": description,
                    "statut": statut,
                },
                connection,
            )
        room = room_repository.get_by_id(room_id)
        assert room is not None
        return room

    def create_reservation(
        self,
        *,
        user_id: int | None = None,
        room_id: int | None = None,
        reservation_date: str | None = None,
        start: str = "09:00",
        end: str = "10:00",
        statut: str = "confirmee",
    ):
        with transaction() as connection:
            reservation_id = reservation_repository.create(
                utilisateur_id=user_id or self.student.id,
                salle_id=room_id or self.room.id,
                date_reservation=reservation_date or future_date(),
                heure_debut=start,
                heure_fin=end,
                connection=connection,
            )
            if statut != "confirmee":
                connection.execute(
                    "UPDATE reservations SET statut = ? WHERE id = ?",
                    (statut, reservation_id),
                )
        reservation = reservation_repository.get_by_id(reservation_id)
        assert reservation is not None
        return reservation

    # ------------------------------------------------------------------
    # Actions et lectures
    # ------------------------------------------------------------------

    def login(self, email: str, password: str, follow_redirects: bool = True):
        return self.client.post(
            "/connexion",
            data={"email": email, "mot_de_passe": password},
            follow_redirects=follow_redirects,
        )

    def login_student(self):
        return self.login(self.student.email, "Etudiante123!")

    def login_other_student(self):
        return self.login(self.other_student.email, "Autre12345!")

    def login_admin(self):
        return self.login(self.admin.email, "AdminTest123!")

    def logout(self):
        return self.client.post("/deconnexion")

    def book(
        self,
        start: str = "10:00",
        end: str = "11:00",
        reservation_date: str | None = None,
        room_id: int | None = None,
        follow_redirects: bool = True,
    ):
        return self.client.post(
            "/reservations/nouvelle",
            data={
                "salle_id": str(room_id or self.room.id),
                "date_reservation": reservation_date or future_date(),
                "heure_debut": start,
                "heure_fin": end,
            },
            follow_redirects=follow_redirects,
        )

    def get_reservation(self, reservation_id: int):
        return reservation_repository.get_by_id(reservation_id)

    def count(self, table: str, where: str = "", params: tuple[Any, ...] = ()) -> int:
        query = f"SELECT COUNT(*) AS total FROM {table}"
        if where:
            query += f" WHERE {where}"
        row = get_db().execute(query, params).fetchone()
        return int(row["total"])

    def session_data(self) -> dict:
        with self.client.session_transaction() as session:
            return dict(session)
