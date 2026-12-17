"""Contrôle d'accessibilité de base, sans dépendance externe.

Exemple :
    python scripts/accessibility_check.py --base-url http://127.0.0.1:5000
    python scripts/accessibility_check.py --base-url https://quietlibrary.pythonanywhere.com

Le script vérifie : langue du document, titre, lien d'évitement, labels des
champs, noms accessibles des boutons, attribut alt des images et identifiants
HTML uniques. Ce n'est pas un audit RGAA/WCAG complet.
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from html.parser import HTMLParser

PATHS = ["/", "/salles", "/connexion", "/inscription"]


class AccessibilityParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang: str | None = None
        self.title_parts: list[str] = []
        self._in_title = False
        self.ids: list[str] = []
        self.labels_for: set[str] = set()
        self.controls: list[dict[str, str | None]] = []
        self.buttons: list[dict[str, str | None]] = []
        self._button_stack: list[dict[str, str | None]] = []
        self.images: list[str | None] = []
        self.has_skip_link = False

    def handle_starttag(self, tag: str, attrs) -> None:
        attributes = dict(attrs)
        if tag == "html":
            self.lang = attributes.get("lang")
        if tag == "title":
            self._in_title = True
        if attributes.get("id"):
            self.ids.append(attributes["id"])
        if tag == "label" and attributes.get("for"):
            self.labels_for.add(attributes["for"])
        if tag in {"input", "select", "textarea"}:
            input_type = (attributes.get("type") or "").lower()
            if tag == "input" and input_type in {
                "hidden",
                "submit",
                "button",
                "reset",
                "image",
            }:
                return
            self.controls.append(
                {
                    "tag": tag,
                    "id": attributes.get("id"),
                    "aria-label": attributes.get("aria-label"),
                    "type": input_type,
                }
            )
        if tag == "button":
            self._button_stack.append(
                {"aria-label": attributes.get("aria-label"), "text": ""}
            )
        if tag == "img":
            self.images.append(attributes.get("alt"))
        if tag == "a" and "skip-link" in (attributes.get("class") or "").split():
            self.has_skip_link = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag == "button" and self._button_stack:
            self.buttons.append(self._button_stack.pop())

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._button_stack:
            self._button_stack[-1]["text"] += data


def audit_html(html: str) -> list[str]:
    parser = AccessibilityParser()
    parser.feed(html)
    issues: list[str] = []

    if parser.lang != "fr":
        issues.append("langue du document absente ou différente de « fr »")
    if not "".join(parser.title_parts).strip():
        issues.append("balise <title> vide ou absente")
    if not parser.has_skip_link:
        issues.append("lien d'évitement vers le contenu principal absent")

    doublons = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    if doublons:
        issues.append(f"identifiants HTML dupliqués : {', '.join(doublons)}")

    for control in parser.controls:
        identifiant = control.get("id")
        if control.get("aria-label"):
            continue
        if not identifiant or identifiant not in parser.labels_for:
            issues.append(
                f"champ {control.get('tag')} sans label associé "
                f"(id={identifiant!r})"
            )

    for image_alt in parser.images:
        if image_alt is None:
            issues.append("image sans attribut alt")

    for button in parser.buttons:
        if not (button.get("aria-label") or str(button.get("text") or "").strip()):
            issues.append("bouton sans nom accessible (texte ou aria-label)")

    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Contrôle d'accessibilité de base des pages QuietLibrary."
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:5000",
        help="URL de base du site à contrôler.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Délai maximal par requête en secondes.",
    )
    args = parser.parse_args(argv)
    base_url = args.base_url.rstrip("/")

    total_issues = 0
    for path in PATHS:
        url = base_url + path
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "QuietLibraryAccessibilityCheck/1.0"}
            )
            with urllib.request.urlopen(request, timeout=args.timeout) as response:
                html = response.read().decode("utf-8", errors="replace")
        except Exception as error:  # pragma: no cover - réseau
            print(f"[ERREUR] {path} : {error}")
            total_issues += 1
            continue

        issues = audit_html(html)
        if issues:
            total_issues += len(issues)
            print(f"[ATTENTION] {path} : {len(issues)} point(s)")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"[OK] {path} : aucun problème détecté")

    print(
        f"\nRésultat : {'OK' if total_issues == 0 else str(total_issues) + ' problème(s)'} "
        f"sur {len(PATHS)} page(s)."
    )
    return 0 if total_issues == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
