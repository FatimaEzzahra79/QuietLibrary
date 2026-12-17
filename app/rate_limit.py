"""Limitation en mémoire des tentatives de connexion.

Le compteur est propre au processus : il protège efficacement une instance
unique (PythonAnywhere, Waitress, Gunicorn avec un seul worker) contre les
tentatives de force brute. Pour plusieurs processus, remplacer le stockage
par une table SQLite ou Redis.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Callable

from flask import current_app


@dataclass
class _Bucket:
    failures: int = 0
    window_started: float = 0.0
    locked_until: float = 0.0


class LoginRateLimiter:
    """Compteur de tentatives avec verrouillage temporaire."""

    def __init__(
        self,
        *,
        max_attempts: int = 5,
        max_attempts_per_ip: int = 20,
        window_seconds: int = 15 * 60,
        lockout_seconds: int = 15 * 60,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_attempts = max(0, int(max_attempts))
        self.max_attempts_per_ip = max(0, int(max_attempts_per_ip))
        self.window_seconds = max(1, int(window_seconds))
        self.lockout_seconds = max(1, int(lockout_seconds))
        self._clock = clock
        self._lock = threading.Lock()
        self._buckets: dict[str, _Bucket] = {}

    @property
    def enabled(self) -> bool:
        return self.max_attempts > 0 or self.max_attempts_per_ip > 0

    @staticmethod
    def _account_key(ip: str, email: str) -> str:
        return f"account:{ip}|{email.strip().lower()}"

    @staticmethod
    def _ip_key(ip: str) -> str:
        return f"ip:{ip}"

    def _prune(self, now: float) -> None:
        expired = [
            key
            for key, bucket in self._buckets.items()
            if bucket.locked_until <= now
            and now - bucket.window_started > self.window_seconds
        ]
        for key in expired:
            self._buckets.pop(key, None)

    def _retry_after(self, key: str, now: float) -> int:
        bucket = self._buckets.get(key)
        if bucket is None or bucket.locked_until <= now:
            return 0
        return max(1, int(bucket.locked_until - now + 0.999))

    def retry_after(self, ip: str, email: str) -> int:
        """Retourne le nombre de secondes à attendre avant de réessayer."""
        if not self.enabled:
            return 0
        now = self._clock()
        with self._lock:
            self._prune(now)
            return max(
                self._retry_after(self._account_key(ip, email), now),
                self._retry_after(self._ip_key(ip), now),
            )

    def register_failure(self, ip: str, email: str) -> int:
        """Enregistre un échec et retourne le délai d'attente (0 si libre)."""
        if not self.enabled:
            return 0
        now = self._clock()
        with self._lock:
            self._prune(now)
            account_key = self._account_key(ip, email)
            ip_key = self._ip_key(ip)
            self._increment(account_key, now, self.max_attempts)
            self._increment(ip_key, now, self.max_attempts_per_ip)
            return max(
                self._retry_after(account_key, now),
                self._retry_after(ip_key, now),
            )

    def _increment(self, key: str, now: float, limit: int) -> None:
        if limit <= 0:
            return
        bucket = self._buckets.get(key)
        if (
            bucket is None
            or now - bucket.window_started > self.window_seconds
            or (bucket.locked_until and bucket.locked_until <= now)
        ):
            # Fenêtre expirée ou verrouillage terminé : on repart de zéro.
            bucket = _Bucket(window_started=now)
            self._buckets[key] = bucket
        bucket.failures += 1
        if bucket.failures >= limit:
            bucket.locked_until = now + self.lockout_seconds

    def reset(self, ip: str, email: str) -> None:
        """Efface le compteur après une connexion réussie."""
        if not self.enabled:
            return
        with self._lock:
            self._buckets.pop(self._account_key(ip, email), None)
            self._buckets.pop(self._ip_key(ip), None)

    def clear(self) -> None:
        with self._lock:
            self._buckets.clear()


def get_login_rate_limiter() -> LoginRateLimiter:
    """Retourne le limiteur attaché à l'application Flask courante."""
    limiter = current_app.extensions.get("login_rate_limiter")
    if limiter is None:
        limiter = LoginRateLimiter()
        current_app.extensions["login_rate_limiter"] = limiter
    return limiter
