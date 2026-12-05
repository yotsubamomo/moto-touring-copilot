"""E1 Lite run program (SPEC-E1 E1-7, Issue #23): four subcommands after the freeze.

    PYTHONPATH=src python experiments/e1_lite/run_e1.py pace-geometry \
        --manifest <FM-YYYYMMDD-NN.json> --frozen-dir <folder of the two frozen tables> \
        --gpx-dir <GPX folder> --trip-manifest <trip manifest> \
        (--landmarks <landmarks.json> | --no-landmarks) --out <new geometry file outside git>
    ... run_e1.py engine-pairs --manifest ... --frozen-dir ... --geometry <file> --geometry-sha256 <hex> \
        (--archive <e1-holdout-archive.json> --archive-sha256 <hex> | --pace-only) --out <new pairs file>
    ... run_e1.py fetch-engine-times --manifest ... --frozen-dir ... --landmarks <landmarks.json> \
        --pairs <file> --pairs-sha256 <hex> --snapshot-dir <existing folder outside git> --out <new file>
    ... run_e1.py report --manifest ... --frozen-dir ... --geometry <file> --geometry-sha256 <hex> \
        (--archive <file> --archive-sha256 <hex> | --pace-only) \
        (--engine-times <file> --engine-times-sha256 <hex> --snapshot-dir <folder> | --no-engine-times) \
        --public-dir <existing folder> --private-dir <another existing folder outside git>

Running any subcommand on real data or against the real routing service is reserved for the acceptor
(SPEC-E1 section 5, W-E1-RUN; OC-1 section 4.2, RB-7). The program does not judge any authorization.

Every subcommand first checks the freeze with the E1-2 functions only (FM-8 items 1 to 5;
`read_manifest`, `verify_freeze`, `verify_landmarks_file`; R-23-4, R-23-6). The research pace table
header, its categories and the public derived rows are the ones `verify_freeze` returns. Every other
JSON input is parsed with the E1-2 strict parser (`parse_strict_json`; CL-E1-6, R-23-5). Hashes use the
E1-2 functions (CL-E1-1, R-23-1): the manifest file's own SHA-256 is rule T wherever it is recorded or
compared; the geometry file, the archive, the pairs file, the engine-time file, the landmark file and
the route snapshots are rule B. Every file written here is UTF-8 with LF only, written once, never
overwritten (`write_text_once`; R-23-2). No subcommand writes into the frozen files' folders,
`experiments/freeze/`, or a holdout archive folder or any folder below one: a folder that holds one of
E1-6's four archive-folder names (the archive, the opened record and their `.partial` staging names),
found on the resolved output folder and its parents, whether or not an archive is an input (R-23-17,
R1-23-01). A failure while an output file is being written says so (stage `writing`): that file may
exist, complete or in part, the files written before it exist, and nothing is removed or retried
(R1-23-02).

1. `pace-geometry` (scope (a)): opens only the pace trips of the research pace table, and only through
   `ingest`'s `load_manifest`, `select_pace_trips` and `check_pace_entries` (IS-1); there is no
   parameter for a holdout GPX file. Before any GPX file is opened: the output file does not exist,
   the freeze verifies, the landmark file matches the manifest and has the shape of CL-E1-18 with no
   code point U+D800 to U+DFFF in a name or source (CL-E1-23; R-23-15, R-23-18), `IngestParams()` is
   the frozen one, the trip manifest is strict JSON. Each pace GPX file is opened once. From the points of
   that one reading the trip's derived rows are rebuilt with the same call as the `ingest` rebuild
   (`build_rows`, `trip_role = pace`, the trip manifest's `route_id`, `IngestParams()`), turned public
   (`to_public`) and compared with the frozen rows `verify_freeze` returns: they must be equal row by row
   and column by column, with no tolerance (CL-E1-24; R-23-19). A trip that differs refuses after the
   pace GPX files were opened and before any output, with no retry and no trip skipped. The comparison
   binds the geometry to the frozen rows (the same data); it does not show that a GPX file is genuine,
   nor that the familiarity split is valid. Then, from the same points, per pace trip it computes, in
   memory, the overlap
   and familiarity against the other pace trips (AP-8, CL-E1-15), the landmark passes and segments
   (RE-2, RE-3) and each segment's sub-track rows and actual times (RE-6) with E1-5. A familiarity that
   is null or missing stops before the geometry file is written (CL-E1-16; R-23-12). The geometry file
   is private (trip ids, track points) and stays out of version control.
2. `engine-pairs` (scope (b)): the distinct directed landmark pairs (from, to) of the segments in the
   geometry file and, when given, the holdout archive (only `format: e1-holdout-archive/1`; the opened
   record is never read; R-23-17). The pairs file holds landmark names only, no trip link.
3. `fetch-engine-times` (scope (c), RE-4): one `routing.get_route` call per pair in normal mode,
   `one_way`, with a request whose positions are exactly the two landmarks' (RE-9, CL-R1-9). More than
   30 pairs stop before any request is sent; nothing is cut or sampled. No pair is retried. The
   endpoint is the routing package's constant: there is no endpoint or URL parameter, and this module
   reads no env variable (H-1). The snapshots go into the caller's snapshot folder (SPEC-R1). The
   output maps each pair to its `snapshot_id` and the outbound leg's `engine_time_s`, or to the route
   error code.
4. `report` (scope (d)): opens no GPX file and uses no network. It checks the manifest, the geometry
   file and the archive (unless `--pace-only`) and the engine-time file by their SHA-256 before anything
   else, then computes with E1-4 and E1-5 and writes, once each, the public results (JSON and Markdown,
   aggregates only) to the public folder and the per-trip details to the private folder (two different
   folders). The pace trips' leave-one-trip-out is the research pace table's own: its derived rows,
   header `trip_ids` and `min_segments`; no parameter changes them (R-23-9). An error of E1-4 or E1-5
   stops before any output; nothing is relabelled as not compared (R-23-7).

Standard output has counts and SHA-256 values only (AC(7)). A refusal names its rule on standard
error, never a value, a trip id, a coordinate, a file name or a path (argparse errors included).

What the public results say (AP-12; CL-E1-9, CL-E1-15, CL-E1-17): the manifest_id and SHA-256, the
archive SHA-256, the snapshot_ids used; the whole-trip definition (AP-2); AP-7 marked by margin_basis
(CL-E1-9), with the default coefficient said to be the preset value; that the conservative estimate is
not P90, not a percentile and has no coverage guarantee; that the routing-engine time is not Google
Maps or general navigation and the engine column is not a whole-trip comparison; the trips and
segments not compared and why; NOT RUN for parts not run. Output from synthetic data is titled
"SYNTHETIC — not an E1 Lite result". The 100 m, 50 m, 3 samples, 50 %, 300 m, 2 km, 15 km, 120 m and
95 % of AP-8 and RE-2 to RE-5 are heuristic thresholds set before any result, not validated. Any number
this program produces from synthetic inputs is not an E1 Lite result.

This module imports neither `holdout_eval` nor anything under `experiments/cr01_checks/` (R-23-16).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import geometry  # E1-5: experiments/e1_lite/geometry.py, imported as a sibling module (no package)
import metrics   # E1-4: experiments/e1_lite/metrics.py, imported as a sibling module (no package)
from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams, TrackPoint, build_rows, read_gpx, to_public
from moto_copilot.ingest.__main__ import ManifestError, check_pace_entries, load_manifest, select_pace_trips
from moto_copilot.routing import (
    AdoptedRoute,
    EngineRouteRequest,
    RouteFailure,
    SnapshotStore,
    ValhallaClient,
    decode_polyline6,
    get_route,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FREEZE_DIRECTORY = "experiments/freeze"
ARCHIVE_FORMAT = "e1-holdout-archive/1"          # IS-5; the only archive `report` accepts (R-23-17)
GEOMETRY_FORMAT = "e1-pace-geometry/1"
PAIRS_FORMAT = "e1-engine-pairs/1"
ENGINE_TIMES_FORMAT = "e1-engine-times/1"
RESULTS_FORMAT = "e1-results/1"
DETAILS_FORMAT = "e1-trip-details/1"
RESULTS_JSON = "e1-results.json"
RESULTS_MD = "e1-results.md"
DETAILS_FILE = "e1-trip-details.json"
SYNTHETIC_TITLE = "SYNTHETIC \N{EM DASH} not an E1 Lite result"   # AP-12, DD-E1-6
REAL_TITLES = {GEOMETRY_FORMAT: "E1 Lite pace-trip geometry", PAIRS_FORMAT: "E1 Lite landmark pairs",
               ENGINE_TIMES_FORMAT: "E1 Lite routing-engine times", RESULTS_FORMAT: "E1 Lite results",
               DETAILS_FORMAT: "E1 Lite per-trip details"}
MAX_PAIRS = 30                                    # RE-4
PACE = "pace"
HOLDOUT = "holdout"
RUN, NOT_RUN = "RUN", "NOT RUN"
TAIPEI = dt.timezone(dt.timedelta(hours=8))
LANDMARKS_KEY = "landmarks"                       # CL-E1-18 item 2
LANDMARK_KEYS = ("name", "lat", "lon", "source")  # CL-E1-18 item 2
SEGMENT_KEYS = ("from", "to", "start_index", "end_index", "n_rows", "rows", "timed", "reason",
                "actual_moving_s", "actual_ride_s", "along_m", "points")
REASON_ROUTE_ERROR = "route_error"                # RE-4: the route error code follows after ":"
ENGINE_DEFINITIONS = {"moving": ("engine_vs_moving", "m1_moving_vs_moving"),
                      "ride": ("engine_vs_ride", "m1_ride_vs_ride")}  # RE-8, CL-E1-17 item 3

# --- AP-12 statements of the public results ------------------------------------------------------
NOTE_TRIP = ("A trip is the recorded range of one GPX file after trimming. Moving time is moving_time_s; "
             "ride time within the recorded range is moving_time_s plus short_stop_time_s. Long stops are not "
             "included, and neither time is the door-to-door total elapsed time (AP-2).")
NOTE_TIMED = ("Only timed segments are compared. Suspect and invalid segments are left out of the prediction and "
              "of the actual time alike, with nothing filled in or scaled up (AP-3, CL-E1-8).")
NOTE_SAME_TRIPS = ("Every model is compared on the same trips; trips and segments that are not compared are "
                   "listed with their counts and reasons, and nothing is filled in (AP-6).")
NOTE_SMALL = ("A cell with fewer than 3 trips lists only its counts: no MAE, MAPE or mean signed error, and no "
              "conclusion (AP-9; for the routing-engine column the trips are the trips with a compared segment, "
              "CL-E1-17).")
NOTE_CONSERVATIVE = ("The conservative estimate (actual ride time within the M1 ride prediction times one plus "
                     "margin_coeff) is a descriptive setting: it is not P90, not any percentile, and it has no "
                     "coverage guarantee (AP-7).")
NOTE_FAMILIARITY = ("Familiar means an overlap of at least 50 percent with the reference trips (AP-8), as a whole "
                    "percentage with the fraction dropped (CL-E1-15). The 100 m, 50 m, 3 samples and 50 percent "
                    "are heuristic thresholds set before any result, not validated; familiarity is a descriptive "
                    "split.")
NOTE_ENGINE = ("The routing-engine time does not represent Google Maps or general navigation, and the "
               "routing-engine column is not a whole-trip comparison: it covers only segments between public "
               "landmarks (RE-1 to RE-8). It makes no claim that the personal pace is more accurate than any "
               "navigation service.")
NOTE_ENGINE_DEFINITIONS = ("Engine time and M1 are each set against the actual moving time and the actual ride "
                           "time, side by side; neither is claimed to be the definition that matches the engine "
                           "time (RE-8). A stop that crosses the end of a sub-track counts only inside it, a "
                           "known approximation (RE-6). The 300 m, 2 km, 15 km, 120 m and 95 percent of RE-2 to "
                           "RE-5 are heuristic thresholds set before any result, not validated.")
NOTE_H1 = ("H1 is judged only on the pace trips' leave-one-trip-out, moving time, group C2+C3. The pace trips' "
           "numbers are development numbers, not a prior prediction; holdout results are descriptive only and do "
           "not judge H1 (AP-10).")
NOTE_NOT_RUN = "A part that was not run is marked NOT RUN; it is not a result."
NOTE_SYNTHETIC = "Every number here comes from synthetic inputs and is not an E1 Lite result."
AP7_PLAN_NOTE = ("The AP-7 mark follows SPEC-E1 CL-E1-9: in the plan E1-AP-v1, the words that by construction "
                 "at most two trips fall outside presuppose margin_basis loo_rule, and they are not a guarantee "
                 "on the number of trips (R-23-10).")
AP7_DEFAULT_COEFF_NOTE = ("margin_coeff is the preset default value: fewer than eight leave-one-trip-out folds "
                          "were counted, and it was not derived from data (CL-E1-9).")
ENGINE_LANDMARKS_NULL = ("not compared: the landmark coordinates were not provided at the freeze "
                         "(landmarks: null)")
ENGINE_NOT_RUN = "NOT RUN: no routing-engine times were given to this report"
HOLDOUT_NOT_RUN = "NOT RUN: report --pace-only, the holdout archive was not used"


def _now() -> dt.datetime:
    """The clock, read once per run for created_at."""
    return dt.datetime.now(TAIPEI)


class RunRefused(Exception):
    """A subcommand refused or failed. `reason` names the rule; the message never carries a trip id, a
    coordinate, a date-time, a file name, a path or an input value. `stage` says what was done before
    the failure: `before_gpx` (pace-geometry: no GPX file opened), `pace_opened` (pace GPX files were
    opened), `before_requests` (fetch-engine-times: no request sent), `requests_sent`, or None (no
    GPX file and no network involved before the outputs), or `writing` (writing an output file was
    attempted: that file, and the outputs written before it, may exist; R1-23-02). `notes` are fixed
    phrases shown with the stage."""

    def __init__(self, reason: str, message: str, *, stage: str | None = None, notes: tuple[str, ...] = ()):
        super().__init__(f"{reason}: {message}")
        self.reason = reason
        self.stage = stage
        self.notes = tuple(notes)


STAGE_TEXT = {
    None: "refused (nothing was written)",
    "before_gpx": "refused (no GPX file was opened; nothing was written)",
    "pace_opened": "refused after opening pace GPX files (no geometry file was written)",
    "before_requests": "refused (no request was sent; nothing was written)",
    "requests_sent": ("failed after sending routing requests (no engine-time file was written; snapshots "
                      "stored so far stay in the snapshot folder)"),
    "writing": "failed while writing an output file (see the notes for what may have been written)",
}
# Fixed phrases of a failure while writing (R1-23-02). None names a file or a path.
OUTPUT_MAY_EXIST = "the output file being written may exist, complete or in part; it was not removed"
OUTPUT_UNVERIFIED = "the output file was written but its bytes read back do not verify; it was not removed"
EARLIER_WRITTEN = "the output files written before it exist"
NOTHING_EARLIER = "no other output file of this run was written"
PACE_GPX_OPENED = "pace GPX files were opened"
SNAPSHOTS_KEPT = "snapshots stored so far stay in the snapshot folder"


def stage_text(error: RunRefused) -> str:
    text = STAGE_TEXT.get(error.stage, STAGE_TEXT[None])
    return text if not error.notes else f"{text}; {'; '.join(error.notes)}"


@dataclass(frozen=True)
class GeometryResult:
    pace_trips: int
    segments: int
    geometry_sha256: str


@dataclass(frozen=True)
class PairsResult:
    pairs: int
    pairs_sha256: str


@dataclass(frozen=True)
class EngineTimesResult:
    pairs: int
    snapshots: int
    route_errors: int
    engine_times_sha256: str


@dataclass(frozen=True)
class ReportResult:
    pace_trips: int
    holdout_trips: int
    results_json_sha256: str
    results_md_sha256: str
    details_sha256: str
    results: dict


# --- helpers ---------------------------------------------------------------------------------------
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


def _is_sha256(value) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _strict_json(data: bytes, what: str):
    try:
        return fm.parse_strict_json(data)  # CL-E1-6, R-23-5
    except ValueError:
        raise RunRefused("input_unreadable", f"the {what} is not strict UTF-8 JSON (duplicate key, non-finite "
                         f"number or not JSON)") from None


def _read_input(path: Path, what: str) -> bytes:
    if not path.is_file():
        raise RunRefused("input_missing", f"the {what} does not exist or is not a regular file")
    try:
        return path.read_bytes()
    except OSError:
        raise RunRefused("input_unreadable", f"the {what} cannot be read") from None


def _hashed_input(path: Path, expected_sha256, what: str) -> bytes:
    """The bytes of a rule-B input whose SHA-256 the caller gives (CL-E1-1, R-23-1). The same bytes are
    then parsed, so the parsed content is the checked one."""
    if not _is_sha256(expected_sha256):
        raise RunRefused("invalid_argument", f"the expected SHA-256 of the {what} is not 64 lowercase hex characters")
    data = _read_input(path, what)
    if fm.rule_b_sha256(data) != expected_sha256:
        raise RunRefused("hash_mismatch", f"the {what}'s SHA-256 (raw bytes) differs from the one given")
    return data


def _forbidden_places(frozen_dir: Path, manifest_path: Path, repo_root: Path) -> list[Path]:
    places = [frozen_dir, manifest_path.parent]
    places += [root.joinpath(*FREEZE_DIRECTORY.split("/")) for root in (repo_root, REPO_ROOT)]
    return places


# R-23-17, R1-23-01: the names E1-6 writes into an archive folder (CL-E1-19, CL-E1-22). A folder that
# holds any of them is an archive folder; no subcommand writes into it or below it.
ARCHIVE_FOLDER_NAMES = ("e1-holdout-archive.json", "e1-holdout-opened.json", "e1-holdout-archive.json.partial",
                        "e1-holdout-opened.json.partial")


def _in_archive_folder(folder: Path) -> bool:
    """True when the folder, resolved (aliases, `..`, letter case as the system compares it), or any of
    its parents holds one of E1-6's four archive-folder names: it is an archive folder or below one.
    Only these names are asked for; nothing in the folders is opened or read."""
    resolved = folder.resolve()
    return any(os.path.lexists(place / name) for place in (resolved, *resolved.parents)
               for name in ARCHIVE_FOLDER_NAMES)


def _check_output_folder(folder: Path, forbidden: list[Path], what: str) -> None:
    """An output folder (of a file, or the snapshot folder): it exists, and it is not where the frozen
    files are nor an archive folder or below one (R-23-17, whether or not an archive is an input)."""
    if not folder.is_dir():
        raise RunRefused("output_location", f"the folder of the {what} does not exist (it is never created here)")
    if any(_inside(folder, place) for place in forbidden):
        raise RunRefused("output_location", f"the {what} would be written where the frozen files or the holdout "
                         f"archive are")
    if _in_archive_folder(folder):
        raise RunRefused("output_location", f"the {what} would be written into a holdout archive folder")


def _check_output_file(path: Path, forbidden: list[Path], what: str) -> None:
    """A new output file: its folder passes `_check_output_folder` and the file does not exist."""
    _check_output_folder(path.parent, forbidden, what)
    if os.path.lexists(path):
        raise RunRefused("output_exists", f"the {what} already exists; it is written once and never overwritten")


def _json_bytes(obj, *, indent: int | None = None) -> bytes:
    """UTF-8 JSON with LF only, no NaN or infinity, sorted keys (the same content gives the same bytes).
    Raises ValueError (non-finite number, or a string UTF-8 cannot carry) or TypeError."""
    separators = (",", ":") if indent is None else (",", ": ")
    text = json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=indent, separators=separators,
                      allow_nan=False) + "\n"
    return _text_bytes(text)


def _text_bytes(text: str) -> bytes:
    if "\r" in text:
        raise ValueError("the text contains a CR")
    return text.encode("utf-8")


CONTENT_ERRORS = (ValueError, TypeError, RecursionError, OverflowError)


def _encode(obj, what: str, *, indent: int | None = None, stage: str | None = None) -> bytes:
    try:
        return _json_bytes(obj, indent=indent)
    except CONTENT_ERRORS:
        failed = True
    if failed:  # raised here, so no exception holding the content is kept as __context__
        raise RunRefused("output_content", f"the {what} cannot be written as strict UTF-8 JSON", stage=stage)


def _write_once(path: Path, data: bytes, what: str, *, earlier: int = 0, context: tuple[str, ...] = ()) -> str:
    """Create `path` once with `data` (E1-2 `write_text_once`: "x" mode, UTF-8, LF only); returns its
    rule-B SHA-256 read back from the written file. Nothing is overwritten, removed or retried.

    A failure here leaves with stage `writing` (R1-23-02): once the writer was called, the file may
    exist, complete or in part (the writer can fail after creating it), or it was written and does not
    read back the same. `earlier` is the number of output files of this run already written, and
    `context` says what else happened before (pace GPX files opened, snapshots stored)."""
    notes = (*context, EARLIER_WRITTEN if earlier else NOTHING_EARLIER)
    try:
        fm.write_text_once(path, data.decode("utf-8"))
    except OSError:
        failed = True
    else:
        failed = False
    if failed:
        raise RunRefused("write_failed", f"the {what} could not be written completely", stage="writing",
                         notes=(*notes, OUTPUT_MAY_EXIST))
    try:
        digest = fm.rule_b_file_sha256(path)
    except OSError:
        digest = None
    if digest != fm.rule_b_sha256(data):
        raise RunRefused("write_failed", f"the {what} was written but does not verify", stage="writing",
                         notes=(*notes, OUTPUT_UNVERIFIED))
    return digest


def _title(data_origin: str, fmt: str) -> str:
    return SYNTHETIC_TITLE if data_origin == "synthetic" else REAL_TITLES[fmt]


def _guarded(progress: list, function, **kwargs):
    """Run a subcommand; any failure leaves as RunRefused. An exception no step turned into one is
    reported with the stage reached and its type name only (a message may hold a path or a value)."""
    failed = None
    try:
        return function(progress, **kwargs)
    except RunRefused as error:
        if error.stage is None:  # a check that does not know the stage: the stage reached
            error.stage = progress[0]
        raise
    except Exception as error:
        failed = type(error).__name__
    raise RunRefused("unexpected_failure", failed, stage=progress[0])


# --- the freeze, the landmark file and the frozen ingest parameters ------------------------------------
def _verify_freeze(manifest_path: Path, frozen_dir: Path, repo_root: Path) -> tuple[fm.LoadedManifest, fm.VerifiedFreeze]:
    """FM-8 items 1 to 5 with the E1-2 functions only (R-23-4, R-23-6)."""
    try:
        loaded = fm.read_manifest(manifest_path)
        verified = fm.verify_freeze(loaded.manifest, frozen_dir, repo_root)
    except fm.FreezeVerificationError as error:  # the reason only: details may name trip ids
        raise RunRefused("freeze_verification", f"the freeze does not verify ({error.reason})") from None
    return loaded, verified


def _has_surrogate(text: str) -> bool:
    """CL-E1-23: True when the string holds a code point U+D800 to U+DFFF (not a Unicode scalar value)."""
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def _landmarks(manifest: dict, landmarks_path: Path | None) -> list[dict] | None:
    """R-22-2 with `verify_landmarks_file` (R-23-1), then the content (R-23-15, R-23-18). The parsed bytes
    are hashed again (rule B), so the parsed content is the verified one. CL-E1-18: an object with exactly
    the key `landmarks`, a non-empty list of objects with exactly `name` (non-empty string, unique),
    `lat`, `lon` (JSON numbers, finite, -90 <= lat <= 90, -180 <= lon <= 180) and `source` (non-empty
    string, checked, never used or written). CL-E1-23: no code point U+D800 to U+DFFF in `name` or
    `source`, whether or not the landmark is used. The order of the list has no meaning. Returns the
    landmarks as {name, lat, lon}, or None with `landmarks: null` and no landmark file."""
    try:
        fm.verify_landmarks_file(manifest, landmarks_path)
    except fm.FreezeVerificationError as error:
        raise RunRefused("landmarks", f"the landmark file does not match the manifest ({error.reason})") from None
    if landmarks_path is None:
        return None
    data = _read_input(landmarks_path, "landmark file")
    if fm.rule_b_sha256(data) != manifest["landmarks"]["sha256"]:
        raise RunRefused("landmarks", "the landmark file changed after it was verified")
    parsed = _strict_json(data, "landmark file")
    if not isinstance(parsed, dict) or set(parsed) != {LANDMARKS_KEY} or not isinstance(parsed[LANDMARKS_KEY], list):
        raise RunRefused("landmarks", "the landmark file is not an object with exactly the key landmarks holding a list")
    if not parsed[LANDMARKS_KEY]:  # CL-E1-18 item 4: "no landmarks" is `landmarks: null` in the manifest
        raise RunRefused("landmarks", "the landmark list is empty")
    names: set[str] = set()
    out = []
    for item in parsed[LANDMARKS_KEY]:
        if not (isinstance(item, dict) and set(item) == set(LANDMARK_KEYS)):
            raise RunRefused("landmarks", "a landmark is not an object with exactly name, lat, lon and source")
        name, lat, lon, source = (item[key] for key in LANDMARK_KEYS)
        if not (isinstance(name, str) and name and isinstance(source, str) and source):
            raise RunRefused("landmarks", "a landmark has no name or no source text")
        if _has_surrogate(name) or _has_surrogate(source):  # CL-E1-23
            raise RunRefused("landmarks", "a landmark name or source holds a code point that UTF-8 cannot carry")
        if name in names:
            raise RunRefused("landmarks", "two landmarks have the same name")
        names.add(name)
        if not (_is_number(lat) and _is_number(lon) and math.isfinite(lat) and math.isfinite(lon)
                and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise RunRefused("landmarks", "a landmark position is not a finite latitude and longitude in range")
        out.append({"name": name, "lat": lat, "lon": lon})
    return out


def _check_ingest_version(manifest: dict) -> IngestParams:
    """The frozen ingest_version is the one of the current `IngestParams()` (RE-6: the frozen parameters)."""
    params = IngestParams()
    recorded = {manifest["research_pace"]["ingest_version"], manifest["derived_segments"]["ingest_version"]}
    if recorded != {params.ingest_version}:
        raise RunRefused("ingest_version", "IngestParams().ingest_version is not the manifest's ingest_version")
    return params


# --- the geometry file and the archive ------------------------------------------------------------------
def _common_binding(doc: dict, loaded: fm.LoadedManifest, what: str, *, ingest: bool = True) -> None:
    """A private input of this run belongs to this manifest: its manifest_sha256 (rule T), manifest_id,
    data_origin and (geometry, archive) ingest_version are the manifest's."""
    manifest = loaded.manifest
    if doc.get("manifest_sha256") != loaded.sha256:
        raise RunRefused("manifest_hash_mismatch", f"the {what} records another manifest SHA-256 (rule T)")
    if doc.get("manifest_id") != manifest["manifest_id"] or doc.get("data_origin") != manifest["data_origin"]:
        raise RunRefused("binding_mismatch", f"the {what} records another manifest_id or data_origin")
    if ingest and doc.get("ingest_version") != manifest["derived_segments"]["ingest_version"]:
        raise RunRefused("binding_mismatch", f"the {what} records another ingest_version")


def _check_trip_records(trips, what: str) -> dict[str, dict]:
    """The per-trip records of the geometry file or the archive: trip_id, overlap with a familiarity of
    `familiar` or `unfamiliar` (CL-E1-16: null or missing stops; R-23-12) and segments with the keys of
    E1-5 `segment_rows` plus along_m and points. Returns them by trip id."""
    if not isinstance(trips, list):
        raise RunRefused("content", f"the {what} has no list of trips")
    out: dict[str, dict] = {}
    for trip in trips:
        if not (isinstance(trip, dict) and isinstance(trip.get("trip_id"), str) and trip["trip_id"]
                and isinstance(trip.get("overlap"), dict) and isinstance(trip.get("segments"), list)):
            raise RunRefused("content", f"a trip of the {what} has no trip_id, overlap or segments")
        if trip["trip_id"] in out:
            raise RunRefused("content", f"the {what} lists a trip more than once")
        if trip["overlap"].get("familiarity") not in metrics.FAMILIARITY_LABELS:
            raise RunRefused("familiarity", f"a trip of the {what} has no familiarity (null or missing; CL-E1-16)")
        for segment in trip["segments"]:
            if not (isinstance(segment, dict) and set(segment) == set(SEGMENT_KEYS)
                    and isinstance(segment["from"], str) and isinstance(segment["to"], str)
                    and isinstance(segment["points"], list) and isinstance(segment["rows"], list)):
                raise RunRefused("content", f"a segment of the {what} does not have the expected fields")
        out[trip["trip_id"]] = trip
    return out


def _load_geometry(path: Path, sha256, loaded: fm.LoadedManifest, verified: fm.VerifiedFreeze) -> dict[str, dict]:
    doc = _strict_json(_hashed_input(path, sha256, "geometry file"), "geometry file")
    if not isinstance(doc, dict) or doc.get("format") != GEOMETRY_FORMAT:
        raise RunRefused("content", f"the geometry file is not {GEOMETRY_FORMAT}")
    _common_binding(doc, loaded, "geometry file")
    trips = _check_trip_records(doc.get("trips"), "geometry file")
    if set(trips) != set(verified.pace_header["trip_ids"]):
        raise RunRefused("binding_mismatch", "the geometry file's trips are not the research pace table's trip_ids")
    return trips


def _load_archive(path: Path, sha256, loaded: fm.LoadedManifest) -> tuple[list[dict], dict[str, dict]]:
    """The holdout archive (IS-5): only `format: e1-holdout-archive/1` (R-23-17), bound to this manifest
    (manifest_sha256 rule T, manifest_id, data_origin, ingest_version, holdout count and list hash)."""
    doc = _strict_json(_hashed_input(path, sha256, "archive"), "archive")
    if not isinstance(doc, dict) or doc.get("format") != ARCHIVE_FORMAT:
        raise RunRefused("archive_format", f"the archive is not {ARCHIVE_FORMAT} (an opened record is not an archive)")
    _common_binding(doc, loaded, "archive")
    if doc.get("holdout") != {"count": loaded.manifest["holdout"]["count"],
                              "list_sha256": loaded.manifest["holdout"]["list_sha256"]}:
        raise RunRefused("binding_mismatch", "the archive's holdout count or list hash is not the manifest's")
    trips = _check_trip_records(doc.get("trips"), "archive")
    rows = doc.get("derived_segments")
    if len(trips) != loaded.manifest["holdout"]["count"] or not isinstance(rows, list) \
            or not all(isinstance(r, dict) and r.get("trip_id") in trips for r in rows):
        raise RunRefused("content", "the archive's trips or rows are not the holdout trips")
    return rows, trips


def _pairs_of(*trip_sets: dict[str, dict]) -> list[tuple[str, str]]:
    """The distinct directed landmark pairs of the segments, sorted (RE-4)."""
    found = {(s["from"], s["to"]) for trips in trip_sets for trip in trips.values() for s in trip["segments"]}
    return sorted(found)


# --- (a) pace-geometry ---------------------------------------------------------------------------------
def _pace_entries(trip_manifest_path: Path, trip_ids: list, gpx_dir: Path) -> list[dict]:
    """IS-1: the pace trips of the research pace table, only through `ingest`'s `load_manifest`,
    `select_pace_trips` and `check_pace_entries` (CL-B1-3, CL-B1-11). The trip manifest is also parsed
    with the E1-2 strict parser (R-23-5) and must say the same. `ingest`'s messages name trip ids or
    paths, so only the rule is reported."""
    strict = _strict_json(_read_input(trip_manifest_path, "trip manifest"), "trip manifest")
    try:
        trips = load_manifest(trip_manifest_path)
        chosen, _not_opened = select_pace_trips(trips, list(trip_ids))
        check_pace_entries(gpx_dir, chosen, trips)
    except ManifestError:
        raise RunRefused("trip_manifest", "the trip manifest or its pace entries do not pass the ingest checks "
                         "before opening") from None
    if not isinstance(strict, dict) or strict.get("trips") != trips:
        raise RunRefused("trip_manifest", "the trip manifest changed while it was read")
    return chosen


def _canonical(rows: list[dict]) -> str:
    """The rows as canonical JSON text (sorted keys, no NaN): equal texts are equal rows, column by
    column and type by type (a list and a tuple, 1 and 1.0 are told apart as JSON writes them)."""
    return json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _rebuilt_rows_equal(points, entry: dict, params: IngestParams, frozen: list[dict]) -> bool:
    """CL-E1-24 (1): the trip's rows rebuilt from these points with the same call as the `ingest`
    rebuild (`build_rows(points, trip_id, trip_role="pace", route_id=<trip manifest>, params=IngestParams())`),
    as the public version (`to_public`), are exactly the frozen rows of the trip in the frozen order:
    the same number of rows and every column the same, with no tolerance. This binds the geometry to
    the frozen rows (the same data); it does not show that the GPX file is genuine, nor that the
    familiarity split is valid (CL-E1-24 (5))."""
    rebuilt, _report = build_rows(points, trip_id=entry["trip_id"], trip_role=PACE, route_id=entry.get("route_id"),
                                  params=params)
    try:
        return _canonical(to_public(rebuilt)) == _canonical(frozen)
    except CONTENT_ERRORS:  # a value JSON cannot write is not equal to a frozen (strict JSON) value
        return False


def _segments(track, trip_id: str, trip_role: str, route_id, landmarks: list[dict] | None) -> list[dict]:
    """RE-2, RE-3 and RE-6 with E1-5: the landmark pair, the sub-track rows and times, and the points."""
    if landmarks is None:
        return []
    out = []
    for segment in geometry.select_segments(geometry.landmark_passes(track, landmarks)):
        timing = geometry.segment_rows(track, segment, trip_id=trip_id, trip_role=trip_role, route_id=route_id)
        sub = track.points[segment["start_index"]:segment["end_index"] + 1]
        out.append({**timing, "along_m": segment["along_m"],
                    "points": [{"lat": p.lat, "lon": p.lon, "time": p.time.astimezone(TAIPEI).isoformat()}
                               for p in sub]})
    return out


def pace_geometry(*, manifest_path, frozen_dir, gpx_dir, trip_manifest_path, landmarks_path, out_path,
                  repo_root=REPO_ROOT, now: dt.datetime | None = None) -> GeometryResult:
    """Scope (a). Pass `landmarks_path=None` for an explicit "no landmark file". See the module docstring."""
    return _guarded(["before_gpx"], _pace_geometry, manifest_path=manifest_path, frozen_dir=frozen_dir,
                    gpx_dir=gpx_dir, trip_manifest_path=trip_manifest_path, landmarks_path=landmarks_path,
                    out_path=out_path, repo_root=repo_root, now=now)


def _pace_geometry(progress, *, manifest_path, frozen_dir, gpx_dir, trip_manifest_path, landmarks_path, out_path,
                   repo_root, now) -> GeometryResult:
    manifest_path, frozen_dir, gpx_dir = Path(manifest_path), Path(frozen_dir), Path(gpx_dir)
    trip_manifest_path, out_path, repo_root = Path(trip_manifest_path), Path(out_path), Path(repo_root)
    landmarks_path = None if landmarks_path is None else Path(landmarks_path)
    moment = now or _now()
    if moment.tzinfo is None:
        raise RunRefused("invalid_argument", "the time must be timezone-aware", stage="before_gpx")
    created_at = moment.astimezone(TAIPEI).replace(microsecond=0).isoformat()

    # --- before any GPX file is opened -------------------------------------------------------------
    _check_output_file(out_path, _forbidden_places(frozen_dir, manifest_path, repo_root), "geometry file")
    loaded, verified = _verify_freeze(manifest_path, frozen_dir, repo_root)
    manifest = verified.manifest
    landmarks = _landmarks(manifest, landmarks_path)
    params = _check_ingest_version(manifest)
    trip_ids = verified.pace_header["trip_ids"]                       # R-23-4: from verify_freeze only
    chosen = _pace_entries(trip_manifest_path, trip_ids, gpx_dir)

    # --- the pace trips (IS-1) --------------------------------------------------------------------
    progress[0] = "pace_opened"
    frozen_by_trip: dict[str, list[dict]] = {}
    for row in verified.derived_rows:                                  # the frozen rows, in the frozen order
        frozen_by_trip.setdefault(row["trip_id"], []).append(row)
    tracks = {}
    for e in chosen:
        try:
            points = read_gpx(gpx_dir / e["source_file"])[0]           # each pace GPX file is opened once
            same = _rebuilt_rows_equal(points, e, params, frozen_by_trip.get(e["trip_id"], []))
        except Exception as error:  # the type only: a message may hold a path or a value
            raise RunRefused("evaluation_failed", f"{type(error).__name__} while reading the pace GPX files",
                             stage="pace_opened") from None
        if not same:                                                   # CL-E1-24 (3): no retry, no skip
            raise RunRefused("rebuild_mismatch", "the derived rows rebuilt from 1 pace trip's GPX file differ from "
                             "the frozen derived rows (CL-E1-24); no output was written", stage="pace_opened")
        try:
            tracks[e["trip_id"]] = geometry.trimmed_track(points, params)   # the same points as compared
        except Exception as error:
            raise RunRefused("evaluation_failed", f"{type(error).__name__} while trimming a pace track",
                             stage="pace_opened") from None
    entries = {e["trip_id"]: e for e in chosen}
    trips = []
    for trip_id in sorted(tracks):
        references = [tracks[t] for t in sorted(tracks) if t != trip_id]  # AP-8: the fold's other pace trips
        overlap = geometry.overlap(tracks[trip_id], references)
        if overlap["familiarity"] not in metrics.FAMILIARITY_LABELS:   # CL-E1-16, R-23-12
            raise RunRefused("familiarity", "a pace trip has no familiarity (no reference trip; CL-E1-16)",
                             stage="pace_opened")
        trips.append({"trip_id": trip_id, "overlap": overlap,
                      "segments": _segments(tracks[trip_id], trip_id, PACE, entries[trip_id].get("route_id"),
                                            landmarks)})
    doc = {"format": GEOMETRY_FORMAT, "title": _title(manifest["data_origin"], GEOMETRY_FORMAT),
           "manifest_id": manifest["manifest_id"], "manifest_sha256": loaded.sha256,
           "ingest_version": params.ingest_version, "data_origin": manifest["data_origin"],
           "created_at": created_at, "trips": trips}
    data = _encode(doc, "geometry file", stage="pace_opened")
    digest = _write_once(out_path, data, "geometry file", context=(PACE_GPX_OPENED,))
    return GeometryResult(len(trips), sum(len(t["segments"]) for t in trips), digest)


# --- (b) engine-pairs -----------------------------------------------------------------------------------
def engine_pairs(*, manifest_path, frozen_dir, geometry_path, geometry_sha256, archive_path=None,
                 archive_sha256=None, out_path, repo_root=REPO_ROOT) -> PairsResult:
    """Scope (b). `archive_path=None` (with `archive_sha256=None`) is `--pace-only`."""
    return _guarded([None], _engine_pairs, manifest_path=manifest_path, frozen_dir=frozen_dir,
                    geometry_path=geometry_path, geometry_sha256=geometry_sha256, archive_path=archive_path,
                    archive_sha256=archive_sha256, out_path=out_path, repo_root=repo_root)


def _engine_pairs(progress, *, manifest_path, frozen_dir, geometry_path, geometry_sha256, archive_path,
                  archive_sha256, out_path, repo_root) -> PairsResult:
    manifest_path, frozen_dir, out_path = Path(manifest_path), Path(frozen_dir), Path(out_path)
    geometry_path, repo_root = Path(geometry_path), Path(repo_root)
    if (archive_path is None) != (archive_sha256 is None):
        raise RunRefused("invalid_argument", "give the archive together with its SHA-256, or neither (--pace-only)")
    forbidden = _forbidden_places(frozen_dir, manifest_path, repo_root)
    if archive_path is not None:
        archive_path = Path(archive_path)
        forbidden.append(archive_path.parent)                          # R-23-17
    _check_output_file(out_path, forbidden, "pairs file")
    loaded, verified = _verify_freeze(manifest_path, frozen_dir, repo_root)
    manifest = verified.manifest
    pace_trips = _load_geometry(geometry_path, geometry_sha256, loaded, verified)
    holdout_trips = {} if archive_path is None else _load_archive(archive_path, archive_sha256, loaded)[1]
    pairs = _pairs_of(pace_trips, holdout_trips)
    doc = {"format": PAIRS_FORMAT, "title": _title(manifest["data_origin"], PAIRS_FORMAT),
           "manifest_id": manifest["manifest_id"], "manifest_sha256": loaded.sha256,
           "data_origin": manifest["data_origin"], "geometry_sha256": geometry_sha256,
           "archive_sha256": archive_sha256, "pairs": [{"from": a, "to": b} for a, b in pairs]}
    digest = _write_once(out_path, _encode(doc, "pairs file"), "pairs file")
    return PairsResult(len(pairs), digest)


# --- (c) fetch-engine-times -----------------------------------------------------------------------------
def _load_pairs(path: Path, sha256, loaded: fm.LoadedManifest) -> dict:
    doc = _strict_json(_hashed_input(path, sha256, "pairs file"), "pairs file")
    if not isinstance(doc, dict) or doc.get("format") != PAIRS_FORMAT or not isinstance(doc.get("pairs"), list):
        raise RunRefused("content", f"the pairs file is not {PAIRS_FORMAT}")
    _common_binding(doc, loaded, "pairs file", ingest=False)
    if not _is_sha256(doc.get("geometry_sha256")) or not (doc.get("archive_sha256") is None
                                                          or _is_sha256(doc.get("archive_sha256"))):
        raise RunRefused("content", "the pairs file does not record the geometry and archive hashes")
    pairs = []
    for item in doc["pairs"]:
        if not (isinstance(item, dict) and set(item) == {"from", "to"} and isinstance(item["from"], str)
                and isinstance(item["to"], str) and item["from"] and item["to"] and item["from"] != item["to"]):
            raise RunRefused("content", "a pair of the pairs file is not two different landmark names")
        pairs.append((item["from"], item["to"]))
    if pairs != sorted(set(pairs)):
        raise RunRefused("content", "the pairs of the pairs file are not distinct and sorted")
    return {"pairs": pairs, "geometry_sha256": doc["geometry_sha256"], "archive_sha256": doc["archive_sha256"]}


def _engine_request(origin: dict, destination: dict) -> EngineRouteRequest:
    """RE-4: a one_way request between two landmarks; its positions are exactly the two landmarks'
    (RE-9). The landmark names are the place codes of the request key and of the stored snapshot; they
    are not sent (only latitude, longitude and the location type are; CL-R1-5)."""
    def place(mark: dict) -> dict:
        return {"kind": "landmark", "ref_id": mark["name"], "name": mark["name"], "entry_ref_id": None}

    def position(mark: dict, role: str) -> dict:
        return {"ref_id": mark["name"], "role": role, "lat": mark["lat"], "lon": mark["lon"]}

    return EngineRouteRequest(
        trip_type="one_way", origin=place(origin), destination=place(destination), via=[],
        definitions={mark["name"]: {"lat": mark["lat"], "lon": mark["lon"]} for mark in (origin, destination)},
        positions={"outbound": [position(origin, "origin"), position(destination, "destination")]},
    )


def _outbound(snapshot: dict) -> dict:
    legs = [leg for leg in snapshot["legs"] if leg["direction"] == "outbound"]
    if len(legs) != 1:
        raise RunRefused("snapshot", "a snapshot has no single outbound leg")
    return legs[0]


def fetch_engine_times(*, manifest_path, frozen_dir, landmarks_path, pairs_path, pairs_sha256, snapshot_dir,
                       out_path, transport, repo_root=REPO_ROOT, now: dt.datetime | None = None) -> EngineTimesResult:
    """Scope (c). `transport` sends one HTTP POST (the routing package's interface); the endpoint is the
    package's constant. `now` is the time of the 30-day reuse window of normal mode (SPEC-R1)."""
    return _guarded(["before_requests"], _fetch_engine_times, manifest_path=manifest_path, frozen_dir=frozen_dir,
                    landmarks_path=landmarks_path, pairs_path=pairs_path, pairs_sha256=pairs_sha256,
                    snapshot_dir=snapshot_dir, out_path=out_path, transport=transport, repo_root=repo_root, now=now)


def _fetch_engine_times(progress, *, manifest_path, frozen_dir, landmarks_path, pairs_path, pairs_sha256,
                        snapshot_dir, out_path, transport, repo_root, now) -> EngineTimesResult:
    manifest_path, frozen_dir, pairs_path = Path(manifest_path), Path(frozen_dir), Path(pairs_path)
    snapshot_dir, out_path, repo_root = Path(snapshot_dir), Path(out_path), Path(repo_root)
    stage = "before_requests"
    if landmarks_path is None:
        raise RunRefused("landmarks", "fetch-engine-times needs the landmark file", stage=stage)
    forbidden = _forbidden_places(frozen_dir, manifest_path, repo_root)
    _check_output_file(out_path, forbidden, "engine-time file")
    _check_output_folder(snapshot_dir, forbidden, "route snapshots")       # SnapshotStore writes into it
    loaded, verified = _verify_freeze(manifest_path, frozen_dir, repo_root)
    manifest = verified.manifest
    landmarks = {m["name"]: m for m in _landmarks(manifest, Path(landmarks_path))}
    pairs = _load_pairs(pairs_path, pairs_sha256, loaded)
    if any(a not in landmarks or b not in landmarks for a, b in pairs["pairs"]):
        raise RunRefused("pairs", "a pair names a landmark that is not in the landmark file", stage=stage)
    if len(pairs["pairs"]) > MAX_PAIRS:                                   # RE-4: stop, do not cut or sample
        raise RunRefused("too_many_pairs", f"more than {MAX_PAIRS} distinct landmark pairs; no request was sent",
                         stage=stage)
    if not callable(transport):
        raise RunRefused("invalid_argument", "the transport is not callable", stage=stage)
    try:
        store = SnapshotStore(snapshot_dir)
        client = ValhallaClient(transport)                                 # the constant endpoint (H-1)
    except Exception as error:
        raise RunRefused("routing_setup", f"{type(error).__name__} while preparing the routing client",
                         stage=stage) from None

    results, snapshots, errors = [], 0, 0
    progress[0] = "requests_sent"
    for a, b in pairs["pairs"]:
        try:  # one get_route per pair; nothing is retried
            route = get_route(_engine_request(landmarks[a], landmarks[b]), store=store, client=client, now=now)
            if isinstance(route, RouteFailure):
                results.append({"from": a, "to": b, "route_error": route.code})
                errors += 1
                continue
            if not isinstance(route, AdoptedRoute) or route.snapshot_id is None:
                raise TypeError("get_route returned no adopted engine route")
            leg = _outbound(store.load(route.snapshot_id))
            results.append({"from": a, "to": b, "snapshot_id": route.snapshot_id,
                            "snapshot_sha256": fm.rule_b_file_sha256(store.path_for(route.snapshot_id)),
                            "engine_time_s": leg["engine_time_s"]})
            snapshots += 1
        except RunRefused as error:
            raise RunRefused(error.reason, str(error).split(": ", 1)[-1], stage="requests_sent") from None
        except Exception as error:  # store errors propagate from get_route (CL-R1-21): stop, the type only
            raise RunRefused("fetch_failed", f"{type(error).__name__} while getting a route",
                             stage="requests_sent") from None
    doc = {"format": ENGINE_TIMES_FORMAT, "title": _title(manifest["data_origin"], ENGINE_TIMES_FORMAT),
           "manifest_id": manifest["manifest_id"], "manifest_sha256": loaded.sha256,
           "data_origin": manifest["data_origin"], "landmarks_sha256": manifest["landmarks"]["sha256"],
           "pairs_sha256": pairs_sha256, "geometry_sha256": pairs["geometry_sha256"],
           "archive_sha256": pairs["archive_sha256"], "pairs": results}
    digest = _write_once(out_path, _encode(doc, "engine-time file", stage="requests_sent"), "engine-time file",
                         context=(SNAPSHOTS_KEPT,))
    return EngineTimesResult(len(results), snapshots, errors, digest)


# --- (d) report ------------------------------------------------------------------------------------------
def _load_engine_times(path: Path, sha256, loaded: fm.LoadedManifest, geometry_sha256: str,
                       archive_sha256, needed: list[tuple[str, str]], snapshot_dir: Path) -> tuple[dict, dict]:
    """The engine-time file, bound to this manifest, landmark file, geometry file and archive, with
    exactly the pairs this report needs; each snapshot's file hash (rule B) and outbound engine time are
    the recorded ones. Returns (pair -> entry, snapshot_id -> route points)."""
    doc = _strict_json(_hashed_input(path, sha256, "engine-time file"), "engine-time file")
    if not isinstance(doc, dict) or doc.get("format") != ENGINE_TIMES_FORMAT or not isinstance(doc.get("pairs"), list):
        raise RunRefused("content", f"the engine-time file is not {ENGINE_TIMES_FORMAT}")
    _common_binding(doc, loaded, "engine-time file", ingest=False)
    if doc.get("landmarks_sha256") != loaded.manifest["landmarks"]["sha256"]:
        raise RunRefused("binding_mismatch", "the engine-time file records another landmark file")
    if doc.get("geometry_sha256") != geometry_sha256 or doc.get("archive_sha256") != archive_sha256:
        raise RunRefused("binding_mismatch", "the engine-time file was made for another geometry file or archive")
    entries: dict[tuple[str, str], dict] = {}
    for item in doc["pairs"]:
        if not (isinstance(item, dict) and isinstance(item.get("from"), str) and isinstance(item.get("to"), str)):
            raise RunRefused("content", "an entry of the engine-time file has no landmark pair")
        pair = (item["from"], item["to"])
        if pair in entries:
            raise RunRefused("content", "the engine-time file lists a pair more than once")
        if set(item) == {"from", "to", "route_error"} and isinstance(item["route_error"], str) and item["route_error"]:
            entries[pair] = item
        elif set(item) == {"from", "to", "snapshot_id", "snapshot_sha256", "engine_time_s"}:
            entries[pair] = item
        else:
            raise RunRefused("content", "an entry of the engine-time file is neither a snapshot nor a route error")
    if set(entries) != set(needed):
        raise RunRefused("binding_mismatch", "the engine-time file's pairs are not the pairs of these segments")
    routes: dict[str, list] = {}
    if any("snapshot_id" in e for e in entries.values()):
        try:
            store = SnapshotStore(snapshot_dir)
        except Exception:
            failed = True
        else:
            failed = False
        if failed:
            raise RunRefused("snapshot_directory", "the snapshot folder does not exist")
    for entry in entries.values():
        if "snapshot_id" not in entry:
            continue
        sid = entry["snapshot_id"]
        try:
            snapshot = store.load(sid)
            digest = fm.rule_b_file_sha256(store.path_for(sid))
            leg = _outbound(snapshot)
            points = decode_polyline6(leg["shape"])
        except RunRefused:
            raise
        except Exception as error:
            raise RunRefused("snapshot", f"{type(error).__name__} while reading a route snapshot") from None
        if digest != entry["snapshot_sha256"] or leg["engine_time_s"] != entry["engine_time_s"]:
            raise RunRefused("snapshot", "a route snapshot's SHA-256 (raw bytes) or engine time differs from the "
                             "engine-time file")
        routes[sid] = points
    return entries, routes


def _sub_track(segment: dict, params: IngestParams):
    """The segment's sub-track points as an E1-5 TrimmedTrack (indices 0 to n-1) for RE-5."""
    points = []
    for p in segment["points"]:
        if not (isinstance(p, dict) and _is_number(p.get("lat")) and _is_number(p.get("lon"))
                and isinstance(p.get("time"), str)):
            raise RunRefused("content", "a sub-track point does not have lat, lon and time")
        points.append(TrackPoint(p["lat"], p["lon"], dt.datetime.fromisoformat(p["time"])))
    return geometry.TrimmedTrack(points=tuple(points), raw=tuple(points), raw_index=tuple(range(len(points))),
                                 params=params)


def _segment_comparisons(dataset: str, trips: dict[str, dict], records: dict[str, dict], engine: dict,
                         routes: dict, params: IngestParams) -> list[dict]:
    """RE-4 to RE-8 per segment, in trip and segment order. A route error is "not compared" with its code
    (RE-4); otherwise E1-5 `route_match` (RE-5) and `segment_comparison` (RE-6 to RE-8) decide, with the
    trip's E1-4 record (the fold for a pace trip, the research pace table for a holdout trip)."""
    out = []
    for trip_id in sorted(trips):
        for segment in trips[trip_id]["segments"]:
            entry = engine[(segment["from"], segment["to"])]
            base = {"dataset": dataset, "trip_id": trip_id, "from": segment["from"], "to": segment["to"]}
            if "route_error" in entry:
                out.append({**base, "compared": False, "reason": f"{REASON_ROUTE_ERROR}:{entry['route_error']}",
                            "snapshot_id": None, "errors": None})
                continue
            if trip_id not in records:
                raise RunRefused("content", "a segment's trip has no E1-4 record")
            track = _sub_track(segment, params)
            local = {"from": segment["from"], "to": segment["to"], "start_index": 0, "end_index": len(track.points) - 1}
            match = geometry.route_match(track, local, routes[entry["snapshot_id"]])
            # the same match, identified by the segment's own indices into its trimmed track
            match = {**match, "start_index": segment["start_index"], "end_index": segment["end_index"]}
            result = geometry.segment_comparison(segment, match, records[trip_id], engine_time_s=entry["engine_time_s"])
            out.append({**base, **{k: result[k] for k in ("compared", "reason", "engine_time_s", "actual_moving_s",
                                                         "actual_ride_s", "m1_moving_s", "m1_ride_s", "errors")},
                        "snapshot_id": entry["snapshot_id"]})
    return out


def engine_cells(comparisons: list[dict], n_trips: int) -> dict:
    """CL-E1-17: one cell per time definition (moving, ride) of one dataset, engine time and M1 side by
    side on the same compared segments. The trips of a cell are the distinct trips with at least one
    compared segment; fewer than 3: only the counts (segments, trips, not compared); otherwise also the
    MAPE and the mean signed error over the segments (each segment weighs the same). `n_trips` is the
    dataset's number of trips, for the trips without any compared segment."""
    compared = [c for c in comparisons if c["compared"]]
    covered = {c["trip_id"] for c in compared}
    reasons = Counter(c["reason"] for c in comparisons if not c["compared"])
    cells = {}
    for definition, (engine_key, m1_key) in ENGINE_DEFINITIONS.items():
        cell = {"n_segments": len(compared), "n_trips": len(covered),
                "not_compared": {"n_segments": sum(reasons.values()), "reasons": dict(sorted(reasons.items())),
                                 "n_trips_without_compared_segment": n_trips - len(covered)}}
        if len(covered) >= metrics.MIN_TRIPS:
            cell["models"] = {
                name: {"mape_pct": sum(abs(c["errors"][key]) for c in compared) / len(compared) * 100,
                       "mean_signed_error_pct": sum(c["errors"][key] for c in compared) / len(compared) * 100}
                for name, key in (("engine", engine_key), ("m1", m1_key))}
        cells[definition] = cell
    return cells


def _ap7(comparison: dict, header: dict) -> dict:
    """AP-7 with CL-E1-9 (R-23-8 to R-23-10): E1-4's count, mark and note, the margin_coeff and margin_basis
    of the verified header, the plan sentence of R-23-10, and with default the preset-value sentence."""
    out = metrics.conservative_count(comparison, margin_coeff=header["margin_coeff"],
                                     margin_basis=header["margin_basis"])
    out["plan_note"] = AP7_PLAN_NOTE
    if header["margin_basis"] == "default":
        out["margin_coeff_note"] = AP7_DEFAULT_COEFF_NOTE
    return out


def _report_paths(public_dir: Path, private_dir: Path, forbidden: list[Path]) -> tuple[Path, Path, Path]:
    for folder, what in ((public_dir, "public folder"), (private_dir, "private folder")):
        _check_output_folder(folder, forbidden, what)
    if _inside(public_dir, private_dir) or _inside(private_dir, public_dir):
        raise RunRefused("output_location", "the public and the private folder must be two different folders, "
                         "neither inside the other")
    paths = (public_dir / RESULTS_JSON, public_dir / RESULTS_MD, private_dir / DETAILS_FILE)
    for path in paths:
        _check_output_file(path, forbidden, "report output")
    return paths


def report(*, manifest_path, frozen_dir, geometry_path, geometry_sha256, archive_path=None, archive_sha256=None,
           engine_times_path=None, engine_times_sha256=None, snapshot_dir=None, public_dir, private_dir,
           repo_root=REPO_ROOT) -> ReportResult:
    """Scope (d). `archive_path=None` is `--pace-only`; `engine_times_path=None` is `--no-engine-times`."""
    return _guarded([None], _report, manifest_path=manifest_path, frozen_dir=frozen_dir, geometry_path=geometry_path,
                    geometry_sha256=geometry_sha256, archive_path=archive_path, archive_sha256=archive_sha256,
                    engine_times_path=engine_times_path, engine_times_sha256=engine_times_sha256,
                    snapshot_dir=snapshot_dir, public_dir=public_dir, private_dir=private_dir, repo_root=repo_root)


def _report(progress, *, manifest_path, frozen_dir, geometry_path, geometry_sha256, archive_path, archive_sha256,
            engine_times_path, engine_times_sha256, snapshot_dir, public_dir, private_dir, repo_root) -> ReportResult:
    manifest_path, frozen_dir, geometry_path = Path(manifest_path), Path(frozen_dir), Path(geometry_path)
    public_dir, private_dir, repo_root = Path(public_dir), Path(private_dir), Path(repo_root)
    if (archive_path is None) != (archive_sha256 is None):
        raise RunRefused("invalid_argument", "give the archive together with its SHA-256, or neither (--pace-only)")
    if (engine_times_path is None) != (engine_times_sha256 is None) or \
            (engine_times_path is None) != (snapshot_dir is None):
        raise RunRefused("invalid_argument", "give the engine-time file with its SHA-256 and the snapshot folder, "
                         "or none of them (--no-engine-times)")
    pace_only = archive_path is None
    forbidden = _forbidden_places(frozen_dir, manifest_path, repo_root)
    if not pace_only:
        archive_path = Path(archive_path)
        forbidden.append(archive_path.parent)                           # R-23-17
    outputs = _report_paths(public_dir, private_dir, forbidden)

    # --- every check before any output --------------------------------------------------------------
    loaded, verified = _verify_freeze(manifest_path, frozen_dir, repo_root)
    manifest, header = verified.manifest, verified.pace_header
    pace_trips = _load_geometry(geometry_path, geometry_sha256, loaded, verified)
    holdout_rows, holdout_trips = ([], {}) if pace_only else _load_archive(archive_path, archive_sha256, loaded)
    landmarks_null = manifest["landmarks"] is None
    if landmarks_null and engine_times_path is not None:
        raise RunRefused("landmarks", "the manifest has no landmark file (landmarks: null), so there are no "
                         "routing-engine times to use")
    needed = _pairs_of(pace_trips, holdout_trips)
    engine, routes = {}, {}
    if engine_times_path is not None:
        engine, routes = _load_engine_times(Path(engine_times_path), engine_times_sha256, loaded, geometry_sha256,
                                            archive_sha256, needed, Path(snapshot_dir))
    params = IngestParams()

    # --- E1-4 and E1-5 (any error stops before any output; R-23-7, R-23-9) --------------------------------
    pace_loo = metrics.loo_comparison(verified.derived_rows, list(header["trip_ids"]),
                                      min_segments=header["min_segments"])
    pace_familiarity = {t: pace_trips[t]["overlap"]["familiarity"] for t in pace_trips}
    pace_records = {t["trip_id"]: t for t in pace_loo["trips"]}
    pace = {"status": RUN, "summary": metrics.summarize(pace_loo, familiarity=pace_familiarity),
            "ap7": _ap7(pace_loo, header), "h1": metrics.h1_verdict(pace_loo)}
    if pace_only:
        holdout = {"status": NOT_RUN, "reason": HOLDOUT_NOT_RUN}
        holdout_records: dict[str, dict] = {}
        holdout_comparison = None
    else:
        holdout_comparison = metrics.holdout_comparison(holdout_rows, header, verified.pace_categories,
                                                        verified.derived_rows)
        holdout_records = {t["trip_id"]: t for t in holdout_comparison["trips"]}
        holdout_familiarity = {t: holdout_trips[t]["overlap"]["familiarity"] for t in holdout_trips}
        holdout = {"status": RUN, "n_archive_trips": len(holdout_trips),
                   "n_archive_trips_without_rows": len(set(holdout_trips) - set(holdout_records)),
                   "summary": metrics.summarize(holdout_comparison, familiarity=holdout_familiarity),
                   "ap7": _ap7(holdout_comparison, header)}

    comparisons: list[dict] = []
    if landmarks_null:
        engine_column = {"status": "not_compared", "reason": ENGINE_LANDMARKS_NULL}
    elif engine_times_path is None:
        engine_column = {"status": NOT_RUN, "reason": ENGINE_NOT_RUN}
    else:
        pace_segments = _segment_comparisons("pace_loo", pace_trips, pace_records, engine, routes, params)
        comparisons += pace_segments
        cells = {"pace_loo": engine_cells(pace_segments, len(pace_trips))}
        if pace_only:
            cells["holdout"] = {"status": NOT_RUN, "reason": HOLDOUT_NOT_RUN}
        else:
            holdout_segments = _segment_comparisons("holdout", holdout_trips, holdout_records, engine, routes, params)
            comparisons += holdout_segments
            cells["holdout"] = engine_cells(holdout_segments, len(holdout_trips))
        engine_column = {"status": RUN, "cells": cells,
                         "n_route_errors": sum(1 for e in engine.values() if "route_error" in e)}
    used = sorted({c["snapshot_id"] for c in comparisons if c["snapshot_id"] is not None})

    synthetic = manifest["data_origin"] == "synthetic"
    notes = [NOTE_TRIP, NOTE_TIMED, NOTE_SAME_TRIPS, NOTE_SMALL, NOTE_CONSERVATIVE, AP7_PLAN_NOTE, NOTE_FAMILIARITY,
             NOTE_ENGINE, NOTE_ENGINE_DEFINITIONS, NOTE_H1, NOTE_NOT_RUN] + ([NOTE_SYNTHETIC] if synthetic else [])
    results = {
        "format": RESULTS_FORMAT, "title": _title(manifest["data_origin"], RESULTS_FORMAT),
        "data_origin": manifest["data_origin"],
        "manifest": {"manifest_id": manifest["manifest_id"], "sha256": loaded.sha256,
                     "created_at": manifest["created_at"]},
        "analysis_plan": manifest["analysis_plans"]["e1"]["plan_id"],
        "research_pace": {key: manifest["research_pace"][key] for key in
                          ("pace_version", "category_scheme", "min_segments", "method", "margin_coeff",
                           "margin_basis", "n_trips")},
        "archive_sha256": archive_sha256,
        "snapshot_ids": used,
        "notes": notes,
        "pace_loo": pace,
        "holdout": holdout,
        "route_engine": engine_column,
    }
    details = {"format": DETAILS_FORMAT, "title": _title(manifest["data_origin"], DETAILS_FORMAT),
               "data_origin": manifest["data_origin"], "manifest_id": manifest["manifest_id"],
               "manifest_sha256": loaded.sha256, "trips": _trip_details(pace_loo, pace_familiarity, holdout_comparison,
                                                                        holdout_trips),
               "segments": comparisons}
    json_bytes = _encode(results, "public results", indent=2)
    md_bytes = _markdown_bytes(results)
    details_bytes = _encode(details, "per-trip details")

    # --- the outputs, once each -------------------------------------------------------------------
    json_path, md_path, details_path = outputs
    digests = []
    for n, (path, data, what) in enumerate(((json_path, json_bytes, "public results (JSON)"),
                                            (md_path, md_bytes, "public results (Markdown)"),
                                            (details_path, details_bytes, "per-trip details"))):
        digests.append(_write_once(path, data, what, earlier=n))
    return ReportResult(len(pace_trips), len(holdout_trips), digests[0], digests[1], digests[2], results)


def _trip_details(pace_loo: dict, pace_familiarity: dict, holdout_comparison: dict | None,
                  holdout_trips: dict) -> list[dict]:
    """The private per-trip details: trip ids with their comparison records and familiarity."""
    out = []
    for dataset, comparison, trips in (("pace_loo", pace_loo, None), ("holdout", holdout_comparison, holdout_trips)):
        if comparison is None:
            continue
        for t in comparison["trips"]:
            familiarity = pace_familiarity[t["trip_id"]] if trips is None else trips[t["trip_id"]]["overlap"]["familiarity"]
            out.append({"dataset": dataset, "trip_id": t["trip_id"], "familiarity": familiarity,
                        "compared": t["compared"], "reason": t["reason"], "groups": t["groups"],
                        "n_excluded_segments": t["n_excluded_segments"],
                        "excluded_length_share": t["excluded_length_share"]})
    return out


# --- the Markdown rendering of the public results ----------------------------------------------------------
def _fmt(value, digits: int = 2) -> str:
    if value is None:
        return "-"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _md_layers(summary: dict) -> list[str]:
    lines = []
    for layer, data in summary["layers"].items():
        nc = data["not_compared"]
        reasons = ", ".join(f"{k}: {v}" for k, v in nc["reasons"].items()) or "none"
        lines += [f"#### Layer `{layer}`", "",
                  f"- trips: {data['n_trips']}; compared: {data['n_compared']}; not compared: {nc['n_trips']} "
                  f"(reasons: {reasons})"]
        excluded = data["excluded_segments"]
        if "n_excluded_segments" in excluded:
            lines.append(f"- excluded segments of the compared trips: {excluded['n_excluded_segments']}; median "
                         f"share of the trimmed length excluded: {_fmt(excluded['median_excluded_length_share'], 3)}")
        else:
            lines.append(f"- excluded segments: only the trip count is listed ({excluded['n_trips']} trips; AP-9)")
        lines += ["", "| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | "
                      "optimistic trips |", "| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |"]
        for comparison, groups in data["comparisons"].items():
            for group, cell in groups.items():
                if "models" not in cell:
                    lines.append(f"| {comparison} | {group} | {cell['n_trips']} | (counts only, AP-9) | - | - | - | - |")
                    continue
                for model, m in cell["models"].items():
                    lines.append(f"| {comparison} | {group} | {cell['n_trips']} | {model.upper()} | "
                                 f"{_fmt(m['mae_s'] / 60)} | {_fmt(m['mape_pct'])} | "
                                 f"{_fmt(m['mean_signed_error_pct'])} | {m['n_optimistic']} |")
        lines.append("")
    return lines


def _md_ap7(ap7: dict) -> list[str]:
    lines = [f"- margin_coeff: {_fmt(ap7['margin_coeff'])}; margin_basis: `{ap7['margin_basis']}`"]
    if "margin_coeff_note" in ap7:
        lines.append(f"- {ap7['margin_coeff_note']}")
    within = ap7.get("n_within")
    lines.append(f"- compared trips: {ap7['n_trips']}; within: "
                 f"{'(counts only, AP-9)' if within is None else within}; "
                 f"by construction: {_fmt(ap7['by_construction'])}")
    lines += [f"- {ap7['note']}", f"- {ap7['plan_note']}", ""]
    return lines


def _md_engine(column: dict) -> list[str]:
    if column["status"] != RUN:
        return [f"- {column['reason']}", ""]
    lines = [f"- route errors: {column['n_route_errors']}", ""]
    for dataset, cells in column["cells"].items():
        lines.append(f"### `{dataset}`")
        lines.append("")
        if cells.get("status") == NOT_RUN:
            lines += [f"- {cells['reason']}", ""]
            continue
        lines += ["| time definition | compared segments | trips | not compared segments | trips without a "
                  "compared segment | reasons | engine MAPE (%) | engine mean signed error (%) | M1 MAPE (%) | "
                  "M1 mean signed error (%) |",
                  "| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |"]
        for definition, cell in cells.items():
            nc = cell["not_compared"]
            reasons = ", ".join(f"{k}: {v}" for k, v in nc["reasons"].items()) or "none"
            models = cell.get("models")
            values = ["-"] * 4 if models is None else [
                _fmt(models["engine"]["mape_pct"]), _fmt(models["engine"]["mean_signed_error_pct"]),
                _fmt(models["m1"]["mape_pct"]), _fmt(models["m1"]["mean_signed_error_pct"])]
            lines.append(f"| {definition} | {cell['n_segments']} | {cell['n_trips']} | {nc['n_segments']} | "
                         f"{nc['n_trips_without_compared_segment']} | {reasons} | {' | '.join(values)} |")
        lines.append("")
    return lines


def _markdown_bytes(results: dict) -> bytes:
    m, rp = results["manifest"], results["research_pace"]
    lines = [f"# {results['title']}", "",
             f"- data_origin: `{results['data_origin']}`",
             f"- freeze manifest: `{m['manifest_id']}`, SHA-256 (rule T) `{m['sha256']}`, created_at `{m['created_at']}`",
             f"- analysis plan: `{results['analysis_plan']}`",
             f"- research pace table: `{rp['pace_version']}`, `{rp['category_scheme']}`, min_segments "
             f"{rp['min_segments']}, method `{rp['method']}`, {rp['n_trips']} trips",
             f"- holdout archive SHA-256: {'NOT RUN' if results['archive_sha256'] is None else '`' + results['archive_sha256'] + '`'}",
             f"- route snapshots used: {', '.join(f'`{s}`' for s in results['snapshot_ids']) or 'none'}",
             "", "## Notes", ""]
    lines += [f"- {note}" for note in results["notes"]]
    pace = results["pace_loo"]
    lines += ["", "## Pace trips, leave one trip out", ""]
    lines += _md_layers(pace["summary"])
    lines += ["### AP-7 conservative-estimate count", ""] + _md_ap7(pace["ap7"])
    h1 = pace["h1"]
    lines += ["### H1", "", f"- verdict: `{h1['verdict']}`; trips: {h1['n_trips']} ({h1['comparison']}, {h1['group']})"]
    if "mape_m1_pct" in h1:
        lines.append(f"- MAPE M1: {_fmt(h1['mape_m1_pct'])} %; MAPE B0: {_fmt(h1['mape_b0_pct'])} %")
    lines += [f"- {h1['note']}", ""]
    holdout = results["holdout"]
    lines += ["## Holdout trips", ""]
    if holdout["status"] != RUN:
        lines += [f"- {holdout['reason']}", ""]
    else:
        lines += [f"- archive trips: {holdout['n_archive_trips']}; without any derived row: "
                  f"{holdout['n_archive_trips_without_rows']}", ""]
        lines += _md_layers(holdout["summary"])
        lines += ["### AP-7 conservative-estimate count", ""] + _md_ap7(holdout["ap7"])
    lines += ["## Routing-engine column", ""] + _md_engine(results["route_engine"])
    return _text_bytes("\n".join(lines).rstrip("\n") + "\n")


# --- command line -------------------------------------------------------------------------------------------
PROG = "run_e1.py"  # fixed: argparse would otherwise derive it from sys.argv[0], which may hold a path
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "
_GROUP_REQUIRED_ERROR = "one of the arguments "


class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed (as `freeze.py` and `holdout_eval.py`):
    only the option name and the kind of problem, never a value, an unknown argument's text or a path."""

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
    return "unrecognized, missing or extra arguments (not shown); see --help"


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="E1 Lite run program (SPEC-E1 E1-7). Prints counts and SHA-256 only.")
    sub = parser.add_subparsers(dest="command", required=True, parser_class=_SafeArgumentParser)

    def common(p):
        p.add_argument("--manifest", type=Path, required=True, help="freeze manifest file")
        p.add_argument("--frozen-dir", type=Path, required=True, help="folder of the two frozen tables")

    def archive(p):
        group = p.add_mutually_exclusive_group(required=True)
        group.add_argument("--archive", type=Path, help="holdout archive (e1-holdout-archive/1)")
        group.add_argument("--pace-only", action="store_true", help="explicitly: no holdout archive")
        p.add_argument("--archive-sha256", help="SHA-256 of the archive (printed by the holdout evaluation)")

    p = sub.add_parser("pace-geometry", allow_abbrev=False, help="familiarity and segments of the pace trips")
    common(p)
    p.add_argument("--gpx-dir", type=Path, required=True, help="GPX folder")
    p.add_argument("--trip-manifest", type=Path, required=True, help="trip manifest")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--landmarks", type=Path, help="landmark file recorded in the manifest")
    group.add_argument("--no-landmarks", action="store_true", help="explicitly: no landmark file")
    p.add_argument("--out", type=Path, required=True, help="new geometry file outside version control")

    p = sub.add_parser("engine-pairs", allow_abbrev=False, help="the directed landmark pairs to fetch")
    common(p)
    p.add_argument("--geometry", type=Path, required=True, help="geometry file of pace-geometry")
    p.add_argument("--geometry-sha256", required=True, help="SHA-256 printed by pace-geometry")
    archive(p)
    p.add_argument("--out", type=Path, required=True, help="new pairs file")

    p = sub.add_parser("fetch-engine-times", allow_abbrev=False, help="routing-engine times of the pairs")
    common(p)
    p.add_argument("--landmarks", type=Path, required=True, help="landmark file recorded in the manifest")
    p.add_argument("--pairs", type=Path, required=True, help="pairs file of engine-pairs")
    p.add_argument("--pairs-sha256", required=True, help="SHA-256 printed by engine-pairs")
    p.add_argument("--snapshot-dir", type=Path, required=True, help="existing route snapshot folder outside git")
    p.add_argument("--out", type=Path, required=True, help="new engine-time file")

    p = sub.add_parser("report", allow_abbrev=False, help="public results and private per-trip details")
    common(p)
    p.add_argument("--geometry", type=Path, required=True, help="geometry file of pace-geometry")
    p.add_argument("--geometry-sha256", required=True, help="SHA-256 printed by pace-geometry")
    archive(p)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--engine-times", type=Path, help="engine-time file of fetch-engine-times")
    group.add_argument("--no-engine-times", action="store_true", help="explicitly: no routing-engine times")
    p.add_argument("--engine-times-sha256", help="SHA-256 printed by fetch-engine-times")
    p.add_argument("--snapshot-dir", type=Path, help="route snapshot folder of fetch-engine-times")
    p.add_argument("--public-dir", type=Path, required=True, help="existing folder for the public results")
    p.add_argument("--private-dir", type=Path, required=True, help="another existing folder, outside git")
    return parser


def _run(args) -> list[str]:
    """One subcommand; returns the standard-output lines (counts and SHA-256 only)."""
    if args.command == "pace-geometry":
        r = pace_geometry(manifest_path=args.manifest, frozen_dir=args.frozen_dir, gpx_dir=args.gpx_dir,
                          trip_manifest_path=args.trip_manifest,
                          landmarks_path=None if args.no_landmarks else args.landmarks, out_path=args.out)
        return [f"pace trips: {r.pace_trips}", f"segments: {r.segments}", f"geometry sha256: {r.geometry_sha256}"]
    if args.command in ("engine-pairs", "report") and args.pace_only != (args.archive_sha256 is None):
        raise RunRefused("invalid_arguments", "--archive needs --archive-sha256, and --pace-only takes neither")
    if args.command == "engine-pairs":
        r = engine_pairs(manifest_path=args.manifest, frozen_dir=args.frozen_dir, geometry_path=args.geometry,
                         geometry_sha256=args.geometry_sha256, archive_path=args.archive,
                         archive_sha256=args.archive_sha256, out_path=args.out)
        return [f"pairs: {r.pairs}", f"pairs sha256: {r.pairs_sha256}"]
    if args.command == "fetch-engine-times":
        from moto_copilot.routing import http_transport  # the real transport, imported only here
        r = fetch_engine_times(manifest_path=args.manifest, frozen_dir=args.frozen_dir, landmarks_path=args.landmarks,
                               pairs_path=args.pairs, pairs_sha256=args.pairs_sha256, snapshot_dir=args.snapshot_dir,
                               out_path=args.out, transport=http_transport.https_transport)
        return [f"pairs: {r.pairs}", f"snapshots: {r.snapshots}", f"route errors: {r.route_errors}",
                f"engine times sha256: {r.engine_times_sha256}"]
    with_engine = not args.no_engine_times
    if with_engine != (args.engine_times_sha256 is not None) or with_engine != (args.snapshot_dir is not None):
        raise RunRefused("invalid_arguments", "--engine-times needs --engine-times-sha256 and --snapshot-dir, and "
                         "--no-engine-times takes neither")
    r = report(manifest_path=args.manifest, frozen_dir=args.frozen_dir, geometry_path=args.geometry,
               geometry_sha256=args.geometry_sha256, archive_path=args.archive, archive_sha256=args.archive_sha256,
               engine_times_path=args.engine_times, engine_times_sha256=args.engine_times_sha256,
               snapshot_dir=args.snapshot_dir, public_dir=args.public_dir, private_dir=args.private_dir)
    return [f"pace trips: {r.pace_trips}", f"holdout trips: {r.holdout_trips}",
            f"results json sha256: {r.results_json_sha256}", f"results markdown sha256: {r.results_md_sha256}",
            f"trip details sha256: {r.details_sha256}"]


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        lines = _run(args)
    except RunRefused as error:  # messages carry no value, path or trip id
        print(f"{stage_text(error)}: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # anything else: the type only, its message may hold a path
        print(f"failed ({type(error).__name__})", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
