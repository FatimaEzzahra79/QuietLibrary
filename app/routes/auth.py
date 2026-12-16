"""Inscription, connexion et déconnexion."""

from __future__ import annotations

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.models.exceptions import AuthenticationError, ValidationError
from app.routes._helpers import flash_error
from app.security import home_for
from app.services import auth_service
from app.utils import safe_redirect_target

bp = Blueprint("auth", __name__)


def _redirect_authenticated_user():
    if g.get("user") is not None:
        return redirect(home_for(g.user))
    return None


@bp.route("/inscription", methods=["GET", "POST"])
def register():
    existing_redirect = _redirect_authenticated_user()
    if existing_redirect:
        return existing_redirect

    form_values = request.form if request.method == "POST" else {}
    if request.method == "POST":
        try:
            user = auth_service.register_user(request.form)
        except ValidationError as error:
            flash_error(error)
        else:
            flash(
                "Votre compte a bien été créé. Vous pouvez maintenant "
                "vous connecter.",
                "success",
            )
            return redirect(url_for("auth.login", email=user.email))

    return render_template(
        "auth/register.html",
        form=form_values,
    )


@bp.route("/connexion", methods=["GET", "POST"])
def login():
    existing_redirect = _redirect_authenticated_user()
    if existing_redirect:
        return existing_redirect

    next_url = request.values.get("next", "")
    form_values = request.form if request.method == "POST" else {
        "email": request.args.get("email", "")
    }

    if request.method == "POST":
        try:
            user = auth_service.authenticate(request.form)
        except (ValidationError, AuthenticationError) as error:
            flash_error(error)
        else:
            session.clear()
            session["user_id"] = user.id
            session.permanent = True
            flash(f"Bienvenue, {user.nom} !", "success")
            target = safe_redirect_target(next_url, home_for(user))
            return redirect(target)

    return render_template(
        "auth/login.html",
        form=form_values,
        next_url=next_url,
    )


@bp.post("/deconnexion")
def logout():
    session.clear()
    flash("Vous avez été déconnecté(e).", "info")
    return redirect(url_for("main.home"))
