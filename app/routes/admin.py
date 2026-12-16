"""Espace d'administration : tableaux de bord, salles et réservations."""

from __future__ import annotations

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app.models.exceptions import BusinessError, NotFoundError, ValidationError
from app.routes._helpers import flash_error, room_form_values
from app.security import admin_required
from app.services import (
    auth_service,
    reservation_service,
    room_service,
    stats_service,
)
from app.utils import safe_redirect_target

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("")
@admin_required
def dashboard():
    donnees = stats_service.admin_dashboard()
    return render_template("admin/dashboard.html", **donnees)


@bp.get("/salles")
@admin_required
def rooms():
    return render_template(
        "admin/rooms.html",
        salles=room_service.list_rooms_for_admin(),
    )


@bp.route("/salles/nouvelle", methods=["GET", "POST"])
@admin_required
def room_new():
    form_values = {"statut": "disponible"}

    if request.method == "POST":
        try:
            salle = room_service.create_room(request.form)
        except ValidationError as error:
            flash_error(error)
            form_values = request.form
        else:
            flash(f"La salle « {salle.nom} » a été ajoutée.", "success")
            return redirect(url_for("admin.rooms"))

    return render_template(
        "admin/room_form.html",
        mode="new",
        salle=None,
        form=form_values,
    )


@bp.route("/salles/<int:room_id>/modifier", methods=["GET", "POST"])
@admin_required
def room_edit(room_id: int):
    salle = room_service.get_room(room_id)
    form_values = room_form_values(salle)

    if request.method == "POST":
        try:
            salle = room_service.update_room(room_id, request.form)
        except (ValidationError, NotFoundError) as error:
            flash_error(error)
            form_values = request.form
        else:
            flash(f"La salle « {salle.nom} » a été mise à jour.", "success")
            return redirect(url_for("admin.rooms"))

    return render_template(
        "admin/room_form.html",
        mode="edit",
        salle=salle,
        form=form_values,
    )


@bp.post("/salles/<int:room_id>/supprimer")
@admin_required
def room_delete(room_id: int):
    try:
        salle = room_service.get_room(room_id)
        room_service.delete_room(room_id)
    except (BusinessError, NotFoundError) as error:
        flash_error(error)
    else:
        flash(f"La salle « {salle.nom} » a été supprimée.", "success")
    return redirect(url_for("admin.rooms"))


@bp.get("/reservations")
@admin_required
def reservations():
    toutes_les_salles = room_service.list_rooms()
    try:
        reservations_trouvees, filtres = reservation_service.search_reservations(
            request.args
        )
    except ValidationError as error:
        flash_error(error)
        reservations_trouvees = []
        filtres = {
            "date": request.args.get("date", ""),
            "salle_id": request.args.get("salle_id", ""),
            "statut": request.args.get("statut", ""),
        }

    return render_template(
        "admin/reservations.html",
        reservations=reservations_trouvees,
        filtres=filtres,
        salles=toutes_les_salles,
        next_url=request.full_path.rstrip("?"),
    )


@bp.post("/reservations/<int:reservation_id>/annuler")
@admin_required
def reservation_cancel(reservation_id: int):
    try:
        reservation = reservation_service.cancel_reservation(
            reservation_id, as_admin=True
        )
    except (BusinessError, NotFoundError) as error:
        flash_error(error)
    else:
        flash(
            "La réservation de "
            f"{reservation.utilisateur_nom} pour la salle "
            f"« {reservation.salle_nom} » a été annulée.",
            "success",
        )

    cible = safe_redirect_target(
        request.form.get("next"),
        url_for("admin.reservations"),
    )
    return redirect(cible)


@bp.get("/etudiants")
@admin_required
def students():
    etudiants = auth_service.list_students()
    return render_template(
        "admin/students.html",
        etudiants=etudiants,
    )
