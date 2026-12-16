"""Routes étudiantes de réservation et route publique de disponibilité."""

from __future__ import annotations

from datetime import date, timedelta

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from app.models.exceptions import BusinessError, NotFoundError, ValidationError
from app.routes._helpers import flash_error
from app.security import student_required
from app.services import reservation_service, room_service, stats_service

bp = Blueprint("reservations", __name__)


@bp.route("/reservations/nouvelle", methods=["GET", "POST"])
@student_required
def create():
    salles = room_service.list_available_rooms()

    if request.method == "POST":
        try:
            reservation = reservation_service.create_reservation(
                g.user.id, request.form
            )
        except (ValidationError, BusinessError, NotFoundError) as error:
            flash_error(error)
        else:
            flash(
                "Votre réservation est confirmée. Pensez à vérifier "
                "l'heure de début.",
                "success",
            )
            return redirect(
                url_for(
                    "reservations.confirmation",
                    reservation_id=reservation.id,
                )
            )
        form_values = request.form
    else:
        salle_demandee = request.args.get("salle_id", type=int)
        salle_ids = {salle.id for salle in salles}
        salle_preferee = (
            str(salle_demandee) if salle_demandee in salle_ids else ""
        )
        form_values = {
            "salle_id": salle_preferee,
            "date_reservation": (date.today() + timedelta(days=1)).isoformat(),
        }

    return render_template(
        "reservations/create.html",
        salles=salles,
        form=form_values,
    )


@bp.get("/reservations/<int:reservation_id>/confirmation")
@student_required
def confirmation(reservation_id: int):
    reservation = reservation_service.get_reservation_for_user(
        reservation_id, g.user.id
    )
    return render_template(
        "reservations/confirmation.html",
        reservation=reservation,
    )


@bp.get("/mes-reservations")
@student_required
def mine():
    donnees = stats_service.student_dashboard(g.user.id)
    return render_template(
        "reservations/mine.html",
        a_venir=donnees["a_venir"],
        historique=donnees["historique"],
        stats=donnees["stats"],
    )


@bp.post("/reservations/<int:reservation_id>/annuler")
@student_required
def cancel(reservation_id: int):
    try:
        reservation = reservation_service.cancel_reservation(
            reservation_id, user_id=g.user.id
        )
    except (ValidationError, BusinessError, NotFoundError) as error:
        flash_error(error)
    else:
        flash(
            f"La réservation de la salle « {reservation.salle_nom} » "
            "a été annulée.",
            "success",
        )
    return redirect(url_for("reservations.mine"))
