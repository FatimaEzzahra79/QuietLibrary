"""Aides de présentation (messages d'erreur, formulaires)."""

from __future__ import annotations

from flask import flash

from app.models.exceptions import QuietLibraryError, ValidationError


def flash_error(error: QuietLibraryError) -> None:
    """Affiche une ou plusieurs erreurs métier sous forme de messages Flash."""
    messages = (
        error.messages if isinstance(error, ValidationError) else [str(error)]
    )
    for message in messages:
        flash(message, "danger")


def room_form_values(room) -> dict[str, str]:
    """Transforme une salle en valeurs utilisables par le formulaire."""
    return {
        "nom": room.nom,
        "capacite": str(room.capacite),
        "localisation": room.localisation,
        "description": room.description,
        "statut": room.statut,
    }
