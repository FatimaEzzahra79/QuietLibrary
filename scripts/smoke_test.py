"""Vérification de bout en bout d'un site QuietLibrary déployé.

Exemple :
    python scripts/smoke_test.py --base-url https://quietlibrary.pythonanywhere.com

Le script contrôle les pages publiques, les en-têtes de sécurité, la sonde de
santé, la connexion étudiante, la page de changement de mot de passe, la
connexion administrateur et le téléchargement d'une sauvegarde. Il ne modifie
aucune donnée (pas de réservation, pas de changement de mot de passe).
"""

from __future__ import annotations

import argparse
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

FOOTER_CREDIT = "Created by Fatima Ezzahra HIBAT ALLAH"


@dataclass
class Response:
    status: int
    body: str
    headers: object
    url: str
    raw: bytes


class Client:
    def __init__(self, base_url: str, timeout: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.cookies = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cookies)
        )

    def request(
        self,
        method: str,
        path: str,
        data: dict[str, str] | None = None,
    ) -> Response:
        url = self.base_url + path
        encoded = urllib.parse.urlencode(data).encode("utf-8") if data else None
        request = urllib.request.Request(
            url,
            data=encoded,
            method=method,
            headers={"User-Agent": "QuietLibrarySmokeTest/1.0"},
        )
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                raw = response.read()
                return Response(
                    response.status,
                    raw.decode("utf-8", errors="replace"),
                    response.headers,
                    response.geturl(),
                    raw,
                )
        except urllib.error.HTTPError as error:
            raw = error.read()
            return Response(
                error.code,
                raw.decode("utf-8", errors="replace"),
                error.headers,
                error.geturl(),
                raw,
            )

    def get(self, path: str) -> Response:
        return self.request("GET", path)

    def post(self, path: str, data: dict[str, str]) -> Response:
        return self.request("POST", path, data)


def csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    if not match:
        raise RuntimeError("Jeton CSRF introuvable dans la page.")
    return match.group(1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Smoke test HTTP de QuietLibrary."
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:5000",
        help="URL de base du site.",
    )
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument(
        "--student-email", default="etudiant@quietlibrary.fr"
    )
    parser.add_argument("--student-password", default="Etudiant123!")
    parser.add_argument("--admin-email", default="admin@quietlibrary.fr")
    parser.add_argument("--admin-password", default="Admin123!")
    args = parser.parse_args(argv)

    client = Client(args.base_url, args.timeout)
    failures: list[str] = []
    checks = 0

    def check(name: str, condition: bool, detail: str = "") -> None:
        nonlocal checks
        checks += 1
        if condition:
            print(f"[OK] {name}")
        else:
            failures.append(name)
            print(f"[ECHEC] {name}" + (f" — {detail}" if detail else ""))

    # 1. Pages publiques et en-têtes.
    public_pages = ["/", "/salles", "/connexion", "/inscription"]
    for path in public_pages:
        response = client.get(path)
        check(f"GET {path} -> 200", response.status == 200, str(response.status))
        html = response.body
        check(f"{path} : pied de page", FOOTER_CREDIT in html)
        check(f"{path} : nom Amira absent", "Amira" not in html)
        check(
            f"{path} : aucune ressource CDN",
            "cdn.jsdelivr.net" not in html
            and "fonts.googleapis.com" not in html
            and "fonts.gstatic.com" not in html,
        )
        check(
            f"{path} : CSP présente",
            "default-src 'self'" in (response.headers.get("Content-Security-Policy") or ""),
        )
        check(
            f"{path} : X-Content-Type-Options",
            response.headers.get("X-Content-Type-Options") == "nosniff",
        )

    # 2. Sonde de santé.
    health = client.get("/healthz")
    check("GET /healthz -> 200", health.status == 200, str(health.status))
    try:
        payload = json.loads(health.body)
    except ValueError:
        payload = {}
    check(
        "/healthz : statut ok",
        payload == {"status": "ok", "database": "ok"},
        health.body[:120],
    )

    # 3. Page 404 personnalisée.
    not_found = client.get("/page-introuvable-smoke")
    check("Page 404 -> 404", not_found.status == 404, str(not_found.status))
    check("Page 404 : pied de page", FOOTER_CREDIT in not_found.body)

    # 4. Connexion étudiante.
    login_page = client.get("/connexion")
    token = csrf_token(login_page.body)
    student_login = client.post(
        "/connexion",
        {
            "csrf_token": token,
            "email": args.student_email,
            "mot_de_passe": args.student_password,
        },
    )
    check(
        "Connexion étudiante -> tableau de bord",
        student_login.status == 200
        and "Bonjour" in student_login.body
        and "Tableau de bord" in student_login.body,
        str(student_login.status),
    )
    account_page = client.get("/compte/mot-de-passe")
    check(
        "Page changement de mot de passe accessible",
        account_page.status == 200
        and "Changer mon mot de passe" in account_page.body,
        str(account_page.status),
    )
    forbidden = client.get("/admin")
    check("Étudiant interdit sur /admin -> 403", forbidden.status == 403, str(forbidden.status))
    logout_token = csrf_token(student_login.body)
    client.post("/deconnexion", {"csrf_token": logout_token})

    # 5. Connexion administrateur.
    login_page = client.get("/connexion")
    token = csrf_token(login_page.body)
    admin_login = client.post(
        "/connexion",
        {
            "csrf_token": token,
            "email": args.admin_email,
            "mot_de_passe": args.admin_password,
        },
    )
    check(
        "Connexion administrateur -> tableau de bord",
        admin_login.status == 200 and "Vue d'ensemble" in admin_login.body,
        str(admin_login.status),
    )
    students_page = client.get("/admin/etudiants")
    check(
        "Page étudiants accessible",
        students_page.status == 200 and "Étudiants inscrits" in students_page.body,
        str(students_page.status),
    )
    backup = client.get("/admin/sauvegarde")
    check(
        "Téléchargement de sauvegarde",
        backup.status == 200 and backup.raw.startswith(b"SQLite format 3\x00"),
        str(backup.status),
    )
    admin_token = csrf_token(admin_login.body)
    client.post("/deconnexion", {"csrf_token": admin_token})

    print(f"\nRésultat : {checks - len(failures)}/{checks} contrôles réussis.")
    if failures:
        print("Échecs : " + ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
