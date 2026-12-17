"""Validation des données de formulaires (couche métier).

Les erreurs sont cumulées afin de guider l'utilisateur en une seule fois.
Toutes les valeurs sont normalisées avant d'être transmises aux services.
"""

from __future__ import annotations

import re
from datetime import date, datetime, time
from typing import Any, Mapping

from app.models.exceptions import ValidationError
from app.models.reservation import STATUTS_RESERVATION
from app.models.room import STATUTS_SALLE

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _text(data: Mapping[str, Any], field: str) -> str:
    value = data.get(field, "")
    return "" if value is None else str(value).strip()


def _compact(data: Mapping[str, Any], field: str) -> str:
    return " ".join(_text(data, field).split())


def _parse_date(value: str) -> date | None:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _parse_time(value: str) -> time | None:
    try:
        return datetime.strptime(value, "%H:%M").time()
    except (TypeError, ValueError):
        return None


def _parse_positive_int(value: Any) -> int | None:
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return parsed if parsed > 0 else None


def _validate_password_strength(
    password: str,
    errors: list[str],
    label: str = "Le mot de passe",
) -> None:
    if len(password) < 8:
        errors.append(f"{label} doit contenir au moins 8 caractères.")
    elif len(password) > 128:
        errors.append(f"{label} ne peut pas dépasser 128 caractères.")
    elif not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        errors.append(
            f"{label} doit contenir au moins une lettre et un chiffre."
        )


def validate_registration(data: Mapping[str, Any]) -> dict[str, str]:
    """Valide la création d'un compte étudiant."""
    nom = _compact(data, "nom")
    email = _compact(data, "email").lower()
    password = str(data.get("mot_de_passe", "") or "")
    confirmation = str(data.get("confirmation_mot_de_passe", "") or "")
    errors: list[str] = []

    if not (3 <= len(nom) <= 80):
        errors.append("Le nom complet doit contenir entre 3 et 80 caractères.")
    if not email:
        errors.append("L'adresse email est obligatoire.")
    elif len(email) > 120 or not EMAIL_PATTERN.match(email):
        errors.append("Veuillez saisir une adresse email valide.")
    _validate_password_strength(password, errors)
    if password != confirmation:
        errors.append("Les deux mots de passe ne correspondent pas.")

    if errors:
        raise ValidationError(errors)
    return {"nom": nom, "email": email, "mot_de_passe": password}


def validate_password_change(data: Mapping[str, Any]) -> dict[str, str]:
    """Valide le changement de mot de passe d'un utilisateur connecté."""
    current = str(data.get("mot_de_passe_actuel", "") or "")
    new_password = str(data.get("nouveau_mot_de_passe", "") or "")
    confirmation = str(data.get("confirmation_nouveau_mot_de_passe", "") or "")
    errors: list[str] = []

    if not current:
        errors.append("Le mot de passe actuel est obligatoire.")
    _validate_password_strength(new_password, errors, "Le nouveau mot de passe")
    if new_password != confirmation:
        errors.append("Les deux nouveaux mots de passe ne correspondent pas.")
    if current and new_password and current == new_password:
        errors.append("Le nouveau mot de passe doit être différent de l'actuel.")

    if errors:
        raise ValidationError(errors)
    return {
        "mot_de_passe_actuel": current,
        "nouveau_mot_de_passe": new_password,
    }


def validate_login(data: Mapping[str, Any]) -> dict[str, str]:
    """Vérifie la présence des identifiants de connexion."""
    email = _compact(data, "email").lower()
    password = str(data.get("mot_de_passe", "") or "")
    errors: list[str] = []
    if not email:
        errors.append("L'adresse email est obligatoire.")
    if not password:
        errors.append("Le mot de passe est obligatoire.")
    if errors:
        raise ValidationError(errors)
    return {"email": email, "mot_de_passe": password}


def validate_room_form(data: Mapping[str, Any]) -> dict[str, Any]:
    """Valide les informations d'une salle (ajout ou modification)."""
    nom = _compact(data, "nom")
    localisation = _compact(data, "localisation")
    description = _text(data, "description")
    statut = _text(data, "statut") or "disponible"
    capacite_brute = _text(data, "capacite")
    errors: list[str] = []

    if not (2 <= len(nom) <= 80):
        errors.append("Le nom de la salle doit contenir entre 2 et 80 caractères.")
    if not (2 <= len(localisation) <= 120):
        errors.append("La localisation doit contenir entre 2 et 120 caractères.")
    if len(description) > 600:
        errors.append("La description ne peut pas dépasser 600 caractères.")
    if statut not in STATUTS_SALLE:
        errors.append("Le statut de la salle doit être « disponible » ou « indisponible ».")

    try:
        capacite = int(capacite_brute)
    except (TypeError, ValueError):
        capacite = None
        errors.append("La capacité doit être un nombre entier.")
    else:
        if not (1 <= capacite <= 100):
            errors.append("La capacité doit être comprise entre 1 et 100 personnes.")

    if errors:
        raise ValidationError(errors)
    return {
        "nom": nom,
        "capacite": capacite,
        "localisation": localisation,
        "description": description,
        "statut": statut,
    }


def validate_reservation_form(
    data: Mapping[str, Any],
    *,
    opening: str = "08:00",
    closing: str = "20:00",
    today: date | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Valide une demande de réservation et normalise date et horaires."""
    today = today or date.today()
    now = now or datetime.now()
    errors: list[str] = []

    salle_id = _parse_positive_int(data.get("salle_id"))
    if salle_id is None:
        errors.append("Veuillez sélectionner une salle valide.")

    date_saisie = _text(data, "date_reservation")
    date_reservation = _parse_date(date_saisie)
    if date_reservation is None:
        errors.append("Veuillez saisir une date valide (format attendu : AAAA-MM-JJ).")
    elif date_reservation < today:
        errors.append("La date de réservation ne peut pas être dans le passé.")

    heure_debut_saisie = _text(data, "heure_debut")
    heure_fin_saisie = _text(data, "heure_fin")
    heure_debut = _parse_time(heure_debut_saisie)
    heure_fin = _parse_time(heure_fin_saisie)

    if heure_debut is None:
        errors.append("Veuillez saisir une heure de début valide.")
    if heure_fin is None:
        errors.append("Veuillez saisir une heure de fin valide.")

    opening_time = _parse_time(opening) or time(8, 0)
    closing_time = _parse_time(closing) or time(20, 0)

    if heure_debut and heure_fin:
        if heure_debut >= heure_fin:
            errors.append("L'heure de début doit être strictement antérieure à l'heure de fin.")
        else:
            if heure_debut < opening_time:
                errors.append(
                    f"Une réservation ne peut pas commencer avant {opening}."
                )
            if heure_fin > closing_time:
                errors.append(
                    f"Une réservation doit se terminer au plus tard à {closing}."
                )
            if date_reservation and date_reservation >= today:
                debut_datetime = datetime.combine(date_reservation, heure_debut)
                if debut_datetime <= now:
                    errors.append("Le créneau choisi est déjà passé.")

    if errors:
        raise ValidationError(errors)

    return {
        "salle_id": salle_id,
        "date_reservation": date_reservation.isoformat(),
        "heure_debut": heure_debut.strftime("%H:%M"),
        "heure_fin": heure_fin.strftime("%H:%M"),
    }


def validate_availability_query(
    data: Mapping[str, Any],
    *,
    opening: str = "08:00",
    closing: str = "20:00",
    today: date | None = None,
) -> dict[str, Any]:
    """Valide la consultation des disponibilités (horaires facultatifs)."""
    today = today or date.today()
    errors: list[str] = []
    salle_id = _parse_positive_int(data.get("salle_id"))
    if salle_id is None:
        errors.append("Le paramètre « salle_id » est obligatoire et doit être un entier positif.")

    date_reservation = _parse_date(_text(data, "date"))
    if date_reservation is None:
        errors.append("Le paramètre « date » doit être une date valide (AAAA-MM-JJ).")
    elif date_reservation < today:
        errors.append("La date consultée ne peut pas être dans le passé.")

    debut_brut = _text(data, "debut")
    fin_brut = _text(data, "fin")
    heure_debut = _parse_time(debut_brut) if debut_brut else None
    heure_fin = _parse_time(fin_brut) if fin_brut else None

    if bool(debut_brut) != bool(fin_brut):
        errors.append("Les heures de début et de fin doivent être fournies ensemble.")
    elif debut_brut and (heure_debut is None or heure_fin is None):
        errors.append("Les heures doivent respecter le format HH:MM.")
    elif heure_debut and heure_fin:
        if heure_debut >= heure_fin:
            errors.append("L'heure de début doit être strictement antérieure à l'heure de fin.")
        else:
            opening_time = _parse_time(opening) or time(8, 0)
            closing_time = _parse_time(closing) or time(20, 0)
            if heure_debut < opening_time or heure_fin > closing_time:
                errors.append(
                    f"Les horaires doivent être compris entre {opening} et {closing}."
                )

    if errors:
        raise ValidationError(errors)
    return {
        "salle_id": salle_id,
        "date_reservation": date_reservation.isoformat(),
        "heure_debut": heure_debut.strftime("%H:%M") if heure_debut else None,
        "heure_fin": heure_fin.strftime("%H:%M") if heure_fin else None,
    }


def validate_reservation_filters(data: Mapping[str, Any]) -> dict[str, Any]:
    """Valide les filtres du tableau des réservations administrateur."""
    errors: list[str] = []
    date_filtre = _text(data, "date")
    salle_id_brut = _text(data, "salle_id")
    statut = _text(data, "statut")
    salle_id = None

    if date_filtre:
        parsed = _parse_date(date_filtre)
        if parsed is None:
            errors.append("Le filtre de date est invalide.")
        else:
            date_filtre = parsed.isoformat()
    if salle_id_brut:
        salle_id = _parse_positive_int(salle_id_brut)
        if salle_id is None:
            errors.append("Le filtre de salle est invalide.")
    if statut and statut not in STATUTS_RESERVATION:
        errors.append("Le filtre de statut est invalide.")

    if errors:
        raise ValidationError(errors)
    return {
        "date": date_filtre or None,
        "salle_id": salle_id,
        "statut": statut or None,
    }
