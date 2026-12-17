"""Test de charge simple, sans dépendance externe.

Exemple contre un serveur local :
    python scripts/load_test.py --url http://127.0.0.1:5000/ --requests 200 --concurrency 10

Exemple contre le site en ligne :
    python scripts/load_test.py --url https://quietlibrary.pythonanywhere.com/ --requests 100 --concurrency 5
"""

from __future__ import annotations

import argparse
import statistics
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def percentile(values: list[float], ratio: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = int(round((ratio / 100.0) * (len(ordered) - 1)))
    index = max(0, min(len(ordered) - 1, index))
    return ordered[index]


def fetch(url: str, timeout: float) -> tuple[int | str, float]:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "QuietLibraryLoadTest/1.0"},
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response.read()
            status: int | str = response.status
    except urllib.error.HTTPError as error:
        error.read()
        status = error.code
    except Exception as error:  # pragma: no cover - réseau
        status = type(error).__name__
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return status, elapsed_ms


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Test de charge HTTP simple pour QuietLibrary."
    )
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:5000/",
        help="URL à interroger.",
    )
    parser.add_argument(
        "--requests",
        type=int,
        default=200,
        help="Nombre total de requêtes.",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=10,
        help="Nombre de requêtes simultanées.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Délai maximal par requête en secondes.",
    )
    args = parser.parse_args(argv)

    if args.requests <= 0 or args.concurrency <= 0:
        print("Les valeurs de --requests et --concurrency doivent être positives.", file=sys.stderr)
        return 2

    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        results = list(
            executor.map(
                lambda _: fetch(args.url, args.timeout),
                range(args.requests),
            )
        )
    duration = time.perf_counter() - started

    latencies = [elapsed for _, elapsed in results]
    statuses: dict[int | str, int] = {}
    for status, _ in results:
        statuses[status] = statuses.get(status, 0) + 1

    succes = statuses.get(200, 0)
    print(f"URL              : {args.url}")
    print(f"Requêtes         : {args.requests} (concurrence {args.concurrency})")
    print(f"Durée totale     : {duration:.2f} s")
    print(f"Débit            : {args.requests / duration:.1f} req/s")
    print(f"Latence moyenne  : {statistics.mean(latencies):.1f} ms")
    print(f"Latence médiane  : {statistics.median(latencies):.1f} ms")
    print(f"Latence p95      : {percentile(latencies, 95):.1f} ms")
    print(f"Latence p99      : {percentile(latencies, 99):.1f} ms")
    print(f"Latence max      : {max(latencies):.1f} ms")
    print("Codes HTTP       : " + ", ".join(
        f"{status}={count}" for status, count in sorted(statuses.items(), key=lambda item: str(item[0]))
    ))
    print(f"Succès HTTP 200  : {succes}/{args.requests} ({succes / args.requests * 100:.1f} %)")
    return 0 if succes == args.requests else 1


if __name__ == "__main__":
    raise SystemExit(main())
