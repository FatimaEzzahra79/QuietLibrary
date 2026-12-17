"""Espace d'administration : tableaux de bord, salles et réservations."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_file,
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
from database.backup import create_backup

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


@bp.post("/etudiants/<int:user_id>/reinitialiser")
@admin_required
def reset_student_password(user_id: int):
    """Réinitialise le mot de passe d'un étudiant (sans envoi d'email)."""
    try:
        etudiant, temporary_password = auth_service.reset_password(user_id)
    except NotFoundError as error:
        flash_error(error)
    else:
        current_app.logger.warning(
            "Mot de passe réinitialisé pour %s par %s",
            etudiant.email,
            g.user.email,
        )
        flash(
            f"Mot de passe réinitialisé pour {etudiant.nom} "
            f"({etudiant.email}). Mot de passe temporaire : "
            f"{temporary_password} — communiquez-le à l'étudiant, qui devra "
            "le changer après sa connexion.",
            "warning",
        )
    return redirect(url_for("admin.students"))


@bp.get("/sauvegarde")
@admin_required
def download_backup():
    """Télécharge une copie cohérente de la base SQLite (admin uniquement)."""
    source = Path(current_app.config["DATABASE"])
    temp_dir = Path(tempfile.mkdtemp(prefix="quietlibrary-backup-"))
    try:
        target = create_backup(source, temp_dir, keep=0)
    except Exception as error:
        shutil.rmtree(temp_dir, ignore_errors=True)
        current_app.logger.exception("Échec de la sauvegarde manuelle")
        flash(f"La sauvegarde a échoué : {error}", "danger")
        return redirect(url_for("admin.dashboard"))

    current_app.logger.info(
        "Sauvegarde téléchargée par %s", g.user.email
    )
    response = send_file(
        target,
        as_attachment=True,
        download_name=target.name,
        mimetype="application/vnd.sqlite3",
    )
    response.call_on_close(
        lambda: shutil.rmtree(temp_dir, ignore_errors=True)
    )
    return response
