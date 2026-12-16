"""Modèle métier représentant une salle."""

from __future__ import annotations

from dataclasses import dataclass
from sqlite3 import Row

STATUT_SALLE_DISPONIBLE = "disponible"
STATUT_SALLE_INDISPONIBLE = "indisponible"
STATUTS_SALLE = (STATUT_SALLE_DISPONIBLE, STATUT_SALLE_INDISPONIBLE)


@dataclass(frozen=True)
class Room:
    id: int
    nom: str
    capacite: int
    localisation: str
    description: str
    statut: str
    reservations_actives: int = 0

    @property
    def is_available(self) -> bool:
        return self.statut == STATUT_SALLE_DISPONIBLE

    @property
    def statut_libelle(self) -> str:
        return "Disponible" if self.is_available else "Indisponible"

    @classmethod
    def from_row(cls, row: Row) -> "Room":
        keys = row.keys()
        return cls(
            id=row["id"],
            nom=row["nom"],
            capacite=int(row["capacite"]),
            localisation=row["localisation"],
            description=row["description"] or "",
            statut=row["statut"],
            reservations_actives=(
                int(row["reservations_actives"])
                if "reservations_actives" in keys
                else 0
            ),
        )
