"""Sécurité transversale : CSRF, sessions et contrôle des rôles."""

from __future__ import annotations

import hmac
import secrets
from functools import wraps

from flask import (
    abort,
    current_app,
    flash,
    g,
    redirect,
    request,
    session,
    url_for,
)

from app.models.user import User

METHODES_PROTEGEES = {"POST", "PUT", "PATCH", "DELETE"}


def get_csrf_token() -> str:
    """Retourne (et crée si besoin) le jeton CSRF de la session."""
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def protect_csrf() -> None:
    """Vérifie le jeton CSRF de toutes les requêtes modificatrices."""
    if not current_app.config.get("CSRF_ENABLED", True):
        return
    if request.method not in METHODES_PROTEGEES:
        return

    expected = session.get("csrf_token")
    submitted = request.form.get("csrf_token") or request.headers.get(
        "X-CSRF-Token", ""
    )
    if not expected or not submitted or not hmac.compare_digest(
        str(expected), str(submitted)
    ):
        abort(
            400,
            description=(
                "Jeton de sécurité absent, invalide ou expiré. "
                "Rechargez la page puis recommencez."
            ),
        )


def login_required(view):
    """Impose un utilisateur connecté."""

    @wraps(view)
    def wrapped_view(**kwargs):
        if g.get("user") is None:
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            next_url = request.full_path.rstrip("?")
            return redirect(
                url_for("auth.login", next=next_url)
            )
        return view(**kwargs)

    return wrapped_view


def student_required(view):
    """Réserve une vue aux étudiants connectés."""

    @wraps(view)
    def wrapped_view(**kwargs):
        user: User | None = g.get("user")
        if user is None:
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            next_url = request.full_path.rstrip("?")
            return redirect(url_for("auth.login", next=next_url))
        if not user.is_student:
            abort(403)
        return view(**kwargs)

    return wrapped_view


def admin_required(view):
    """Réserve une vue aux administrateurs connectés."""

    @wraps(view)
    def wrapped_view(**kwargs):
        user: User | None = g.get("user")
        if user is None:
            flash("Veuillez vous connecter pour accéder à cet espace.", "warning")
            next_url = request.full_path.rstrip("?")
            return redirect(url_for("auth.login", next=next_url))
        if not user.is_admin:
            abort(403)
        return view(**kwargs)

    return wrapped_view


def home_for(user: User) -> str:
    """URL d'accueil adaptée au rôle de l'utilisateur."""
    if user.is_admin:
        return url_for("admin.dashboard")
    return url_for("student.dashboard")


def init_app(app) -> None:
    """Branche la protection CSRF sur l'application Flask."""
    app.before_request(protect_csrf)
