"""Tests du changement et de la réinitialisation des mots de passe."""

from __future__ import annotations

import re

from werkzeug.security import check_password_hash

from app.repositories import user_repository
from tests.base import QuietLibraryTestCase


class PasswordChangeTests(QuietLibraryTestCase):
    def test_visiteur_redirige_vers_la_connexion(self):
        response = self.client.get("/compte/mot-de-passe")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/connexion", response.headers["Location"])

    def test_page_accessible_une_fois_connecte(self):
        self.login_student()
        response = self.client.get("/compte/mot-de-passe")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Changer mon mot de passe", response.get_data(as_text=True)
        )

    def test_mot_de_passe_actuel_incorrect_refuse(self):
        self.login_student()
        response = self.client.post(
            "/compte/mot-de-passe",
            data={
                "mot_de_passe_actuel": "Mauvais123!",
                "nouveau_mot_de_passe": "Nouveau12345!",
                "confirmation_nouveau_mot_de_passe": "Nouveau12345!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Le mot de passe actuel est incorrect",
            response.get_data(as_text=True),
        )
        user = user_repository.get_by_id(self.student.id)
        self.assertTrue(
            check_password_hash(user.mot_de_passe, "Etudiante123!")
        )

    def test_nouveau_mot_de_passe_trop_simple_refuse(self):
        self.login_student()
        response = self.client.post(
            "/compte/mot-de-passe",
            data={
                "mot_de_passe_actuel": "Etudiante123!",
                "nouveau_mot_de_passe": "abc",
                "confirmation_nouveau_mot_de_passe": "abc",
            },
        )

        self.assertIn(
            "au moins 8 caractères", response.get_data(as_text=True)
        )

    def test_confirmation_differente_refusee(self):
        self.login_student()
        response = self.client.post(
            "/compte/mot-de-passe",
            data={
                "mot_de_passe_actuel": "Etudiante123!",
                "nouveau_mot_de_passe": "Nouveau12345!",
                "confirmation_nouveau_mot_de_passe": "Different12345!",
            },
        )

        self.assertIn(
            "ne correspondent pas", response.get_data(as_text=True)
        )

    def test_nouveau_mot_de_passe_identique_a_l_actuel_refuse(self):
        self.login_student()
        response = self.client.post(
            "/compte/mot-de-passe",
            data={
                "mot_de_passe_actuel": "Etudiante123!",
                "nouveau_mot_de_passe": "Etudiante123!",
                "confirmation_nouveau_mot_de_passe": "Etudiante123!",
            },
        )

        self.assertIn(
            "doit être différent",
            response.get_data(as_text=True),
        )

    def test_changement_valide_deconnecte_et_applique_le_nouveau_mot_de_passe(self):
        self.login_student()
        response = self.client.post(
            "/compte/mot-de-passe",
            data={
                "mot_de_passe_actuel": "Etudiante123!",
                "nouveau_mot_de_passe": "Nouveau12345!",
                "confirmation_nouveau_mot_de_passe": "Nouveau12345!",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Votre mot de passe a été modifié",
            response.get_data(as_text=True),
        )
        self.assertNotIn("user_id", self.session_data())

        ancien = self.login(self.student.email, "Etudiante123!")
        self.assertIn(
            "Email ou mot de passe incorrect",
            ancien.get_data(as_text=True),
        )
        self.assertNotIn("user_id", self.session_data())

        nouveau = self.login(self.student.email, "Nouveau12345!")
        self.assertEqual(nouveau.status_code, 200)
        self.assertIn("Bonjour, Étudiante", nouveau.get_data(as_text=True))
        self.assertEqual(self.session_data().get("user_id"), self.student.id)


class AdminPasswordResetTests(QuietLibraryTestCase):
    def test_admin_reinitialise_et_affiche_un_mot_de_passe_temporaire(self):
        self.login_admin()
        response = self.client.post(
            f"/admin/etudiants/{self.student.id}/reinitialiser",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("Mot de passe temporaire :", html)
        match = re.search(
            r"Mot de passe temporaire\s*:\s*([A-Za-z0-9]+)", html
        )
        self.assertIsNotNone(match)
        mot_de_passe_temporaire = match.group(1)
        self.assertGreaterEqual(len(mot_de_passe_temporaire), 8)
        self.assertRegex(mot_de_passe_temporaire, r"[A-Za-z]")
        self.assertRegex(mot_de_passe_temporaire, r"\d")

        self.logout()
        ancien = self.login(self.student.email, "Etudiante123!")
        self.assertIn(
            "Email ou mot de passe incorrect",
            ancien.get_data(as_text=True),
        )
        nouveau = self.login(self.student.email, mot_de_passe_temporaire)
        self.assertEqual(nouveau.status_code, 200)
        self.assertIn("Bonjour, Étudiante", nouveau.get_data(as_text=True))

    def test_etudiant_ne_peut_pas_reinitialiser_un_compte(self):
        self.login_student()
        response = self.client.post(
            f"/admin/etudiants/{self.other_student.id}/reinitialiser"
        )

        self.assertEqual(response.status_code, 403)
        autre = user_repository.get_by_id(self.other_student.id)
        self.assertTrue(check_password_hash(autre.mot_de_passe, "Autre12345!"))

    def test_admin_ne_peut_pas_reinitialiser_un_administrateur(self):
        self.login_admin()
        response = self.client.post(
            f"/admin/etudiants/{self.admin.id}/reinitialiser",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("Étudiant introuvable", response.get_data(as_text=True))
        admin = user_repository.get_by_id(self.admin.id)
        self.assertTrue(check_password_hash(admin.mot_de_passe, "AdminTest123!"))
