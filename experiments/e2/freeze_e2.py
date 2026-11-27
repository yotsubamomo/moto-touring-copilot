"""E2 freeze script (SPEC-E2 v1 EM-9, BK-3, BK-6, EM-3, EF-6; E2-3): write the E2 freeze manifest
once, and (`build-catalog`) a frozen route catalog file once.

    PYTHONPATH=src python experiments/e2/freeze_e2.py build-catalog \
        --e1-manifest experiments/freeze/FM-<YYYYMMDD>-<NN>.json --e1-manifest-sha256 <rule T> \
        --snapshot-dir <route snapshot store> --route-id RS-<10 hex> --bundle <data bundle> \
        --name <route name> --out-dir <existing folder outside experiments/e2/freeze/>

    PYTHONPATH=src python experiments/e2/freeze_e2.py freeze \
        --e1-manifest experiments/freeze/FM-<YYYYMMDD>-<NN>.json --e1-manifest-sha256 <rule T> \
        --plan experiments/e2/ANALYSIS_PLAN.md --plan-id E2-AP-v<N> \
        --tracked-dir <folder of the bank files> --bank-id E2-BANK-v<N> --key-id E2-KEY-v<N> \
        --profile-id E2-PROFILE-v<N> --vocabulary-id E2-VOCAB-v<N> \
        --data-dir <folder of the data bundles and route catalogs> --snapshot-dir <route snapshot store> \
        --manifest-id E2FM-<YYYYMMDD>-<NN> --manifest-out <dir>/E2FM-<YYYYMMDD>-<NN>.json \
        --data-origin real|synthetic --purpose formal|pilot
    (a Pilot freeze gives the one E2-PILOT-v<N> as both --bank-id and --key-id; CL-E2-12)

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (sections 5.3 to 5.5, the
Ticket in section 6.3 and the clarifications in section 14, in particular CL-E2-4, CL-E2-6 and
CL-E2-9).

`freeze` does every check in memory first, and writes only when all of them pass (EM-9):

1. the arguments; where the manifest goes (a synthetic manifest is never written into
   `experiments/e2/freeze/` or below it, of the given repository or of this script's); its name is
   exactly `<manifest_id>.json`, its date is the date of `created_at` in +08:00, it does not exist;
2. EM-3, the E1 binding: the E1 manifest at `experiments/freeze/<manifest_id>.json` has the rule-T
   SHA-256 the caller gives (`verify_manifest_file_sha256`), conforms to format 1
   (`check_manifest`), and the FM-6 code is the E1 manifest's (`verify_code_fingerprint`). Only the
   E1 manifest and the FM-6 files are read: the two research tables stay unread (RB-7);
3. the analysis plan (EM-4: its path for its `plan_id`, one declaration, rule T);
4. the bank, key, Profile and vocabulary (rule T) and the data bundles and route catalogs the
   questions use (rule B), each read once with `bank.py`, then OR-1 through `oracle.load_frozen`
   (a Pilot: `oracle.load_frozen_pilot`) with `FileRef`s built from the draft manifest (BK-1 to
   BK-7, OR-7's record);
5. BK-3 with the product: each question's `text` and `route_text` pass `planner.guard`
   (`check_free_text`) and `planner.llm.privacy.outgoing_problem`, and `text` is within
   `planner.form.FREE_TEXT_MAX_CHARS`;
6. the route snapshots of the questions' routes, read strictly with `routing.store.select_strict`
   (file SHA-256 rule B, the current freeway check method), and BK-6: each frozen route catalog is
   rebuilt with `routes.build_catalog` from the snapshot's route, the E1 manifest's
   `category_scheme`, the station list of the route's data bundle, no waypoints and the catalog's
   own route name, and must be the same record;
7. OR-8 (formal only; a Pilot file has no cases, CL-E2-12): `oracle.confirmation_violations`
   (CL-E2-6), `oracle.run_confirmation` and `oracle.confirmation_coverage_gaps` on the key's
   `oracle_confirmation` cases;
8. OR-4 and OR-5: `oracle.freeze_violations` (which includes CL-E2-4's rest-dependent rule 1,
   `OR5-RULE1-REST`, and CL-E2-9's `OR5-DUSK-FAIL`); then OR-6 (CL-E2-14):
   `oracle.sensitivity_rows`, whose AP2-6 counts are printed (no manifest field holds them);
9. EF-6, the counts and the run order (computed here, never given by the caller), the settings of
   GR-1, the manifest's structure (`manifest.manifest_violations`), its content against the bank
   (`manifest.content_violations`) and its E1 binding (`manifest.e1_binding_violations`).

Then it writes the manifest once (`manifest.write_manifest_once`) and checks what it wrote with
`manifest.verify_manifest`. Any refusal before the write leaves nothing written.

`build-catalog` writes `catalog-<route_id>.json` once: the record `routes.build_catalog` returns
for the strictly selected snapshot's route, the E1 `category_scheme`, the bundle's station list and
station snapshot version, no waypoints (BK-6's `waypoints=None`, given as an empty list per leg
direction, the form `build_catalog` takes for a `routing` route) and the given name (BK-6). A route catalog holds segment
end coordinates (contract 2): it stays out of git (BK-6) and is never written into
`experiments/e2/freeze/` or `experiments/freeze/`.

Standard output: counts and SHA-256 only (no id, path, name, time or text). A refusal is printed
on standard error by its rule, never with a value. The script opens no GPX file, sends no request,
calls no language model and reads no environment variable.

A Pilot manifest (`purpose = pilot`, CL-E2-12) has the same format: `bank` and `answer_key` both
name the one `E2-PILOT-v<N>.json`; `counts` (with `n_total` 3) and `run_order` (its `P` ids) come from
that file; the question text checks, OR-4 and OR-5 apply, OR-8 does not; it is never written into
`experiments/e2/freeze/`, whatever its `data_origin`. A Pilot's output is not an E2 result.

Imports: `bank`, `manifest`, `oracle` (this folder) and the product modules DD-E2-5(4) allows a
freeze script: `planner.guard`, `planner.form`, `planner.llm.privacy`, `routes`, `routing`,
`ingest.geometry`. Running it on real data is W-E2-FREEZE, reserved for the acceptor. Any output of
it on synthetic data is not an E2 result.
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

import bank
import manifest as e2m
import oracle
from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.planner import guard
from moto_copilot.planner.form import FREE_TEXT_MAX_CHARS
from moto_copilot.planner.llm.privacy import outgoing_problem
from moto_copilot.routes import CatalogError, SegmentingError, build_catalog
from moto_copilot.routing import (
    AdoptedLeg,
    AdoptedRoute,
    PolylineError,
    SnapshotStore,
    SnapshotStoreError,
    StrictModeStop,
    decode_polyline6,
    route_id_for,
    select_strict,
)
from moto_copilot.routing.adoption import FREEWAY_CHECK_METHOD

REPO_ROOT = Path(__file__).resolve().parents[2]
TAIPEI = dt.timezone(dt.timedelta(hours=8))
ROUTE_SOURCE = "routing"
_E1_FILE = re.compile(r"(FM-[0-9]{8}-[0-9]{2})\.json")
_E2_MANIFEST_ID = re.compile(r"E2FM-[0-9]{8}-[0-9]{2}")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_ROUTE_ID = re.compile(r"RS-([0-9a-f]{10})")
NO_WRITE_DIRECTORIES = (e2m.FREEZE_DIRECTORY, e2m.E1_FREEZE_DIRECTORY)
"""Where a route catalog (coordinates, untracked by contract) is never written."""


def _now() -> dt.datetime:
    return dt.datetime.now(TAIPEI)


class FreezeRefused(Exception):
    """The freeze (or the catalog build) was refused. `reason` names the rule; the message never
    carries an id, a path, a name, a text or a value. `written` is True only when the refusal came
    after the file was written (the self-check); the file is then left as it is."""

    def __init__(self, reason: str, message: str, *, written: bool = False):
        super().__init__(f"freeze refused ({reason}): {message}")
        self.reason = reason
        self.written = written


@dataclass(frozen=True)
class FreezeResult:
    n_questions: int
    n_route_snapshots: int
    n_route_catalogs: int
    n_data_bundles: int
    n_code_files: int
    manifest_sha256: str   # rule T of the written manifest (LF only, so the same as rule B)
    manifest: dict
    sensitivity: dict      # CL-E2-14: `sensitivity_counts` of the frozen set


@dataclass(frozen=True)
class CatalogResult:
    n_segments: int
    n_checkpoints: int
    catalog_sha256: str    # rule B of the written catalog file
    path: Path


# --- helpers ------------------------------------------------------------------------------------
def _inside(path: Path, directory: Path) -> bool:
    """True when `path` is `directory` or below it (resolved, case as the system compares it)."""
    child = os.path.normcase(str(path.resolve()))
    parent = os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:  # different drives
        return False


def _same_path(a: Path, b: Path) -> bool:
    return os.path.normcase(str(a.resolve())) == os.path.normcase(str(b.resolve()))


def _in_directory(path: Path, relative: str, repo_root: Path) -> bool:
    return any(_inside(path, root.joinpath(*relative.split("/"))) for root in {repo_root.resolve(), REPO_ROOT})


def _canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def catalog_record(catalog) -> dict:
    """The file form of a `routes.RouteCatalog` (contract 2 lists; BK-6)."""
    return {"route": dict(catalog.route), "route_segments": [dict(s) for s in catalog.route_segments],
            "checkpoints": [dict(c) for c in catalog.checkpoints],
            "station_snapshot_version": catalog.station_snapshot_version}


def catalog_text(record: dict) -> str:
    return json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def adopted_route(snapshot: dict) -> AdoptedRoute:
    """The adopted route of a strictly selected snapshot, built with the public `routing` names the
    same way the product's Snapshot Mode does (shapes decoded, never reversed; a test compares it
    with `routing.source`'s own conversion)."""
    snapshot_id = snapshot["snapshot_id"]
    legs = []
    for leg in snapshot["legs"]:
        try:
            points = tuple(GeoPoint(lat, lon) for lat, lon in decode_polyline6(leg["shape"]))
        except PolylineError:
            raise FreezeRefused("route_snapshot", "a stored shape cannot be decoded") from None
        legs.append(AdoptedLeg(leg["direction"], points, leg["distance_m"], tuple(leg["road_names"])))
    return AdoptedRoute(route_id=route_id_for(snapshot_id), route_source=ROUTE_SOURCE, trip_type=snapshot["trip_type"],
                        snapshot_id=snapshot_id, target_gpx_ref=None, turnaround_m=None, turnaround_source=None,
                        legs=tuple(legs))


def strict_route(snapshot_dir, route_id: str) -> tuple[dict, AdoptedRoute]:
    """The route snapshot of `route_id` (`SN-` and the same 10 hex digits, FM-7) from the store,
    read with `select_strict`: its file SHA-256 (rule B) and request key form the one frozen entry,
    and the snapshot must hold that key and the current freeway check method. Returns the FM-7
    entry and the adopted route."""
    match = _ROUTE_ID.fullmatch(route_id) if isinstance(route_id, str) else None
    if match is None:
        raise FreezeRefused("route_snapshot", "a route_id is not RS- and 10 lowercase hex digits")
    snapshot_id = f"SN-{match.group(1)}"
    try:
        store = SnapshotStore(snapshot_dir)
        sha256 = store.file_sha256(snapshot_id)
        request_key = store.load(snapshot_id)["request_key"]
        entry = {"request_key": request_key, "snapshot_id": snapshot_id, "sha256": sha256}
        snapshot = select_strict(store, request_key, FREEWAY_CHECK_METHOD, [entry])
    except (SnapshotStoreError, StrictModeStop, ValueError):
        raise FreezeRefused("route_snapshot", "a route snapshot is missing, unreadable, invalid or not selected "
                            "in strict mode") from None
    return {"route_id": route_id, **entry}, adopted_route(snapshot)


def no_waypoints(route: AdoptedRoute) -> dict:
    """BK-6's `waypoints=None` ("no waypoints") in the form WP-1 takes for a `routing` route: each leg
    direction with an empty list (`build_catalog` refuses None for a `routing` route)."""
    return {leg.direction: [] for leg in route.legs}


def _rebuild(route: AdoptedRoute, category_scheme: str, stations, station_snapshot_version: str, name) -> dict:
    try:
        catalog = build_catalog(route, category_scheme, stations=stations,
                                station_snapshot_version=station_snapshot_version, waypoints=no_waypoints(route),
                                name=name)
    except (CatalogError, SegmentingError):
        raise FreezeRefused("catalog_build", "routes.build_catalog refused the frozen inputs") from None
    return catalog_record(catalog)


def check_e1(e1_manifest_path, e1_manifest_sha256: str, repo_root, data_origin: str) -> fm.LoadedManifest:
    """EM-3 at freeze time: the E1 manifest must be `experiments/freeze/<manifest_id>.json` below
    `repo_root`, have the given rule-T SHA-256, conform to format 1 and be named by its own
    `manifest_id`; the FM-6 code below `repo_root` must be its `code.files`. A real E2 freeze binds a
    real E1 manifest. Reads only the E1 manifest and the FM-6 files."""
    path, root = Path(e1_manifest_path), Path(repo_root)
    match = _E1_FILE.fullmatch(path.name)
    if match is None or not _same_path(path, root.joinpath(*e2m.e1_manifest_path(match.group(1)).split("/"))):
        raise FreezeRefused("e1_manifest", "the E1 manifest is not experiments/freeze/FM-<YYYYMMDD>-<NN>.json "
                            "of the repository")
    if not (isinstance(e1_manifest_sha256, str) and _HEX64.fullmatch(e1_manifest_sha256)):
        raise FreezeRefused("invalid_argument", "the E1 manifest SHA-256 is not 64 lowercase hex characters")
    try:
        e1 = fm.verify_manifest_file_sha256(path, e1_manifest_sha256)
    except fm.FreezeVerificationError as error:
        raise FreezeRefused("e1_manifest", f"the E1 manifest does not verify ({error.reason})") from None
    if e1.manifest["manifest_id"] != match.group(1):
        raise FreezeRefused("e1_manifest", "the E1 manifest's manifest_id is not its file name")
    if data_origin == "real" and e1.manifest["data_origin"] != "real":
        raise FreezeRefused("e1_manifest", "a real E2 freeze binds an E1 manifest that is not real")
    try:
        fm.verify_code_fingerprint(e1.manifest["code"]["files"], root)
    except fm.FreezeVerificationError:
        raise FreezeRefused("e1_code", "the FM-6 code differs from the E1 manifest") from None
    return e1


def _research_pace(e1: fm.LoadedManifest) -> dict:
    """EM-3: the four values, copied from the E1 manifest."""
    research = e1.manifest["research_pace"]
    return {key: research[key] for key in e2m.RESEARCH_PACE_KEYS}


def _counts(bank_content: dict, key_content: dict, purpose: str) -> dict:
    """EM-4: computed from the bank and the key, never given by the caller. A Pilot file (CL-E2-12
    item 2): the same definition over its own questions and answers, without BK-3's limits."""
    if purpose == "pilot":
        return e2m.counts_of(bank_content["questions"], bank_content["answers"])
    return bank.counts(bank_content, key_content)


SENSITIVITY_ROWS = ("real", "simulated")


def sensitivity_counts(rows) -> dict:
    """CL-E2-14, AP2-6: from `oracle.sensitivity_rows`, for the real and the simulated forecast rows
    of the included round trips: the denominator, the extra rule 3 FAILs (scheme A FAIL, scheme B
    not FAIL) and the questions that turn from feasible to infeasible (scheme B FEASIBLE or
    CONDITIONAL, scheme A INFEASIBLE); and the rows not included (CL-E2-10 (ii)). Counts only."""
    out = {}
    for origin in SENSITIVITY_ROWS:
        included = [r for r in rows if r["included"] and r["weather_origin"] == origin]
        out[origin] = {
            "denominator": len(included),
            "extra_rule3_fail": sum(1 for r in included if r["rule3_a"] == "FAIL" and r["rule3_b"] != "FAIL"),
            "feasible_to_infeasible": sum(1 for r in included if r["status_a"] == "INFEASIBLE"
                                          and r["status_b"] in bank.FEASIBLE_STATUSES),
        }
    out["not_included"] = sum(1 for r in rows if not r["included"])
    return out


def _plan_record(plan_path: Path, plan_id: str, repo_root: Path) -> dict:
    allowed = [p for p in e2m.plan_paths(plan_id) if _same_path(plan_path, repo_root.joinpath(*p.split("/")))]
    if not isinstance(plan_id, str) or re.fullmatch(r"E2-AP-v[1-9][0-9]*", plan_id) is None or not allowed:
        raise FreezeRefused("plan_location", "the analysis plan is not at the plan path allowed for its plan_id")
    if not plan_path.is_file():
        raise FreezeRefused("plan_location", "the analysis plan does not exist or is not a regular file")
    try:
        data = plan_path.read_bytes()  # read once: the hash and the declaration use these bytes
    except OSError:
        raise FreezeRefused("plan_location", "the analysis plan cannot be read") from None
    if e2m.declared_plan_id(data) != plan_id:
        raise FreezeRefused("plan_declaration", "the analysis plan does not declare exactly one plan_id equal to "
                            "the given plan_id")
    return {"plan_id": plan_id, "path": allowed[0], "sha256": fm.rule_t_sha256(data)}


_READERS = {"bank": (bank.read_bank, bank.BANK_ID), "answer_key": (bank.read_answer_key, bank.KEY_ID),
            "profile": (bank.read_profile, bank.PROFILE_ID), "vocabulary": (bank.read_vocabulary, bank.VOCABULARY_ID)}
_PILOT_READERS = {**_READERS, "bank": (bank.read_pilot, bank.PILOT_ID), "answer_key": (bank.read_pilot, bank.PILOT_ID)}


def _read_tracked(tracked_dir: Path, ids: dict, purpose: str) -> dict:
    """The four tracked files. A Pilot (CL-E2-12 item 1): `bank_id` and `key_id` are the same
    `E2-PILOT-v<N>`, read once with `bank.read_pilot` for both sections."""
    if purpose == "pilot" and ids["bank"] != ids["answer_key"]:
        raise FreezeRefused("invalid_argument", "a Pilot freeze names one Pilot file as both bank and key (CL-E2-12)")
    out = {}
    for name, (reader, pattern) in (_PILOT_READERS if purpose == "pilot" else _READERS).items():
        if name == "answer_key" and purpose == "pilot":
            out[name] = out["bank"]
            continue
        file_id = ids[name]
        if not (isinstance(file_id, str) and pattern.fullmatch(file_id)):
            raise FreezeRefused("invalid_argument", f"the {name} id is not its BK-1 id")
        try:
            out[name] = reader(tracked_dir / f"{file_id}.json")
        except bank.BankFormatError:
            raise FreezeRefused("bank_format", f"the {name} file is missing or does not conform (BK-1 to BK-7)") from None
    return out


def _guard_violations(questions: list) -> list[str]:
    """BK-3 with the product (SPEC-001 7.12 item 7, TI-PLN-SB6-1): positions only, never the text."""
    out = []
    for i, q in enumerate(questions):
        for field in ("text", "route_text"):
            if guard.check_free_text(q[field]):
                out.append(f"questions[{i}].{field} is blocked by planner.guard")
            if outgoing_problem({field: q[field]}):
                out.append(f"questions[{i}].{field} is refused by outgoing_problem")
        if len(q["text"]) > FREE_TEXT_MAX_CHARS:
            out.append(f"questions[{i}].text is longer than planner.form.FREE_TEXT_MAX_CHARS")
    return out


def _ordered(values) -> list:
    return sorted(set(values))


def _check_output(manifest_path: Path, manifest_id: str, created_at: str, data_origin: str, purpose: str,
                  repo_root: Path) -> None:
    if purpose == "pilot" and _in_directory(manifest_path, e2m.FREEZE_DIRECTORY, repo_root):
        raise FreezeRefused("pilot_in_freeze_directory", "a Pilot manifest is never written into experiments/e2/freeze/ "
                            "(CL-E2-12 item 6)")
    if data_origin == "synthetic" and _in_directory(manifest_path, e2m.FREEZE_DIRECTORY, repo_root):
        raise FreezeRefused("synthetic_in_freeze_directory", "a synthetic E2 manifest is never written into "
                            "experiments/e2/freeze/ (EM-9)")
    if manifest_path.name != f"{manifest_id}.json":
        raise FreezeRefused("manifest_name", "the manifest file name is not exactly <manifest_id>.json (EM-1)")
    if manifest_id[len("E2FM-"):len("E2FM-") + 8] != created_at[:10].replace("-", ""):
        raise FreezeRefused("manifest_date", "the manifest_id date is not the date of created_at in +08:00 (EM-1)")
    if not manifest_path.parent.is_dir():
        raise FreezeRefused("output_directory", "the manifest's directory does not exist (it is never created here)")
    if manifest_path.exists():
        raise FreezeRefused("already_exists", "the E2 manifest already exists; it is not overwritten")


# --- the freeze ---------------------------------------------------------------------------------
def freeze(*, e1_manifest_path, e1_manifest_sha256: str, plan_path, plan_id: str, tracked_dir, bank_id: str,
           key_id: str, profile_id: str, vocabulary_id: str, data_dir, snapshot_dir, manifest_id: str,
           manifest_path, data_origin: str, purpose: str, repo_root=REPO_ROOT,
           now: dt.datetime | None = None) -> FreezeResult:
    """Run the freeze (see the module docstring). Every argument is required except `repo_root`
    (where the E1 manifest, the plan, FM-6 and EF-6 are resolved) and `now` (the time recorded as
    `created_at`). Raises FreezeRefused; before the write when any check fails."""
    repo_root, manifest_path = Path(repo_root), Path(manifest_path)
    tracked_dir, data_dir = Path(tracked_dir), Path(data_dir)

    # 1. arguments and the output -------------------------------------------------------------
    if data_origin not in e2m.DATA_ORIGINS:
        raise FreezeRefused("invalid_argument", "data_origin is not one of real, synthetic")
    if purpose not in e2m.PURPOSES:
        raise FreezeRefused("invalid_argument", "purpose is not one of formal, pilot")
    if not (isinstance(manifest_id, str) and _E2_MANIFEST_ID.fullmatch(manifest_id)):
        raise FreezeRefused("invalid_argument", "manifest_id is not E2FM-<YYYYMMDD>-<NN>")
    moment = now or _now()
    if moment.tzinfo is None:
        raise FreezeRefused("invalid_argument", "the time must be timezone-aware")
    created_at = moment.astimezone(TAIPEI).replace(microsecond=0).isoformat()
    _check_output(manifest_path, manifest_id, created_at, data_origin, purpose, repo_root)

    # 2. EM-3 ----------------------------------------------------------------------------------
    e1 = check_e1(e1_manifest_path, e1_manifest_sha256, repo_root, data_origin)
    research_pace = _research_pace(e1)

    # 3. EM-4 plan -----------------------------------------------------------------------------
    plan = _plan_record(Path(plan_path), plan_id, repo_root)

    # 4. frozen files and OR-1 -------------------------------------------------------------------
    tracked = _read_tracked(tracked_dir, {"bank": bank_id, "answer_key": key_id, "profile": profile_id,
                                          "vocabulary": vocabulary_id}, purpose)
    bank_content, key_content = tracked["bank"].content, tracked["answer_key"].content
    questions = bank_content["questions"]
    route_ids = _ordered(q["route_id"] for q in questions)
    bundle_ids = _ordered(q["bundle_id"] for q in questions)
    bundles, catalogs = {}, {}
    try:
        for bundle_id in bundle_ids:
            bundles[bundle_id] = bank.read_bundle(data_dir / e2m.bundle_file_name(bundle_id))
        for route_id in route_ids:
            catalogs[route_id] = bank.read_catalog(data_dir / bank.catalog_file_name(route_id))
    except bank.BankFormatError:
        raise FreezeRefused("frozen_data", "a data bundle or route catalog of the questions is missing or does not "
                            "conform (BK-5, BK-6)") from None
    if any(loaded.content["bundle_id"] != bundle_id for bundle_id, loaded in bundles.items()):
        raise FreezeRefused("frozen_data", "a data bundle's bundle_id is not its file name")
    data_bundles = [{"bundle_id": b, "file": e2m.bundle_file_name(b), "sha256": bundles[b].sha256} for b in bundle_ids]
    route_catalogs = [{"route_id": r, "catalog_version": catalogs[r].content["route"]["catalog_version"],
                       "file": bank.catalog_file_name(r), "sha256": catalogs[r].sha256} for r in route_ids]
    id_keys = _PILOT_ID_KEY if purpose == "pilot" else _ID_KEY
    sections = {name: {"file": f"{loaded.content[id_keys[name]]}.json", "sha256": loaded.sha256}
                for name, loaded in tracked.items()}
    refs = e2m.file_refs({**sections, "purpose": purpose, "data_bundles": data_bundles,
                          "route_catalogs": route_catalogs}, tracked_dir, data_dir)
    data_refs = ([oracle.FileRef(*r) for r in refs["bundle_files"]], [oracle.FileRef(*r) for r in refs["catalog_files"]])
    try:
        if purpose == "pilot":  # CL-E2-12 item 4: OR-1 with pilot_data_violations
            frozen = oracle.load_frozen_pilot(oracle.FileRef(*refs["pilot_file"]), oracle.FileRef(*refs["profile_file"]),
                                              *data_refs)
        else:
            frozen = oracle.load_frozen(oracle.FileRef(*refs["bank_file"]), oracle.FileRef(*refs["key_file"]),
                                        oracle.FileRef(*refs["profile_file"]), *data_refs)
    except oracle.OracleInputError:
        raise FreezeRefused("bank_data", "the bank, key, Profile and frozen data do not conform together "
                            "(OR-1; BK-3 to BK-6)") from None

    # 5. BK-3 with the product -------------------------------------------------------------------
    found = _guard_violations(questions)
    if found:
        raise FreezeRefused("question_text", f"{len(found)} question text check(s) failed: " + "; ".join(found))

    # 6. route snapshots and BK-6 ---------------------------------------------------------------
    route_snapshots = []
    first_bundle = {}
    for q in questions:
        first_bundle.setdefault(q["route_id"], q["bundle_id"])
    for route_id in route_ids:
        entry, route = strict_route(snapshot_dir, route_id)
        route_snapshots.append(entry)
        stations = bundles[first_bundle[route_id]].content["stations"]
        frozen_catalog = catalogs[route_id].content
        rebuilt = _rebuild(route, research_pace["category_scheme"], stations["stations"],
                           stations["station_snapshot_version"], frozen_catalog["route"]["name"])
        if _canonical(rebuilt) != _canonical(frozen_catalog):
            raise FreezeRefused("catalog_rebuild", "a frozen route catalog is not what routes.build_catalog gives for "
                                "its frozen inputs (BK-6)")

    # 7. OR-8 (the formal key's cases; a Pilot file has none, CL-E2-12 item 4) ---------------------
    cases = list(frozen.cases)
    found = oracle.confirmation_violations(cases) if purpose == "formal" else []
    if found:
        raise FreezeRefused("confirmation_structure", f"the oracle_confirmation cases do not conform (CL-E2-6): "
                            f"{len(found)} violation(s)")
    found = oracle.run_confirmation(cases) if purpose == "formal" else []
    if found:
        raise FreezeRefused("confirmation_mismatch", f"{len(found)} confirmation case(s) differ from their "
                            "hand-verified expected values (OR-8)")
    found = oracle.confirmation_coverage_gaps(cases) if purpose == "formal" else []
    if found:
        raise FreezeRefused("confirmation_coverage", f"the confirmation cases do not cover what OR-8 asks for: "
                            f"{len(found)} gap(s)")

    # 8. OR-4, OR-5 ----------------------------------------------------------------------------
    found = oracle.freeze_violations(frozen)
    if found:
        raise FreezeRefused("expected_states", f"{len(found)} expected-state disagreement(s) (OR-4, OR-5): "
                            + "; ".join(found))
    try:  # CL-E2-14: OR-6 at freeze time, from the frozen files just checked
        sensitivity = sensitivity_counts(oracle.sensitivity_rows(frozen))
    except oracle.OracleInputError:
        raise FreezeRefused("sensitivity", "the OR-6 sensitivity rows cannot be computed (CL-E2-14)") from None

    # 9. EF-6 and the manifest -------------------------------------------------------------------
    try:
        code_files = e2m.code_fingerprint(repo_root)
    except OSError:
        raise FreezeRefused("code_scope", "the EF-6 code scope cannot be listed or read") from None
    draft = {
        "format": e2m.FORMAT,
        "manifest_id": manifest_id,
        "created_at": created_at,
        "data_origin": data_origin,
        "purpose": purpose,
        "e1_manifest": {"manifest_id": e1.manifest["manifest_id"],
                        "path": e2m.e1_manifest_path(e1.manifest["manifest_id"]), "sha256": e1.sha256},
        "research_pace": research_pace,
        "analysis_plans": {"e2": plan},
        **sections,
        "counts": _counts(bank_content, key_content, purpose),
        "run_order": [q["question_id"] for q in questions],
        "settings": json.loads(json.dumps(e2m.SETTINGS)),
        "route_snapshots": route_snapshots,
        "route_catalogs": route_catalogs,
        "data_bundles": data_bundles,
        "code": {"normalization": e2m.NORMALIZATION, "files": code_files},
        "real_trip": None,
    }
    found = e2m.manifest_violations(draft)
    if found:
        raise FreezeRefused("manifest_format", f"the E2 manifest would not conform: {'; '.join(found)}")
    found = e2m.content_violations(draft, bank_content, key_content)
    if found:
        raise FreezeRefused("manifest_content", f"the E2 manifest would not agree with the bank: {'; '.join(found)}")
    found = e2m.e1_binding_violations(draft, e1)
    if found:
        raise FreezeRefused("e1_binding", f"the E2 manifest would not bind the E1 manifest: {'; '.join(found)}")

    # write once, then the self-check ------------------------------------------------------------
    try:
        manifest_sha256 = e2m.write_manifest_once(manifest_path, draft)
    except FileExistsError:
        raise FreezeRefused("already_exists", "the E2 manifest already exists; it is not overwritten") from None
    except (OSError, e2m.E2FreezeVerificationError):
        raise FreezeRefused("write_failed", "the E2 manifest could not be created") from None
    try:
        e2m.verify_manifest(manifest_path, manifest_sha256, repo_root=repo_root, tracked_dir=tracked_dir,
                            data_dir=data_dir, snapshot_dir=snapshot_dir)
    except e2m.E2FreezeVerificationError as error:
        raise FreezeRefused("self_check", f"the written E2 manifest does not verify ({error.reason})",
                            written=True) from None
    return FreezeResult(len(questions), len(route_snapshots), len(route_catalogs), len(data_bundles), len(code_files),
                        manifest_sha256, draft, sensitivity)


_ID_KEY = {"bank": "bank_id", "answer_key": "key_id", "profile": "version", "vocabulary": "vocabulary_id"}
_PILOT_ID_KEY = {**_ID_KEY, "bank": "pilot_id", "answer_key": "pilot_id"}


# --- build-catalog ------------------------------------------------------------------------------
def write_catalog(*, e1_manifest_path, e1_manifest_sha256: str, snapshot_dir, route_id: str, bundle_path, name,
                  out_dir, repo_root=REPO_ROOT) -> CatalogResult:
    """BK-6: write `catalog-<route_id>.json` once into `out_dir` (an existing folder that is not in
    `experiments/e2/freeze/` or `experiments/freeze/`). The E1 manifest gives the category scheme
    (checked as in `check_e1`, without FM-6); the data bundle gives the station list and its version;
    the route is the strictly selected snapshot's. Raises FreezeRefused before anything is written
    when a check fails."""
    out_dir, repo_root = Path(out_dir), Path(repo_root)
    if any(_in_directory(out_dir, d, repo_root) for d in NO_WRITE_DIRECTORIES):
        raise FreezeRefused("catalog_in_freeze_directory", "a route catalog holds coordinates and is never written "
                            "into experiments/e2/freeze/ or experiments/freeze/ (BK-6)")
    if not out_dir.is_dir():
        raise FreezeRefused("output_directory", "the output directory does not exist (it is never created here)")
    try:
        target = out_dir / bank.catalog_file_name(route_id)
    except ValueError:
        raise FreezeRefused("route_snapshot", "the route_id is not RS- and 10 lowercase hex digits") from None
    if target.exists():
        raise FreezeRefused("already_exists", "the route catalog file already exists; it is not overwritten")
    path, root = Path(e1_manifest_path), repo_root
    match = _E1_FILE.fullmatch(path.name)
    if match is None or not _same_path(path, root.joinpath(*e2m.e1_manifest_path(match.group(1)).split("/"))):
        raise FreezeRefused("e1_manifest", "the E1 manifest is not experiments/freeze/FM-<YYYYMMDD>-<NN>.json "
                            "of the repository")
    try:
        e1 = fm.verify_manifest_file_sha256(path, e1_manifest_sha256)
    except fm.FreezeVerificationError as error:
        raise FreezeRefused("e1_manifest", f"the E1 manifest does not verify ({error.reason})") from None
    try:
        stations = bank.read_bundle(bundle_path).content["stations"]
    except bank.BankFormatError:
        raise FreezeRefused("frozen_data", "the data bundle is missing or does not conform (BK-5)") from None
    _, route = strict_route(snapshot_dir, route_id)
    record = _rebuild(route, e1.manifest["research_pace"]["category_scheme"], stations["stations"],
                      stations["station_snapshot_version"], name)
    if bank.catalog_violations(record):
        raise FreezeRefused("catalog_build", "the built catalog does not conform to BK-6")
    try:
        digest = fm.write_text_once(target, catalog_text(record))
    except FileExistsError:
        raise FreezeRefused("already_exists", "the route catalog file already exists; it is not overwritten") from None
    except OSError:
        raise FreezeRefused("write_failed", "the route catalog file could not be created") from None
    return CatalogResult(len(record["route_segments"]), len(record["checkpoints"]), digest, target)


# --- command line -------------------------------------------------------------------------------
PROG = "freeze_e2.py"  # fixed: argparse would otherwise derive it from sys.argv[0], which may hold a path
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "


class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed (the E1 freeze script's rule)."""

    def error(self, message: str):
        self.exit(2, f"refused (invalid_arguments): {_safe_argument_error(self, message)}\n")


def _safe_argument_error(parser: argparse.ArgumentParser, message: str) -> str:
    known = {option for action in parser._actions for option in action.option_strings}
    known |= {action.dest for action in parser._actions}
    match = _ARGUMENT_ERROR.fullmatch(message)
    if match and all(name in known for name in match.group(1).split("/")):
        return f"argument {match.group(1)}: missing, invalid or conflicting value (value not shown)"
    if message.startswith(_REQUIRED_ERROR):
        names = message[len(_REQUIRED_ERROR):].split(", ")
        if all(name in known for name in names):
            return f"{_REQUIRED_ERROR}{', '.join(names)}"
    return "unrecognized or extra arguments (not shown); see --help"


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="E2 freeze (SPEC-E2 E2-3). Prints counts and SHA-256 only.")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("freeze", "build-catalog"):
        sub = commands.add_parser(command, allow_abbrev=False)
        sub.add_argument("--e1-manifest", type=Path, required=True, help="experiments/freeze/FM-<YYYYMMDD>-<NN>.json")
        sub.add_argument("--e1-manifest-sha256", required=True, help="the E1 manifest's recorded rule-T SHA-256")
        sub.add_argument("--snapshot-dir", type=Path, required=True, help="the route snapshot store")
        if command == "freeze":
            sub.add_argument("--plan", type=Path, required=True, help="the E2 analysis plan")
            sub.add_argument("--plan-id", required=True, help="E2-AP-v<N>")
            sub.add_argument("--tracked-dir", type=Path, required=True, help="folder of the bank, key, Profile, vocabulary")
            sub.add_argument("--bank-id", required=True, help="E2-BANK-v<N>")
            sub.add_argument("--key-id", required=True, help="E2-KEY-v<N>")
            sub.add_argument("--profile-id", required=True, help="E2-PROFILE-v<N>")
            sub.add_argument("--vocabulary-id", required=True, help="E2-VOCAB-v<N>")
            sub.add_argument("--data-dir", type=Path, required=True, help="folder of the data bundles and route catalogs")
            sub.add_argument("--manifest-id", required=True, help="E2FM-<YYYYMMDD>-<NN>")
            sub.add_argument("--manifest-out", type=Path, required=True, help="<dir>/<manifest_id>.json, created once")
            sub.add_argument("--data-origin", required=True, choices=e2m.DATA_ORIGINS)
            sub.add_argument("--purpose", required=True, choices=e2m.PURPOSES)
        else:
            sub.add_argument("--route-id", required=True, help="RS-<10 hex>")
            sub.add_argument("--bundle", type=Path, required=True, help="the data bundle with the route's stations")
            sub.add_argument("--name", required=True, help="the route name")
            sub.add_argument("--out-dir", type=Path, required=True, help="existing folder for catalog-<route_id>.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.command == "freeze":
            result = freeze(e1_manifest_path=args.e1_manifest, e1_manifest_sha256=args.e1_manifest_sha256,
                            plan_path=args.plan, plan_id=args.plan_id, tracked_dir=args.tracked_dir,
                            bank_id=args.bank_id, key_id=args.key_id, profile_id=args.profile_id,
                            vocabulary_id=args.vocabulary_id, data_dir=args.data_dir, snapshot_dir=args.snapshot_dir,
                            manifest_id=args.manifest_id, manifest_path=args.manifest_out,
                            data_origin=args.data_origin, purpose=args.purpose)
        else:
            catalog = write_catalog(e1_manifest_path=args.e1_manifest, e1_manifest_sha256=args.e1_manifest_sha256,
                                    snapshot_dir=args.snapshot_dir, route_id=args.route_id, bundle_path=args.bundle,
                                    name=args.name, out_dir=args.out_dir)
    except FreezeRefused as error:  # messages carry no value, path, id or text
        print(f"refused{' after writing' if error.written else ''}: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # anything else: the type only, its message may hold a path
        print(f"failed ({type(error).__name__})", file=sys.stderr)
        return 1
    if args.command == "freeze":
        print(f"questions: {result.n_questions}")
        print(f"route snapshots: {result.n_route_snapshots}")
        print(f"route catalogs: {result.n_route_catalogs}")
        print(f"data bundles: {result.n_data_bundles}")
        print(f"code files: {result.n_code_files}")
        print(f"E2 freeze manifest sha256: {result.manifest_sha256}")
        for origin in SENSITIVITY_ROWS:  # CL-E2-14: AP2-6's counts, for the W-E2-FREEZE record
            row = result.sensitivity[origin]
            print(f"sensitivity {origin} denominator: {row['denominator']}")
            print(f"sensitivity {origin} extra rule 3 FAIL: {row['extra_rule3_fail']}")
            print(f"sensitivity {origin} feasible to infeasible: {row['feasible_to_infeasible']}")
        print(f"sensitivity not included: {result.sensitivity['not_included']}")
    else:
        print(f"route segments: {catalog.n_segments}")
        print(f"checkpoints: {catalog.n_checkpoints}")
        print(f"route catalog sha256: {catalog.catalog_sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
