"""API JSON de vérification des disponibilités."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.models.exceptions import NotFoundError, ValidationError
from app.services import reservation_service

bp = Blueprint("api", __name__)


@bp.get("/api/disponibilite")
def availability():
    try:
        resultat = reservation_service.check_availability(request.args)
    except ValidationError as error:
        return (
            jsonify(
                {
                    "erreur": "Paramètres invalides.",
                    "messages": error.messages,
                }
            ),
            400,
        )
    except NotFoundError as error:
        return jsonify({"erreur": str(error)}), 404

    return jsonify(resultat)
