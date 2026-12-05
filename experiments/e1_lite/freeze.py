"""E1 Lite freeze script (SPEC-E1 E1-3, Issue #19): write the research pace table, the public derived
segment table and the freeze manifest, once each.

    PYTHONPATH=src python experiments/e1_lite/freeze.py \
        --derived <private derived segment table> --trip-manifest <trip manifest> \
        --out-dir <existing folder> --research-number <N> --plan experiments/e1_lite/ANALYSIS_PLAN.md \
        --plan-id E1-AP-v1 --manifest-id FM-<YYYYMMDD>-<NN> --manifest-out <dir>/FM-<YYYYMMDD>-<NN>.json \
        (--landmarks <landmarks.json> --landmarks-basis public12|public12+c1 | --no-landmarks) \
        --data-origin real|synthetic

What it does (SPEC-E1 DD-E1-5, DD-E1-6, FM-1 to FM-6; CL-E1-1, CL-E1-4, CL-E1-6, CL-E1-7, CL-E1-11 to
CL-E1-14):
- It reads the private derived segment table that the `ingest` rebuild wrote (contract 1, private
  version, only pace trips) and the trip manifest, of which it uses only `trip_id` and `trip_role`.
  Both are parsed with the strict JSON parser of E1-2. It opens no GPX file, and it has no
  parameter that takes one.
- Every check runs first, in memory: the input shapes, contract 1, that every row is a pace row,
  that the rows' trips are exactly the manifest's pace trips, that no trip is both pace and holdout,
  that the rows carry the current `IngestParams().ingest_version`, that none of the three output
  files exists, where the outputs go, the plan path and the landmark file's name, the pace table
  (built in memory with `pace.build_pace_table`, min_segments 30, and checked against contract 3)
  and the manifest's format. Any failure refuses before anything is written (fail closed).
- Two identity checks belong to the same step (CL-E1-11, CL-E1-12). `manifest_id` is given by the
  caller, never taken from a file name; the manifest's file name must be exactly
  `<manifest_id>.json`, and its `<YYYYMMDD>` must be the date of the manifest's own `created_at` in
  +08:00. `plan_id` is given by the caller too and must equal the one `plan_id: E1-AP-v<N>`
  declaration of the plan file, read from the same bytes that are hashed (rule T). The text
  `plan_id:` must occur exactly once in the plan, and that occurrence is a declaration only at the
  start of the text or after a character that is not an ASCII letter, digit, `_` or `-` (so
  `old_plan_id:` is not one).
- Then it writes, in this order and each only if it does not exist: the public derived segment
  table `derived-public-<NN>.json` (`{"derived_segments": rows}`, UTF-8, LF only), the research
  pace table `research-<NN>.json` through `pace.create_pace_table(kind="research", min_segments=30)`,
  and the freeze manifest. Nothing is overwritten.
- Last, it checks what it wrote with the E1-2 functions: the manifest file's own SHA-256 (rule T),
  the format, FM-8 items 1 to 5 and the landmark file.
- It prints only trip counts and the SHA-256 of each written file: no trip id, coordinate,
  date-time or path. A refusal is reported on standard error by its rule, without the value.

`min_segments` (30) and `method` (median_unweighted) are fixed (SPEC-E1 AP-4, E1-3 AC(1)); no
parameter changes them. A synthetic manifest (`data_origin: synthetic`) is never written into
`experiments/freeze/`, nor are the two tables written with it (DD-E1-6, CL-E1-13). The holdout list
hash is the FM-5 hash of the trip manifest's holdout entries; the holdout trips never enter the pace
table. The script does not check that the trip roles have been confirmed, nor that the holdout list
hash equals the value of the real list: both belong to SPEC-E1 G-4, which is the acceptor's.

This script does not decide whether a real freeze may run: running it on real data is SPEC-E1 G-8
to G-11, reserved for the acceptor (RB-7). Any number it produces from synthetic data is not an
E1 Lite result.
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

from moto_copilot.contracts import validate_derived_segments, validate_pace_table, validate_public_private_pair
from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest.segments import IngestParams, to_public
from moto_copilot.pace.table import METHOD, build_pace_table, create_pace_table

REPO_ROOT = Path(__file__).resolve().parents[2]
FREEZE_DIRECTORY = "experiments/freeze"  # FM-1: where the official manifests are committed
MIN_SEGMENTS = 30                        # SPEC-E1 AP-4; not a parameter
PACE = "pace"
HOLDOUT = "holdout"
TAIPEI = dt.timezone(dt.timedelta(hours=8))
_RESEARCH_FILE_ANY = re.compile(r"research-([0-9]{2,})\.json", re.IGNORECASE)
PLAN_ID_MARK = "plan_id:"  # CL-E1-12: exactly one occurrence in the plan text
_WORD_CHARACTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")  # CL-E1-12, CL-E1-14
_PLAN_DECLARATION = re.compile(r"plan_id: (E1-AP-v[1-9][0-9]*)(?![A-Za-z0-9_-])")


def _now() -> dt.datetime:
    """The clock, read once per freeze for created_at and built_at."""
    return dt.datetime.now(TAIPEI)


class FreezeRefused(Exception):
    """The freeze was refused. `reason` names the rule; the message never carries a trip id, a
    path, a file name or an input value. `written` is True only when the refusal came after the
    first file was written (the self-check), and then the files are left as they are."""

    def __init__(self, reason: str, message: str, *, written: bool = False):
        super().__init__(f"freeze refused ({reason}): {message}")
        self.reason = reason
        self.written = written


@dataclass(frozen=True)
class FreezeResult:
    pace_trips: int
    holdout_trips: int
    derived_sha256: str   # rule B of the written public derived segment table
    research_sha256: str  # rule B of the written research pace table
    manifest_sha256: str  # rule T of the written manifest (the same as rule B: LF only)
    manifest: dict


# --- helpers --------------------------------------------------------------------------------
def _same_path(a: Path, b: Path) -> bool:
    return os.path.normcase(str(a.resolve())) == os.path.normcase(str(b.resolve()))


def _inside(path: Path, directory: Path) -> bool:
    """True when `path` is `directory` or below it (resolved, case as the system compares it)."""
    child = os.path.normcase(str(path.resolve()))
    parent = os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:  # different drives
        return False


def _read_strict_json(path: Path, what: str):
    if not path.is_file():
        raise FreezeRefused("input_missing", f"the {what} does not exist or is not a regular file")
    try:
        data = path.read_bytes()
    except OSError:
        raise FreezeRefused("input_unreadable", f"the {what} cannot be read") from None
    try:
        return fm.parse_strict_json(data)  # CL-E1-6, R-19-8: duplicate keys and non-finite numbers refused
    except ValueError:
        raise FreezeRefused("input_unreadable", f"the {what} is not strict UTF-8 JSON (duplicate key, "
                            f"non-finite number or not JSON)") from None


def _private_rows(path: Path) -> list[dict]:
    """R-19-5: an object with exactly the key `derived_segments`, whose value is a list of objects."""
    parsed = _read_strict_json(path, "private derived segment table")
    if not isinstance(parsed, dict) or set(parsed) != {"derived_segments"}:
        raise FreezeRefused("input_shape", "the private derived segment table is not an object with exactly "
                            "the key derived_segments")
    rows = parsed["derived_segments"]
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise FreezeRefused("input_shape", "derived_segments is not a list of objects")
    if not rows:
        raise FreezeRefused("input_shape", "the private derived segment table has no row")
    return rows


def _trip_roles(path: Path) -> tuple[set[str], set[str]]:
    """The pace and holdout trip ids of the trip manifest. Only trip_id and trip_role are read
    (DD-E1-5). A trip listed twice, in particular as both pace and holdout, is refused."""
    parsed = _read_strict_json(path, "trip manifest")
    trips = parsed.get("trips") if isinstance(parsed, dict) else None
    if not isinstance(trips, list):
        raise FreezeRefused("trip_manifest", "the trip manifest is not an object with a list of trips")
    roles: dict[str, list[str]] = {}
    for trip in trips:
        if not (isinstance(trip, dict) and isinstance(trip.get("trip_id"), str) and trip["trip_id"]
                and isinstance(trip.get("trip_role"), str) and trip["trip_role"]):
            raise FreezeRefused("trip_manifest", "a trip manifest entry has no trip_id or trip_role string")
        roles.setdefault(trip["trip_id"], []).append(trip["trip_role"])
    if any({PACE, HOLDOUT} <= set(found) for found in roles.values()):
        raise FreezeRefused("role_overlap", "the trip manifest lists a trip as both pace and holdout")
    if any(len(found) > 1 for found in roles.values()):
        raise FreezeRefused("trip_manifest", "the trip manifest lists a trip more than once")
    pace = {trip_id for trip_id, found in roles.items() if found == [PACE]}
    holdout = {trip_id for trip_id, found in roles.items() if found == [HOLDOUT]}
    if not pace:
        raise FreezeRefused("trip_manifest", "the trip manifest has no pace trip")
    return pace, holdout


def _check_rows(private: list[dict], pace_ids: set[str]) -> list[dict]:
    """AC(2) and contract 1. Returns the public rows (`ingest.to_public`)."""
    if any(row.get("trip_role") != PACE for row in private):
        raise FreezeRefused("non_pace_row", "the derived segment table has a row that is not pace")
    if {row.get("trip_id") for row in private} != pace_ids:
        raise FreezeRefused("trip_set_mismatch", "the derived segment table's trips are not the trip manifest's "
                            "pace trips")
    try:
        violations = validate_derived_segments(private, "private")
        public = to_public(private)
        violations += validate_derived_segments(public, "public")
        violations += validate_public_private_pair(public, private)
    except (TypeError, ValueError, KeyError, AttributeError, OverflowError, RecursionError):
        raise FreezeRefused("contract_violation", "contract 1 could not be checked on the input values") from None
    if violations:
        raise FreezeRefused("contract_violation", f"the derived segment table breaks contract 1 "
                            f"({len(violations)} violation(s))")
    versions = {row.get("ingest_version") for row in public}
    if versions != {IngestParams().ingest_version}:  # R-19-9: the tracked constant only
        raise FreezeRefused("ingest_version", "the rows' ingest_version is not the one of IngestParams()")
    return public


def _check_output_location(out_dir: Path, manifest_path: Path, data_origin: str, repo_root: Path) -> None:
    """DD-E1-6: a synthetic manifest (and its tables) never goes into experiments/freeze/, of the
    given repository or of the repository this script lives in."""
    if data_origin == "synthetic":
        for root in {repo_root.resolve(), REPO_ROOT}:
            freeze_dir = root.joinpath(*FREEZE_DIRECTORY.split("/"))
            if _inside(manifest_path, freeze_dir) or _inside(out_dir, freeze_dir):
                raise FreezeRefused("synthetic_in_freeze_directory", "a synthetic freeze is never written into "
                                    "experiments/freeze/")
    if not out_dir.is_dir():
        raise FreezeRefused("output_directory", "the output directory does not exist (it is never created here)")
    if not manifest_path.parent.is_dir():
        raise FreezeRefused("output_directory", "the manifest's directory does not exist (it is never created here)")


def _check_not_existing(out_dir: Path, number: int, research_name: str, derived_name: str,
                        manifest_path: Path) -> None:
    """AC(3), SB2-T13: nothing is overwritten. A research table with the same number in any digit
    width counts as the same version, as in `pace.create_pace_table`."""
    for path in out_dir.iterdir():
        match = _RESEARCH_FILE_ANY.fullmatch(path.name)
        if match and int(match.group(1)) == number:
            raise FreezeRefused("already_exists", "this research- version already exists; it is not overwritten")
    targets = (out_dir / research_name, out_dir / derived_name)
    if any(path.exists() for path in targets):
        raise FreezeRefused("already_exists", "an output file already exists; it is not overwritten")
    if manifest_path.exists():
        raise FreezeRefused("already_exists", "the freeze manifest already exists; it is not overwritten")
    if any(_same_path(manifest_path, path) for path in targets):
        raise FreezeRefused("already_exists", "the manifest path is the path of another output file")


def _declared_plan_id(data: bytes) -> str | None:
    """CL-E1-12 item 2: the plan's own declaration, or None. The bytes are normalised as rule T does
    (every CR LF to LF, once) and decoded as strict UTF-8; the ASCII text `plan_id:` must occur exactly
    once in the whole text (an occurrence inside another word counts), followed by one space and
    `E1-AP-v<N>`, and after `<N>` the end of the text or a character that is not an ASCII letter,
    digit, `_` or `-`. CL-E1-14: that one occurrence is a declaration only at the start of the text
    or after a character that is not an ASCII letter, digit, `_` or `-`; inside another word
    (`old_plan_id:`, `x-plan_id:`, `1plan_id:`) it is not, and the plan has no declaration."""
    try:
        text = data.replace(b"\r\n", b"\n").decode("utf-8")
    except UnicodeDecodeError:
        return None
    if text.count(PLAN_ID_MARK) != 1:
        return None
    at = text.index(PLAN_ID_MARK)
    if at > 0 and text[at - 1] in _WORD_CHARACTERS:
        return None
    match = _PLAN_DECLARATION.match(text, at)
    return match.group(1) if match else None


def _plan_record(plan_path: Path, plan_id: str, repo_root: Path) -> dict:
    """FG-7, R-19-9: the plan file must be at the analysis plan path allowed for plan_id, below
    the repository root; its SHA-256 is rule T (R-19-1). Then R-19-14 (CL-E1-12): the plan's own
    declaration, judged on the same bytes that are hashed, must equal plan_id."""
    allowed = [p for p in fm.plan_paths(plan_id) if _same_path(plan_path, repo_root.joinpath(*p.split("/")))]
    if not allowed:
        raise FreezeRefused("plan_location", "the analysis plan is not at the plan path allowed for its plan_id")
    if not plan_path.is_file():
        raise FreezeRefused("plan_location", "the analysis plan does not exist or is not a regular file")
    try:
        data = plan_path.read_bytes()  # read once: the hash and the declaration use these bytes
    except OSError:
        raise FreezeRefused("plan_location", "the analysis plan cannot be read") from None
    if _declared_plan_id(data) != plan_id:
        raise FreezeRefused("plan_declaration", "the analysis plan does not declare exactly one plan_id equal to "
                            "the given plan_id")
    return {"plan_id": plan_id, "path": allowed[0], "sha256": fm.rule_t_sha256(data)}


def _landmarks_record(landmarks_path: Path | None, landmarks_basis: str | None) -> dict | None:
    """FG-4, R-19-9, CL-E1-1: with no landmark file, `null`; otherwise the file must be named
    landmarks.json, it is hashed by its raw bytes (rule B) and its content is not parsed."""
    if landmarks_path is None:
        if landmarks_basis is not None:
            raise FreezeRefused("landmarks", "a landmark list basis was given without a landmark file")
        return None
    if landmarks_path.name != fm.LANDMARKS_FILE:
        raise FreezeRefused("landmarks", f"the landmark file is not named {fm.LANDMARKS_FILE}")
    if landmarks_basis not in fm.LANDMARK_LIST_BASES:
        raise FreezeRefused("landmarks", f"the landmark list basis is not one of {', '.join(fm.LANDMARK_LIST_BASES)}")
    if not landmarks_path.is_file():
        raise FreezeRefused("landmarks", "the landmark file does not exist or is not a regular file")
    try:
        digest = fm.rule_b_file_sha256(landmarks_path)
    except OSError:
        raise FreezeRefused("landmarks", "the landmark file cannot be read") from None
    return {"file": fm.LANDMARKS_FILE, "sha256": digest, "list_basis": landmarks_basis}


def _derived_text(public: list[dict]) -> str:
    """R-19-4: exactly one key, no NaN or infinity (allow_nan=False), LF only."""
    return json.dumps({"derived_segments": public}, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def _manifest(*, manifest_id: str, created_at: str, data_origin: str, header: dict, research_name: str,
              research_sha256: str, derived_name: str, derived_sha256: str, n_rows: int, ingest_version: str,
              holdout_count: int, holdout_sha256: str, plan: dict, code_files: dict, landmarks: dict | None) -> dict:
    """The manifest of format 1. Every research_pace value comes from the pace table header (R-19-9)."""
    research = {field: header[field] for field in fm.HEADER_FIELDS}
    research.update(file=research_name, sha256=research_sha256)
    return {
        "format": fm.FORMAT,
        "manifest_id": manifest_id,
        "created_at": created_at,
        "data_origin": data_origin,
        "research_pace": research,
        "derived_segments": {"file": derived_name, "sha256": derived_sha256, "version": fm.DERIVED_VERSION,
                             "n_rows": n_rows, "ingest_version": ingest_version},
        "holdout": {"count": holdout_count, "list_sha256": holdout_sha256, "rule": fm.HOLDOUT_RULE},
        "analysis_plans": {"e1": plan},
        "code": {"normalization": fm.NORMALIZATION, "files": code_files},
        "landmarks": landmarks,
        "route_snapshots": [],  # FM-7: E1 uses no route snapshot (DD-E1-3)
    }


def verify_written_freeze(manifest_path, manifest_sha256: str, out_dir, repo_root,
                          landmarks_path) -> fm.VerifiedFreeze:
    """The self-check with the E1-2 functions only: the manifest file's own SHA-256 (rule T) and
    format, FM-8 items 1 to 5 on the tables in `out_dir` and the code and plan under `repo_root`,
    and the landmark file (None for an explicit "no landmark file")."""
    loaded = fm.verify_manifest_file_sha256(manifest_path, manifest_sha256)
    verified = fm.verify_freeze(loaded.manifest, out_dir, repo_root)
    fm.verify_landmarks_file(loaded.manifest, landmarks_path)
    return verified


# --- the freeze -----------------------------------------------------------------------------
def freeze(*, derived_path, trip_manifest_path, out_dir, research_number: int, plan_path, plan_id: str,
           manifest_id: str, manifest_path, landmarks_path, landmarks_basis, data_origin: str,
           repo_root=REPO_ROOT, now: dt.datetime | None = None) -> FreezeResult:
    """Run the freeze. Every argument is required except `repo_root` (where the plan path and the
    FM-6 code are resolved) and `now` (the time recorded as created_at and built_at). Pass
    `landmarks_path=None, landmarks_basis=None` for an explicit "no landmark file".

    Raises FreezeRefused; before the first write when any check fails."""
    derived_path, trip_manifest_path = Path(derived_path), Path(trip_manifest_path)
    out_dir, plan_path, manifest_path = Path(out_dir), Path(plan_path), Path(manifest_path)
    repo_root = Path(repo_root)
    landmarks_path = None if landmarks_path is None else Path(landmarks_path)

    # --- every check, in memory; nothing is written in this part ---------------------------
    if data_origin not in fm.DATA_ORIGINS:
        raise FreezeRefused("invalid_argument", f"data_origin is not one of {', '.join(fm.DATA_ORIGINS)}")
    if not isinstance(research_number, int) or isinstance(research_number, bool) or research_number < 0:
        raise FreezeRefused("invalid_argument", "the research- number is not a non-negative integer")
    moment = (now or _now())
    if moment.tzinfo is None:
        raise FreezeRefused("invalid_argument", "the time must be timezone-aware")
    moment = moment.astimezone(TAIPEI).replace(microsecond=0)
    pace_version = f"research-{research_number:02d}"
    research_name = fm.research_pace_file_name(pace_version)    # FG-2, R-18-10
    derived_name = fm.derived_segments_file_name(pace_version)  # FG-3, R-18-10

    _check_output_location(out_dir, manifest_path, data_origin, repo_root)
    _check_not_existing(out_dir, research_number, research_name, derived_name, manifest_path)
    private = _private_rows(derived_path)
    pace_ids, holdout_ids = _trip_roles(trip_manifest_path)
    public = _check_rows(private, pace_ids)
    plan = _plan_record(plan_path, plan_id, repo_root)
    landmarks = _landmarks_record(landmarks_path, landmarks_basis)
    try:
        code_files = fm.code_fingerprint(repo_root)
    except OSError:
        raise FreezeRefused("code_scope", "the FM-6 code scope cannot be listed or read") from None
    trip_ids = sorted(pace_ids)
    try:
        header, categories = build_pace_table(public, trip_ids, pace_version=pace_version,
                                              min_segments=MIN_SEGMENTS, built_at=moment)
        pace_violations = validate_pace_table(header, categories, public)
    except ValueError:
        raise FreezeRefused("pace_table", "the research pace table cannot be built from these rows") from None
    if pace_violations or header["method"] != METHOD or header["min_segments"] != MIN_SEGMENTS:
        raise FreezeRefused("pace_table", "the research pace table does not conform to contract 3")
    derived_text = _derived_text(public)
    try:
        holdout_sha256 = fm.holdout_list_sha256(holdout_ids)  # FM-5, from the trip manifest's holdout entries
    except ValueError:
        raise FreezeRefused("trip_manifest", "the holdout trip ids do not identify one list (FM-5)") from None
    common = dict(manifest_id=manifest_id, created_at=moment.isoformat(), data_origin=data_origin,
                  research_name=research_name, derived_name=derived_name, n_rows=len(public),
                  ingest_version=IngestParams().ingest_version, holdout_count=len(holdout_ids),
                  holdout_sha256=holdout_sha256, plan=plan, code_files=code_files, landmarks=landmarks)
    # The manifest with the in-memory values: its format is checked before anything is written.
    # The research table's hash is not known before create_pace_table writes it; any 64-hex value
    # stands in for it here, the format check does not depend on which.
    draft = _manifest(header=header, research_sha256="0" * 64,
                      derived_sha256=fm.rule_b_sha256(derived_text.encode("utf-8")), **common)
    violations = fm.manifest_violations(draft)
    if violations:
        raise FreezeRefused("manifest_format", f"the freeze manifest would not conform to format 1: "
                            f"{'; '.join(violations)}")
    # CL-E1-11 (R-19-12, R-19-13): manifest_id is the caller's; it is checked, never derived.
    if manifest_path.name != f"{manifest_id}.json":
        raise FreezeRefused("manifest_name", "the manifest file name is not exactly <manifest_id>.json")
    if manifest_id[len("FM-"):len("FM-") + 8] != draft["created_at"][:10].replace("-", ""):
        raise FreezeRefused("manifest_date", "the manifest_id date is not the date of created_at in +08:00")

    # --- writes, each create-only ----------------------------------------------------------
    try:
        fm.write_text_once(out_dir / derived_name, derived_text)
    except OSError:
        raise FreezeRefused("write_failed", "the public derived segment table could not be created") from None
    try:
        path, written_header, written_categories = create_pace_table(
            out_dir, public, trip_ids, kind="research", min_segments=MIN_SEGMENTS, built_at=moment,
            number=research_number)
    except (OSError, ValueError):
        raise FreezeRefused("write_failed", "the research pace table could not be created", written=True) from None
    if path.name != research_name or written_header != header or written_categories != categories:
        raise FreezeRefused("self_check", "the written research pace table differs from the one checked",
                            written=True)
    derived_sha256 = fm.rule_b_file_sha256(out_dir / derived_name)  # R-19-1: read back, rule B
    research_sha256 = fm.rule_b_file_sha256(path)
    manifest = _manifest(header=written_header, research_sha256=research_sha256, derived_sha256=derived_sha256,
                         **common)
    try:
        manifest_sha256 = fm.write_manifest_once(manifest_path, manifest)
    except (OSError, fm.FreezeVerificationError):
        raise FreezeRefused("write_failed", "the freeze manifest could not be created", written=True) from None

    # --- self-check with the E1-2 functions ------------------------------------------------
    try:
        verified = verify_written_freeze(manifest_path, manifest_sha256, out_dir, repo_root, landmarks_path)
    except fm.FreezeVerificationError as error:
        raise FreezeRefused("self_check", f"the written freeze does not verify ({error.reason})",
                            written=True) from None
    if verified.pace_header != written_header:
        raise FreezeRefused("self_check", "the verified pace table header differs", written=True)
    return FreezeResult(len(pace_ids), len(holdout_ids), derived_sha256, research_sha256, manifest_sha256, manifest)


# --- command line ---------------------------------------------------------------------------
PROG = "freeze.py"  # fixed: argparse would otherwise derive it from sys.argv[0], which may hold a path
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "
_GROUP_REQUIRED_ERROR = "one of the arguments "


class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed (R1-19-01).

    argparse builds its error text from the offending value ("invalid int value: 'x'", "invalid
    choice: 'x'", "unrecognized arguments: x ...") and prints it with the usage line. `error` is the
    hook argparse calls before printing anything; here it prints only the option name and the kind
    of problem, never a value, an unknown argument's text or a path, and exits with status 2."""

    def error(self, message: str):
        self.exit(2, f"refused (invalid_arguments): {_safe_argument_error(self, message)}\n")


def _known_options(parser: argparse.ArgumentParser) -> set[str]:
    return {option for action in parser._actions for option in action.option_strings}


def _safe_argument_error(parser: argparse.ArgumentParser, message: str) -> str:
    """The rule of an argparse error, using only this parser's own option names."""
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
                                 description="E1 Lite freeze (SPEC-E1 E1-3). Prints counts and SHA-256 only.")
    parser.add_argument("--derived", type=Path, required=True, help="private derived segment table (ingest output)")
    parser.add_argument("--trip-manifest", type=Path, required=True, help="trip manifest (trip_id and trip_role)")
    parser.add_argument("--out-dir", type=Path, required=True, help="existing folder for the two tables")
    parser.add_argument("--research-number", type=int, required=True, help="NN of research-NN")
    parser.add_argument("--plan", type=Path, required=True, help="analysis plan file (FG-7 path)")
    parser.add_argument("--plan-id", required=True, help="E1-AP-v<N>")
    parser.add_argument("--manifest-id", required=True, help="FM-<YYYYMMDD>-<NN>")
    parser.add_argument("--manifest-out", type=Path, required=True,
                        help="freeze manifest file to create, named exactly <manifest_id>.json")
    parser.add_argument("--data-origin", required=True, choices=fm.DATA_ORIGINS)
    landmarks = parser.add_mutually_exclusive_group(required=True)
    landmarks.add_argument("--landmarks", type=Path, help="landmark file, named landmarks.json")
    landmarks.add_argument("--no-landmarks", action="store_true", help="explicitly: no landmark file")
    parser.add_argument("--landmarks-basis", choices=fm.LANDMARK_LIST_BASES, help="with --landmarks")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        result = freeze(derived_path=args.derived, trip_manifest_path=args.trip_manifest, out_dir=args.out_dir,
                        research_number=args.research_number, plan_path=args.plan, plan_id=args.plan_id,
                        manifest_id=args.manifest_id, manifest_path=args.manifest_out,
                        landmarks_path=None if args.no_landmarks else args.landmarks,
                        landmarks_basis=args.landmarks_basis, data_origin=args.data_origin)
    except FreezeRefused as error:  # messages carry no value, path or trip id
        print(f"refused{' after writing' if error.written else ''}: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # anything else: the type only, its message may hold a path
        print(f"failed ({type(error).__name__})", file=sys.stderr)
        return 1
    print(f"pace trips: {result.pace_trips}")
    print(f"holdout trips: {result.holdout_trips}")
    print(f"public derived segment table sha256: {result.derived_sha256}")
    print(f"research pace table sha256: {result.research_sha256}")
    print(f"freeze manifest sha256: {result.manifest_sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
