"""Sauvegarde cohérente de la base SQLite QuietLibrary.

Utilisation :
    python -m database.backup
    python -m database.backup --output C:\\sauvegardes --keep 30

La copie est réalisée avec l'API de sauvegarde de SQLite : elle reste cohérente
même si l'application est en train d'écrire (mode WAL inclus).
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from config import Config


def _unique_target(backup_dir: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = backup_dir / f"quietlibrary-{stamp}.db"
    counter = 1
    while target.exists():
        target = backup_dir / f"quietlibrary-{stamp}-{counter}.db"
        counter += 1
    return target


def prune_backups(backup_dir: str | Path, keep: int) -> list[Path]:
    """Supprime les sauvegardes les plus anciennes au-delà de ``keep``."""
    if keep <= 0:
        return []
    directory = Path(backup_dir)
    backups = sorted(
        directory.glob("quietlibrary-*.db"),
        key=lambda path: (path.stat().st_mtime_ns, path.name),
        reverse=True,
    )
    removed: list[Path] = []
    for old_backup in backups[keep:]:
        old_backup.unlink(missing_ok=True)
        removed.append(old_backup)
    return removed


def create_backup(
    database_path: str | Path,
    backup_dir: str | Path | None = None,
    *,
    keep: int = 14,
) -> Path:
    """Crée une sauvegarde vérifiée de la base et applique la rétention."""
    source = Path(database_path)
    if not source.is_file():
        raise FileNotFoundError(f"Base de données introuvable : {source}")

    destination_dir = (
        Path(backup_dir) if backup_dir is not None else source.parent / "backups"
    )
    destination_dir.mkdir(parents=True, exist_ok=True)
    target = _unique_target(destination_dir)

    source_connection = sqlite3.connect(str(source))
    target_connection = sqlite3.connect(str(target))
    try:
        source_connection.backup(target_connection)
    finally:
        target_connection.close()
        source_connection.close()

    check_connection = sqlite3.connect(str(target))
    try:
        result = check_connection.execute("PRAGMA integrity_check").fetchone()
    finally:
        check_connection.close()
    if not result or result[0] != "ok":
        target.unlink(missing_ok=True)
        raise RuntimeError("La sauvegarde créée est corrompue.")

    prune_backups(destination_dir, keep)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Crée une sauvegarde cohérente de la base QuietLibrary."
    )
    parser.add_argument(
        "--database",
        default=Config.DATABASE,
        help="Chemin de la base SQLite à sauvegarder.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Dossier de destination (par défaut : backups/ à côté de la base).",
    )
    parser.add_argument(
        "--keep",
        type=int,
        default=14,
        help="Nombre de sauvegardes à conserver (0 = illimité).",
    )
    args = parser.parse_args(argv)

    try:
        target = create_backup(args.database, args.output, keep=args.keep)
    except Exception as error:  # pragma: no cover - message CLI
        print(f"Erreur : {error}", file=sys.stderr)
        return 1

    print(f"Sauvegarde créée : {target}")
    return 0


if __name__ == "__main__":  # pragma: no cover - point d'entrée CLI
    raise SystemExit(main())
