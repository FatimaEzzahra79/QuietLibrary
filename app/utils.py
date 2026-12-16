"""Petites fonctions utilitaires partagées par la couche présentation."""

from __future__ import annotations

from datetime import date, datetime

MOIS_FRANCAIS = (
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
)


def format_date_fr(value: str | date | None) -> str:
    """Formate une date ISO en français : « 12 juin 2026 »."""
    if not value:
        return "—"
    try:
        parsed = value if isinstance(value, date) else date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return str(value)
    return f"{parsed.day} {MOIS_FRANCAIS[parsed.month - 1]} {parsed.year}"


def format_datetime_fr(value: str | None) -> str:
    """Formate un horodatage SQLite : « 12/06/2026 à 14:30 »."""
    if not value:
        return "—"
    try:
        parsed = datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            parsed = datetime.fromisoformat(str(value))
        except ValueError:
            return str(value)
    return parsed.strftime("%d/%m/%Y à %H:%M")


def format_hauteur(minutes: int) -> str:
    """Transforme une durée en minutes en libellé lisible."""
    if minutes <= 0:
        return "0 h"
    heures, reste = divmod(int(minutes), 60)
    if heures and reste:
        return f"{heures} h {reste:02d}"
    if heures:
        return f"{heures} h"
    return f"{reste} min"


def safe_redirect_target(target: str | None, fallback: str) -> str:
    """N'accepte qu'un chemin interne pour éviter les redirections ouvertes."""
    if not target:
        return fallback
    if not target.startswith("/") or target.startswith("//"):
        return fallback
    if "\\" in target:
        return fallback
    return target
