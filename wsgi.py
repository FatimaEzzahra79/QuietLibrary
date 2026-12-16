"""Point d'entrée WSGI pour les serveurs de production (Gunicorn, Waitress)."""

from app import create_app

app = create_app()
