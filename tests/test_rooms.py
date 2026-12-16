"""Tests de consultation et de gestion des salles."""

from __future__ import annotations

from app.repositories import room_repository
from tests.base import QuietLibraryTestCase, future_date


class RoomTests(QuietLibraryTestCase):
    def test_consultation_publique_de_la_liste_des_salles(self):
        response = self.client.get("/salles")

        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("Salle Test", text)
        self.assertIn("Bâtiment de test", text)

    def test_consultation_des_details_d_une_salle(self):
        response = self.client.get(f"/salles/{self.room.id}")

        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("Salle Test", text)
        self.assertIn("4 place", text)
        self.assertIn("Bâtiment de test", text)

    def test_administrateur_ajoute_une_salle(self):
        self.login_admin()
        response = self.client.post(
            "/admin/salles/nouvelle",
            data={
                "nom": "Salle Nouvelle",
                "capacite": "6",
                "localisation": "Bâtiment C — 2e étage",
                "description": "Une salle ajoutée par le test d'intégration.",
                "statut": "disponible",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("a été ajoutée", response.get_data(as_text=True))
        room = room_repository.get_by_name("Salle Nouvelle")
        self.assertIsNotNone(room)
        self.assertEqual(room.capacite, 6)
        self.assertTrue(room.is_available)

    def test_etudiant_ne_peut_pas_ajouter_de_salle(self):
        self.login_student()
        response = self.client.post(
            "/admin/salles/nouvelle",
            data={
                "nom": "Salle Interdite",
                "capacite": "4",
                "localisation": "Bâtiment X",
                "description": "Tentative non autorisée.",
                "statut": "disponible",
            },
        )

        self.assertEqual(response.status_code, 403)
        self.assertIsNone(room_repository.get_by_name("Salle Interdite"))

    def test_administrateur_modifie_une_salle(self):
        self.login_admin()
        response = self.client.post(
            f"/admin/salles/{self.room.id}/modifier",
            data={
                "nom": "Salle Test Rénovée",
                "capacite": "8",
                "localisation": "Bâtiment D — 3e étage",
                "description": "Description mise à jour pendant le test.",
                "statut": "indisponible",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("a été mise à jour", response.get_data(as_text=True))
        room = room_repository.get_by_id(self.room.id)
        self.assertEqual(room.nom, "Salle Test Rénovée")
        self.assertEqual(room.capacite, 8)
        self.assertEqual(room.statut, "indisponible")

    def test_administrateur_supprime_une_salle_sans_reservation(self):
        room = self.create_room(
            nom="Salle Éphémère",
            localisation="Bâtiment E",
            description="Salle sans réservation.",
        )
        self.login_admin()
        response = self.client.post(
            f"/admin/salles/{room.id}/supprimer",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("a été supprimée", response.get_data(as_text=True))
        self.assertIsNone(room_repository.get_by_id(room.id))

    def test_suppression_refusee_si_reservation_active(self):
        self.create_reservation(
            user_id=self.student.id,
            room_id=self.room.id,
            reservation_date=future_date(12),
            start="09:00",
            end="10:00",
        )
        self.login_admin()
        response = self.client.post(
            f"/admin/salles/{self.room.id}/supprimer",
            follow_redirects=True,
        )

        self.assertIn("Impossible de supprimer", response.get_data(as_text=True))
        self.assertIsNotNone(room_repository.get_by_id(self.room.id))
        self.assertEqual(self.count("reservations"), 1)

    def test_suppression_autorisee_si_seule_reservation_est_annulee(self):
        room = self.create_room(
            nom="Salle Annulée",
            localisation="Bâtiment F",
            description="Salle dont la seule réservation est annulée.",
        )
        self.create_reservation(
            user_id=self.student.id,
            room_id=room.id,
            reservation_date=future_date(12),
            start="09:00",
            end="10:00",
            statut="annulee",
        )
        self.login_admin()
        response = self.client.post(
            f"/admin/salles/{room.id}/supprimer",
            follow_redirects=True,
        )

        self.assertIn("a été supprimée", response.get_data(as_text=True))
        self.assertIsNone(room_repository.get_by_id(room.id))
        self.assertEqual(self.count("reservations"), 0)

    def test_ajout_refuse_si_capacite_invalide(self):
        self.login_admin()
        response = self.client.post(
            "/admin/salles/nouvelle",
            data={
                "nom": "Salle Invalide",
                "capacite": "0",
                "localisation": "Bâtiment G",
                "description": "Capacité invalide.",
                "statut": "disponible",
            },
            follow_redirects=True,
        )

        self.assertIn("capacité doit être comprise", response.get_data(as_text=True))
        self.assertIsNone(room_repository.get_by_name("Salle Invalide"))

    def test_ajout_refuse_si_nom_de_salle_deja_pris(self):
        self.login_admin()
        response = self.client.post(
            "/admin/salles/nouvelle",
            data={
                "nom": "SALLE TEST",
                "capacite": "5",
                "localisation": "Bâtiment H",
                "description": "Nom déjà utilisé avec une autre casse.",
                "statut": "disponible",
            },
            follow_redirects=True,
        )

        self.assertIn("porte déjà ce nom", response.get_data(as_text=True))
        self.assertEqual(self.count("salles"), 1)

    def test_salle_indisponible_visible_mais_signalee(self):
        room = self.create_room(
            nom="Salle Fermée",
            localisation="Bâtiment I",
            description="Salle indisponible pour travaux.",
            statut="indisponible",
        )
        response = self.client.get("/salles")

        text = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Salle Fermée", text)
        self.assertIn("Indisponible", text)
        detail = self.client.get(f"/salles/{room.id}")
        self.assertIn("Cette salle est indisponible", detail.get_data(as_text=True))
