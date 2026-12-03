"""Build a history store from an existing trip manifest (SPEC-ING v1, DD-ING-11).

    python -m moto_copilot.history seed --trip-manifest M --gpx-dir D --store S [--reserved-hashes R]

`S` must exist and be empty, and must be a private folder that version control ignores. Only the
manifest's `pace` entries are opened, under their exact listed names in `D`; the other entries are
never opened, hashed or stat-ed, and their content hashes come only from `R`
({"format": "moto-reserved-hashes/1", "entries": [{"trip_id", "content_sha256"}]}, one entry for
each non-pace trip; any letter case), or stay unknown without `R`.

Only counts are printed: trips per role, trips with an unknown hash and the pace version. No file
name, path, hash or trip id. Exit code: 0 seeded, 2 refused (nothing written to `S`), 1 the store
could not be written.
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

from .ledger import StoreFormatError
from .store import SeedRefused, StoreBusy, StoreInconsistent, UpdateRefused, seed_store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m moto_copilot.history", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    seed = commands.add_parser("seed", help="build a new history store from a trip manifest")
    seed.add_argument("--trip-manifest", type=Path, required=True)
    seed.add_argument("--gpx-dir", type=Path, required=True)
    seed.add_argument("--store", type=Path, required=True, help="an existing, empty, private folder")
    seed.add_argument("--reserved-hashes", type=Path, help="content hashes of the non-pace entries")
    args = parser.parse_args(argv)

    try:
        store = seed_store(args.store, trip_manifest=args.trip_manifest, gpx_dir=args.gpx_dir,
                           reserved_hashes=args.reserved_hashes, now=dt.datetime.now(dt.timezone.utc))
        status = store.status()
        current = store.current()
    except (SeedRefused, UpdateRefused) as error:
        print(f"refused: {error.reason}")
        return 2
    except (StoreBusy, StoreInconsistent, StoreFormatError, OSError):
        print("failed: the history store could not be written")
        return 1
    version = current.header["pace_version"] if current is not None else "none"
    print(f"seeded | pace: {status.pace} | holdout: {status.holdout} | excluded: {status.excluded} | "
          f"unknown hash: {status.unknown_hash} | pace_version: {version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
