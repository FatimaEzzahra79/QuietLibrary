"""Modèle métier représentant une réservation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from sqlite3 import Row

STATUT_CONFIRMEE = "confirmee"
STATUT_ANNULEE = "annulee"
STATUTS_RESERVATION = (STATUT_CONFIRMEE, STATUT_ANNULEE)


@dataclass(frozen=True)
class Reservation:
    id: int
    utilisateur_id: int
    salle_id: int
    date_reservation: str
    heure_debut: str
    heure_fin: str
    statut: str
    date_creation: str
    salle_nom: str = ""
    salle_localisation: str = ""
    utilisateur_nom: str = ""
    utilisateur_email: str = ""

    @property
    def is_confirmed(self) -> bool:
        return self.statut == STATUT_CONFIRMEE

    @property
    def is_cancelled(self) -> bool:
        return self.statut == STATUT_ANNULEE

    @property
    def statut_libelle(self) -> str:
        return "Confirmée" if self.is_confirmed else "Annulée"

    @property
    def has_started(self) -> bool:
        """Indique si le créneau a déjà commencé (heure locale)."""
        aujourd_hui = date.today().isoformat()
        if self.date_reservation < aujourd_hui:
            return True
        if self.date_reservation > aujourd_hui:
            return False
        return self.heure_debut <= datetime.now().strftime("%H:%M")

    @property
    def is_upcoming(self) -> bool:
        return self.is_confirmed and not self.has_started

    @property
    def duree_minutes(self) -> int:
        debut = datetime.strptime(self.heure_debut, "%H:%M")
        fin = datetime.strptime(self.heure_fin, "%H:%M")
        return int((fin - debut).total_seconds() // 60)

    @classmethod
    def from_row(cls, row: Row) -> "Reservation":
        keys = row.keys()
        return cls(
            id=row["id"],
            utilisateur_id=row["utilisateur_id"],
            salle_id=row["salle_id"],
            date_reservation=row["date_reservation"],
            heure_debut=row["heure_debut"],
            heure_fin=row["heure_fin"],
            statut=row["statut"],
            date_creation=row["date_creation"],
            salle_nom=row["salle_nom"] if "salle_nom" in keys else "",
            salle_localisation=(
                row["salle_localisation"] if "salle_localisation" in keys else ""
            ),
            utilisateur_nom=(
                row["utilisateur_nom"] if "utilisateur_nom" in keys else ""
            ),
            utilisateur_email=(
                row["utilisateur_email"] if "utilisateur_email" in keys else ""
            ),
        )
