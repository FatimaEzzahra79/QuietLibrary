"""Inscription, connexion et déconnexion."""

from __future__ import annotations

from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.models.exceptions import AuthenticationError, ValidationError
from app.rate_limit import get_login_rate_limiter
from app.routes._helpers import flash_error
from app.security import home_for, login_required
from app.services import auth_service
from app.utils import safe_redirect_target

bp = Blueprint("auth", __name__)


def _too_many_attempts_response(retry_after: int, form_values, next_url: str):
    minutes = max(1, (retry_after + 59) // 60)
    flash(
        "Trop de tentatives de connexion. "
        f"Réessayez dans {minutes} minute{'s' if minutes > 1 else ''}.",
        "danger",
    )
    response = make_response(
        render_template(
            "auth/login.html",
            form=form_values,
            next_url=next_url,
        ),
        429,
    )
    response.headers["Retry-After"] = str(retry_after)
    return response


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
        ip_address = request.remote_addr or "inconnue"
        submitted_email = request.form.get("email", "")
        limiter = get_login_rate_limiter()

        retry_after = limiter.retry_after(ip_address, submitted_email)
        if retry_after > 0:
            return _too_many_attempts_response(
                retry_after, form_values, next_url
            )

        try:
            user = auth_service.authenticate(request.form)
        except ValidationError as error:
            flash_error(error)
        except AuthenticationError as error:
            current_app.logger.warning(
                "Échec de connexion pour %s depuis %s",
                submitted_email.strip().lower() or "(email vide)",
                ip_address,
            )
            retry_after = limiter.register_failure(
                ip_address, submitted_email
            )
            if retry_after > 0:
                return _too_many_attempts_response(
                    retry_after, form_values, next_url
                )
            flash_error(error)
        else:
            limiter.reset(ip_address, submitted_email)
            session.clear()
            session["user_id"] = user.id
            session.permanent = True
            current_app.logger.info(
                "Connexion réussie pour %s depuis %s", user.email, ip_address
            )
            flash(f"Bienvenue, {user.nom} !", "success")
            target = safe_redirect_target(next_url, home_for(user))
            return redirect(target)

    return render_template(
        "auth/login.html",
        form=form_values,
        next_url=next_url,
    )


@bp.route("/compte/mot-de-passe", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        try:
            auth_service.change_password(g.user.id, request.form)
        except (ValidationError, AuthenticationError) as error:
            flash_error(error)
        else:
            email = g.user.email
            current_app.logger.info(
                "Mot de passe modifié pour %s", email
            )
            session.clear()
            flash(
                "Votre mot de passe a été modifié. "
                "Connectez-vous avec vos nouveaux identifiants.",
                "success",
            )
            return redirect(url_for("auth.login", email=email))

    return render_template("auth/change_password.html")


@bp.post("/deconnexion")
def logout():
    session.clear()
    flash("Vous avez été déconnecté(e).", "info")
    return redirect(url_for("main.home"))
