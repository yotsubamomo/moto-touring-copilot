"""Freeze manifest: file format `moto-freeze-manifest/1` and its verification (SPEC-E1 FM-1 to FM-8).

One manifest records what the E1 Lite freeze fixed: the research pace table, the public derived
segment table, the hash of the holdout list, the analysis plan, a fingerprint of the code, the
landmark file (or none) and route snapshots. It is shared by E1 and E2 (FM-1, FM-7); E2's own
sections come with a new `format` version, not here.

What this module provides (SPEC-E1 E1-2):
- `manifest_violations`: the structure check of format 1 (FM-2 to FM-4, FM-7). It returns a list
  of messages; an empty list means the manifest conforms. Messages name the field and the rule but
  never echo a value, so they carry no trip id, path or other private content.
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

# FM-4: what a manifest must not carry. These scan the free-form strings of a manifest; the fixed
# values (format, holdout.rule, created_at) are checked for equality or format instead.
_TRIP_ID_TOKEN = re.compile(r"(?<![A-Za-z0-9])T[0-9]{3}(?![0-9])")  # contract 1 trip_id
_DATE_TOKEN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TIME_TOKEN = re.compile(r"[0-9]{2}:[0-9]{2}")
_COORDINATE_TOKEN = re.compile(r"[0-9]{1,3}\.[0-9]{4,}")
_PRIVATE_DIRECTORY = "data"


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
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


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


def _free_strings(manifest: dict) -> list[tuple[str, str]]:
    """(field, value) for every string a producer chooses freely; fixed or format-checked values
    (format, manifest_id, created_at, data_origin, holdout.rule, hashes, ids) are left out."""
    out = []
    for section, fields in (("research_pace", ("pace_version", "file", "category_scheme", "margin_basis", "method",
                                                "ingest_version")),
                            ("derived_segments", ("file", "version", "ingest_version")),
                            ("landmarks", ("file", "list_basis"))):
        record = manifest.get(section)
        if isinstance(record, dict):
            out += [(f"{section}.{f}", record[f]) for f in fields if isinstance(record.get(f), str)]
    plans = manifest.get("analysis_plans")
    plan = plans.get("e1") if isinstance(plans, dict) else None
    if isinstance(plan, dict):
        out += [(f"analysis_plans.e1.{f}", plan[f]) for f in ("plan_id", "path") if isinstance(plan.get(f), str)]
    code = manifest.get("code")
    files = code.get("files") if isinstance(code, dict) else None
    if isinstance(files, dict):
        out += [("code.files (a path)", path) for path in files if isinstance(path, str)]
    return out


def _private_content_violations(manifest: dict) -> list[str]:
    """FM-4: no trip id, coordinate, date or time (created_at aside), GPX file or private path."""
    out = []
    for field, value in _free_strings(manifest):
        if _TRIP_ID_TOKEN.search(value):
            out.append(f"{field} contains something shaped like a trip_id (FM-4)")
        if _DATE_TOKEN.search(value) or _TIME_TOKEN.search(value):
            out.append(f"{field} contains a date or a time (FM-4)")
        if _COORDINATE_TOKEN.search(value):
            out.append(f"{field} contains something shaped like a coordinate (FM-4)")
        if value.lower().endswith(".gpx"):
            out.append(f"{field} names a GPX file (FM-4)")
    paths = []
    plans = manifest.get("analysis_plans")
    plan = plans.get("e1") if isinstance(plans, dict) else None
    if isinstance(plan, dict) and isinstance(plan.get("path"), str):
        paths.append(("analysis_plans.e1.path", plan["path"]))
    code = manifest.get("code")
    if isinstance(code, dict) and isinstance(code.get("files"), dict):
        paths += [("code.files (a path)", p) for p in code["files"] if isinstance(p, str)]
    for field, path in paths:
        if path.split("/")[0] == _PRIVATE_DIRECTORY:
            out.append(f"{field} is under the private {_PRIVATE_DIRECTORY}/ directory (FM-4)")
    return out


def manifest_violations(manifest: Any) -> list[str]:
    """(a) The structure check of format 1 (FM-2 to FM-4, FM-7). An empty list means it conforms."""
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


def _strict_json(data: bytes) -> Any:
    """Parse UTF-8 JSON; duplicate keys, NaN and infinities are errors (ValueError)."""
    return json.loads(data.decode("utf-8"), object_pairs_hook=_reject_duplicate_keys,
                      parse_constant=_reject_constant)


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
        manifest = _strict_json(data)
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
        manifest = _strict_json(data)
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
        parsed = _strict_json(data)
    except ValueError:
        raise FreezeVerificationError("unreadable", f"the {what} is not strict UTF-8 JSON") from None
    if not isinstance(parsed, dict) or set(parsed) != set(keys):
        raise FreezeVerificationError("unreadable", f"the {what} is not an object with exactly {', '.join(keys)}")
    return parsed


def _check_pace_table(research: dict, header: Any, categories: Any, rows: list[dict]) -> None:
    """FM-8 item 3."""
    if not isinstance(header, dict) or not isinstance(categories, list) or \
            not all(isinstance(c, dict) for c in categories):
        raise FreezeVerificationError("unreadable", "the research pace table has no header object or category list")
    version = header.get("pace_version")
    if not isinstance(version, str) or _RESEARCH_VERSION.fullmatch(version) is None:
        raise FreezeVerificationError("not_research", "the pace table is not a research- table (SB2-T10, S34)")
    differing = [field for field in HEADER_FIELDS if not _same_value(header.get(field), research[field])]
    if differing:
        raise FreezeVerificationError("header_mismatch", "the pace table header differs from research_pace in "
                                      + ", ".join(differing))
    derived_violations = validate_derived_segments(rows, "public")
    if derived_violations:
        raise FreezeVerificationError("contract_violation", f"the derived segment table breaks contract 1 "
                                      f"({len(derived_violations)} violation(s))", derived_violations)
    pace_violations = validate_pace_table(header, categories, rows)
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
    """FM-8 item 5, the code: the FM-6 scope listed now must be exactly the recorded set of paths,
    and every rule-T hash must be the same."""
    try:
        current = code_fingerprint(repo_root)
    except OSError:
        raise FreezeVerificationError("code_mismatch", "the FM-6 code scope cannot be listed or read") from None
    added = sorted(set(current) - set(files))
    removed = sorted(set(files) - set(current))
    changed = sorted(p for p in set(current) & set(files) if current[p] != files[p])
    if added or removed or changed:
        parts = [f"{label}: {', '.join(paths)}" for label, paths in
                 (("not in the manifest", added), ("missing", removed), ("changed", changed)) if paths]
        raise FreezeVerificationError("code_mismatch", "the code fingerprint differs; " + "; ".join(parts))


def verify_freeze(manifest: Any, frozen_dir, repo_root) -> VerifiedFreeze:
    """FM-8, items 1 to 5, before any data is read; any mismatch raises FreezeVerificationError.

    `frozen_dir` holds the research pace table and the derived segment table under the file names
    the manifest records; `repo_root` is where the plan's path and the FM-6 scope are resolved.
    The returned tables are parsed from the very bytes whose hashes were checked."""
    check_manifest(manifest)                                                     # item 1
    frozen, root = Path(frozen_dir), Path(repo_root)
    research, derived = manifest["research_pace"], manifest["derived_segments"]
    pace_bytes = _frozen_file(frozen, research, "research pace table")         # item 2
    derived_bytes = _frozen_file(frozen, derived, "derived segment table")
    pace = _parse_object(pace_bytes, ("pace_header", "pace_categories"), "research pace table")
    rows = _parse_object(derived_bytes, ("derived_segments",), "derived segment table")["derived_segments"]
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise FreezeVerificationError("unreadable", "the derived segment table is not a list of records")
    header, categories = pace["pace_header"], pace["pace_categories"]
    _check_pace_table(research, header, categories, rows)                       # item 3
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
