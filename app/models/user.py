"""Modèle métier représentant un utilisateur."""

from __future__ import annotations

from dataclasses import dataclass
from sqlite3 import Row

ROLE_ETUDIANT = "etudiant"
ROLE_ADMINISTRATEUR = "administrateur"
ROLES_VALIDES = (ROLE_ETUDIANT, ROLE_ADMINISTRATEUR)


@dataclass(frozen=True)
class User:
    id: int
    nom: str
    email: str
    mot_de_passe: str
    role: str
    date_creation: str
    reservations_count: int = 0
    derniere_reservation: str | None = None

    @property
    def is_admin(self) -> bool:
        return self.role == ROLE_ADMINISTRATEUR

    @property
    def is_student(self) -> bool:
        return self.role == ROLE_ETUDIANT

    @property
    def role_libelle(self) -> str:
        return "Administrateur" if self.is_admin else "Étudiant"

    @classmethod
    def from_row(cls, row: Row) -> "User":
        keys = row.keys()
        return cls(
            id=row["id"],
            nom=row["nom"],
            email=row["email"],
            mot_de_passe=row["mot_de_passe"],
            role=row["role"],
            date_creation=row["date_creation"],
            reservations_count=(
                int(row["reservations_count"])
                if "reservations_count" in keys
                else 0
            ),
            derniere_reservation=(
                row["derniere_reservation"]
                if "derniere_reservation" in keys
                else None
            ),
        )
