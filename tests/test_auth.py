"""Tests d'authentification, de rôles et de sécurité des formulaires."""

from __future__ import annotations

import re

from werkzeug.security import check_password_hash

from app.repositories import user_repository
from tests.base import QuietLibraryTestCase


class AuthenticationTests(QuietLibraryTestCase):
    def test_inscription_valide_cree_un_compte_et_hash_le_mot_de_passe(self):
        response = self.client.post(
            "/inscription",
            data={
                "nom": "Nouvelle Étudiante",
                "email": "nouvelle.etudiante@universite.fr",
                "mot_de_passe": "Nouveau123!",
                "confirmation_mot_de_passe": "Nouveau123!",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("Votre compte a bien été créé", response.get_data(as_text=True))

        user = user_repository.get_by_email("nouvelle.etudiante@universite.fr")
        self.assertIsNotNone(user)
        self.assertEqual(user.role, "etudiant")
        self.assertNotEqual(user.mot_de_passe, "Nouveau123!")
        self.assertTrue(check_password_hash(user.mot_de_passe, "Nouveau123!"))
        self.assertNotIn("user_id", self.session_data())

    def test_inscription_refusee_si_email_deja_utilise(self):
        response = self.client.post(
            "/inscription",
            data={
                "nom": "Doublon Étudiante",
                "email": "ETUDIANTE@TEST.FR",
                "mot_de_passe": "Nouveau123!",
                "confirmation_mot_de_passe": "Nouveau123!",
            },
            follow_redirects=True,
        )

        self.assertIn("existe déjà", response.get_data(as_text=True))
        self.assertEqual(self.count("utilisateurs"), 3)

    def test_inscription_refusee_si_mots_de_passe_differents(self):
        response = self.client.post(
            "/inscription",
            data={
                "nom": "Étudiante Distraite",
                "email": "distraite@universite.fr",
                "mot_de_passe": "Nouveau123!",
                "confirmation_mot_de_passe": "Different123!",
            },
            follow_redirects=True,
        )

        self.assertIn("ne correspondent pas", response.get_data(as_text=True))
        self.assertIsNone(user_repository.get_by_email("distraite@universite.fr"))

    def test_inscription_refusee_si_mot_de_passe_trop_simple(self):
        response = self.client.post(
            "/inscription",
            data={
                "nom": "Étudiante Simple",
                "email": "simple@universite.fr",
                "mot_de_passe": "abc",
                "confirmation_mot_de_passe": "abc",
            },
            follow_redirects=True,
        )

        text = response.get_data(as_text=True)
        self.assertIn("au moins 8 caractères", text)
        self.assertIsNone(user_repository.get_by_email("simple@universite.fr"))

    def test_connexion_valide_ouvre_le_tableau_de_bord(self):
        response = self.login_student()

        self.assertEqual(response.status_code, 200)
        self.assertIn("Bonjour, Étudiante", response.get_data(as_text=True))
        session = self.session_data()
        self.assertEqual(session.get("user_id"), self.student.id)

    def test_connexion_refusee_avec_mauvais_mot_de_passe(self):
        response = self.login("etudiante@test.fr", "MauvaisMotDePasse123!")

        text = response.get_data(as_text=True)
        self.assertIn("Email ou mot de passe incorrect", text)
        self.assertNotIn("user_id", self.session_data())

    def test_deconnexion_vide_la_session(self):
        self.login_student()
        self.assertIn("user_id", self.session_data())

        response = self.logout()

        self.assertEqual(response.status_code, 302)
        self.assertNotIn("user_id", self.session_data())
        dashboard = self.client.get("/tableau-de-bord")
        self.assertEqual(dashboard.status_code, 302)
        self.assertIn("/connexion", dashboard.headers["Location"])

    def test_etudiant_ne_peut_pas_acceder_a_l_administration(self):
        self.login_student()
        response = self.client.get("/admin")

        self.assertEqual(response.status_code, 403)
        self.assertIn("Accès refusé", response.get_data(as_text=True))

    def test_administrateur_ne_peut_pas_acceder_aux_pages_etudiantes(self):
        self.login_admin()
        response = self.client.get("/tableau-de-bord")

        self.assertEqual(response.status_code, 403)

    def test_administrateur_accede_a_son_tableau_de_bord(self):
        response = self.login_admin()

        self.assertEqual(response.status_code, 200)
        self.assertIn("Vue d'ensemble", response.get_data(as_text=True))

    def test_visiteur_redirige_vers_la_connexion_pour_reserver(self):
        response = self.client.get("/reservations/nouvelle")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/connexion", response.headers["Location"])
        self.assertEqual(self.count("reservations"), 0)

    def test_post_sans_jeton_csrf_est_rejete(self):
        self.app.config["CSRF_ENABLED"] = True
        try:
            rejected = self.client.post(
                "/connexion",
                data={
                    "email": self.student.email,
                    "mot_de_passe": "Etudiante123!",
                },
            )
            self.assertEqual(rejected.status_code, 400)
            self.assertIn("Jeton de sécurité", rejected.get_data(as_text=True))

            # Un jeton légitime, généré par la page de connexion, est accepté.
            page = self.client.get("/connexion")
            match = re.search(
                r'name="csrf_token" value="([^"]+)"',
                page.get_data(as_text=True),
            )
            self.assertIsNotNone(match)
            accepted = self.client.post(
                "/connexion",
                data={
                    "email": self.student.email,
                    "mot_de_passe": "Etudiante123!",
                    "csrf_token": match.group(1),
                },
            )
            self.assertEqual(accepted.status_code, 302)
        finally:
            self.app.config["CSRF_ENABLED"] = False
