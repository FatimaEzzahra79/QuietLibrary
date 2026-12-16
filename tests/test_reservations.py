"""Tests des réservations, conflits, annulations et disponibilités."""

from __future__ import annotations

import sqlite3

from database.database import connect_database, transaction
from tests.base import QuietLibraryTestCase, future_date, past_date


class ReservationTests(QuietLibraryTestCase):
    def test_reservation_d_une_salle_disponible(self):
        self.login_student()
        response = self.book(start="10:00", end="11:30")

        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("Réservation confirmée", text)
        self.assertIn("Salle Test", text)
        self.assertEqual(self.count("reservations"), 1)

        reservation = self.get_reservation(1)
        self.assertEqual(reservation.statut, "confirmee")
        self.assertEqual(reservation.heure_debut, "10:00")
        self.assertEqual(reservation.heure_fin, "11:30")
        self.assertEqual(reservation.utilisateur_id, self.student.id)

    def test_refus_d_une_reservation_en_conflit(self):
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:30",
        )
        self.login_student()
        response = self.book(start="10:00", end="11:00")

        self.assertIn("déjà réservée", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 1)

    def test_refus_d_un_creneau_identique(self):
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_student()
        response = self.book(start="09:00", end="10:00")

        self.assertIn("déjà réservée", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 1)

    def test_deux_reservations_consecutives_autorisees(self):
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_student()
        response = self.book(start="10:00", end="11:00")

        self.assertIn("Réservation confirmée", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 2)
        self.assertEqual(self.count("reservations", "statut = 'confirmee'"), 2)

    def test_horaire_invalide_debut_apres_fin_refuse(self):
        self.login_student()
        response = self.book(start="11:00", end="10:00")

        self.assertIn("strictement antérieure", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 0)

    def test_horaire_hors_ouverture_refuse(self):
        self.login_student()
        response = self.book(start="07:00", end="08:00")

        self.assertIn("commencer avant 08:00", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 0)

    def test_date_dans_le_passe_refusee(self):
        self.login_student()
        response = self.book(
            start="10:00",
            end="11:00",
            reservation_date=past_date(1),
        )

        self.assertIn("ne peut pas être dans le passé", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 0)

    def test_salle_indisponible_refusee(self):
        with transaction() as connection:
            connection.execute(
                "UPDATE salles SET statut = 'indisponible' WHERE id = ?",
                (self.room.id,),
            )
        self.login_student()
        response = self.book(start="10:00", end="11:00")

        self.assertIn("indisponible", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations"), 0)

    def test_page_de_reservation_exclut_les_salles_indisponibles(self):
        self.create_room(
            nom="Salle Créneau Fermé",
            localisation="Bâtiment J",
            description="Salle non proposée.",
            statut="indisponible",
        )
        self.login_student()
        response = self.client.get("/reservations/nouvelle")

        text = response.get_data(as_text=True)
        self.assertNotIn("Salle Créneau Fermé", text)
        self.assertIn("Salle Test", text)

    def test_annulation_libere_le_creneau(self):
        reservation = self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_student()
        response = self.client.post(
            f"/reservations/{reservation.id}/annuler",
            follow_redirects=True,
        )
        self.assertIn("a été annulée", response.get_data(as_text=True))
        self.assertEqual(self.get_reservation(reservation.id).statut, "annulee")

        self.logout()
        self.login_other_student()
        response = self.book(start="09:00", end="10:00")
        self.assertIn("Réservation confirmée", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations", "statut = 'confirmee'"), 1)

    def test_reservation_annulee_ne_bloque_pas_un_creneau_identique(self):
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
            statut="annulee",
        )
        self.login_student()
        response = self.book(start="09:00", end="10:00")

        self.assertIn("Réservation confirmée", response.get_data(as_text=True))
        self.assertEqual(self.count("reservations", "statut = 'confirmee'"), 1)

    def test_etudiant_ne_peut_pas_annuler_la_reservation_d_un_autre(self):
        reservation = self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_student()
        response = self.client.post(
            f"/reservations/{reservation.id}/annuler",
            follow_redirects=True,
        )

        self.assertIn("introuvable", response.get_data(as_text=True))
        self.assertEqual(self.get_reservation(reservation.id).statut, "confirmee")

    def test_annulation_refusee_apres_debut_du_creneau(self):
        reservation = self.create_reservation(
            user_id=self.student.id,
            reservation_date=past_date(1),
            start="09:00",
            end="10:00",
        )
        self.login_student()
        response = self.client.post(
            f"/reservations/{reservation.id}/annuler",
            follow_redirects=True,
        )

        self.assertIn("déjà commencée", response.get_data(as_text=True))
        self.assertEqual(self.get_reservation(reservation.id).statut, "confirmee")

    def test_mes_reservations_ne_montrent_pas_celles_des_autres(self):
        self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        autre_salle = self.create_room(
            nom="Salle Autre",
            localisation="Bâtiment K",
            description="Salle d'un autre étudiant.",
        )
        self.create_reservation(
            user_id=self.other_student.id,
            room_id=autre_salle.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_student()
        response = self.client.get("/mes-reservations")

        text = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Salle Test", text)
        self.assertNotIn("Salle Autre", text)

    def test_confirmation_inaccessible_a_un_autre_etudiant(self):
        reservation = self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_other_student()
        response = self.client.get(
            f"/reservations/{reservation.id}/confirmation"
        )

        self.assertEqual(response.status_code, 404)

    def test_administrateur_consulte_toutes_les_reservations(self):
        self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="10:00",
            end="11:00",
        )
        self.login_admin()
        response = self.client.get("/admin/reservations")

        text = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.student.email, text)
        self.assertIn(self.other_student.email, text)
        self.assertIn("Salle Test", text)

        self.logout()
        self.login_student()
        forbidden = self.client.get("/admin/reservations")
        self.assertEqual(forbidden.status_code, 403)

    def test_administrateur_annule_une_reservation(self):
        reservation = self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.login_admin()
        response = self.client.post(
            f"/admin/reservations/{reservation.id}/annuler",
            follow_redirects=True,
        )

        self.assertIn("a été annulée", response.get_data(as_text=True))
        self.assertEqual(self.get_reservation(reservation.id).statut, "annulee")

    def test_filtre_administrateur_par_statut(self):
        self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=future_date(),
            start="10:00",
            end="11:00",
            statut="annulee",
        )
        self.login_admin()
        response = self.client.get("/admin/reservations?statut=annulee")

        text = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.other_student.email, text)
        self.assertNotIn(self.student.email, text)

    def test_api_disponibilite_et_creneaux_occupes(self):
        date_test = future_date()
        self.create_reservation(
            user_id=self.other_student.id,
            reservation_date=date_test,
            start="09:00",
            end="10:00",
        )

        libre = self.client.get(
            "/api/disponibilite",
            query_string={
                "salle_id": self.room.id,
                "date": date_test,
                "debut": "10:00",
                "fin": "11:00",
            },
        )
        self.assertEqual(libre.status_code, 200)
        self.assertTrue(libre.get_json()["disponible"])

        conflit = self.client.get(
            "/api/disponibilite",
            query_string={
                "salle_id": self.room.id,
                "date": date_test,
                "debut": "09:30",
                "fin": "10:30",
            },
        )
        self.assertEqual(conflit.status_code, 200)
        self.assertFalse(conflit.get_json()["disponible"])
        self.assertIn("déjà réservée", conflit.get_json()["message"])

        occupation = self.client.get(
            "/api/disponibilite",
            query_string={"salle_id": self.room.id, "date": date_test},
        )
        data = occupation.get_json()
        self.assertIsNone(data["disponible"])
        self.assertEqual(
            data["creneaux_occupes"],
            [{"debut": "09:00", "fin": "10:00"}],
        )

    def test_api_parametres_invalides(self):
        response = self.client.get(
            "/api/disponibilite",
            query_string={"salle_id": self.room.id, "date": "pas-une-date"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("erreur", response.get_json())

    def test_trigger_sqlite_bloque_un_chevauchement_direct(self):
        """Prouve que la protection existe aussi au niveau de la base."""
        self.create_reservation(
            user_id=self.student.id,
            reservation_date=future_date(),
            start="09:00",
            end="10:00",
        )
        connection = connect_database(self.database_path)
        try:
            with self.assertRaises(sqlite3.IntegrityError) as context:
                connection.execute(
                    """
                    INSERT INTO reservations
                        (utilisateur_id, salle_id, date_reservation,
                         heure_debut, heure_fin, statut)
                    VALUES (?, ?, ?, ?, ?, 'confirmee')
                    """,
                    (
                        self.other_student.id,
                        self.room.id,
                        future_date(),
                        "09:30",
                        "10:30",
                    ),
                )
            self.assertIn("CONFLIT_RESERVATION", str(context.exception))
        finally:
            connection.close()
        self.assertEqual(self.count("reservations"), 1)
