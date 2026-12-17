"""Configuration WSGI pour un déploiement gratuit sur PythonAnywhere.

Mode d'emploi :
1. Sur PythonAnywhere, onglet Web, créer une application « Manual configuration »
   avec la même version Python que le virtualenv (par exemple Python 3.13).
2. Cliquer sur le lien « WSGI configuration file »
   (par exemple /var/www/<username>_pythonanywhere_com_wsgi.py).
3. Remplacer tout le contenu de ce fichier par le contenu du présent fichier.
4. Enregistrer, puis cliquer sur « Reload ».

Le projet doit être placé dans /home/<username>/QuietLibrary (dossier par défaut).
Aucune clé secrète n'est écrite dans le code : elle est générée une seule fois
dans /home/<username>/.quietlibrary_secret_key, hors du dépôt Git.
"""

from __future__ import annotations

import os
import secrets
import sys
from pathlib import Path

# Dossier du projet sur PythonAnywhere. Surchargeable pour les tests locaux.
PROJECT_DIR = Path(
    os.environ.get("QUIETLIBRARY_PROJECT_DIR", str(Path.home() / "QuietLibrary"))
)

if not PROJECT_DIR.is_dir():
    raise RuntimeError(
        f"Dossier du projet introuvable : {PROJECT_DIR}. "
        "Décompressez QuietLibrary_pythonanywhere.zip dans ~/QuietLibrary."
    )

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
os.chdir(PROJECT_DIR)

# Configuration de production adaptée à PythonAnywhere (HTTPS fourni par la
# plateforme). Le debug est désactivé et les cookies de session exigent HTTPS.
os.environ["ENVIRONMENT"] = "production"
os.environ["FLASK_DEBUG"] = "0"
os.environ["SESSION_COOKIE_SECURE"] = "1"
os.environ["TRUST_PROXY_HEADERS"] = "0"
os.environ["CSRF_ENABLED"] = "1"
os.environ.setdefault("AUTO_SEED_DEMO_DATA", "1")
os.environ.setdefault("TRUSTED_HOSTS", "quietlibrary.pythonanywhere.com")
os.environ.setdefault("LIBRARY_OPENING_TIME", "08:00")
os.environ.setdefault("LIBRARY_CLOSING_TIME", "20:00")

# Base SQLite persistante sur le disque PythonAnywhere.
os.environ["DATABASE_PATH"] = str(PROJECT_DIR / "instance" / "quietlibrary.db")

# Clé secrète persistante, générée automatiquement au premier démarrage et
# stockée hors du projet (jamais dans Git, jamais dans le dossier public).
secret_file = Path(
    os.environ.get(
        "QUIETLIBRARY_SECRET_FILE",
        str(Path.home() / ".quietlibrary_secret_key"),
    )
)
if not secret_file.exists():
    secret_file.parent.mkdir(parents=True, exist_ok=True)
    secret_file.write_text(secrets.token_hex(32), encoding="utf-8")
    try:
        os.chmod(secret_file, 0o600)
    except OSError:
        pass
os.environ["SECRET_KEY"] = secret_file.read_text(encoding="utf-8").strip()

# Point d'entrée attendu par PythonAnywhere : la variable doit s'appeler
# « application ». Ne jamais appeler app.run() ici.
from wsgi import app as application  # noqa: E402
