"""Service d'authentification et de gestion des comptes."""

from __future__ import annotations

import secrets
import sqlite3
import string
from typing import Any, Mapping

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.exceptions import AuthenticationError, NotFoundError, ValidationError
from app.models.user import ROLE_ETUDIANT, User
from app.repositories import user_repository
from app.validators import (
    validate_login,
    validate_password_change,
    validate_registration,
)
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


def change_password(user_id: int, form: Mapping[str, Any]) -> User:
    """Vérifie le mot de passe actuel puis enregistre le nouveau."""
    data = validate_password_change(form)
    user = get_user(user_id)
    if not check_password_hash(
        user.mot_de_passe, data["mot_de_passe_actuel"]
    ):
        raise AuthenticationError("Le mot de passe actuel est incorrect.")

    with transaction() as connection:
        updated = user_repository.update_password(
            user_id,
            generate_password_hash(data["nouveau_mot_de_passe"]),
            connection,
        )
    if not updated:  # pragma: no cover - défense en profondeur
        raise NotFoundError("Utilisateur introuvable.")
    return get_user(user_id)


def _generate_temporary_password(length: int = 12) -> str:
    letters = string.ascii_letters
    digits = string.digits
    core = "".join(
        secrets.choice(letters + digits) for _ in range(max(0, length - 2))
    )
    return secrets.choice(letters) + secrets.choice(digits) + core


def reset_password(user_id: int) -> tuple[User, str]:
    """Réinitialise le mot de passe d'un étudiant et retourne le temporaire."""
    user = get_user(user_id)
    if not user.is_student:
        raise NotFoundError("Étudiant introuvable.")

    temporary_password = _generate_temporary_password()
    with transaction() as connection:
        updated = user_repository.update_password(
            user_id,
            generate_password_hash(temporary_password),
            connection,
        )
    if not updated:  # pragma: no cover - défense en profondeur
        raise NotFoundError("Étudiant introuvable.")
    return user, temporary_password


def list_students() -> list[User]:
    """Liste les étudiants pour l'espace d'administration."""
    return user_repository.list_students()


def count_students() -> int:
    return user_repository.count_students()
