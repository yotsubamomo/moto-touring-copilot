"""Freeze manifest: file format `moto-freeze-manifest/1` and its verification (SPEC-E1 FM-1 to FM-8).

One manifest records what the E1 Lite freeze fixed: the research pace table, the public derived
segment table, the hash of the holdout list, the analysis plan, a fingerprint of the code, the
landmark file (or none) and route snapshots. It is shared by E1 and E2 (FM-1, FM-7); E2's own
sections come with a new `format` version, not here.

What this module provides (SPEC-E1 E1-2):
- `manifest_violations`: the structure check of format 1 (FM-2 to FM-4, FM-7, CL-E1-7). It returns a
  list of messages; an empty list means the manifest conforms. Messages name the field and the rule
  but never echo a value, so they carry no trip id, path or other private content. The check has
  three parts, and only these (CL-E1-7 §3.1, §3.2):
  1. the closed key sets and types of FM-2 and FM-3 (no field means a position);
  2. a closed grammar for every string field (FG-1 to FG-9): a value outside its field's grammar
     is refused, whatever it looks like, so every string value can only be read as the quantity
     its field declares;
  3. a bounded shape scan kept as a supplement (CL-E1-5): it refuses strings that hold something
     shaped like a trip id, a date or a time, a decimal number or a degree sign, a `.gpx` or `.fit`
     name, a path character outside the path fields, a first path component `data` (Windows rules)
     or a path component ending with a dot or a space. It is a fixed list of shapes, not complete.
  The check does not tell whether a value is a coordinate and does not claim that a manifest holds
  no position: numbers, hashes and in-grammar values may coincide with how some coordinate is
  written. Whether a value is what its field says is up to its source (E1-3, FM-8, G-11).
- `research_pace_file_name`, `derived_segments_file_name`, `LANDMARKS_FILE`, `PLAN_PATH`,
  `plan_paths`: the canonical names of FG-2, FG-3, FG-4 and FG-7 (R-18-10), the same definitions
  the structure check uses.
- `parse_strict_json`: the strict JSON parser of E1-2 (CL-E1-4, CL-E1-6; R-18-6). Duplicate keys,
  any number that is not finite once parsed (`NaN`, `Infinity`, `-Infinity`, and overflowing
  literals such as `1e999`) and nesting too deep to parse are errors.
- `holdout_list_sha256`: the holdout list hash of FM-5, the same algorithm as
  `experiments/cr01_checks/designate_holdout.py` (sorted trip ids joined with "," as UTF-8).
- `code_fingerprint_paths` and `code_fingerprint`: the scope and hashes of FM-6.
- Two SHA-256 rules (decision-20261118-issue17-c171, CL-E1-1). Rule T (`crlf-to-lf`) replaces every
  CR LF by LF once, left to right, and hashes the result; it is used for files that pass through
  git: the code files, the analysis plan and the manifest file itself. Rule B hashes the raw bytes;
  it is used for files that by contract stay out of git: the research pace table, the derived
  segment table and the landmark file. Every check below fixes its rule; the rule is never a
  parameter.
- `verify_freeze` (FM-8 items 1 to 5), `verify_manifest_file_sha256`, `verify_landmarks_file`:
  any mismatch raises `FreezeVerificationError` (fail closed). Nothing is returned on failure, and
  nothing falls back to another file or version.
- `write_text_once` and `write_manifest_once`: create a new file and never overwrite one. Text is
  written as UTF-8 with LF only, without the platform's newline translation.

This module imports only the standard library and `moto_copilot.contracts` (DD-E1-1), so an
oracle that may not import the product modules can still use it. It opens no network connection
and never reads a GPX file.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import schemas as S
from .validate import validate_derived_segments, validate_pace_table

FORMAT = "moto-freeze-manifest/1"
NORMALIZATION = "crlf-to-lf"
HOLDOUT_RULE = "CR-01 §13 (frozen 2026-11-15)"
DERIVED_VERSION = "public"
DATA_ORIGINS = ("real", "synthetic")
LANDMARK_LIST_BASES = ("public12", "public12+c1")

# FM-2: the closed set of top-level keys of format 1. FM-3: the closed key set of each section.
TOP_LEVEL_KEYS = ("format", "manifest_id", "created_at", "data_origin", "research_pace", "derived_segments",
                  "holdout", "analysis_plans", "code", "landmarks", "route_snapshots")
RESEARCH_PACE_KEYS = ("pace_version", "file", "sha256", "category_scheme", "margin_coeff", "margin_basis",
                      "min_segments", "method", "ingest_version", "n_trips")
DERIVED_SEGMENTS_KEYS = ("file", "sha256", "version", "n_rows", "ingest_version")
HOLDOUT_KEYS = ("count", "list_sha256", "rule")
ANALYSIS_PLANS_KEYS = ("e1",)
PLAN_KEYS = ("plan_id", "path", "sha256")
CODE_KEYS = ("normalization", "files")
LANDMARKS_KEYS = ("file", "sha256", "list_basis")
ROUTE_SNAPSHOT_KEYS = ("route_id", "request_key", "snapshot_id", "sha256")

# FM-8 item 3: the research_pace values that must equal the research pace table's header.
HEADER_FIELDS = ("pace_version", "category_scheme", "margin_coeff", "margin_basis", "min_segments", "method",
                 "ingest_version", "n_trips")

# FM-6: the scope of the code fingerprint, relative to the repository root.
CODE_DIRECTORIES = ("src/moto_copilot/ingest", "src/moto_copilot/pace", "experiments/e1_lite")
CODE_CONTRACT_FILES = ("src/moto_copilot/contracts/__init__.py", "src/moto_copilot/contracts/schemas.py",
                       "src/moto_copilot/contracts/validate.py", "src/moto_copilot/contracts/freeze_manifest.py")

# Formats. Every pattern is used with fullmatch and spells its classes in ASCII.
_HEX64 = re.compile(r"[0-9a-f]{64}")
_RESEARCH_VERSION = re.compile(r"research-[0-9]{2,}")  # FM-3; user- is refused (SB2-T10)
_MANIFEST_ID = re.compile(r"FM-([0-9]{8})-[0-9]{2}")  # FM-1
_CREATED_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+08:00")
_PLAN_ID = re.compile(r"E1-AP-v[1-9][0-9]*")  # AP-13: E1-AP-v1, E1-AP-v2, ...
_SNAPSHOT_ID = re.compile(r"SN-([0-9a-f]{10})")  # SPEC-001 §2, as in contracts.schemas
_ROUTE_ID = re.compile(r"RS-([0-9a-f]{10})")  # FM-7: RS- plus the 10 hex digits of the snapshot_id

# The bounded shape scan (CL-E1-5, kept as a supplement by CL-E1-7 §3.4). It covers the strings
# listed in `_free_strings` and refuses exactly these shapes: a trip id anywhere in a string, with
# any letters around it and in either case; a decimal number or a degree sign; a date with any
# separator or none; a time; a `.gpx` or `.fit` name; a path separator, drive or colon in a string
# that is not a path. It is a fixed list, not a definition of a coordinate: a coordinate written
# another way is not caught here. That is what the field grammars below are for (CL-E1-7).
_TRIP_ID_TOKEN = re.compile(r"[Tt][0-9]{3}")  # contract 1 trip_id, wherever it appears
_DATE_TOKENS = (re.compile(r"[0-9]{4}[-/._][0-9]{1,2}[-/._][0-9]{1,2}"),
                re.compile(r"(19|20)[0-9]{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])"))
_TIME_TOKEN = re.compile(r"[0-9]{1,2}:[0-9]{2}")
_COORDINATE_TOKENS = (re.compile(r"[0-9]+\.[0-9]+"), re.compile("\N{DEGREE SIGN}"))
_PRIVATE_FILE_TYPE = re.compile(r"\.(gpx|fit)(?![A-Za-z0-9])", re.IGNORECASE)
_PATH_CHARACTERS = ("/", "\\", ":")
_PRIVATE_DIRECTORY = "data"

# Field grammars (CL-E1-7 §3.3, FG-2 to FG-8). Each pattern is matched against the whole value with
# fullmatch, in ASCII classes; no surrounding space or newline, no full-width digits.
_RESEARCH_FILE = re.compile(r"research-([0-9]{2,})\.json")                     # FG-2
_DERIVED_FILE = re.compile(r"derived-public-([0-9]{2,})\.json")                # FG-3
LANDMARKS_FILE = "landmarks.json"                                              # FG-4
_THRESHOLD = r"(0|[1-9][0-9]{0,3})"
_CATEGORY_SCHEME = re.compile(rf"curv-tercile-{_THRESHOLD}-{_THRESHOLD}")      # FG-5
_THRESHOLD_STEP = 5
_INGEST_VERSION = re.compile(r"ingest-[a-z][1-9]-[1-9][0-9]?")                 # FG-6
PLAN_PATH = "experiments/e1_lite/ANALYSIS_PLAN.md"                             # FG-7
_PLAN_ID_NUMBER = re.compile(r"E1-AP-v([1-9][0-9]*)")
_CODE_NAME = r"[a-z_]+([0-9][a-z_]*)?"                                         # FG-8
_CODE_PATH = re.compile(r"(src/moto_copilot/ingest|src/moto_copilot/pace|experiments/e1_lite)"
                        rf"(/{_CODE_NAME})*/{_CODE_NAME}\.py")


def research_pace_file_name(pace_version: str) -> str:
    """FG-2: the research pace table's file name, `<pace_version>.json` (as `create_pace_table` names it)."""
    if not isinstance(pace_version, str) or _RESEARCH_VERSION.fullmatch(pace_version) is None:
        raise ValueError("pace_version is not research- followed by two or more digits")
    return f"{pace_version}.json"


def derived_segments_file_name(pace_version: str) -> str:
    """FG-3: the public derived segment table's file name, `derived-public-<NN>.json`, where `<NN>` is
    the digit string of `pace_version` as written (leading zeros kept)."""
    if not isinstance(pace_version, str) or _RESEARCH_VERSION.fullmatch(pace_version) is None:
        raise ValueError("pace_version is not research- followed by two or more digits")
    return f"derived-public-{pace_version[len('research-'):]}.json"


def plan_paths(plan_id: Any) -> tuple[str, ...]:
    """FG-7: the plan paths allowed for `plan_id`. `PLAN_PATH` always; `ANALYSIS_PLAN_v<N>.md` too
    when `plan_id` is a valid `E1-AP-v<N>` (with the same `<N>`). An invalid or missing plan_id
    allows only `PLAN_PATH`."""
    match = _PLAN_ID_NUMBER.fullmatch(plan_id) if isinstance(plan_id, str) else None
    if match is None:
        return (PLAN_PATH,)
    return (PLAN_PATH, f"experiments/e1_lite/ANALYSIS_PLAN_v{match.group(1)}.md")


class FreezeVerificationError(Exception):
    """A freeze manifest check failed (FM-8). Nothing was returned; stop, do not fall back.

    `reason` is one of: invalid_manifest, file_missing, unreadable, hash_mismatch, not_research,
    header_mismatch, contract_violation, derived_rows_mismatch, plan_mismatch, code_mismatch,
    landmarks_mismatch, manifest_hash_mismatch.

    The message names the field and the rule only. `details` may hold contract validation messages,
    which can name trip ids: do not print it to a public output.
    """

    def __init__(self, reason: str, message: str, details: Iterable[str] = ()):
        super().__init__(f"freeze verification failed ({reason}): {message}")
        self.reason = reason
        self.details = list(details)


class FreezeManifestFormatError(FreezeVerificationError):
    """The manifest does not conform to format 1. `violations` lists every problem found."""

    def __init__(self, violations: list[str]):
        super().__init__("invalid_manifest", f"{len(violations)} format violation(s): " + "; ".join(violations),
                         violations)
        self.violations = list(violations)


@dataclass(frozen=True)
class LoadedManifest:
    manifest: dict
    sha256: str  # rule T of the manifest file's bytes


@dataclass(frozen=True)
class VerifiedFreeze:
    """The frozen inputs, parsed from the same bytes whose hashes were checked."""

    manifest: dict
    pace_header: dict
    pace_categories: list[dict]
    derived_rows: list[dict]


# --- SHA-256 rules (CL-E1-1) ----------------------------------------------------------------
def rule_t_sha256(data: bytes) -> str:
    """Rule T (`crlf-to-lf`): SHA-256 of the bytes with every CR LF replaced by LF, once, left to
    right. Nothing else changes: a lone CR, a BOM, the final newline and the encoding stay as they are."""
    return hashlib.sha256(bytes(data).replace(b"\r\n", b"\n")).hexdigest()


def rule_b_sha256(data: bytes) -> str:
    """Rule B: SHA-256 of the raw bytes."""
    return hashlib.sha256(bytes(data)).hexdigest()


def rule_t_file_sha256(path) -> str:
    return rule_t_sha256(Path(path).read_bytes())


def rule_b_file_sha256(path) -> str:
    return rule_b_sha256(Path(path).read_bytes())


# --- FM-5: holdout list hash ----------------------------------------------------------------
def holdout_list_sha256(trip_ids: Iterable[str]) -> str:
    """SHA-256 of the holdout trip ids sorted (code point order) and joined with ",", as UTF-8.

    The same algorithm as `designate_holdout.py`. A trip id must be a string without ",", and no
    trip may appear twice: otherwise the joined text would not identify one list."""
    ids = list(trip_ids)
    if not all(isinstance(t, str) for t in ids):
        raise ValueError("every holdout trip id must be a string")
    if any("," in t for t in ids):
        raise ValueError("a holdout trip id must not contain ','")
    if len(set(ids)) != len(ids):
        raise ValueError("a holdout trip appears more than once")
    return hashlib.sha256(",".join(sorted(ids)).encode("utf-8")).hexdigest()


# --- FM-6: code fingerprint -----------------------------------------------------------------
def code_fingerprint_paths(repo_root) -> list[str]:
    """The files of FM-6, as repository-relative paths with "/" in sorted order: every `.py` under
    `src/moto_copilot/ingest/`, `src/moto_copilot/pace/` and `experiments/e1_lite/` (subdirectories
    included), and the four files of `src/moto_copilot/contracts/`. A directory or one of the four
    files that does not exist is an error (FileNotFoundError): the scope is never silently smaller."""
    root = Path(repo_root)
    found: set[str] = set()
    for relative in CODE_DIRECTORIES:
        directory = root / relative
        if not directory.is_dir():
            raise FileNotFoundError(f"code fingerprint directory {relative} does not exist")
        for dirpath, dirnames, filenames in os.walk(directory):
            dirnames.sort()
            for name in filenames:
                path = Path(dirpath) / name
                if name.endswith(".py") and path.is_file():
                    found.add(path.relative_to(root).as_posix())
    for relative in CODE_CONTRACT_FILES:
        if not (root / relative).is_file():
            raise FileNotFoundError(f"code fingerprint file {relative} does not exist")
        found.add(relative)
    return sorted(found)


def code_fingerprint(repo_root) -> dict[str, str]:
    """`code.files` of FM-3: each FM-6 path and its rule-T SHA-256."""
    root = Path(repo_root)
    return {relative: rule_t_file_sha256(root / relative) for relative in code_fingerprint_paths(root)}


# --- (a) structure of format 1 -------------------------------------------------------------
def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_finite_number(value: Any) -> bool:
    """A JSON number that is finite as a float. An integer too large for a float (10**400 is valid
    JSON) is not one: it is reported as a violation instead of raising OverflowError (R1-18-04)."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def _is_sha256(value: Any) -> bool:
    return isinstance(value, str) and _HEX64.fullmatch(value) is not None


def is_valid_file_name(value: Any) -> bool:
    """FM-4: a file name without any directory, drive letter, `..` or `:`."""
    return (isinstance(value, str) and value not in ("", ".") and "\x00" not in value
            and not any(part in value for part in ("/", "\\", ":", "..")))


def is_valid_relative_path(value: Any) -> bool:
    """FM-4: a repository-relative path separated by "/": no leading "/", no "\\", no drive letter
    or ":", no empty, "." or ".." component."""
    if not isinstance(value, str) or value == "" or "\\" in value or ":" in value or "\x00" in value:
        return False
    return all(part not in ("", ".", "..") for part in value.split("/"))


def _key_violations(label: str, record: Any, keys: tuple[str, ...]) -> list[str]:
    if not isinstance(record, dict):
        return [f"{label} must be an object"]
    out = [f"{label} is missing the key {key!r}" for key in keys if key not in record]
    unknown = [key for key in record if key not in keys]
    if unknown:
        out.append(f"{label} has {len(unknown)} unknown key(s); format 1 allows only {', '.join(keys)}")
    return out


def _manifest_id_violations(value: Any) -> list[str]:
    match = _MANIFEST_ID.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        return ["manifest_id is not FM-<YYYYMMDD>-<NN>"]
    try:
        dt.datetime.strptime(match.group(1), "%Y%m%d")
    except ValueError:
        return ["manifest_id does not carry a valid date YYYYMMDD"]
    return []


def _created_at_violations(value: Any) -> list[str]:
    if not isinstance(value, str) or _CREATED_AT.fullmatch(value) is None:
        return ["created_at is not an ISO 8601 date-time with the +08:00 offset"]
    try:
        dt.datetime.fromisoformat(value)
    except ValueError:
        return ["created_at is not a valid date-time"]
    return []


def _research_pace_violations(section: dict) -> list[str]:
    out = []
    version = section.get("pace_version")
    if not isinstance(version, str) or _RESEARCH_VERSION.fullmatch(version) is None:
        out.append("research_pace.pace_version is not research- followed by two or more digits "
                   "(a user- table is never frozen; SB2-T10)")
    if "file" in section and not is_valid_file_name(section["file"]):
        out.append("research_pace.file is not a bare file name (no directory, drive, '..' or ':')")
    if "sha256" in section and not _is_sha256(section["sha256"]):
        out.append("research_pace.sha256 is not 64 lowercase hex characters")
    for field in ("category_scheme", "ingest_version"):
        if field in section and not (isinstance(section[field], str) and section[field]):
            out.append(f"research_pace.{field} is not a non-empty string")
    if "margin_coeff" in section and not _is_finite_number(section["margin_coeff"]):
        out.append("research_pace.margin_coeff is not a finite number")
    if "margin_basis" in section and section["margin_basis"] not in S.MARGIN_BASES:
        out.append(f"research_pace.margin_basis is not one of {', '.join(S.MARGIN_BASES)}")
    if "min_segments" in section and not (_is_int(section["min_segments"]) and section["min_segments"] >= 1):
        out.append("research_pace.min_segments is not an integer of at least 1")
    methods = S.PACE_HEADER["properties"]["method"]["enum"]
    if "method" in section and section["method"] not in methods:
        out.append(f"research_pace.method is not one of {', '.join(methods)}")
    if "n_trips" in section and not (_is_int(section["n_trips"]) and section["n_trips"] >= 0):
        out.append("research_pace.n_trips is not a non-negative integer")
    return out


def _derived_segments_violations(section: dict) -> list[str]:
    out = []
    if "file" in section and not is_valid_file_name(section["file"]):
        out.append("derived_segments.file is not a bare file name (no directory, drive, '..' or ':')")
    if "sha256" in section and not _is_sha256(section["sha256"]):
        out.append("derived_segments.sha256 is not 64 lowercase hex characters")
    if "version" in section and section["version"] != DERIVED_VERSION:
        out.append(f"derived_segments.version is not {DERIVED_VERSION!r}")
    if "n_rows" in section and not (_is_int(section["n_rows"]) and section["n_rows"] >= 0):
        out.append("derived_segments.n_rows is not a non-negative integer")
    if "ingest_version" in section and not (isinstance(section["ingest_version"], str) and section["ingest_version"]):
        out.append("derived_segments.ingest_version is not a non-empty string")
    return out


def _holdout_violations(section: dict) -> list[str]:
    out = []
    if "count" in section and not (_is_int(section["count"]) and section["count"] >= 0):
        out.append("holdout.count is not a non-negative integer")
    if "list_sha256" in section and not _is_sha256(section["list_sha256"]):
        out.append("holdout.list_sha256 is not 64 lowercase hex characters")
    if "rule" in section and section["rule"] != HOLDOUT_RULE:
        out.append(f"holdout.rule is not {HOLDOUT_RULE!r}")
    return out


def _analysis_plans_violations(section: Any) -> list[str]:
    out = _key_violations("analysis_plans", section, ANALYSIS_PLANS_KEYS)
    if not isinstance(section, dict) or "e1" not in section:
        return out
    plan = section["e1"]
    out += _key_violations("analysis_plans.e1", plan, PLAN_KEYS)
    if not isinstance(plan, dict):
        return out
    if "plan_id" in plan and not (isinstance(plan["plan_id"], str) and _PLAN_ID.fullmatch(plan["plan_id"])):
        out.append("analysis_plans.e1.plan_id is not E1-AP-v<N> (AP-13)")
    if "path" in plan and not is_valid_relative_path(plan["path"]):
        out.append("analysis_plans.e1.path is not a repository-relative path separated by '/'")
    if "sha256" in plan and not _is_sha256(plan["sha256"]):
        out.append("analysis_plans.e1.sha256 is not 64 lowercase hex characters")
    return out


def _code_violations(section: dict) -> list[str]:
    out = []
    if "normalization" in section and section["normalization"] != NORMALIZATION:
        out.append(f"code.normalization is not {NORMALIZATION!r}")
    files = section.get("files")
    if "files" in section and not isinstance(files, dict):
        out.append("code.files must be an object of path -> SHA-256")
    elif isinstance(files, dict):
        if any(not is_valid_relative_path(path) for path in files):
            out.append("code.files has a key that is not a repository-relative path separated by '/'")
        if any(not _is_sha256(digest) for digest in files.values()):
            out.append("code.files has a value that is not 64 lowercase hex characters")
    return out


def _landmarks_violations(section: Any) -> list[str]:
    if section is None:
        return []
    if not isinstance(section, dict):
        return ["landmarks must be null or an object"]
    out = _key_violations("landmarks", section, LANDMARKS_KEYS)
    if "file" in section and not is_valid_file_name(section["file"]):
        out.append("landmarks.file is not a bare file name (no directory, drive, '..' or ':')")
    if "sha256" in section and not _is_sha256(section["sha256"]):
        out.append("landmarks.sha256 is not 64 lowercase hex characters")
    if "list_basis" in section and section["list_basis"] not in LANDMARK_LIST_BASES:
        out.append(f"landmarks.list_basis is not one of {', '.join(LANDMARK_LIST_BASES)}")
    return out


def _route_snapshots_violations(section: Any) -> list[str]:
    if not isinstance(section, list):
        return ["route_snapshots must be a list"]
    out = []
    snapshot_ids, request_keys = [], []
    for i, item in enumerate(section):
        label = f"route_snapshots[{i}]"
        out += _key_violations(label, item, ROUTE_SNAPSHOT_KEYS)
        if not isinstance(item, dict):
            continue
        request_key, snapshot_id, route_id = item.get("request_key"), item.get("snapshot_id"), item.get("route_id")
        if "request_key" in item and not _is_sha256(request_key):
            out.append(f"{label}.request_key is not 64 lowercase hex characters")
        if "sha256" in item and not _is_sha256(item.get("sha256")):
            out.append(f"{label}.sha256 is not 64 lowercase hex characters")
        snapshot_match = _SNAPSHOT_ID.fullmatch(snapshot_id) if isinstance(snapshot_id, str) else None
        if "snapshot_id" in item and snapshot_match is None:
            out.append(f"{label}.snapshot_id is not SN- followed by 10 lowercase hex digits")
        route_match = _ROUTE_ID.fullmatch(route_id) if isinstance(route_id, str) else None
        if "route_id" in item and route_match is None:
            out.append(f"{label}.route_id is not RS- followed by 10 lowercase hex digits")
        if route_match and snapshot_match and route_match.group(1) != snapshot_match.group(1):
            out.append(f"{label}.route_id does not have the 10 hex digits of its snapshot_id (FM-7)")
        if isinstance(snapshot_id, str):
            snapshot_ids.append(snapshot_id)
        if isinstance(request_key, str):
            request_keys.append(request_key)
    if len(set(snapshot_ids)) != len(snapshot_ids):
        out.append("route_snapshots has a snapshot_id more than once (FM-7)")
    if len(set(request_keys)) != len(request_keys):
        out.append("route_snapshots has a request_key more than once (FM-7)")
    return out


def _is_category_scheme(value: Any) -> bool:
    """FG-5: `curv-tercile-<a>-<b>`, each 0 or up to four digits without a leading zero, both
    multiples of 5, and a <= b."""
    match = _CATEGORY_SCHEME.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        return False
    a, b = int(match.group(1)), int(match.group(2))
    return a % _THRESHOLD_STEP == 0 and b % _THRESHOLD_STEP == 0 and a <= b


def _is_code_path(value: Any) -> bool:
    """FG-8: one of the four FM-6 contracts files, or a `.py` under the three FM-6 directories whose
    every component is lower-case letters and underscores with at most one digit, not first."""
    return isinstance(value, str) and (value in CODE_CONTRACT_FILES or _CODE_PATH.fullmatch(value) is not None)


def _field_grammar_violations(manifest: dict) -> list[str]:
    """CL-E1-7, FG-2 to FG-8 (R-18-9). A value outside its field's grammar is a violation. Messages
    name the field and the rule; they never echo the value or the value it was compared with."""
    out = []
    research = manifest.get("research_pace") if isinstance(manifest.get("research_pace"), dict) else {}
    derived = manifest.get("derived_segments") if isinstance(manifest.get("derived_segments"), dict) else {}
    version = research.get("pace_version")
    version_ok = isinstance(version, str) and _RESEARCH_VERSION.fullmatch(version) is not None

    if "file" in research:                                                         # FG-2
        value = research["file"]
        if not (isinstance(value, str) and _RESEARCH_FILE.fullmatch(value)):
            out.append("research_pace.file is not research-<digits>.json (FG-2)")
        elif version_ok and value != research_pace_file_name(version):
            out.append("research_pace.file is not research_pace.pace_version followed by .json (FG-2)")
    if "file" in derived:                                                          # FG-3
        value = derived["file"]
        if not (isinstance(value, str) and _DERIVED_FILE.fullmatch(value)):
            out.append("derived_segments.file is not derived-public-<digits>.json (FG-3)")
        elif version_ok and value != derived_segments_file_name(version):
            out.append("derived_segments.file does not carry the digits of research_pace.pace_version (FG-3)")
    landmarks = manifest.get("landmarks")
    if isinstance(landmarks, dict) and "file" in landmarks and landmarks["file"] != LANDMARKS_FILE:  # FG-4
        out.append(f"landmarks.file is not {LANDMARKS_FILE} (FG-4)")
    if "category_scheme" in research and not _is_category_scheme(research["category_scheme"]):    # FG-5
        out.append("research_pace.category_scheme is not curv-tercile-<a>-<b> with a <= b, both multiples "
                   "of 5 written as 0 or one to four digits without a leading zero (FG-5)")
    for label, section in (("research_pace", research), ("derived_segments", derived)):          # FG-6
        if "ingest_version" in section and not (isinstance(section["ingest_version"], str)
                                                and _INGEST_VERSION.fullmatch(section["ingest_version"])):
            out.append(f"{label}.ingest_version is not ingest-<letter><digit 1-9>-<1 to 99> (FG-6)")
    plans = manifest.get("analysis_plans")
    plan = plans.get("e1") if isinstance(plans, dict) else None
    if isinstance(plan, dict) and "path" in plan and plan["path"] not in plan_paths(plan.get("plan_id")):  # FG-7
        out.append("analysis_plans.e1.path is not the analysis plan path allowed for its plan_id (FG-7)")
    code = manifest.get("code")
    files = code.get("files") if isinstance(code, dict) else None
    if isinstance(files, dict):                                                    # FG-8
        outside = sum(1 for path in files if not _is_code_path(path))
        if outside:
            out.append(f"code.files has {outside} key(s) outside the FM-6 file names (FG-8)")
    return out


# The string fields of format 1 that FM-4's scan does not cover, because their whole value is fixed,
# an enumeration or a strict format checked above: format, manifest_id, created_at, holdout.rule,
# code.normalization, every sha256 / list_sha256 / request_key / snapshot_id / route_id, and the
# code.files hashes. Every other string field is listed in `_free_strings`.
_FREE_FIELDS = (("research_pace", ("pace_version", "file", "category_scheme", "margin_basis", "method",
                                   "ingest_version")),
                ("derived_segments", ("file", "version", "ingest_version")),
                ("landmarks", ("file", "list_basis")))


def _free_strings(manifest: dict) -> list[tuple[str, str, bool]]:
    """(field, value, is_path) for every string the bounded shape scan covers (CL-E1-5). Since
    CL-E1-7 each of these fields also has a closed grammar (FG-1 to FG-9); the scan is the supplement."""
    out = []
    if isinstance(manifest.get("data_origin"), str):
        out.append(("data_origin", manifest["data_origin"], False))
    for section, fields in _FREE_FIELDS:
        record = manifest.get(section)
        if isinstance(record, dict):
            out += [(f"{section}.{f}", record[f], False) for f in fields if isinstance(record.get(f), str)]
    plans = manifest.get("analysis_plans")
    plan = plans.get("e1") if isinstance(plans, dict) else None
    if isinstance(plan, dict):
        if isinstance(plan.get("plan_id"), str):
            out.append(("analysis_plans.e1.plan_id", plan["plan_id"], False))
        if isinstance(plan.get("path"), str):
            out.append(("analysis_plans.e1.path", plan["path"], True))
    code = manifest.get("code")
    files = code.get("files") if isinstance(code, dict) else None
    if isinstance(files, dict):
        out += [("code.files (a path)", path, True) for path in files if isinstance(path, str)]
    return out


def _windows_component(part: str) -> str:
    """How Windows resolves a path component: case-insensitive, trailing dots and spaces dropped."""
    return part.rstrip(" .").casefold()


def _private_content_violations(manifest: dict) -> list[str]:
    """The bounded shape scan of CL-E1-5 over `_free_strings`: something shaped like a trip id, a date
    or a time, a decimal number or a degree sign, a `.gpx` or `.fit` name, a path character outside a
    path field, a first path component `data` under Windows rules, or a path component ending with a
    dot or a space. Only these shapes; it does not recognise every way a coordinate can be written,
    and it is not what keeps positions out of a manifest (CL-E1-7 §3.2, §3.4). Messages name the
    field and the rule, never the value."""
    out = []
    for field, value, is_path in _free_strings(manifest):
        if _TRIP_ID_TOKEN.search(value):
            out.append(f"{field} contains something shaped like a trip_id (FM-4)")
        if any(p.search(value) for p in _DATE_TOKENS) or _TIME_TOKEN.search(value):
            out.append(f"{field} contains a date or a time (FM-4)")
        if any(p.search(value) for p in _COORDINATE_TOKENS):
            out.append(f"{field} contains a decimal number or a degree sign, the shape of a coordinate (FM-4)")
        if _PRIVATE_FILE_TYPE.search(value):
            out.append(f"{field} names a GPX or FIT file (FM-4)")
        if is_path:
            parts = value.split("/")
            if _windows_component(parts[0]) == _PRIVATE_DIRECTORY:
                out.append(f"{field} is under the private {_PRIVATE_DIRECTORY}/ directory (FM-4)")
            if any(part != part.rstrip(" .") for part in parts):
                out.append(f"{field} has a component that ends with a dot or a space (FM-4)")
        elif any(c in value for c in _PATH_CHARACTERS):
            out.append(f"{field} contains a path separator, a drive or a colon (FM-4)")
    return out


def manifest_violations(manifest: Any) -> list[str]:
    """(a) The structure check of format 1 (FM-2 to FM-4, FM-7, CL-E1-7): key sets and types, the
    field grammars FG-1 to FG-9, and the bounded shape scan. An empty list means it conforms."""
    if not isinstance(manifest, dict):
        return ["the manifest must be a JSON object"]
    out = _key_violations("manifest", manifest, TOP_LEVEL_KEYS)
    if "format" in manifest and manifest["format"] != FORMAT:
        out.append(f"format is not {FORMAT!r}")
    if "manifest_id" in manifest:
        out += _manifest_id_violations(manifest["manifest_id"])
    if "created_at" in manifest:
        out += _created_at_violations(manifest["created_at"])
    if "data_origin" in manifest and manifest["data_origin"] not in DATA_ORIGINS:
        out.append(f"data_origin is not one of {', '.join(DATA_ORIGINS)}")
    for key, keys, check in (("research_pace", RESEARCH_PACE_KEYS, _research_pace_violations),
                             ("derived_segments", DERIVED_SEGMENTS_KEYS, _derived_segments_violations),
                             ("holdout", HOLDOUT_KEYS, _holdout_violations),
                             ("code", CODE_KEYS, _code_violations)):
        if key in manifest:
            section = manifest[key]
            out += _key_violations(key, section, keys)
            if isinstance(section, dict):
                out += check(section)
    if "analysis_plans" in manifest:
        out += _analysis_plans_violations(manifest["analysis_plans"])
    if "landmarks" in manifest:
        out += _landmarks_violations(manifest["landmarks"])
    if "route_snapshots" in manifest:
        out += _route_snapshots_violations(manifest["route_snapshots"])
    out += _field_grammar_violations(manifest)
    out += _private_content_violations(manifest)
    return out


def check_manifest(manifest: Any) -> None:
    """FM-8 item 1: raise FreezeManifestFormatError unless the manifest conforms to format 1."""
    violations = manifest_violations(manifest)
    if violations:
        raise FreezeManifestFormatError(violations)


# --- reading -----------------------------------------------------------------------------------
def _reject_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def _reject_constant(_name):
    raise ValueError("NaN and infinities are not JSON")


def _finite_float(text: str) -> float:
    """CL-E1-6: a JSON number with a fraction or an exponent must be finite once parsed. Overflowing
    literals such as `1e999` parse to an infinity and are refused; `1e308` and underflow to 0.0 are not."""
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("a number is not finite once parsed")
    return value


def parse_strict_json(data: bytes) -> Any:
    """The strict JSON parser of E1-2 (CL-E1-4, CL-E1-6; R-18-6), for E1-3, E1-6 and E1-7 to reuse.

    Parses UTF-8 bytes. Raises ValueError, whose message never carries the input, for: bytes that
    are not UTF-8 or not JSON (a BOM included); a duplicate key in any object; any number that is not
    finite once parsed, that is the literals `NaN`, `Infinity`, `-Infinity` and any literal that
    overflows to an infinity (`1e999`, `-1e999`, `1.8e308`); nesting too deep to parse. An integer
    literal too long for Python's int conversion is refused by `json` itself; integers too large for
    a float are left to the callers' range checks (R1-18-04)."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("the bytes are not UTF-8") from None
    try:
        return json.loads(text, object_pairs_hook=_reject_duplicate_keys,
                          parse_constant=_reject_constant, parse_float=_finite_float)
    except json.JSONDecodeError as error:  # a fresh error: the original keeps the whole input in `.doc`
        raise ValueError(f"not JSON: {error.msg} at line {error.lineno} column {error.colno}") from None
    except RecursionError:
        raise ValueError("the JSON is nested too deeply") from None


def _read_bytes(path: Path, what: str) -> bytes:
    if not path.is_file():
        raise FreezeVerificationError("file_missing", f"the {what} does not exist or is not a regular file")
    try:
        return path.read_bytes()
    except OSError:
        raise FreezeVerificationError("unreadable", f"the {what} cannot be read") from None


def read_manifest(path) -> LoadedManifest:
    """Read a manifest file once: its format-1 content and the rule-T SHA-256 of the same bytes."""
    data = _read_bytes(Path(path), "manifest file")
    try:
        manifest = parse_strict_json(data)
    except ValueError:
        raise FreezeManifestFormatError(["the manifest file is not strict UTF-8 JSON"]) from None
    check_manifest(manifest)
    return LoadedManifest(manifest, rule_t_sha256(data))


def verify_manifest_file_sha256(path, expected_sha256: str) -> LoadedManifest:
    """The manifest file's own hash (rule T; IS-5, AP-12, E1-7) must equal `expected_sha256`, and
    the file must conform to format 1. Returns the loaded manifest."""
    if not _is_sha256(expected_sha256):
        raise FreezeVerificationError("manifest_hash_mismatch", "the expected SHA-256 is not 64 lowercase hex characters")
    data = _read_bytes(Path(path), "manifest file")
    if rule_t_sha256(data) != expected_sha256:
        raise FreezeVerificationError("manifest_hash_mismatch", "the manifest file's SHA-256 (rule T) differs")
    try:
        manifest = parse_strict_json(data)
    except ValueError:
        raise FreezeManifestFormatError(["the manifest file is not strict UTF-8 JSON"]) from None
    check_manifest(manifest)
    return LoadedManifest(manifest, expected_sha256)


# --- (d) verification (FM-8) --------------------------------------------------------------
def _same_value(a: Any, b: Any) -> bool:
    """Equal JSON values; a bool never equals a number."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    return type(a) is type(b) and a == b


def _frozen_file(frozen_dir: Path, section: dict, what: str) -> bytes:
    """FM-8 item 2: the file exists and the SHA-256 of its raw bytes (rule B) is the recorded one."""
    data = _read_bytes(frozen_dir / section["file"], what)
    if rule_b_sha256(data) != section["sha256"]:
        raise FreezeVerificationError("hash_mismatch", f"the {what}'s SHA-256 (raw bytes) differs from the manifest")
    return data


def _parse_object(data: bytes, keys: tuple[str, ...], what: str) -> dict:
    try:
        parsed = parse_strict_json(data)
    except ValueError:
        raise FreezeVerificationError("unreadable", f"the {what} is not strict UTF-8 JSON") from None
    if not isinstance(parsed, dict) or set(parsed) != set(keys):
        raise FreezeVerificationError("unreadable", f"the {what} is not an object with exactly {', '.join(keys)}")
    return parsed


def _is_safe_scalar(value: Any) -> bool:
    """A JSON scalar the existing contract validators can handle: a string, a bool, null, or a number
    that fits in a float (R1-18-04: lists, objects and integers like 10**400 are not)."""
    if value is None or isinstance(value, (str, bool)):
        return True
    if isinstance(value, float):
        return True
    if isinstance(value, int):
        try:
            float(value)
        except OverflowError:
            return False
        return True
    return False


def _is_scalar_record(record: Any) -> bool:
    return isinstance(record, dict) and all(_is_safe_scalar(v) for v in record.values())


def _check_pace_shape(header: Any, categories: Any) -> None:
    """The research pace table's header and categories hold only values the checks below can take.
    `trip_ids` is the one list: of scalars."""
    if not isinstance(header, dict) or not isinstance(categories, list):
        raise FreezeVerificationError("unreadable", "the research pace table has no header object or category list")
    trip_ids = header.get("trip_ids")
    if not (isinstance(trip_ids, list) and all(_is_safe_scalar(t) for t in trip_ids)) or \
            not _is_scalar_record({k: v for k, v in header.items() if k != "trip_ids"}) or \
            not all(_is_scalar_record(c) for c in categories):
        raise FreezeVerificationError("contract_violation", "the research pace table has a value that is not a "
                                      "JSON scalar of a supported range where contract 3 needs one")


def _check_derived_shape(rows: Any) -> None:
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise FreezeVerificationError("unreadable", "the derived segment table is not a list of records")
    if not all(_is_scalar_record(row) for row in rows):
        raise FreezeVerificationError("contract_violation", "the derived segment table has a value that is not a "
                                      "JSON scalar of a supported range (contract 1)")


def _check_header(research: dict, header: dict) -> None:
    """FM-8 item 3, the header: a research- table whose values are the manifest's."""
    version = header.get("pace_version")
    if not isinstance(version, str) or _RESEARCH_VERSION.fullmatch(version) is None:
        raise FreezeVerificationError("not_research", "the pace table is not a research- table (SB2-T10, S34)")
    differing = [field for field in HEADER_FIELDS if not _same_value(header.get(field), research[field])]
    if differing:
        raise FreezeVerificationError("header_mismatch", "the pace table header differs from research_pace in "
                                      + ", ".join(differing))


def _check_contracts(header: dict, categories: list, rows: list) -> None:
    """FM-8 item 3, the contracts (CL-E1-5): contract 1 (public) on the rows, then contract 3 with them.
    The shapes were checked first; should an existing validator still fail on some value, that is a
    contract violation too, reported through the dedicated exception (R1-18-04)."""
    try:
        derived_violations = validate_derived_segments(rows, "public")
        pace_violations = [] if derived_violations else validate_pace_table(header, categories, rows)
    except (TypeError, ValueError, KeyError, AttributeError, OverflowError, RecursionError):
        raise FreezeVerificationError("contract_violation", "the contract validation could not complete on the "
                                      "values of the frozen tables") from None
    if derived_violations:
        raise FreezeVerificationError("contract_violation", f"the derived segment table breaks contract 1 "
                                      f"({len(derived_violations)} violation(s))", derived_violations)
    if pace_violations:
        raise FreezeVerificationError("contract_violation", f"the research pace table breaks contract 3 with the "
                                      f"derived segment table ({len(pace_violations)} violation(s))", pace_violations)


def _check_derived_rows(section: dict, header: dict, rows: list[dict]) -> None:
    """FM-8 item 4."""
    if len(rows) != section["n_rows"]:
        raise FreezeVerificationError("derived_rows_mismatch", "the derived segment table's row count differs from n_rows")
    if any(row.get("trip_role") != "pace" for row in rows):
        raise FreezeVerificationError("derived_rows_mismatch", "the derived segment table has a row that is not pace")
    versions = {row.get("ingest_version") for row in rows}
    if len(versions) != 1:
        raise FreezeVerificationError("derived_rows_mismatch", "the derived segment table does not have exactly one "
                                      "ingest_version")
    if not _same_value(versions.pop(), section["ingest_version"]):
        raise FreezeVerificationError("derived_rows_mismatch", "the derived segment table's ingest_version differs "
                                      "from the manifest")
    trip_ids = header.get("trip_ids")
    if not isinstance(trip_ids, list) or {row.get("trip_id") for row in rows} != set(trip_ids):
        raise FreezeVerificationError("derived_rows_mismatch", "the derived segment table's trips differ from the "
                                      "pace table header's trip_ids")


def _check_plan(plan: dict, root: Path) -> None:
    """FM-8 item 5, the plan file: rule T (CL-E1-1)."""
    data = _read_bytes(root.joinpath(*plan["path"].split("/")), "analysis plan file")
    if rule_t_sha256(data) != plan["sha256"]:
        raise FreezeVerificationError("plan_mismatch", "the analysis plan's SHA-256 (rule T) differs from the manifest")


def verify_code_fingerprint(files: Mapping[str, str], repo_root) -> None:
    """FM-8 item 5, the code (R1-18-03): first the FM-6 paths listed now are compared with the recorded
    set, without reading any file's content; a different set stops there. Then the files are hashed
    one at a time in sorted order (rule T), and the first hash that differs stops before any further
    file is read. Messages give counts only, never a path (R1-18-02)."""
    root = Path(repo_root)
    try:
        paths = code_fingerprint_paths(root)
    except OSError:
        raise FreezeVerificationError("code_mismatch", "the FM-6 code scope cannot be listed") from None
    listed, recorded = set(paths), set(files)
    if listed != recorded:
        raise FreezeVerificationError("code_mismatch", f"the FM-6 file set differs from the manifest: "
                                      f"{len(listed - recorded)} file(s) not recorded, "
                                      f"{len(recorded - listed)} recorded file(s) missing")
    for relative in paths:
        try:
            digest = rule_t_file_sha256(root / relative)
        except OSError:
            raise FreezeVerificationError("code_mismatch", "a file of the FM-6 scope cannot be read") from None
        if digest != files[relative]:
            raise FreezeVerificationError("code_mismatch", "a file of the FM-6 scope differs from the manifest "
                                          "(rule T)")


def verify_freeze(manifest: Any, frozen_dir, repo_root) -> VerifiedFreeze:
    """FM-8, items 1 to 5, before any data is read; any mismatch raises FreezeVerificationError.

    `frozen_dir` holds the research pace table and the derived segment table under the file names
    the manifest records; `repo_root` is where the plan's path and the FM-6 scope are resolved.
    The returned tables are parsed from the very bytes whose hashes were checked. Each check runs
    as soon as its input is there, so the first mismatch stops before the next file is read: the
    pace table is read, hashed, parsed and its header compared before the derived table is read,
    and both tables pass before the plan and the code are read (R1-18-03)."""
    check_manifest(manifest)                                                     # item 1
    frozen, root = Path(frozen_dir), Path(repo_root)
    research, derived = manifest["research_pace"], manifest["derived_segments"]
    pace_bytes = _frozen_file(frozen, research, "research pace table")         # item 2
    pace = _parse_object(pace_bytes, ("pace_header", "pace_categories"), "research pace table")
    header, categories = pace["pace_header"], pace["pace_categories"]
    _check_pace_shape(header, categories)
    _check_header(research, header)                                              # item 3, header
    derived_bytes = _frozen_file(frozen, derived, "derived segment table")     # item 2
    rows = _parse_object(derived_bytes, ("derived_segments",), "derived segment table")["derived_segments"]
    _check_derived_shape(rows)
    _check_contracts(header, categories, rows)                                   # item 3, contracts 1 and 3
    _check_derived_rows(derived, header, rows)                                   # item 4
    _check_plan(manifest["analysis_plans"]["e1"], root)                          # item 5
    verify_code_fingerprint(manifest["code"]["files"], root)
    return VerifiedFreeze(manifest, header, categories, rows)


def verify_landmarks_file(manifest: Any, landmarks_path) -> None:
    """The landmark file against the manifest (CL-E1-1; R-22-2): with `landmarks: null` no landmark
    file is accepted (pass None for an explicit "no landmark file"); otherwise the file must exist
    and its raw-byte SHA-256 (rule B) must be the recorded one."""
    check_manifest(manifest)
    recorded = manifest["landmarks"]
    if recorded is None:
        if landmarks_path is not None:
            raise FreezeVerificationError("landmarks_mismatch", "the manifest has no landmark file, but one was given")
        return
    if landmarks_path is None:
        raise FreezeVerificationError("landmarks_mismatch", "the manifest records a landmark file, but none was given")
    data = _read_bytes(Path(landmarks_path), "landmark file")
    if rule_b_sha256(data) != recorded["sha256"]:
        raise FreezeVerificationError("landmarks_mismatch", "the landmark file's SHA-256 (raw bytes) differs")


# --- (e) write once -----------------------------------------------------------------------
def write_text_once(path, text: str) -> str:
    """Create `path` with `text` as UTF-8 and LF only; an existing file is an error (FileExistsError)
    and is left as it was. The directory must exist. Returns the SHA-256 of the written bytes
    (rule B; with LF only, rule T gives the same value)."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    if "\r" in text:
        raise ValueError("the text contains a CR; files are written with LF only")
    data = text.encode("utf-8")
    with Path(path).open("xb") as handle:  # "x": fails if the file exists, never truncates it
        handle.write(data)
    return rule_b_sha256(data)


def manifest_text(manifest: Any) -> str:
    """The JSON text of a conforming manifest (sorted keys, two-space indent, final LF)."""
    check_manifest(manifest)
    return json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def write_manifest_once(path, manifest: Any) -> str:
    """Check the manifest (nothing is written when it does not conform), then create the file once.
    Returns the manifest file's SHA-256 under rule T."""
    return write_text_once(path, manifest_text(manifest))
