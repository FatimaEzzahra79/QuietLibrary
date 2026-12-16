"""Configuration centralisée de l'application QuietLibrary."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Charge le fichier .env local sans écraser les variables déjà définies
# (PowerShell, Render, etc.). Ce fichier n'est jamais versionné.
load_dotenv(BASE_DIR / ".env")


def _env_bool(name: str, default: bool) -> bool:
    """Lit une variable d'environnement booléenne de façon tolérante."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "oui", "on"}


class Config:
    """Configuration commune à tous les environnements."""

    # Obligatoire en production : fournir une clé longue et aléatoire.
    # Aucune clé secrète réelle n'est stockée dans le code source.
    SECRET_KEY = os.environ.get("SECRET_KEY")

    # "production" active les contrôles de sécurité du déploiement.
    ENVIRONMENT = os.environ.get("ENVIRONMENT", "development").strip().lower()

    DATABASE = os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "instance" / "quietlibrary.db"),
    )

    # Les données de démonstration ne sont créées que si la base est vide.
    AUTO_SEED_DEMO_DATA = _env_bool("AUTO_SEED_DEMO_DATA", True)

    # Protection CSRF maison : désactivable uniquement pour les tests.
    CSRF_ENABLED = _env_bool("CSRF_ENABLED", True)

    # Cookies de session.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", False)
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8  # 8 heures

    # Horaires d'ouverture de la bibliothèque.
    LIBRARY_OPENING_TIME = os.environ.get("LIBRARY_OPENING_TIME", "08:00")
    LIBRARY_CLOSING_TIME = os.environ.get("LIBRARY_CLOSING_TIME", "20:00")

    # Derrière le proxy HTTPS de Render, ProxyFix restaure le schéma et l'hôte.
    TRUST_PROXY_HEADERS = _env_bool("TRUST_PROXY_HEADERS", False)

    DEBUG = _env_bool("FLASK_DEBUG", False)

    # Limite la taille des formulaires et évite les envois abusifs.
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024


class TestingConfig(Config):
    """Configuration utilisée par les tests unitaires."""

    TESTING = True
    ENVIRONMENT = "testing"
    DEBUG = False
    AUTO_SEED_DEMO_DATA = False
    CSRF_ENABLED = False
    SECRET_KEY = "cle-de-test-quietlibrary"
