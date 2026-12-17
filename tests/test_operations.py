"""Tests des sauvegardes, de la rétention et du téléchargement admin."""

from __future__ import annotations

import io
import sqlite3
import tempfile
from contextlib import closing, redirect_stderr, redirect_stdout
from pathlib import Path

from database.backup import create_backup, main as backup_main, prune_backups
from database.database import get_db
from tests.base import QuietLibraryTestCase


class BackupTests(QuietLibraryTestCase):
    def test_base_en_mode_wal(self):
        row = get_db().execute("PRAGMA journal_mode").fetchone()
        self.assertEqual(row[0].lower(), "wal")

    def test_sauvegarde_complete_et_verifiee(self):
        with tempfile.TemporaryDirectory() as dossier:
            cible = create_backup(self.database_path, dossier, keep=0)

            self.assertTrue(cible.is_file())
            self.assertGreater(cible.stat().st_size, 0)
            with closing(sqlite3.connect(cible)) as connexion:
                self.assertEqual(
                    connexion.execute("PRAGMA integrity_check").fetchone()[0],
                    "ok",
                )
                self.assertEqual(
                    connexion.execute(
                        "SELECT COUNT(*) FROM utilisateurs"
                    ).fetchone()[0],
                    3,
                )
                self.assertEqual(
                    connexion.execute("SELECT COUNT(*) FROM salles").fetchone()[0],
                    1,
                )

    def test_retention_supprime_les_plus_anciennes(self):
        with tempfile.TemporaryDirectory() as dossier:
            for _ in range(3):
                create_backup(self.database_path, dossier, keep=0)
            sauvegardes = list(Path(dossier).glob("quietlibrary-*.db"))
            self.assertEqual(len(sauvegardes), 3)

            supprimees = prune_backups(dossier, 2)
            self.assertEqual(len(supprimees), 1)
            self.assertEqual(
                len(list(Path(dossier).glob("quietlibrary-*.db"))), 2
            )

    def test_sauvegarde_refuse_une_base_absente(self):
        with tempfile.TemporaryDirectory() as dossier:
            with self.assertRaises(FileNotFoundError):
                create_backup(
                    Path(dossier) / "absente.db", dossier, keep=0
                )

    def test_commande_cli_cree_une_sauvegarde(self):
        with tempfile.TemporaryDirectory() as dossier:
            sortie = io.StringIO()
            with redirect_stdout(sortie):
                code = backup_main(
                    [
                        "--database",
                        self.database_path,
                        "--output",
                        dossier,
                        "--keep",
                        "2",
                    ]
                )

            self.assertEqual(code, 0)
            self.assertIn("Sauvegarde créée", sortie.getvalue())
            self.assertEqual(
                len(list(Path(dossier).glob("quietlibrary-*.db"))), 1
            )

    def test_commande_cli_retourne_une_erreur_si_base_absente(self):
        with tempfile.TemporaryDirectory() as dossier:
            erreurs = io.StringIO()
            with redirect_stderr(erreurs):
                code = backup_main(
                    [
                        "--database",
                        str(Path(dossier) / "absente.db"),
                        "--output",
                        dossier,
                    ]
                )

            self.assertEqual(code, 1)
            self.assertIn("introuvable", erreurs.getvalue())


class AdminBackupDownloadTests(QuietLibraryTestCase):
    def test_visiteur_redirige_vers_la_connexion(self):
        response = self.client.get("/admin/sauvegarde")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/connexion", response.headers["Location"])

    def test_etudiant_interdit(self):
        self.login_student()
        response = self.client.get("/admin/sauvegarde")

        self.assertEqual(response.status_code, 403)

    def test_admin_telecharge_une_base_sqlite_valide(self):
        self.login_admin()
        response = self.client.get("/admin/sauvegarde")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/vnd.sqlite3")
        self.assertIn("attachment", response.headers["Content-Disposition"])
        self.assertIn(".db", response.headers["Content-Disposition"])
        self.assertTrue(response.data.startswith(b"SQLite format 3\x00"))
        self.assertGreater(len(response.data), 1000)
        response.close()
