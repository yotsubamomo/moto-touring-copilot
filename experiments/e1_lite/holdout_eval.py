"""E1 Lite holdout evaluation (SPEC-E1 E1-6, Issue #22): the isolated script that reads the holdout
trips once, after the freeze, and writes the holdout archive once.

    PYTHONPATH=src python experiments/e1_lite/holdout_eval.py \
        --manifest <FM-YYYYMMDD-NN.json> --frozen-dir <folder of the two frozen tables> \
        --gpx-dir <GPX folder> --trip-manifest <trip manifest> \
        (--landmarks <landmarks.json> | --no-landmarks) --archive-dir <existing folder outside git>

This is the only program of E1 that opens a holdout GPX file (SPEC-E1 IS-1). Running it on real data
is the unsealing of the holdout trips: that is the acceptor's decision (OC-1 §4.2, RB-7(2); IS-7),
and it may not run on real data before the E2 part of the archive is defined (IS-6, SPEC-E1 G-13).
The script does not judge any authorization itself.

What it does (SPEC-E1 IS-1 to IS-7; CL-E1-1, CL-E1-4, CL-E1-6, CL-E1-7, CL-E1-15, CL-E1-16, CL-E1-18 to
CL-E1-23; R-22-1 to R-22-20; R2-22-01):
1. Before any GPX file is opened, every check of IS-2, and any failure refuses with no GPX opened:
   - the archive folder exists, is not where the frozen files are (the frozen-table folder, the
     manifest's folder, `experiments/freeze/`), and none of four names exists in it: the archive
     `e1-holdout-archive.json`, the opened record `e1-holdout-opened.json` and their staging names
     `e1-holdout-archive.json.partial`, `e1-holdout-opened.json.partial` (CL-E1-19, CL-E1-22). The script
     never clears any of them. That the archive folder is outside version control is the caller's
     guarantee; the script does not ask git (CL-E1-21);
   - FM-8 items 1 to 5, only through the E1-2 functions (`read_manifest`, `verify_freeze`; R-22-6).
     The research pace table header and the public derived rows used here are the ones
     `verify_freeze` returns (R-22-4), so CL-E1-6 applies to them (R-22-5);
   - the landmark file against the manifest with `verify_landmarks_file` (R-22-2): with
     `landmarks: null` only an explicit "no landmark file" is accepted; otherwise the file's raw
     bytes (rule B) must have the recorded SHA-256. The same bytes, hashed again, are parsed with the
     E1-2 strict JSON parser (R-22-5) and must have the shape of CL-E1-18; no `name` or `source` may
     hold a code point U+D800 to U+DFFF, which no UTF-8 text can carry (CL-E1-23), whether or not the
     landmark would be used by any segment;
   - `IngestParams().ingest_version` equals both `ingest_version` values of the manifest;
   - the trip manifest (strict JSON, R-22-5): no holdout trip is in the research pace table's
     `trip_ids`; every trip of `trip_ids` is a `pace` entry; the holdout entries' count and FM-5
     hash equal the manifest's `holdout` section;
   - the research pace table's `trip_ids` is not empty (R-22-7, CL-E1-16 item 3);
   - IS-3 for every entry that will be opened (the holdout trips and the research pace table's pace
     trips): its name is exactly an entry of the GPX folder listing, no entry left unopened names the
     same file (by `ingest`'s name key or the 8.3 short name), and by its own metadata it is a
     regular file, not a link or other reparse point, with one hard link (the CL-B1-11 checks,
     with `ingest`'s own functions). Entries that are not opened (the excluded trip, other roles,
     pace entries outside the research table) are never opened or stat-ed: their `source_file` is
     only compared as text.
2. Then it opens the research pace table's pace trips (reference tracks for AP-8 only).
3. Before it first tries to open a holdout GPX file, it publishes the opened record
   `e1-holdout-opened.json` once into the archive folder (CL-E1-19): `format`
   (`e1-holdout-opened/1`), `manifest_id`, `manifest_sha256`, `holdout` (`count`, `list_sha256`),
   `created_at` and `data_origin`; no trip id, coordinate, file name, path or trip time. If it cannot
   be published, or its staging name cannot be removed, no holdout GPX file is opened. This
   publication is also the check that the archive folder supports hard links (CL-E1-22).
4. Then it opens the holdout trips. For each it builds the private derived segment rows with the
   frozen `IngestParams()` (`trip_role = holdout`) and checks them against contract 1 (private,
   public and the pair); computes the overlap and familiarity against the pace trips (AP-8,
   CL-E1-15; E1-5 `geometry.overlap`); and, with a landmark file, the landmark passes and segments
   (RE-2, RE-3) and each segment's sub-track points and RE-6 rows (E1-5). Everything is computed in
   memory first.
5. It publishes the archive `e1-holdout-archive.json` once into the archive folder, and prints the
   holdout trip count, the reference trip count and the archive's SHA-256 (rule B, read back from the
   published file). Nothing else is printed on standard output: no trip id, coordinate, date-time,
   file name or path. A refusal names its rule on standard error, never a value.

Publication (CL-E1-22), the same for both files: the content is serialized (sorted keys, no NaN or
infinity, one final LF, no CR) and encoded as UTF-8 inside the same guard as the steps below, so a
content that cannot be serialized or encoded fails with the stage of that publication point
(R2-22-01); the bytes are written to `<final name>.partial`, created with "xb"; write, flush, `os.fsync` and
close must all succeed; then `os.link` creates the final name, which must not exist yet (never
`os.rename`, `os.replace`, a move or a copy); then the staging name is removed with `os.unlink`; then
the final name is read back and its rule-B SHA-256 must equal that of the bytes written. Only the
script's own staging names of this run are ever removed. A final name is never deleted, moved,
renamed, truncated, overwritten or opened for writing. When only the archive's staging name could
not be removed, the run succeeds (the final archive is complete and verified) and standard error has
one fixed warning line.

Every failure belongs to one of three stages (CL-E1-19), given by `HoldoutRefused.stage` and written
on standard error with what is in the archive folder: `before_gpx` (no GPX file was opened),
`pace_only` (pace GPX files were opened, no holdout GPX file was opened; the holdout trips are still
sealed), `holdout_opened` (from the first attempt to open a holdout GPX file on: the opened record
stays in the archive folder, and the message says whether an archive was written, whether a name
this run did not write was found, or whether a staging file may remain). A failure of any other
kind inside `evaluate` is reported with the stage reached at that moment, never as a bare exception.
The script never retries, and never deletes, moves or rewrites the opened record or the archive. What may happen after a failure, and any second reading of the holdout
trips, is the acceptor's decision (decision-20261119-issue22-qda §2.4), not this script's.

It builds or changes no pace table. The module itself neither imports nor calls `create_pace_table`,
`build_pace_table`, `loo_folds` or `margin_from_residuals`, and does not import `moto_copilot.pace`
or E1-4's `metrics` directly (IS-4, CL-E1-20). `geometry` imports `metrics`, which imports those
`pace` functions for its own use; no run calls them. It writes nothing into the frozen files' folders.

The archive (`format: e1-holdout-archive/1`) holds the IS-5 fields: `manifest_id` (from the verified
manifest), `manifest_sha256` (the manifest file's own SHA-256, rule T; R-22-1), `ingest_version`,
`holdout` (`count`, `list_sha256`), `created_at` (+08:00, the same as the opened record's),
`data_origin` (from the manifest) and the IS-4 content: `derived_segments` (the holdout trips' private
rows) and `trips` (per holdout trip, sorted by trip id: `overlap` and `segments`). `title` says
"SYNTHETIC — not an E1 Lite result" when `data_origin` is `synthetic` (DD-E1-6, AP-12). The archive
is private (it holds trip ids, start times and track points) and stays out of version control; later
reports read only the archive and check its SHA-256 (rule B) and the manifest hash it records. The
landmark `source` texts are not copied into the archive (CL-E1-18).

Known limits: the 100 m, 50 m, 3 samples, 50 %, 300 m, 2 km and 15 km of AP-8, RE-2 and RE-3 are
heuristic thresholds set before any result, not validated; familiarity is a descriptive split. Any
number this script produces from synthetic inputs is not an E1 Lite result.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import geometry  # E1-5: experiments/e1_lite/geometry.py, imported as a sibling module (no package)
from moto_copilot.contracts import schemas as S
from moto_copilot.contracts import validate_derived_segments, validate_public_private_pair
from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams, read_gpx, to_public
from moto_copilot.ingest import build_rows
from moto_copilot.ingest.__main__ import pace_link_problem, pace_name_problem, source_key

REPO_ROOT = Path(__file__).resolve().parents[2]
FREEZE_DIRECTORY = "experiments/freeze"
ARCHIVE_FORMAT = "e1-holdout-archive/1"
ARCHIVE_FILE = "e1-holdout-archive.json"
OPENED_FORMAT = "e1-holdout-opened/1"                          # CL-E1-19
OPENED_FILE = "e1-holdout-opened.json"
PARTIAL_SUFFIX = ".partial"                                    # CL-E1-22: the staging names
BEFORE_GPX, PACE_ONLY, HOLDOUT_OPENED = "before_gpx", "pace_only", "holdout_opened"  # CL-E1-19 item 3
SYNTHETIC_TITLE = "SYNTHETIC \N{EM DASH} not an E1 Lite result"   # AP-12, DD-E1-6
REAL_TITLE = "E1 Lite holdout archive"
PACE = "pace"
HOLDOUT = "holdout"
TAIPEI = dt.timezone(dt.timedelta(hours=8))
LANDMARKS_KEY = "landmarks"                                    # CL-E1-18 item 2
LANDMARK_KEYS = ("name", "lat", "lon", "source")               # CL-E1-18 item 2 (RE-1: name, latitude, longitude, source)
_TRIP_ID_PATTERN = S.DERIVED_SEGMENT_PUBLIC["properties"]["trip_id"]["pattern"]
_ROUTE_ID_PATTERN = S.ROUTE_ID_PATTERN


def _now() -> dt.datetime:
    """The clock, read once per run for created_at."""
    return dt.datetime.now(TAIPEI)


class HoldoutRefused(Exception):
    """The evaluation was refused or failed. `reason` names the rule; the message never carries a trip
    id, a coordinate, a date-time, a file name, a path or an input value.

    `stage` (CL-E1-19 item 3) is `before_gpx` (no GPX file was opened), `pace_only` (pace GPX files
    were opened, no holdout GPX file was opened), or `holdout_opened` (a holdout GPX file was opened,
    or its opening was attempted; the opened record stays). `opened` is True for the two later
    stages. `notes` are fixed phrases that say what is in the archive folder (CL-E1-22 §3.3), shown
    by `stage_text`."""

    def __init__(self, reason: str, message: str, *, stage: str = BEFORE_GPX, notes: tuple[str, ...] = ()):
        if stage not in (BEFORE_GPX, PACE_ONLY, HOLDOUT_OPENED):
            raise ValueError("unknown failure stage")
        super().__init__(f"holdout evaluation refused ({reason}): {message}")
        self.reason = reason
        self.stage = stage
        self.opened = stage != BEFORE_GPX
        self.notes = tuple(notes)


# Fixed phrases of standard error (CL-E1-19 item 3, CL-E1-22 §3.3). None names a file or a path.
NO_ARCHIVE = "no archive was written"
ARCHIVE_STAGING_LEFT = "a partial staging file of the archive may remain in the archive folder"
ARCHIVE_NAME_EXISTS = "an archive name exists that this run did not write, and it was not changed"
ARCHIVE_MISMATCH = "the archive was written but does not verify, and it was not changed"
NO_OPENED_RECORD = "no opened record was written"
OPENED_STAGING_LEFT = "the opened record's staging file may remain in the archive folder"
OPENED_NAME_EXISTS = "an opened record exists that this run did not write, and it was not changed"
OPENED_MISMATCH = "the opened record was written but does not verify, and it was not changed"
OPENED_STAGING_NOT_REMOVED = "the opened record was written, but its staging name was not removed"
OPENED_STAYS = "the opened record stays in the archive folder"
ARCHIVE_STAGING_WARNING = "warning: the archive's staging name was not removed"
STAGE_PREFIX = {
    BEFORE_GPX: ("refused", ("no GPX file was opened",)),
    PACE_ONLY: ("refused after opening pace GPX files only", ("no holdout GPX file was opened",)),
    HOLDOUT_OPENED: ("failed after opening holdout GPX files", ()),
}


def stage_text(error: HoldoutRefused) -> str:
    """The standard-error lead of a failure: the stage and what is in the archive folder."""
    prefix, base = STAGE_PREFIX[error.stage]
    notes = list(base) + list(error.notes) + ([OPENED_STAYS] if error.stage == HOLDOUT_OPENED else [])
    return f"{prefix} ({'; '.join(notes)})"


@dataclass(frozen=True)
class HoldoutResult:
    holdout_trips: int
    reference_trips: int
    archive_sha256: str  # rule B of the written archive (LF only, so rule T gives the same value)
    archive: dict
    archive_staging_left: bool = False  # CL-E1-22 §3.3 item 4: published and verified, staging name kept


@dataclass(frozen=True)
class _Entry:
    trip_id: str
    source_file: str
    trip_role: str
    route_id: str | None


# --- helpers --------------------------------------------------------------------------------
def _norm(path: Path) -> str:
    return os.path.normcase(str(path.resolve()))


def _inside(path: Path, directory: Path) -> bool:
    """True when `path` is `directory` or below it (resolved, case as the system compares it)."""
    child, parent = _norm(path), _norm(directory)
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:  # different drives
        return False


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _strict_json(data: bytes, what: str):
    try:
        return fm.parse_strict_json(data)  # CL-E1-6, R-22-5
    except ValueError:
        raise HoldoutRefused("input_unreadable", f"the {what} is not strict UTF-8 JSON (duplicate key, "
                             f"non-finite number or not JSON)") from None


def _read_input(path: Path, what: str) -> bytes:
    if not path.is_file():
        raise HoldoutRefused("input_missing", f"the {what} does not exist or is not a regular file")
    try:
        return path.read_bytes()
    except OSError:
        raise HoldoutRefused("input_unreadable", f"the {what} cannot be read") from None


# --- IS-2: checks before any GPX file is opened -----------------------------------------------
def _check_archive_location(archive_dir: Path, frozen_dir: Path, manifest_path: Path,
                            repo_root: Path) -> tuple[Path, Path]:
    """IS-4, IS-5, CL-E1-19, CL-E1-22: the archive and the opened record go into an existing folder
    given by the caller, never where the frozen files are, and only once: none of the two final names
    and the two staging names may exist yet. Nothing found here is cleared."""
    if not archive_dir.is_dir():
        raise HoldoutRefused("archive_directory", "the archive folder does not exist (it is never created here)")
    frozen_places = [frozen_dir, manifest_path.parent]
    frozen_places += [root.joinpath(*FREEZE_DIRECTORY.split("/")) for root in (repo_root, REPO_ROOT)]
    if any(_inside(archive_dir, place) for place in frozen_places):
        raise HoldoutRefused("archive_directory", "the archive folder is a folder of the frozen files or below one")
    archive_path, opened_path = archive_dir / ARCHIVE_FILE, archive_dir / OPENED_FILE
    if os.path.lexists(archive_path):
        raise HoldoutRefused("archive_exists", "the archive already exists; the holdout trips are read only once")
    if os.path.lexists(opened_path):  # CL-E1-19 item 2
        raise HoldoutRefused("holdout_already_opened", "the opened record exists: the holdout trips were opened "
                             "before, and they are read only once")
    if os.path.lexists(_staging(archive_path)):  # CL-E1-22 §3.4
        raise HoldoutRefused("archive_staging_exists", "a staging file of the archive exists: an earlier run "
                             "opened the holdout trips")
    if os.path.lexists(_staging(opened_path)):
        raise HoldoutRefused("opened_staging_exists", "a staging file of the opened record exists from an "
                             "earlier run")
    return archive_path, opened_path


def _verify_freeze(manifest_path: Path, frozen_dir: Path, repo_root: Path) -> tuple[fm.LoadedManifest, fm.VerifiedFreeze]:
    """FM-8 items 1 to 5 with the E1-2 functions only (R-22-4, R-22-6)."""
    try:
        loaded = fm.read_manifest(manifest_path)
        verified = fm.verify_freeze(loaded.manifest, frozen_dir, repo_root)
    except fm.FreezeVerificationError as error:  # the reason only: details may name trip ids
        raise HoldoutRefused("freeze_verification", f"the freeze does not verify ({error.reason})") from None
    return loaded, verified


def _has_surrogate(text: str) -> bool:
    """CL-E1-23: True when the string holds a code point U+D800 to U+DFFF (not a Unicode scalar value)."""
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def _landmarks(manifest: dict, landmarks_path: Path | None) -> list[dict] | None:
    """R-22-2 with `verify_landmarks_file`, then the landmark file's content (R-22-5). The bytes that
    are parsed are hashed again (rule B), so the parsed content is the verified one.

    CL-E1-18: the file is a JSON object with exactly the key `landmarks`, whose value is a non-empty
    list of objects with exactly `name` (a non-empty string, unique, case-sensitive), `lat`, `lon`
    (JSON numbers, not booleans, strings or null, finite, -90 <= lat <= 90 and -180 <= lon <= 180)
    and `source` (a non-empty string). The order of the list has no meaning. `source` is checked but
    not used or copied anywhere.

    CL-E1-23 (R-22-19): `name` and `source` hold Unicode scalar values only: a code point U+D800 to
    U+DFFF (such as an unpaired surrogate written as a JSON escape) makes the file not conforming,
    before any GPX file is opened, whether or not the landmark would be used. A paired escape is
    parsed into one scalar value and conforms. The test is on code points, not on any codec."""
    try:
        fm.verify_landmarks_file(manifest, landmarks_path)
    except fm.FreezeVerificationError as error:
        raise HoldoutRefused("landmarks", f"the landmark file does not match the manifest ({error.reason})") from None
    if landmarks_path is None:
        return None
    data = _read_input(landmarks_path, "landmark file")
    if fm.rule_b_sha256(data) != manifest["landmarks"]["sha256"]:
        raise HoldoutRefused("landmarks", "the landmark file changed after it was verified")
    parsed = _strict_json(data, "landmark file")
    if not isinstance(parsed, dict) or set(parsed) != {LANDMARKS_KEY} or not isinstance(parsed[LANDMARKS_KEY], list):
        raise HoldoutRefused("landmarks", "the landmark file is not an object with exactly the key landmarks "
                             "holding a list")
    if not parsed[LANDMARKS_KEY]:  # CL-E1-18 item 4: "no landmarks" is `landmarks: null` in the manifest
        raise HoldoutRefused("landmarks", "the landmark list is empty")
    names: set[str] = set()
    out = []
    for item in parsed[LANDMARKS_KEY]:
        if not (isinstance(item, dict) and set(item) == set(LANDMARK_KEYS)):
            raise HoldoutRefused("landmarks", "a landmark is not an object with exactly name, lat, lon and source")
        name, lat, lon, source = (item[key] for key in LANDMARK_KEYS)
        if not (isinstance(name, str) and name and isinstance(source, str) and source):
            raise HoldoutRefused("landmarks", "a landmark has no name or no source text")
        if _has_surrogate(name) or _has_surrogate(source):  # CL-E1-23
            raise HoldoutRefused("landmarks", "a landmark name or source holds a code point that UTF-8 cannot carry")
        if name in names:
            raise HoldoutRefused("landmarks", "two landmarks have the same name")
        names.add(name)
        if not (_is_number(lat) and _is_number(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise HoldoutRefused("landmarks", "a landmark position is not a finite latitude and longitude in range")
        out.append({"name": name, "lat": lat, "lon": lon})
    return out


def _check_ingest_version(manifest: dict) -> IngestParams:
    """IS-2: the frozen ingest_version is the one of the current `IngestParams()`."""
    params = IngestParams()
    recorded = {manifest["research_pace"]["ingest_version"], manifest["derived_segments"]["ingest_version"]}
    if recorded != {params.ingest_version}:
        raise HoldoutRefused("ingest_version", "IngestParams().ingest_version is not the manifest's ingest_version")
    return params


def _trip_entries(path: Path) -> list[_Entry]:
    """The trip manifest: an object with a list `trips`; each entry has non-empty `trip_id`,
    `source_file` and `trip_role` strings and an optional `route_id` (null or a string); no trip id
    twice. Parsed with the E1-2 strict JSON parser (R-22-5)."""
    parsed = _strict_json(_read_input(path, "trip manifest"), "trip manifest")
    trips = parsed.get("trips") if isinstance(parsed, dict) else None
    if not isinstance(trips, list):
        raise HoldoutRefused("trip_manifest", "the trip manifest is not an object with a list of trips")
    out, seen = [], set()
    for trip in trips:
        if not (isinstance(trip, dict) and all(isinstance(trip.get(k), str) and trip.get(k)
                                               for k in ("trip_id", "source_file", "trip_role"))):
            raise HoldoutRefused("trip_manifest", "a trip manifest entry has no trip_id, source_file or trip_role "
                                 "string")
        route_id = trip.get("route_id")
        if route_id is not None and not isinstance(route_id, str):
            raise HoldoutRefused("trip_manifest", "a trip manifest entry has a route_id that is not a string")
        if trip["trip_id"] in seen:
            raise HoldoutRefused("trip_manifest", "the trip manifest lists a trip more than once")
        seen.add(trip["trip_id"])
        out.append(_Entry(trip["trip_id"], trip["source_file"], trip["trip_role"], route_id))
    return out


def _check_roles(manifest: dict, reference_ids: list, entries: list[_Entry]) -> tuple[list[_Entry], list[_Entry]]:
    """IS-2 on the trip manifest; returns the reference (pace) entries in trip_ids order and the
    holdout entries sorted by trip id."""
    by_id = {e.trip_id: e for e in entries}
    holdout = sorted((e for e in entries if e.trip_role == HOLDOUT), key=lambda e: e.trip_id)
    if {e.trip_id for e in holdout} & set(reference_ids):
        raise HoldoutRefused("holdout_in_pace_table", "a holdout trip is in the research pace table's trip_ids")
    if not all(isinstance(t, str) and t in by_id and by_id[t].trip_role == PACE for t in reference_ids):
        raise HoldoutRefused("pace_trip_not_pace", "a trip of the research pace table is not a pace entry of the "
                             "trip manifest")
    try:
        list_sha256 = fm.holdout_list_sha256([e.trip_id for e in holdout])
    except ValueError:
        raise HoldoutRefused("holdout_list", "the holdout trip ids do not identify one list (FM-5)") from None
    if len(holdout) != manifest["holdout"]["count"]:
        raise HoldoutRefused("holdout_list", "the number of holdout entries differs from the manifest's count")
    if list_sha256 != manifest["holdout"]["list_sha256"]:
        raise HoldoutRefused("holdout_list", "the holdout list hash (FM-5) differs from the manifest's")
    for e in holdout:  # contract 1 values the rows will carry, checked before anything is opened
        if re.search(_TRIP_ID_PATTERN, e.trip_id) is None or \
                (e.route_id is not None and re.search(_ROUTE_ID_PATTERN, e.route_id) is None):
            raise HoldoutRefused("trip_manifest", "a holdout entry's trip_id or route_id does not fit contract 1")
    return [by_id[t] for t in reference_ids], holdout


def _check_entries(gpx_dir: Path, to_open: list[_Entry], entries: list[_Entry]) -> None:
    """IS-3, the CL-B1-11 checks, before any GPX file is opened. The GPX folder is listed for names
    only. Only the entries to open are asked for metadata; the others are compared as text."""
    try:
        listed = set(os.listdir(gpx_dir))
    except OSError:
        raise HoldoutRefused("gpx_entries", "the GPX folder cannot be listed") from None
    opened_ids = {e.trip_id for e in to_open}
    other_keys = {source_key(e.source_file) for e in entries if e.trip_id not in opened_ids}
    keys = [source_key(e.source_file) for e in to_open]
    if len(set(keys)) != len(keys):
        raise HoldoutRefused("gpx_entries", "two entries to open name the same file")
    if any(key in other_keys for key in keys):
        raise HoldoutRefused("gpx_entries", "an entry to open names the same file as an entry that is not opened")
    for e in to_open:
        why = pace_name_problem(gpx_dir, e.source_file, listed, other_keys)
        if why:
            raise HoldoutRefused("gpx_entries", f"an entry to open {why}")
    for e in to_open:
        why = pace_link_problem(gpx_dir, e.source_file)
        if why:
            raise HoldoutRefused("gpx_entries", f"an entry to open {why}")


# --- after the checks: open, compute in memory ------------------------------------------------
def _points(gpx_dir: Path, entry: _Entry) -> list:
    points, _without_time = read_gpx(gpx_dir / entry.source_file)
    return points


def _check_rows(private: list[dict], holdout_ids: set[str], ingest_version: str) -> None:
    """IS-4: the holdout rows pass contract 1 (private, public, pair) and are all holdout rows."""
    try:
        public = to_public(private)
        violations = validate_derived_segments(private, "private")
        violations += validate_derived_segments(public, "public")
        violations += validate_public_private_pair(public, private)
    except (TypeError, ValueError, KeyError, AttributeError, OverflowError, RecursionError):
        raise HoldoutRefused("contract_violation", "contract 1 could not be checked on the holdout rows",
                             stage=HOLDOUT_OPENED, notes=(NO_ARCHIVE,)) from None
    if violations:
        raise HoldoutRefused("contract_violation", f"the holdout rows break contract 1 ({len(violations)} "
                             f"violation(s))", stage=HOLDOUT_OPENED, notes=(NO_ARCHIVE,))
    if any(r.get("trip_role") != HOLDOUT or r.get("trip_id") not in holdout_ids
           or r.get("ingest_version") != ingest_version for r in private):
        raise HoldoutRefused("contract_violation", "a holdout row is not a holdout row of this run",
                             stage=HOLDOUT_OPENED, notes=(NO_ARCHIVE,))


def _segments(track, entry: _Entry, landmarks: list[dict] | None) -> list[dict]:
    """RE-2, RE-3 and RE-6 with E1-5: the landmark pair, the sub-track points and the rows."""
    if landmarks is None:
        return []
    out = []
    for segment in geometry.select_segments(geometry.landmark_passes(track, landmarks)):
        timing = geometry.segment_rows(track, segment, trip_id=entry.trip_id, trip_role=HOLDOUT,
                                       route_id=entry.route_id)
        sub = track.points[segment["start_index"]:segment["end_index"] + 1]
        out.append({**timing, "along_m": segment["along_m"],
                    "points": [{"lat": p.lat, "lon": p.lon, "time": p.time.astimezone(TAIPEI).isoformat()}
                               for p in sub]})
    return out


def _holdout_results(gpx_dir: Path, reference_tracks: list, holdout: list[_Entry], params: IngestParams,
                     landmarks: list[dict] | None) -> tuple[list[dict], list[dict]]:
    """Open the holdout trips; build their rows, familiarity and segments in memory."""
    rows: list[dict] = []
    trips: list[dict] = []
    for e in holdout:
        points = _points(gpx_dir, e)
        private, _report = build_rows(points, trip_id=e.trip_id, trip_role=HOLDOUT, route_id=e.route_id,
                                      params=params)
        rows += private
        track = geometry.trimmed_track(points, params)
        overlap = geometry.overlap(track, reference_tracks)
        if overlap["familiarity"] not in (geometry.FAMILIAR, geometry.UNFAMILIAR):  # CL-E1-16
            raise ValueError("a holdout trip has no familiarity")
        trips.append({"trip_id": e.trip_id, "overlap": overlap, "segments": _segments(track, e, landmarks)})
    return rows, trips


def _staging(final: Path) -> Path:
    """CL-E1-22: the staging name of a final name, in the same folder."""
    return final.with_name(final.name + PARTIAL_SUFFIX)


class _PublishError(Exception):
    """A publication failed. kind: `write` (the bytes contain a CR, or create, write, flush, fsync or
    close of the staging file failed), `link` (os.link failed, not because the final name exists), `final_exists`
    (the final name appeared and was not created by this run), `mismatch` (the final name was
    created, but its bytes read back do not have the hash written). staging_left: the staging name
    could not be removed."""

    def __init__(self, kind: str, staging_left: bool):
        super().__init__(kind)
        self.kind = kind
        self.staging_left = staging_left


def _remove_staging(staging: Path) -> bool:
    """Remove this run's own staging name; True when it is gone. Never called for a final name."""
    if not staging.name.endswith(PARTIAL_SUFFIX):
        raise ValueError("only a staging name is ever removed")
    try:
        os.unlink(staging)
    except OSError:
        return False
    return True


def _publish(final: Path, data: bytes) -> tuple[str, bool]:
    """CL-E1-22 §3.2: write `data` to the staging name ("xb"), flush, fsync and close; create the final
    name with os.link (it must not exist); remove the staging name; read the final name back and
    check its rule-B SHA-256. Returns (that SHA-256, whether the staging name was removed). Raises
    _PublishError; the final name is never changed by this function once it exists."""
    staging = _staging(final)
    if not isinstance(data, bytes) or b"\r" in data:
        raise _PublishError("write", staging_left=False)
    try:
        handle = staging.open("xb")  # "x": the staging name must not exist; nothing is overwritten
    except OSError:
        raise _PublishError("write", staging_left=False) from None  # not created by this run: not touched
    try:
        with handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError:
        raise _PublishError("write", staging_left=not _remove_staging(staging)) from None
    try:
        os.link(staging, final)  # creates the final name once; fails if it exists, never overwrites
    except FileExistsError:
        raise _PublishError("final_exists", staging_left=not _remove_staging(staging)) from None
    except OSError:
        raise _PublishError("link", staging_left=not _remove_staging(staging)) from None
    removed = _remove_staging(staging)
    try:
        digest = fm.rule_b_file_sha256(final)  # read back from the final name (R-22-1, CL-E1-1)
    except OSError:
        digest = None
    if digest != fm.rule_b_sha256(data):
        raise _PublishError("mismatch", staging_left=not removed)
    return digest, removed


# The errors a content can raise while it is serialized or encoded (json.dumps with allow_nan=False:
# ValueError for a non-finite number, TypeError for a value JSON cannot hold, RecursionError for a
# cycle or deep nesting; str.encode: UnicodeEncodeError, a ValueError). R2-22-01: they are caught at
# each publication point together with _PublishError.
CONTENT_ERRORS = (ValueError, TypeError, RecursionError, OverflowError)


def _encoded(obj: dict) -> bytes:
    """The bytes to publish: `_json_text` encoded as strict UTF-8. Raises one of CONTENT_ERRORS."""
    text = _json_text(obj)
    if "\r" in text:
        raise ValueError("the text contains a CR")
    return text.encode("utf-8")


def _json_text(obj: dict) -> str:
    """CL-E1-1, R-22-5: UTF-8 text, LF only, no NaN or infinity; sorted keys, so the same content
    gives the same bytes."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"


# --- the evaluation ---------------------------------------------------------------------------
_GENERIC_NOTES = {BEFORE_GPX: (), PACE_ONLY: (NO_OPENED_RECORD,), HOLDOUT_OPENED: (NO_ARCHIVE,)}


def evaluate(*, manifest_path, frozen_dir, gpx_dir, trip_manifest_path, landmarks_path, archive_dir,
             repo_root=REPO_ROOT, now: dt.datetime | None = None) -> HoldoutResult:
    """Run the holdout evaluation (see `_evaluate`). Any failure leaves as HoldoutRefused with its
    stage (CL-E1-19 item 3): an exception that no step turned into one is reported with the stage
    reached when it happened and the type name only (R2-22-01; FA ruling issue22-c1 §3.2 item 4)."""
    progress = [BEFORE_GPX]
    failed = None
    try:
        return _evaluate(progress, manifest_path=manifest_path, frozen_dir=frozen_dir, gpx_dir=gpx_dir,
                         trip_manifest_path=trip_manifest_path, landmarks_path=landmarks_path,
                         archive_dir=archive_dir, repo_root=repo_root, now=now)
    except HoldoutRefused:
        raise
    except Exception as error:  # the type only: a message or attribute may hold a path or a value
        failed = type(error).__name__
    # raised outside the except block, so the original exception is not kept as __context__
    raise HoldoutRefused("unexpected_failure", failed, stage=progress[0], notes=_GENERIC_NOTES[progress[0]])


def _evaluate(progress: list, *, manifest_path, frozen_dir, gpx_dir, trip_manifest_path, landmarks_path,
              archive_dir, repo_root, now) -> HoldoutResult:
    """Run the holdout evaluation; `progress[0]` is the stage reached (CL-E1-19 item 3). Every argument is required except `repo_root` (where the plan path
    and the FM-6 code are resolved) and `now` (the time recorded as created_at). Pass
    `landmarks_path=None` for an explicit "no landmark file".

    Raises HoldoutRefused with the stage of the failure (CL-E1-19): `before_gpx` when a check of
    IS-2 or IS-3 fails, `pace_only` when it failed after opening pace GPX files only (including the
    opened record that could not be written), `holdout_opened` from the first attempt to open a
    holdout GPX file on (no archive was written; the opened record stays)."""
    manifest_path, frozen_dir, gpx_dir = Path(manifest_path), Path(frozen_dir), Path(gpx_dir)
    trip_manifest_path, archive_dir, repo_root = Path(trip_manifest_path), Path(archive_dir), Path(repo_root)
    landmarks_path = None if landmarks_path is None else Path(landmarks_path)
    moment = now or _now()
    if moment.tzinfo is None:
        raise HoldoutRefused("invalid_argument", "the time must be timezone-aware")
    created_at = moment.astimezone(TAIPEI).replace(microsecond=0).isoformat()

    # --- IS-2 and IS-3: nothing is opened but the manifest, the frozen files, the plan, the code,
    # the landmark file and the trip manifest -------------------------------------------------
    archive_path, opened_path = _check_archive_location(archive_dir, frozen_dir, manifest_path, repo_root)
    loaded, verified = _verify_freeze(manifest_path, frozen_dir, repo_root)
    manifest = verified.manifest
    landmarks = _landmarks(manifest, landmarks_path)
    params = _check_ingest_version(manifest)
    reference_ids = verified.pace_header["trip_ids"]          # R-22-4: from verify_freeze only
    entries = _trip_entries(trip_manifest_path)
    references, holdout = _check_roles(manifest, reference_ids, entries)
    if not references:                                         # R-22-7, CL-E1-16 item 3
        raise HoldoutRefused("no_reference_trips", "the research pace table's trip_ids is empty, so the "
                             "holdout trips would have no reference trips (AP-8)")
    _check_entries(gpx_dir, references + holdout, entries)

    # --- IS-3: the reference trips (pace GPX files only) -----------------------------------------
    progress[0] = PACE_ONLY
    try:
        reference_tracks = [geometry.trimmed_track(_points(gpx_dir, e), params) for e in references]
    except Exception as error:  # the type only: a message may hold a path or a value
        raise HoldoutRefused("evaluation_failed", f"{type(error).__name__} while reading the pace GPX files",
                             stage=PACE_ONLY) from None

    # --- CL-E1-19: the opened record, once, before the first holdout GPX file -----------------------
    common = {
        "manifest_id": manifest["manifest_id"],
        "manifest_sha256": loaded.sha256,                     # R-22-1: rule T, from read_manifest
        "holdout": {"count": len(holdout), "list_sha256": manifest["holdout"]["list_sha256"]},
        "created_at": created_at,
        "data_origin": manifest["data_origin"],
    }
    failure = None
    try:
        _, opened_staging_removed = _publish(opened_path, _encoded({"format": OPENED_FORMAT, **common}))
    except (_PublishError, *CONTENT_ERRORS) as error:  # CL-E1-22 §3.3 item 1: no holdout GPX file is opened
        failure = (error.kind, error.staging_left) if isinstance(error, _PublishError) else ("write", False)
    if failure is not None:  # raised here, so no exception holding the content is kept as __context__
        kind, left = failure
        notes = {"final_exists": (OPENED_NAME_EXISTS,), "mismatch": (OPENED_MISMATCH,)}.get(
            kind, (NO_OPENED_RECORD,)) + ((OPENED_STAGING_LEFT,) if left else ())
        raise HoldoutRefused("opened_record_failed", "the opened record could not be published",
                             stage=PACE_ONLY, notes=notes)
    if not opened_staging_removed:  # CL-E1-22 §3.3 item 1: do not unseal while the folder misbehaves
        raise HoldoutRefused("opened_record_failed", "the opened record's staging name could not be removed",
                             stage=PACE_ONLY, notes=(OPENED_STAGING_NOT_REMOVED,))

    # --- IS-3, IS-4: the holdout trips, computed in memory -------------------------------------------
    progress[0] = HOLDOUT_OPENED  # from the first attempt to open a holdout GPX file on
    try:
        rows, trips = _holdout_results(gpx_dir, reference_tracks, holdout, params, landmarks)
    except Exception as error:  # the type only: a message may hold a path or a value
        raise HoldoutRefused("evaluation_failed", f"{type(error).__name__} after the holdout GPX files were "
                             f"opened", stage=HOLDOUT_OPENED, notes=(NO_ARCHIVE,)) from None
    _check_rows(rows, {e.trip_id for e in holdout}, params.ingest_version)

    # --- IS-5: the archive, once ---------------------------------------------------------------
    archive = {
        "format": ARCHIVE_FORMAT,
        "title": SYNTHETIC_TITLE if manifest["data_origin"] == "synthetic" else REAL_TITLE,
        **common,
        "ingest_version": params.ingest_version,
        "derived_segments": rows,
        "trips": trips,
    }
    failure = None
    try:
        archive_sha256, archive_staging_removed = _publish(archive_path, _encoded(archive))  # R-22-1, CL-E1-22
    except (_PublishError, *CONTENT_ERRORS) as error:  # CL-E1-22 §3.3 item 3; R2-22-01
        failure = (error.kind, error.staging_left) if isinstance(error, _PublishError) else ("write", False)
    if failure is not None:  # raised here, so no exception holding the content is kept as __context__
        kind, left = failure
        reason, note = {"final_exists": ("archive_name_exists", ARCHIVE_NAME_EXISTS),
                        "mismatch": ("archive_mismatch", ARCHIVE_MISMATCH)}.get(kind, ("write_failed", NO_ARCHIVE))
        raise HoldoutRefused(reason, "the archive could not be published", stage=HOLDOUT_OPENED,
                             notes=(note,) + ((ARCHIVE_STAGING_LEFT,) if left else ()))
    return HoldoutResult(len(holdout), len(references), archive_sha256, archive,
                         archive_staging_left=not archive_staging_removed)


# --- command line ---------------------------------------------------------------------------
PROG = "holdout_eval.py"  # fixed: argparse would otherwise derive it from sys.argv[0], which may hold a path
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "
_GROUP_REQUIRED_ERROR = "one of the arguments "


class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed (as `freeze.py`, R1-19-01): only the
    option name and the kind of problem, never a value, an unknown argument's text or a path."""

    def error(self, message: str):
        self.exit(2, f"refused (invalid_arguments): {_safe_argument_error(self, message)}\n")


def _known_options(parser: argparse.ArgumentParser) -> set[str]:
    return {option for action in parser._actions for option in action.option_strings}


def _safe_argument_error(parser: argparse.ArgumentParser, message: str) -> str:
    known = _known_options(parser)
    match = _ARGUMENT_ERROR.fullmatch(message)
    if match and all(name in known for name in match.group(1).split("/")):
        return f"argument {match.group(1)}: missing, invalid or conflicting value (value not shown)"
    if message.startswith(_REQUIRED_ERROR):
        names = message[len(_REQUIRED_ERROR):].split(", ")
        if all(name in known for name in names):
            return f"{_REQUIRED_ERROR}{', '.join(names)}"
    if message.startswith(_GROUP_REQUIRED_ERROR) and message.endswith(" is required"):
        names = message[len(_GROUP_REQUIRED_ERROR):-len(" is required")].split(" ")
        if all(name in known for name in names):
            return f"{_GROUP_REQUIRED_ERROR}{' '.join(names)} is required"
    return "unrecognized or extra arguments (not shown); see --help"


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="E1 Lite holdout evaluation (SPEC-E1 E1-6). Prints counts and "
                                             "SHA-256 only.")
    parser.add_argument("--manifest", type=Path, required=True, help="freeze manifest file")
    parser.add_argument("--frozen-dir", type=Path, required=True, help="folder of the two frozen tables")
    parser.add_argument("--gpx-dir", type=Path, required=True, help="GPX folder")
    parser.add_argument("--trip-manifest", type=Path, required=True, help="trip manifest")
    parser.add_argument("--archive-dir", type=Path, required=True,
                        help="existing folder outside version control (the caller's guarantee)")
    landmarks = parser.add_mutually_exclusive_group(required=True)
    landmarks.add_argument("--landmarks", type=Path, help="landmark file recorded in the manifest")
    landmarks.add_argument("--no-landmarks", action="store_true", help="explicitly: no landmark file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        result = evaluate(manifest_path=args.manifest, frozen_dir=args.frozen_dir, gpx_dir=args.gpx_dir,
                          trip_manifest_path=args.trip_manifest,
                          landmarks_path=None if args.no_landmarks else args.landmarks,
                          archive_dir=args.archive_dir)
    except HoldoutRefused as error:  # messages carry no value, path or trip id
        print(f"{stage_text(error)}: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # anything else: the type only, its message may hold a path
        print(f"failed ({type(error).__name__})", file=sys.stderr)
        return 1
    print(f"holdout trips: {result.holdout_trips}")
    print(f"reference pace trips: {result.reference_trips}")
    print(f"archive sha256: {result.archive_sha256}")
    if result.archive_staging_left:  # CL-E1-22 §3.3 item 4: a success, with one fixed warning
        print(ARCHIVE_STAGING_WARNING, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
