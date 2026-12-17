"""Fabrique de l'application Flask QuietLibrary."""

from __future__ import annotations

import html
import logging
import secrets
from datetime import date
from logging.handlers import RotatingFileHandler
from pathlib import Path

from flask import Flask, g, render_template, request, session
from werkzeug.exceptions import SecurityError

from app.models.exceptions import NotFoundError
from app.models.user import User
from app.rate_limit import LoginRateLimiter
from app.security import get_csrf_token
from app.services import auth_service
from app.utils import format_date_fr, format_datetime_fr, format_hauteur
from config import Config
from database import database
from database.seed import seed_demo_data


def _configure_logging(app: Flask) -> None:
    """Configure le journal applicatif (console + fichier en production)."""
    level_name = str(app.config.get("LOG_LEVEL", "INFO")).upper()
    level = getattr(logging, level_name, logging.INFO)
    app.logger.setLevel(level)

    if not app.config.get("LOG_TO_FILE"):
        return

    log_dir = Path(app.instance_path) / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "quietlibrary.log"
    target = str(log_path.resolve())
    for handler in app.logger.handlers:
        if (
            isinstance(handler, RotatingFileHandler)
            and getattr(handler, "baseFilename", "") == target
        ):
            return

    handler = RotatingFileHandler(
        log_path,
        maxBytes=1_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    handler.setLevel(level)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
    )
    app.logger.addHandler(handler)


def create_app(test_config: dict | None = None) -> Flask:
    """Construit l'application et branche toutes ses dépendances."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    # Sécurité de production : pas de debug, clé secrète obligatoire.
    if app.config.get("ENVIRONMENT") == "production":
        app.config["DEBUG"] = False
        if not app.config.get("SECRET_KEY"):
            raise RuntimeError(
                "SECRET_KEY doit être définie en production. "
                "Ajoutez-la aux variables d'environnement de l'hébergeur."
            )

    if not app.config.get("SECRET_KEY"):
        if app.config.get("TESTING"):
            app.config["SECRET_KEY"] = "cle-de-test-quietlibrary"
        else:
            app.config["SECRET_KEY"] = secrets.token_hex(32)
            app.logger.warning(
                "SECRET_KEY absente : une clé temporaire a été générée. "
                "Définissez SECRET_KEY pour conserver les sessions après "
                "redémarrage."
            )

    _configure_logging(app)

    if (
        app.config.get("ENVIRONMENT") == "production"
        and app.config.get("AUTO_SEED_DEMO_DATA")
    ):
        app.logger.warning(
            "AUTO_SEED_DEMO_DATA est activé en production : les comptes de "
            "démonstration peuvent être créés dans une base vide."
        )

    # Limitation des tentatives de connexion, propre à cette instance.
    app.extensions["login_rate_limiter"] = LoginRateLimiter(
        max_attempts=app.config.get("LOGIN_MAX_ATTEMPTS", 5),
        max_attempts_per_ip=app.config.get("LOGIN_MAX_ATTEMPTS_PER_IP", 20),
        window_seconds=app.config.get("LOGIN_WINDOW_SECONDS", 15 * 60),
        lockout_seconds=app.config.get("LOGIN_LOCKOUT_SECONDS", 15 * 60),
    )

    # Derrière un proxy inverse (Render, etc.), rétablit schéma et hôte réels.
    if app.config.get("TRUST_PROXY_HEADERS"):
        from werkzeug.middleware.proxy_fix import ProxyFix

        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=1,
            x_proto=1,
            x_host=1,
            x_port=1,
        )

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    database_path = Path(app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)

    app.json.ensure_ascii = False

    # 1. Base de données : schéma puis éventuelles données de démonstration.
    database.init_db(app)
    if app.config.get("AUTO_SEED_DEMO_DATA") and not app.config.get("TESTING"):
        seed_demo_data(database_path)
    database.init_app(app)

    # 2. Sécurité : chargement de l'utilisateur puis contrôle CSRF.
    @app.before_request
    def load_logged_in_user() -> None:
        g.user = None
        user_id = session.get("user_id")
        if user_id is not None:
            try:
                g.user = auth_service.get_user(user_id)
            except NotFoundError:
                session.clear()

    from app import security

    security.init_app(app)

    # 3. Présentation : blueprints publics, étudiant et administrateur.
    from app.routes import admin, api, auth, main, reservations, rooms, student

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(rooms.bp)
    app.register_blueprint(reservations.bp)
    app.register_blueprint(api.bp)
    app.register_blueprint(student.bp)
    app.register_blueprint(admin.bp)

    # 4. Filtres et variables accessibles dans tous les gabarits.
    app.add_template_filter(format_date_fr, "date_fr")
    app.add_template_filter(format_datetime_fr, "datetime_fr")
    app.add_template_filter(format_hauteur, "duree_fr")
    app.jinja_env.trim_blocks = True
    app.jinja_env.lstrip_blocks = True

    @app.context_processor
    def inject_globals() -> dict:
        current_user: User | None = getattr(g, "user", None)
        return {
            "current_user": current_user,
            "csrf_token": get_csrf_token,
            "today_iso": date.today().isoformat(),
            "current_year": date.today().year,
            "library_opening": app.config["LIBRARY_OPENING_TIME"],
            "library_closing": app.config["LIBRARY_CLOSING_TIME"],
        }

    # 5. Gestion centralisée des erreurs, sans fuite de détail technique.
    def render_plain_error(code: int, title: str, message: str):
        safe_title = html.escape(title)
        safe_message = html.escape(message)
        return (
            "<!doctype html><html lang=\"fr\"><head><meta charset=\"utf-8\">"
            f"<title>{code} — {safe_title}</title></head>"
            f"<body><h1>{code} — {safe_title}</h1>"
            f"<p>{safe_message}</p></body></html>",
            code,
        )

    def render_error(
        code: int,
        title: str,
        message: str,
    ):
        return (
            render_template(
                "errors/error.html",
                code=code,
                title=title,
                message=message,
            ),
            code,
        )

    @app.errorhandler(400)
    def bad_request(error):
        message = getattr(error, "description", None) or (
            "La requête envoyée est invalide."
        )
        # Un hôte non autorisé (SecurityError) empêche Flask de construire les
        # URL : on répond alors sans gabarit, avec un message échappé.
        if isinstance(error, SecurityError):
            return render_plain_error(400, "Requête invalide", message)
        return render_error(400, "Requête invalide", message)

    @app.errorhandler(403)
    def forbidden(error):
        return render_error(
            403,
            "Accès refusé",
            "Vous n'avez pas les droits nécessaires pour accéder à cette page.",
        )

    @app.errorhandler(404)
    def page_not_found(error):
        return render_error(
            404,
            "Page introuvable",
            "La page ou la ressource demandée n'existe pas ou a été supprimée.",
        )

    @app.errorhandler(405)
    def method_not_allowed(error):
        return render_error(
            405,
            "Méthode non autorisée",
            "Cette action n'est pas autorisée avec la méthode utilisée.",
        )

    @app.errorhandler(413)
    def payload_too_large(error):
        return render_error(
            413,
            "Données trop volumineuses",
            "Le formulaire envoyé dépasse la taille maximale autorisée.",
        )

    @app.errorhandler(NotFoundError)
    def domain_not_found(error):
        return render_error(
            404,
            "Ressource introuvable",
            str(error) or "La ressource demandée est introuvable.",
        )

    @app.errorhandler(500)
    def internal_error(error):
        database.close_db()
        app.logger.exception("Erreur interne non gérée")
        return render_error(
            500,
            "Erreur interne",
            "Une erreur inattendue est survenue. Veuillez réessayer plus tard.",
        )

    # 6. En-têtes de sécurité adaptés à une application universitaire.
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        response.headers.setdefault(
            "Permissions-Policy",
            "geolocation=(), microphone=(), camera=()",
        )
        response.headers.setdefault(
            "Cross-Origin-Opener-Policy", "same-origin"
        )
        response.headers.setdefault(
            "X-Permitted-Cross-Domain-Policies", "none"
        )

        # Toutes les ressources (Bootstrap, icônes, polices) sont servies
        # localement : la politique de contenu peut rester stricte.
        csp = (
            "default-src 'self'; "
            "base-uri 'self'; "
            "object-src 'none'; "
            "frame-ancestors 'self'; "
            "form-action 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; "
            "connect-src 'self'"
        )
        if (
            app.config.get("ENVIRONMENT") == "production"
            and request.is_secure
        ):
            csp += "; upgrade-insecure-requests"
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        response.headers.setdefault("Content-Security-Policy", csp)
        return response

    return app
