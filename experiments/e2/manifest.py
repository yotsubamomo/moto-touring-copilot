"""E2 freeze manifest: format `moto-e2-freeze-manifest/1` and its verification (SPEC-E2 v1 EM-1 to EM-8,
EF-6, CL-E2-1; E2-3).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.5, the Ticket in
section 6.3 and the clarifications in section 14). The E2 manifest is a file of its own, not a new
section of the E1 manifest (CL-E2-1): it binds the E1 manifest `FM-...` by its `manifest_id`, its
path and its rule-T SHA-256, and copies four `research_pace` values of it for the check (EM-3). The
E1 checker (`contracts.freeze_manifest.check_manifest`) refuses this file by its `format`.

What it provides:

- `manifest_violations`: the structure check of EM-1 to EM-8. It returns a list of messages; an
  empty list means the manifest conforms. Every top-level key and every section key is a closed
  set; every string field has a closed grammar and a source (EM-7): there is no free string field,
  so the manifest has no place for a trip id, a coordinate, a private path, a question text or any
  free text. Messages name the field and the rule, never a value.
- Pilot manifests (CL-E2-12): the same format, told apart by `purpose = pilot`. Both `bank` and
  `answer_key` name the one `E2-PILOT-v<N>.json` with the same SHA-256 (rule T); `counts` has the
  definition of `bank.counts` (`counts_of`) without BK-3's limits, and `n_total` is 3; `run_order`
  is the file's `P` ids in file order. The OR-8 cases do not apply (the Pilot file has none).
- `content_violations`: the checks that need the bank and the answer key: `counts` equal
  `bank.counts` (computed, never given by a caller, EM-4), `run_order` is the bank's question order
  (EM-5), every question's `route_id` is in `route_snapshots` (BK-2) and the snapshot, catalog and
  bundle lists are exactly the routes and bundles the questions use, the bank and key files are the
  ones named by their ids.
- `e1_binding_violations`: EM-3 against a loaded E1 manifest.
- EF-6 (EM-6): `code_paths` (every `.py` under `src/moto_copilot/` and `experiments/e2/`, sorted,
  "/" separated), `code_fingerprint` (rule T of each) and `verify_code`.
- Verification that raises `E2FreezeVerificationError` on any mismatch and returns nothing then
  (fail closed): `read_manifest`, `verify_manifest_file_sha256`, `verify_e1`, `verify_plan`,
  `verify_code`, `verify_files`, `verify_route_snapshot_files` and `verify_manifest`, which runs
  them all in that order, each before the next file is read.
- `file_refs`: the (path, SHA-256) pairs of the frozen files the Oracle reads (OR-1; the caller
  turns them into `oracle.FileRef`, since this module may not import the Oracle).
- `manifest_text`, `write_manifest_once`: write a conforming manifest once (`write_text_once`;
  an existing file is an error and stays as it was).

Hash rules (EM-8): files that pass through git (the plan, the bank, the key, the Profile, the
vocabulary, the code, the E1 manifest and this manifest) use rule T; files that stay out of git
by contract (route snapshots, route catalogs, data bundles) use rule B. The rule is fixed per
file, never a parameter, and always one of the `contracts.freeze_manifest` functions.

What it does not do: it does not decide OR-4, OR-5 or OR-8 (the Oracle's, run by `freeze_e2.py`),
does not rebuild route catalogs (BK-6, `freeze_e2.py`) and does not read a route snapshot as a
route (it only hashes the file; `routing` is outside the import boundary). Synthetic manifests are
never E2 results.

Imports: the standard library, `moto_copilot.contracts` and the E2 format module `bank.py` only
(SPEC-E2 section 6.3; DD-E2-5(1)), so the Oracle's import closure stays free of product modules.
No network, no GPX, no environment variable, no log.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any, NamedTuple

import bank  # experiments/e2/bank.py (E2-2), the format layer (DD-E2-5(1))
from moto_copilot.contracts import freeze_manifest as fm

FORMAT = "moto-e2-freeze-manifest/1"                          # EM-1
NORMALIZATION = fm.NORMALIZATION                               # EM-6: crlf-to-lf
DATA_ORIGINS = ("real", "synthetic")                           # EM-2
PURPOSES = ("formal", "pilot")                                 # EM-2

# EM-2: the closed set of top-level keys. EM-3 to EM-6: the closed key set of each section.
TOP_LEVEL_KEYS = ("format", "manifest_id", "created_at", "data_origin", "purpose", "e1_manifest",
                  "research_pace", "analysis_plans", "bank", "answer_key", "profile", "vocabulary",
                  "counts", "run_order", "settings", "route_snapshots", "route_catalogs", "data_bundles",
                  "code", "real_trip")
E1_MANIFEST_KEYS = ("manifest_id", "path", "sha256")
RESEARCH_PACE_KEYS = ("pace_version", "sha256", "category_scheme", "margin_coeff")
ANALYSIS_PLANS_KEYS = ("e2",)
PLAN_KEYS = ("plan_id", "path", "sha256")
FILE_KEYS = ("file", "sha256")
FILE_SECTIONS = ("bank", "answer_key", "profile", "vocabulary")
COUNTS_KEYS = bank.COUNTS_KEYS
SETTINGS_KEYS = ("model", "effort", "max_tokens", "repetitions", "a2_max_model_calls", "group_order")
ROUTE_SNAPSHOT_KEYS = fm.ROUTE_SNAPSHOT_KEYS
ROUTE_CATALOG_KEYS = ("route_id", "catalog_version", "file", "sha256")
DATA_BUNDLE_KEYS = ("bundle_id", "file", "sha256")
CODE_KEYS = ("normalization", "files")

SETTINGS = {"model": "claude-sonnet-5-5", "effort": "medium", "max_tokens": 4096, "repetitions": 1,
            "a2_max_model_calls": 10, "group_order": ["A1", "A2", "A3"]}
"""EM-5: the values of GR-1, fixed. The 10 model calls of A2 are the MVP setting, not validated."""

# EM-1, EM-3, EM-4, EM-6: fixed locations, relative to the repository root.
FREEZE_DIRECTORY = "experiments/e2/freeze"   # where the formal E2 manifests are committed (EM-1)
E1_FREEZE_DIRECTORY = "experiments/freeze"   # where the E1 manifests are (EM-3)
PLAN_PATH = "experiments/e2/ANALYSIS_PLAN.md"
CODE_DIRECTORIES = ("src/moto_copilot", "experiments/e2")
PLAN_ID_MARK = "plan_id:"

# Closed grammars (EM-7). Every pattern is used with fullmatch and spells its classes in ASCII.
_HEX64 = re.compile(r"[0-9a-f]{64}")
_MANIFEST_ID = re.compile(r"E2FM-([0-9]{8})-[0-9]{2}")
_E1_MANIFEST_ID = re.compile(r"FM-([0-9]{8})-[0-9]{2}")
_CREATED_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+08:00")
_RESEARCH_VERSION = re.compile(r"research-[0-9]{2,}")
_THRESHOLD = r"(0|[1-9][0-9]{0,3})"
_CATEGORY_SCHEME = re.compile(rf"curv-tercile-{_THRESHOLD}-{_THRESHOLD}")
_PLAN_ID = re.compile(r"E2-AP-v([1-9][0-9]*)")
_PLAN_DECLARATION = re.compile(r"plan_id: (E2-AP-v[1-9][0-9]*)(?![A-Za-z0-9_-])")
_WORD_CHARACTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")
_QUESTION_ID = re.compile(r"Q[0-9]{2}")
_PILOT_QUESTION_ID = re.compile(r"P[0-9]")
_ROUTE_ID = re.compile(r"RS-[0-9a-f]{10}")
_CATALOG_VERSION = re.compile(r"cat-[0-9a-f]{10}")
_BUNDLE_ID = re.compile(r"DB-[0-9]{2}")
_CODE_NAME = r"[a-z_]+([0-9][a-z_]*)?"                         # FG-8's component grammar
_CODE_PATH = re.compile(rf"(src/moto_copilot|experiments/e2)(/{_CODE_NAME})*/{_CODE_NAME}\.py")
_FILE_ID = {"bank": bank.BANK_ID, "answer_key": bank.KEY_ID, "profile": bank.PROFILE_ID,
            "vocabulary": bank.VOCABULARY_ID}
_PILOT_FILE_ID = {**_FILE_ID, "bank": bank.PILOT_ID, "answer_key": bank.PILOT_ID}  # CL-E2-12 item 1
PILOT_N_TOTAL = 3
"""CL-E2-12 item 2: a Pilot manifest has exactly 3 questions (`DESIGN.md` section 6.3)."""
_JSON = ".json"


class E2FreezeVerificationError(Exception):
    """An E2 freeze manifest check failed. Nothing was returned; stop, do not fall back.

    `reason` is one of: invalid_manifest, manifest_name, manifest_hash_mismatch, file_missing,
    unreadable, e1_manifest, e1_binding, e1_code_mismatch, plan_mismatch, code_mismatch,
    file_mismatch, content_mismatch, snapshot_mismatch. The message names the field and the rule
    only; `violations` lists every problem found (also without values)."""

    def __init__(self, reason: str, message: str, violations=()):
        super().__init__(f"E2 freeze verification failed ({reason}): {message}")
        self.reason = reason
        self.violations = tuple(violations)


class E2ManifestFormatError(E2FreezeVerificationError):
    """The manifest does not conform to `moto-e2-freeze-manifest/1`."""

    def __init__(self, violations):
        violations = list(violations)
        super().__init__("invalid_manifest", f"{len(violations)} format violation(s): " + "; ".join(violations),
                         violations)


class LoadedManifest(NamedTuple):
    manifest: dict
    sha256: str  # rule T of the manifest file's bytes


class VerifiedE2Freeze(NamedTuple):
    """What `verify_manifest` read, each parsed from the bytes whose hash was compared."""

    manifest: dict
    sha256: str
    e1_manifest: dict
    bank: dict
    answer_key: dict
    profile: dict
    vocabulary: dict
    bundles: tuple
    catalogs: tuple


# --- small checks -------------------------------------------------------------------------------
def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_sha256(value: Any) -> bool:
    return type(value) is str and _HEX64.fullmatch(value) is not None


def _matches(pattern: re.Pattern, value: Any) -> bool:
    return type(value) is str and pattern.fullmatch(value) is not None


def _is_finite_number(value: Any) -> bool:
    if type(value) is int:
        try:
            return math.isfinite(float(value))
        except OverflowError:
            return False
    return type(value) is float and math.isfinite(value)


def _same_value(a: Any, b: Any) -> bool:
    """Equal JSON values; a bool never equals a number."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    return type(a) is type(b) and a == b


def _keys(label: str, record: Any, keys: tuple[str, ...]) -> list[str]:
    """The closed key set; the message never names an unknown key (it is a value of the file)."""
    if type(record) is not dict:
        return [f"{label} must be an object"]
    out = [f"{label} is missing the key {key}" for key in keys if key not in record]
    if any(key not in keys for key in record):
        out.append(f"{label} has a key outside its closed key set")
    return out


def _valid_date(digits: str) -> bool:
    try:
        dt.datetime.strptime(digits, "%Y%m%d")
    except ValueError:
        return False
    return True


def is_category_scheme(value: Any) -> bool:
    """FG-5 (the E1 grammar): `curv-tercile-<a>-<b>`, each 0 or up to four digits without a leading
    zero, both multiples of 5, and a <= b."""
    match = _CATEGORY_SCHEME.fullmatch(value) if type(value) is str else None
    if match is None:
        return False
    a, b = int(match.group(1)), int(match.group(2))
    return a % 5 == 0 and b % 5 == 0 and a <= b


def plan_paths(plan_id: Any) -> tuple[str, ...]:
    """EM-4: `experiments/e2/ANALYSIS_PLAN.md`, or `..._v<N>.md` for `E2-AP-v<N>` (the same N)."""
    match = _PLAN_ID.fullmatch(plan_id) if type(plan_id) is str else None
    if match is None:
        return (PLAN_PATH,)
    return (PLAN_PATH, f"experiments/e2/ANALYSIS_PLAN_v{match.group(1)}.md")


def declared_plan_id(data: bytes) -> str | None:
    """EM-4 (CL-E1-12, CL-E1-14, the same rule): the plan's one `plan_id: E2-AP-v<N>` declaration, or
    None. The bytes are normalised as rule T does and decoded as strict UTF-8; `plan_id:` must occur
    exactly once, at the start of the text or after a character that is not an ASCII letter, digit,
    `_` or `-`, followed by one space and `E2-AP-v<N>` that no such character follows."""
    try:
        text = bytes(data).replace(b"\r\n", b"\n").decode("utf-8")
    except UnicodeDecodeError:
        return None
    if text.count(PLAN_ID_MARK) != 1:
        return None
    at = text.index(PLAN_ID_MARK)
    if at > 0 and text[at - 1] in _WORD_CHARACTERS:
        return None
    match = _PLAN_DECLARATION.match(text, at)
    return match.group(1) if match else None


def e1_manifest_path(manifest_id: str) -> str:
    """EM-3: `experiments/freeze/<manifest_id>.json`."""
    if not _matches(_E1_MANIFEST_ID, manifest_id):
        raise ValueError("the E1 manifest_id is not FM-<YYYYMMDD>-<NN>")
    return f"{E1_FREEZE_DIRECTORY}/{manifest_id}{_JSON}"


def bundle_file_name(bundle_id: str) -> str:
    """EM-4, EM-7: a data bundle's file is `bundle-<bundle_id>.json` (the grammar and source of
    `data_bundles[].file`)."""
    if not _matches(_BUNDLE_ID, bundle_id):
        raise ValueError("bundle_id is not DB- and two digits")
    return f"bundle-{bundle_id}{_JSON}"


def snapshot_file_name(snapshot_id: str) -> str:
    """A route snapshot's file in the snapshot store: `SN-<10 hex>.json` (`routing.store`)."""
    if not (type(snapshot_id) is str and re.fullmatch(r"SN-[0-9a-f]{10}", snapshot_id)):
        raise ValueError("snapshot_id is not SN- and 10 lowercase hex digits")
    return f"{snapshot_id}{_JSON}"


def is_code_path(value: Any) -> bool:
    """EM-6, EM-7: a `.py` under `src/moto_copilot/` or `experiments/e2/` whose every component has
    FG-8's grammar (lower-case letters and underscores with at most one digit run, not first)."""
    return _matches(_CODE_PATH, value)


# --- EF-6 ---------------------------------------------------------------------------------------
def code_paths(repo_root) -> list[str]:
    """EM-6: every `.py` under `src/moto_copilot/` and `experiments/e2/` (subdirectories included),
    as repository-relative paths with "/" in sorted order. A directory that does not exist is an
    error (FileNotFoundError): the scope is never silently smaller."""
    root = Path(repo_root)
    found: set[str] = set()
    for relative in CODE_DIRECTORIES:
        directory = root.joinpath(*relative.split("/"))
        if not directory.is_dir():
            raise FileNotFoundError(f"EF-6 directory {relative} does not exist")
        for dirpath, dirnames, filenames in os.walk(directory):
            dirnames.sort()
            for name in filenames:
                path = Path(dirpath) / name
                if name.endswith(".py") and path.is_file():
                    found.add(path.relative_to(root).as_posix())
    return sorted(found)


def code_fingerprint(repo_root) -> dict[str, str]:
    """`code.files` of EM-6: each EF-6 path and its rule-T SHA-256."""
    root = Path(repo_root)
    return {relative: fm.rule_t_file_sha256(root.joinpath(*relative.split("/"))) for relative in code_paths(root)}


def verify_code(files: Mapping[str, str], repo_root) -> None:
    """EM-6: the EF-6 paths listed now must be exactly the recorded set (compared before any file
    is read); then each file is hashed in sorted order (rule T) and the first difference stops
    before the next file is read. Messages give counts only, never a path."""
    root = Path(repo_root)
    try:
        paths = code_paths(root)
    except OSError:
        raise E2FreezeVerificationError("code_mismatch", "the EF-6 code scope cannot be listed") from None
    listed, recorded = set(paths), set(files)
    if listed != recorded:
        raise E2FreezeVerificationError("code_mismatch", f"the EF-6 file set differs from the manifest: "
                                        f"{len(listed - recorded)} file(s) not recorded, "
                                        f"{len(recorded - listed)} recorded file(s) missing")
    for relative in paths:
        try:
            digest = fm.rule_t_file_sha256(root.joinpath(*relative.split("/")))
        except OSError:
            raise E2FreezeVerificationError("code_mismatch", "a file of the EF-6 scope cannot be read") from None
        if digest != files[relative]:
            raise E2FreezeVerificationError("code_mismatch", "a file of the EF-6 scope differs from the manifest "
                                            "(rule T)")


# --- structure (EM-1 to EM-8) -------------------------------------------------------------------
def route_snapshots_violations(section: Any) -> list[str]:
    """EM-4: FM-7's four-key items with the same grammar as E1-2 (the one function of
    `contracts.freeze_manifest`, frozen by FM-6, so the two cannot drift apart)."""
    return fm._route_snapshots_violations(section)


def _e1_manifest_violations(section: dict) -> list[str]:
    out = []
    manifest_id = section.get("manifest_id")
    match = _E1_MANIFEST_ID.fullmatch(manifest_id) if type(manifest_id) is str else None
    if "manifest_id" in section and (match is None or not _valid_date(match.group(1))):
        out.append("e1_manifest.manifest_id is not FM-<YYYYMMDD>-<NN> with a valid date")
    if "path" in section and (match is None or section["path"] != f"{E1_FREEZE_DIRECTORY}/{manifest_id}{_JSON}"):
        out.append("e1_manifest.path is not experiments/freeze/<e1_manifest.manifest_id>.json (EM-3)")
    if "sha256" in section and not _is_sha256(section["sha256"]):
        out.append("e1_manifest.sha256 is not 64 lowercase hex characters")
    return out


def _research_pace_violations(section: dict) -> list[str]:
    out = []
    if "pace_version" in section and not _matches(_RESEARCH_VERSION, section["pace_version"]):
        out.append("research_pace.pace_version is not research- followed by two or more digits")
    if "sha256" in section and not _is_sha256(section["sha256"]):
        out.append("research_pace.sha256 is not 64 lowercase hex characters")
    if "category_scheme" in section and not is_category_scheme(section["category_scheme"]):
        out.append("research_pace.category_scheme is not curv-tercile-<a>-<b> (FG-5)")
    if "margin_coeff" in section and not _is_finite_number(section["margin_coeff"]):
        out.append("research_pace.margin_coeff is not a finite number")
    return out


def _analysis_plans_violations(section: Any) -> list[str]:
    out = _keys("analysis_plans", section, ANALYSIS_PLANS_KEYS)
    if type(section) is not dict or "e2" not in section:
        return out
    plan = section["e2"]
    out += _keys("analysis_plans.e2", plan, PLAN_KEYS)
    if type(plan) is not dict:
        return out
    if "plan_id" in plan and not _matches(_PLAN_ID, plan["plan_id"]):
        out.append("analysis_plans.e2.plan_id is not E2-AP-v<N>")
    if "path" in plan and plan["path"] not in plan_paths(plan.get("plan_id")):
        out.append("analysis_plans.e2.path is not the analysis plan path allowed for its plan_id (EM-4)")
    if "sha256" in plan and not _is_sha256(plan["sha256"]):
        out.append("analysis_plans.e2.sha256 is not 64 lowercase hex characters")
    return out


def _file_section_violations(name: str, section: dict, purpose: Any) -> list[str]:
    out = []
    value = section.get("file")
    pattern = (_PILOT_FILE_ID if purpose == "pilot" else _FILE_ID)[name]
    if "file" in section and not (type(value) is str and value.endswith(_JSON)
                                  and pattern.fullmatch(value[: -len(_JSON)])):
        out.append(f"{name}.file is not the BK-1 file name of its kind for the purpose (<id>.json)")
    if "sha256" in section and not _is_sha256(section["sha256"]):
        out.append(f"{name}.sha256 is not 64 lowercase hex characters")
    return out


def _counts_violations(section: dict, purpose: Any) -> list[str]:
    out = []
    for key in COUNTS_KEYS:
        if key in section and not (_is_int(section[key]) and section[key] >= 0):
            out.append(f"counts.{key} is not a non-negative integer")
    if out or any(key not in section for key in COUNTS_KEYS):
        return out
    c = section
    if c["n_total"] != c["n_weather_real"] + c["n_weather_sim"]:
        out.append("counts: n_total is not n_weather_real + n_weather_sim (BK-3)")
    if c["n_total"] != c["n_expected_feasible"] + c["n_expected_infeasible"]:
        out.append("counts: n_total is not n_expected_feasible + n_expected_infeasible")
    if c["n_round_trip"] > c["n_total"]:
        out.append("counts: n_round_trip is more than n_total")
    if purpose == "pilot" and c["n_total"] != PILOT_N_TOTAL:
        out.append("counts: n_total of a Pilot manifest is not 3 (CL-E2-12)")
    if purpose == "formal":
        if not bank.N_TOTAL_MIN <= c["n_total"] <= bank.N_TOTAL_MAX:
            out.append("counts: n_total is outside 12 to 15 (BK-3)")
        if c["n_weather_sim"] > bank.N_WEATHER_SIM_MAX:
            out.append("counts: n_weather_sim is more than 3 (BK-3)")
        if c["n_expected_feasible"] < 1 or c["n_expected_infeasible"] < 1:
            out.append("counts: no question expected feasible or none expected INFEASIBLE (BK-3)")
    return out


def _run_order_violations(order: Any, counts: Any, purpose: Any) -> list[str]:
    if type(order) is not list:
        return ["run_order must be a list"]
    out = []
    pilot = purpose == "pilot"
    if any(not _matches(_PILOT_QUESTION_ID if pilot else _QUESTION_ID, q) for q in order):
        out.append("run_order has an item that is not " + ("P and one digit (CL-E2-12)" if pilot else "Q and two digits"))
    strings = [q for q in order if type(q) is str]
    if len(set(strings)) != len(strings):
        out.append("run_order has a question_id more than once (EM-5)")
    if type(counts) is dict and _is_int(counts.get("n_total")) and len(order) != counts["n_total"]:
        out.append("run_order does not have n_total items (EM-5)")
    return out


def _settings_violations(section: dict) -> list[str]:
    return [f"settings.{key} is not the GR-1 value (EM-5)" for key in SETTINGS_KEYS
            if key in section and not _same_json(section[key], SETTINGS[key])]


def _same_json(a: Any, b: Any) -> bool:
    if type(a) is list and type(b) is list:
        return len(a) == len(b) and all(_same_json(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


def _listed_violations(name: str, section: Any, keys: tuple[str, ...], check) -> list[str]:
    if type(section) is not list:
        return [f"{name} must be a list"]
    out = []
    for i, item in enumerate(section):
        label = f"{name}[{i}]"
        out += _keys(label, item, keys)
        if type(item) is dict:
            out += check(label, item)
    return out


def _route_catalog_item(label: str, item: dict) -> list[str]:
    out = []
    route_id = item.get("route_id")
    if "route_id" in item and not _matches(_ROUTE_ID, route_id):
        out.append(f"{label}.route_id is not RS- and 10 lowercase hex digits")
    if "catalog_version" in item and not _matches(_CATALOG_VERSION, item["catalog_version"]):
        out.append(f"{label}.catalog_version is not cat- and 10 lowercase hex digits (RC-3)")
    if "file" in item and not (_matches(_ROUTE_ID, route_id) and item["file"] == bank.catalog_file_name(route_id)):
        out.append(f"{label}.file is not catalog-<route_id>.json (BK-6)")
    if "sha256" in item and not _is_sha256(item["sha256"]):
        out.append(f"{label}.sha256 is not 64 lowercase hex characters")
    return out


def _data_bundle_item(label: str, item: dict) -> list[str]:
    out = []
    bundle_id = item.get("bundle_id")
    if "bundle_id" in item and not _matches(_BUNDLE_ID, bundle_id):
        out.append(f"{label}.bundle_id is not DB- and two digits")
    if "file" in item and not (_matches(_BUNDLE_ID, bundle_id) and item["file"] == bundle_file_name(bundle_id)):
        out.append(f"{label}.file is not bundle-<bundle_id>.json (EM-7)")
    if "sha256" in item and not _is_sha256(item["sha256"]):
        out.append(f"{label}.sha256 is not 64 lowercase hex characters")
    return out


def _duplicates(name: str, section: Any, key: str) -> list[str]:
    if type(section) is not list:
        return []
    values = [item.get(key) for item in section if type(item) is dict and type(item.get(key)) is str]
    return [f"{name} has a {key} more than once"] if len(set(values)) != len(values) else []


def _code_violations(section: dict) -> list[str]:
    out = []
    if "normalization" in section and section["normalization"] != NORMALIZATION:
        out.append(f"code.normalization is not {NORMALIZATION}")
    files = section.get("files")
    if "files" in section:
        if type(files) is not dict or not files:
            out.append("code.files must be a non-empty object of path -> SHA-256")
        else:
            outside = sum(1 for path in files if not is_code_path(path))
            if outside:
                out.append(f"code.files has {outside} key(s) outside the EF-6 scope and name grammar (EM-6, FG-8)")
            if any(not _is_sha256(digest) for digest in files.values()):
                out.append("code.files has a value that is not 64 lowercase hex characters")
    return out


def manifest_violations(manifest: Any) -> list[str]:
    """EM-1 to EM-8: key sets, types and the closed grammar of every string field. An empty list
    means the manifest conforms. Messages name the field and the rule, never a value."""
    if type(manifest) is not dict:
        return ["the manifest must be a JSON object"]
    m = manifest
    out = _keys("manifest", m, TOP_LEVEL_KEYS)
    if "format" in m and m["format"] != FORMAT:
        out.append(f"format is not {FORMAT}")
    manifest_id = m.get("manifest_id")
    id_match = _MANIFEST_ID.fullmatch(manifest_id) if type(manifest_id) is str else None
    if "manifest_id" in m and (id_match is None or not _valid_date(id_match.group(1))):
        out.append("manifest_id is not E2FM-<YYYYMMDD>-<NN> with a valid date (EM-1)")
    created_at = m.get("created_at")
    created_ok = _matches(_CREATED_AT, created_at)
    if created_ok:
        try:
            dt.datetime.fromisoformat(created_at)
        except ValueError:
            created_ok = False
    if "created_at" in m and not created_ok:
        out.append("created_at is not an ISO 8601 date-time with the +08:00 offset")
    if id_match is not None and created_ok and id_match.group(1) != created_at[:10].replace("-", ""):
        out.append("manifest_id's date is not the date of created_at in +08:00 (EM-1)")
    if "data_origin" in m and m["data_origin"] not in DATA_ORIGINS:
        out.append("data_origin is not one of real, synthetic")
    if "purpose" in m and m["purpose"] not in PURPOSES:
        out.append("purpose is not one of formal, pilot")
    for key, keys, check in (("e1_manifest", E1_MANIFEST_KEYS, _e1_manifest_violations),
                             ("research_pace", RESEARCH_PACE_KEYS, _research_pace_violations),
                             ("settings", SETTINGS_KEYS, _settings_violations),
                             ("code", CODE_KEYS, _code_violations)):
        if key in m:
            out += _keys(key, m[key], keys)
            if type(m[key]) is dict:
                out += check(m[key])
    if "analysis_plans" in m:
        out += _analysis_plans_violations(m["analysis_plans"])
    for key in FILE_SECTIONS:
        if key in m:
            out += _keys(key, m[key], FILE_KEYS)
            if type(m[key]) is dict:
                out += _file_section_violations(key, m[key], m.get("purpose"))
    if m.get("purpose") == "pilot" and "bank" in m and "answer_key" in m and not _same_json(m["bank"], m["answer_key"]):
        out.append("bank and answer_key of a Pilot manifest are not the same file and SHA-256 (CL-E2-12)")
    if "counts" in m:
        out += _keys("counts", m["counts"], COUNTS_KEYS)
        if type(m["counts"]) is dict:
            out += _counts_violations(m["counts"], m.get("purpose"))
    if "run_order" in m:
        out += _run_order_violations(m["run_order"], m.get("counts"), m.get("purpose"))
    if "route_snapshots" in m:
        out += route_snapshots_violations(m["route_snapshots"])
    if "route_catalogs" in m:
        out += _listed_violations("route_catalogs", m["route_catalogs"], ROUTE_CATALOG_KEYS, _route_catalog_item)
        out += _duplicates("route_catalogs", m["route_catalogs"], "route_id")
    if "data_bundles" in m:
        out += _listed_violations("data_bundles", m["data_bundles"], DATA_BUNDLE_KEYS, _data_bundle_item)
        out += _duplicates("data_bundles", m["data_bundles"], "bundle_id")
    if "real_trip" in m and m["real_trip"] is not None:
        out.append("real_trip is not null (DD-E2-3: v1 has no real-trip question)")
    return out


def check_manifest(manifest: Any) -> None:
    """Raise E2ManifestFormatError unless the manifest conforms."""
    violations = manifest_violations(manifest)
    if violations:
        raise E2ManifestFormatError(violations)


# --- content (needs the bank and the key) -------------------------------------------------------
def counts_of(questions, answers) -> dict[str, int]:
    """EM-4's `counts` with the definition of `bank.counts`, for questions and answers that
    conform: the formal bank and key, or the Pilot file's own questions and answers (CL-E2-12
    item 2, where BK-3's limits do not apply). A test compares it with `bank.counts`."""
    by_id = {a["question_id"]: a for a in answers}
    statuses = [by_id[q["question_id"]]["expected_status"] for q in questions if q["question_id"] in by_id]
    return {
        "n_total": len(questions),
        "n_weather_real": sum(1 for q in questions if q["weather_origin"] == "real"),
        "n_weather_sim": sum(1 for q in questions if q["weather_origin"] == "simulated"),
        "n_expected_feasible": sum(1 for s in statuses if s in bank.FEASIBLE_STATUSES),
        "n_expected_infeasible": sum(1 for s in statuses if s == "INFEASIBLE"),
        "n_round_trip": sum(1 for q in questions if q["trip_type"] == "round_trip"),
    }


def content_violations(manifest: Mapping, bank_content: Mapping, key_content: Mapping) -> list[str]:
    """The checks of a conforming manifest against the bank and the key it records: `counts` equal
    `bank.counts` (EM-4); `run_order` is the bank's question order (EM-5); the route ids of
    `route_snapshots` and of `route_catalogs` are each exactly the routes the questions use, so every
    question's `route_id` is in `route_snapshots` (BK-2); the bundle ids of `data_bundles` are exactly
    the bundles the questions use; the bank and key files are named by their ids. For a Pilot
    manifest (CL-E2-12) `bank_content` and `key_content` are both the Pilot file: it conforms to
    `bank.pilot_violations`, `counts` is `counts_of` its questions and answers, `run_order` is its
    `P` ids in file order and both file sections name it. Raises nothing: a file that does not
    conform is reported as a violation."""
    pilot = manifest["purpose"] == "pilot"
    if pilot:
        if bank.pilot_violations(bank_content) or key_content != bank_content:
            return ["the Pilot file does not conform, or bank and answer_key are not the one Pilot file (CL-E2-12)"]
        questions, answers, file_id = bank_content["questions"], bank_content["answers"], bank_content["pilot_id"]
        expected_counts, names = counts_of(questions, answers), (file_id, file_id)
    else:
        if bank.bank_key_violations(bank_content, key_content):
            return ["the bank and the answer key do not conform (BK-1 to BK-4)"]
        questions = bank_content["questions"]
        expected_counts = bank.counts(bank_content, key_content)
        names = (bank_content["bank_id"], key_content["key_id"])
    out = []
    if manifest["counts"] != expected_counts:
        out.append("counts is not what the bank and the key give (EM-4)")
    if manifest["run_order"] != [q["question_id"] for q in questions]:
        out.append("run_order is not the bank's question order (EM-5)")
    routes = {q["route_id"] for q in questions}
    snapshot_routes = [s["route_id"] for s in manifest["route_snapshots"]]
    if any(q["route_id"] not in snapshot_routes for q in questions):
        out.append("a question's route_id is not in route_snapshots (BK-2)")
    if set(snapshot_routes) != routes or len(set(snapshot_routes)) != len(snapshot_routes):
        out.append("route_snapshots are not exactly the routes of the questions, once each")
    catalog_routes = [c["route_id"] for c in manifest["route_catalogs"]]
    if set(catalog_routes) != routes:
        out.append("route_catalogs are not exactly the routes of the questions (BK-6)")
    if {b["bundle_id"] for b in manifest["data_bundles"]} != {q["bundle_id"] for q in questions}:
        out.append("data_bundles are not exactly the bundles of the questions")
    if manifest["bank"]["file"] != f"{names[0]}{_JSON}":
        out.append("bank.file is not the bank's bank_id")
    if manifest["answer_key"]["file"] != f"{names[1]}{_JSON}":
        out.append("answer_key.file is not the key's key_id")
    return out


def e1_binding_violations(manifest: Mapping, e1: fm.LoadedManifest) -> list[str]:
    """EM-3: `e1_manifest` names the loaded E1 manifest (its `manifest_id`, its path and its rule-T
    SHA-256) and the four `research_pace` values equal the E1 manifest's. A real E2 manifest binds a
    real E1 manifest."""
    section, research = manifest["e1_manifest"], manifest["research_pace"]
    e1_id = e1.manifest.get("manifest_id")
    out = []
    if section["manifest_id"] != e1_id:
        out.append("e1_manifest.manifest_id is not the E1 manifest's manifest_id (EM-3)")
    if section["sha256"] != e1.sha256:
        out.append("e1_manifest.sha256 is not the E1 manifest's SHA-256 under rule T (EM-3)")
    e1_research = e1.manifest.get("research_pace") or {}
    differing = [key for key in RESEARCH_PACE_KEYS if not _same_value(research.get(key), e1_research.get(key))]
    if differing:
        out.append("research_pace differs from the E1 manifest in " + ", ".join(differing) + " (EM-3)")
    if manifest["data_origin"] == "real" and e1.manifest.get("data_origin") != "real":
        out.append("a real E2 manifest binds an E1 manifest that is not real")
    return out


# --- reading and verification -------------------------------------------------------------------
def _read_bytes(path: Path, what: str) -> bytes:
    if not path.is_file():
        raise E2FreezeVerificationError("file_missing", f"the {what} does not exist or is not a regular file")
    try:
        return path.read_bytes()
    except OSError:
        raise E2FreezeVerificationError("unreadable", f"the {what} cannot be read") from None


def _load(data: bytes, name: str) -> dict:
    try:
        content = fm.parse_strict_json(data)
    except ValueError:
        raise E2ManifestFormatError(["the manifest file is not strict UTF-8 JSON"]) from None
    check_manifest(content)
    if name != f"{content['manifest_id']}{_JSON}":
        raise E2FreezeVerificationError("manifest_name", "the manifest file name is not <manifest_id>.json (EM-1)")
    return content


def read_manifest(path) -> LoadedManifest:
    """Read a manifest file once: its conforming content (named `<manifest_id>.json`) and the
    rule-T SHA-256 of the same bytes."""
    path = Path(path)
    data = _read_bytes(path, "E2 manifest file")
    return LoadedManifest(_load(data, path.name), fm.rule_t_sha256(data))


def verify_manifest_file_sha256(path, expected_sha256: str) -> LoadedManifest:
    """The manifest file's own SHA-256 (rule T) must be `expected_sha256` and the file must conform."""
    if not _is_sha256(expected_sha256):
        raise E2FreezeVerificationError("manifest_hash_mismatch", "the expected SHA-256 is not 64 lowercase hex characters")
    path = Path(path)
    data = _read_bytes(path, "E2 manifest file")
    if fm.rule_t_sha256(data) != expected_sha256:
        raise E2FreezeVerificationError("manifest_hash_mismatch", "the E2 manifest file's SHA-256 (rule T) differs")
    return LoadedManifest(_load(data, path.name), expected_sha256)


def verify_e1(manifest: Mapping, repo_root) -> fm.LoadedManifest:
    """EM-3: the E1 manifest at `e1_manifest.path` below `repo_root` has the recorded rule-T SHA-256
    and conforms to format 1 (`verify_manifest_file_sha256`, `check_manifest`), is named by its own
    `manifest_id`, binds as `e1_binding_violations` says, and the FM-6 code is the E1 manifest's
    (`verify_code_fingerprint`). Only tracked files are read: the E1 manifest and the FM-6 files.
    The two research tables stay unread (the Runner's `verify_freeze`, RB-7)."""
    check_manifest(manifest)
    root = Path(repo_root)
    section = manifest["e1_manifest"]
    path = root.joinpath(*section["path"].split("/"))
    try:
        e1 = fm.verify_manifest_file_sha256(path, section["sha256"])
    except fm.FreezeVerificationError as error:
        raise E2FreezeVerificationError("e1_manifest", f"the E1 manifest does not verify ({error.reason})") from None
    if e1.manifest["manifest_id"] != section["manifest_id"]:
        raise E2FreezeVerificationError("e1_binding", "the E1 manifest's manifest_id is not its file name")
    found = e1_binding_violations(manifest, e1)
    if found:
        raise E2FreezeVerificationError("e1_binding", f"{len(found)} binding violation(s): " + "; ".join(found), found)
    try:
        fm.verify_code_fingerprint(e1.manifest["code"]["files"], root)
    except fm.FreezeVerificationError as error:
        raise E2FreezeVerificationError("e1_code_mismatch", f"the FM-6 code is not the E1 manifest's ({error.reason})") from None
    return e1


def verify_plan(manifest: Mapping, repo_root) -> None:
    """EM-4: the plan file at its recorded path has the recorded rule-T SHA-256 and declares exactly
    one `plan_id:` equal to the recorded `plan_id`, judged on the same bytes."""
    plan = manifest["analysis_plans"]["e2"]
    data = _read_bytes(Path(repo_root).joinpath(*plan["path"].split("/")), "E2 analysis plan")
    if fm.rule_t_sha256(data) != plan["sha256"]:
        raise E2FreezeVerificationError("plan_mismatch", "the analysis plan's SHA-256 (rule T) differs from the manifest")
    if declared_plan_id(data) != plan["plan_id"]:
        raise E2FreezeVerificationError("plan_mismatch", "the analysis plan does not declare exactly one plan_id "
                                        "equal to the manifest's")


_READERS = {"bank": bank.read_bank, "answer_key": bank.read_answer_key, "profile": bank.read_profile,
            "vocabulary": bank.read_vocabulary}
_PILOT_READERS = {**_READERS, "bank": bank.read_pilot, "answer_key": bank.read_pilot}  # CL-E2-12 item 1


def file_refs(manifest: Mapping, tracked_dir, data_dir) -> dict:
    """The (path, SHA-256) pairs the Oracle's `load_frozen` takes, from the manifest (OR-1; #50 C-1):
    `bank_file`, `key_file`, `profile_file` under `tracked_dir`; `bundle_files`, `catalog_files`
    (lists, in the manifest's order) under `data_dir`. For a Pilot manifest (CL-E2-12) the keys are
    the ones `load_frozen_pilot` takes: `pilot_file` (the one file both sections name),
    `profile_file`, `bundle_files`, `catalog_files`."""
    tracked, data = Path(tracked_dir), Path(data_dir)
    if manifest["purpose"] == "pilot":
        return {
            "pilot_file": (tracked / manifest["bank"]["file"], manifest["bank"]["sha256"]),
            "profile_file": (tracked / manifest["profile"]["file"], manifest["profile"]["sha256"]),
            "bundle_files": [(data / b["file"], b["sha256"]) for b in manifest["data_bundles"]],
            "catalog_files": [(data / c["file"], c["sha256"]) for c in manifest["route_catalogs"]],
        }
    return {
        "bank_file": (tracked / manifest["bank"]["file"], manifest["bank"]["sha256"]),
        "key_file": (tracked / manifest["answer_key"]["file"], manifest["answer_key"]["sha256"]),
        "profile_file": (tracked / manifest["profile"]["file"], manifest["profile"]["sha256"]),
        "bundle_files": [(data / b["file"], b["sha256"]) for b in manifest["data_bundles"]],
        "catalog_files": [(data / c["file"], c["sha256"]) for c in manifest["route_catalogs"]],
    }


def _read_recorded(reader, what: str, path: Path, sha256: str) -> bank.Loaded:
    try:
        loaded = reader(path)
    except bank.BankFormatError as error:
        raise E2FreezeVerificationError("file_mismatch", f"the {what} file does not conform or is missing",
                                        error.violations) from None
    if loaded.sha256 != sha256:
        raise E2FreezeVerificationError("file_mismatch", f"the {what} file's SHA-256 differs from the manifest (EM-8)")
    return loaded


def verify_files(manifest: Mapping, tracked_dir, data_dir) -> dict:
    """Every recorded bank, key, Profile and vocabulary file (rule T, under `tracked_dir`) and every
    data bundle and route catalog (rule B, under `data_dir`), read once with the `bank.py` readers
    and compared with its recorded SHA-256; then `content_violations`, the bundle ids and catalog
    versions against the files, and `bank.bank_data_violations` over the whole set. For a Pilot
    manifest (CL-E2-12) the `bank` and `answer_key` sections are the one Pilot file, read with
    `bank.read_pilot`, and the last check is `bank.pilot_data_violations`. Returns the contents."""
    tracked, data = Path(tracked_dir), Path(data_dir)
    pilot = manifest["purpose"] == "pilot"
    readers = _PILOT_READERS if pilot else _READERS
    out = {name: _read_recorded(readers[name], name, tracked / manifest[name]["file"], manifest[name]["sha256"]).content
           for name in FILE_SECTIONS}
    bundles = []
    for item in manifest["data_bundles"]:
        loaded = _read_recorded(bank.read_bundle, "data bundle", data / item["file"], item["sha256"])
        if loaded.content["bundle_id"] != item["bundle_id"]:
            raise E2FreezeVerificationError("file_mismatch", "a data bundle's bundle_id is not the manifest's")
        bundles.append(loaded.content)
    catalogs = []
    for item in manifest["route_catalogs"]:
        loaded = _read_recorded(bank.read_catalog, "route catalog", data / item["file"], item["sha256"])
        if loaded.content["route"]["catalog_version"] != item["catalog_version"]:
            raise E2FreezeVerificationError("file_mismatch", "a route catalog's catalog_version is not the manifest's")
        catalogs.append(loaded.content)
    found = content_violations(manifest, out["bank"], out["answer_key"])
    if found:
        raise E2FreezeVerificationError("content_mismatch", f"{len(found)} content violation(s): " + "; ".join(found),
                                        found)
    if pilot:
        found = bank.pilot_data_violations(out["bank"], out["profile"], bundles, catalogs)
    else:
        found = bank.bank_data_violations(out["bank"], out["answer_key"], out["profile"], bundles, catalogs)
    if found:
        raise E2FreezeVerificationError("content_mismatch", "the bank, key, Profile and frozen data do not conform "
                                        "together (BK-3 to BK-6)", found)
    out["bundles"], out["catalogs"] = tuple(bundles), tuple(catalogs)
    return out


def verify_route_snapshot_files(manifest: Mapping, snapshot_dir) -> None:
    """Each recorded route snapshot file `<snapshot_id>.json` in `snapshot_dir` has the recorded
    SHA-256 of its raw bytes (rule B; the value `routing.store.select_strict` compares). Reading the
    snapshot as a route is the caller's (`select_strict`; outside this module's imports)."""
    directory = Path(snapshot_dir)
    for item in manifest["route_snapshots"]:
        data = _read_bytes(directory / snapshot_file_name(item["snapshot_id"]), "route snapshot file")
        if fm.rule_b_sha256(data) != item["sha256"]:
            raise E2FreezeVerificationError("snapshot_mismatch", "a route snapshot file's SHA-256 (raw bytes) "
                                            "differs from the manifest")


def verify_manifest(path, expected_sha256: str, *, repo_root, tracked_dir, data_dir, snapshot_dir) -> VerifiedE2Freeze:
    """The whole check, each step before the next file is read: the manifest file (rule T, format,
    name), the E1 binding and FM-6 (`verify_e1`), the plan, EF-6, the tracked and untracked frozen
    files with the content checks, and the route snapshot files. Raises E2FreezeVerificationError."""
    loaded = verify_manifest_file_sha256(path, expected_sha256)
    m = loaded.manifest
    e1 = verify_e1(m, repo_root)
    verify_plan(m, repo_root)
    verify_code(m["code"]["files"], repo_root)
    files = verify_files(m, tracked_dir, data_dir)
    verify_route_snapshot_files(m, snapshot_dir)
    return VerifiedE2Freeze(m, loaded.sha256, e1.manifest, files["bank"], files["answer_key"], files["profile"],
                            files["vocabulary"], files["bundles"], files["catalogs"])


# --- write once ---------------------------------------------------------------------------------
def manifest_text(manifest: Any) -> str:
    """The JSON text of a conforming manifest (sorted keys, two-space indent, final LF)."""
    check_manifest(manifest)
    return json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def write_manifest_once(path, manifest: Any) -> str:
    """Check the manifest (nothing is written when it does not conform or the file name is not
    `<manifest_id>.json`), then create the file once (`write_text_once`: an existing file is an
    error, FileExistsError, and keeps its bytes). Returns the SHA-256 under rule T."""
    text = manifest_text(manifest)
    if Path(path).name != f"{manifest['manifest_id']}{_JSON}":
        raise E2FreezeVerificationError("manifest_name", "the manifest file name is not <manifest_id>.json (EM-1)")
    return fm.write_text_once(path, text)
