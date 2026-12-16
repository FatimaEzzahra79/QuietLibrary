"""Service d'authentification et de gestion des comptes."""

from __future__ import annotations

import sqlite3
from typing import Any, Mapping

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.exceptions import AuthenticationError, NotFoundError, ValidationError
from app.models.user import ROLE_ETUDIANT, User
from app.repositories import user_repository
from app.validators import validate_login, validate_registration
from database.database import transaction


def register_user(form: Mapping[str, Any]) -> User:
    """Crée un compte étudiant après validation et vérification de l'unicité."""
    data = validate_registration(form)

    with transaction() as connection:
        if user_repository.get_by_email(data["email"], connection):
            raise ValidationError("Un compte existe déjà avec cette adresse email.")

        password_hash = generate_password_hash(data["mot_de_passe"])
        try:
            user_id = user_repository.create(
                nom=data["nom"],
                email=data["email"],
                mot_de_passe_hash=password_hash,
                role=ROLE_ETUDIANT,
                connection=connection,
            )
        except sqlite3.IntegrityError as exc:
            # Filet de sécurité en cas de deux inscriptions simultanées.
            raise ValidationError(
                "Un compte existe déjà avec cette adresse email."
            ) from exc

        user = user_repository.get_by_id(user_id, connection)

    if user is None:  # pragma: no cover - défense en profondeur
        raise NotFoundError("Le compte créé est introuvable.")
    return user


def authenticate(form: Mapping[str, Any]) -> User:
    """Vérifie les identifiants et retourne l'utilisateur connecté."""
    data = validate_login(form)
    user = user_repository.get_by_email(data["email"])

    if user is None or not check_password_hash(
        user.mot_de_passe, data["mot_de_passe"]
    ):
        # Message volontairement identique pour ne pas révéler l'existence
        # d'un compte à partir d'une adresse email.
        raise AuthenticationError("Email ou mot de passe incorrect.")

    return user


def get_user(user_id: int) -> User:
    user = user_repository.get_by_id(user_id)
    if user is None:
        raise NotFoundError("Utilisateur introuvable.")
    return user


def list_students() -> list[User]:
    """Liste les étudiants pour l'espace d'administration."""
    return user_repository.list_students()


def count_students() -> int:
    return user_repository.count_students()
