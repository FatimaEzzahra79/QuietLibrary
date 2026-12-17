"""Tests des en-têtes de sécurité, de la sonde de santé et du limiteur."""

from __future__ import annotations

import re

from app.rate_limit import LoginRateLimiter
from tests.base import QuietLibraryTestCase


class SecurityHeadersTests(QuietLibraryTestCase):
    def test_entetes_de_securite_presents(self):
        response = self.client.get("/")

        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response.headers["X-Frame-Options"], "SAMEORIGIN")
        self.assertEqual(
            response.headers["Referrer-Policy"],
            "strict-origin-when-cross-origin",
        )
        self.assertIn("geolocation=()", response.headers["Permissions-Policy"])
        self.assertEqual(
            response.headers["Cross-Origin-Opener-Policy"], "same-origin"
        )
        csp = response.headers["Content-Security-Policy"]
        self.assertIn("default-src 'self'", csp)
        self.assertIn("script-src 'self'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertNotIn("cdn.jsdelivr.net", csp)
        self.assertNotIn("fonts.googleapis.com", csp)

    def test_hsts_uniquement_en_production_https(self):
        ancien = self.app.config["ENVIRONMENT"]
        self.app.config["ENVIRONMENT"] = "production"
        try:
            http_response = self.client.get("/")
            self.assertNotIn(
                "Strict-Transport-Security", http_response.headers
            )

            https_response = self.client.get(
                "/", base_url="https://quietlibrary.test"
            )
            self.assertIn(
                "max-age=31536000",
                https_response.headers["Strict-Transport-Security"],
            )
            self.assertIn(
                "upgrade-insecure-requests",
                https_response.headers["Content-Security-Policy"],
            )
        finally:
            self.app.config["ENVIRONMENT"] = ancien

    def test_hotes_autorises(self):
        ancien = self.app.config.get("TRUSTED_HOSTS")
        self.app.config["TRUSTED_HOSTS"] = ["quietlibrary.test"]
        try:
            autorise = self.client.get(
                "/", base_url="http://quietlibrary.test"
            )
            self.assertEqual(autorise.status_code, 200)

            refuse = self.client.get("/", base_url="http://hote-malveillant.test")
            self.assertEqual(refuse.status_code, 400)
        finally:
            self.app.config["TRUSTED_HOSTS"] = ancien

    def test_aucune_ressource_cdn_et_assets_locaux_servis(self):
        html = self.client.get("/").get_data(as_text=True)
        self.assertNotIn("cdn.jsdelivr.net", html)
        self.assertNotIn("fonts.googleapis.com", html)
        self.assertNotIn("fonts.gstatic.com", html)

        assets = re.findall(r'(?:href|src)="(/static/[^"]+)"', html)
        self.assertGreaterEqual(len(assets), 5)
        for asset in assets:
            response = self.client.get(asset)
            self.assertEqual(response.status_code, 200, asset)
            self.assertGreater(len(response.data), 0, asset)
            response.close()

        fonts_css = self.client.get("/static/css/fonts.css")
        self.assertIn("@font-face", fonts_css.get_data(as_text=True))
        self.assertIn("../fonts/inter-latin.woff2", fonts_css.get_data(as_text=True))
        fonts_css.close()

    def test_sonde_de_sante(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(), {"status": "ok", "database": "ok"}
        )
        self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_structure_accessibilite_de_base(self):
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn('<html lang="fr">', html)
        self.assertIn('class="skip-link"', html)
        self.assertIn('aria-current="page"', html)

    def test_page_404_conserve_le_gabarit_et_le_pied_de_page(self):
        response = self.client.get("/page-introuvable-test")

        self.assertEqual(response.status_code, 404)
        html = response.get_data(as_text=True)
        self.assertIn("Page introuvable", html)
        self.assertIn("Created by Fatima Ezzahra HIBAT ALLAH", html)
        self.assertNotIn("Amira", html)


class LoginRateLimiterTests(QuietLibraryTestCase):
    def test_blocage_apres_cinq_tentatives_echouees(self):
        for _ in range(4):
            response = self.login("etudiante@test.fr", "Mauvais123!")
            self.assertEqual(response.status_code, 200)

        cinquieme = self.login("etudiante@test.fr", "Mauvais123!")
        self.assertEqual(cinquieme.status_code, 429)
        self.assertIn(
            "Trop de tentatives de connexion",
            cinquieme.get_data(as_text=True),
        )
        self.assertIn("Retry-After", cinquieme.headers)

        # Même le bon mot de passe est refusé pendant le verrouillage.
        bloque = self.login("etudiante@test.fr", "Etudiante123!")
        self.assertEqual(bloque.status_code, 429)
        self.assertNotIn("user_id", self.session_data())

    def test_connexion_reussie_reinitialise_le_compteur(self):
        for _ in range(4):
            self.login("etudiante@test.fr", "Mauvais123!")
        succes = self.login("etudiante@test.fr", "Etudiante123!")
        self.assertEqual(succes.status_code, 200)
        self.logout()

        for _ in range(4):
            response = self.login("etudiante@test.fr", "Mauvais123!")
            self.assertNotEqual(response.status_code, 429)

    def test_limiteur_unitaire_expiration(self):
        horloge = [100.0]
        limiter = LoginRateLimiter(
            max_attempts=2,
            max_attempts_per_ip=0,
            window_seconds=60,
            lockout_seconds=30,
            clock=lambda: horloge[0],
        )

        self.assertEqual(limiter.register_failure("10.0.0.1", "a@test.fr"), 0)
        self.assertEqual(limiter.register_failure("10.0.0.1", "a@test.fr"), 30)
        self.assertEqual(limiter.retry_after("10.0.0.1", "a@test.fr"), 30)

        horloge[0] = 131.0
        self.assertEqual(limiter.retry_after("10.0.0.1", "a@test.fr"), 0)
        self.assertEqual(limiter.register_failure("10.0.0.1", "a@test.fr"), 0)
