"""E2 Runner (SPEC-E2 v2 RN-1 to RN-8, EA-1 to EA-3, AP2-8 with CL-E2-3, CL-E2-11, CL-E2-12,
CL-E2-13 and CL-E2-18; E2-7; SPEC-WX v1 WX-5 scope (2), TI-E2-R3; H-1 to H-4).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.7, the Ticket in
section 6.7 and the clarifications in section 14); SPEC-E2 v2 adds section 6.5 (WX-5) of
`derivation-spec-wx.md` (A3's product rule 3 provider, A2's T7). The rulings behind the clarifications named
here are `decision-20261127-e2-obs-nc-qda.md` (CL-E2-3), `decision-20261127-issue50-rs-qda.md`
(CL-E2-11) and `decision-20261127-issue49-qda.md` (CL-E2-12, CL-E2-13) in the same folder. The
command line is `run_e2.py`; this module holds the four steps it runs:

- `verify` (RN-1, RN-2): the E2 freeze manifest and every file it names
  (`manifest.verify_manifest`: the manifest's own rule-T SHA-256, the E1 binding and FM-6, the
  analysis plan, EF-6, the tracked and untracked frozen files, the route snapshot files), the two
  research tables of the E1 freeze (`contracts.freeze_manifest.verify_freeze`; they stay out of
  git, RB-7), OR-1 (`oracle.load_frozen` or `load_frozen_pilot` with the manifest's hashes), and
  the A3 Profile and vocabulary as the product's `RiderProfile` and `PlaceVocabulary` (which
  refuse a place name equal to a fixed option text, CL-PLN-13 (3); #49 C-9). Any mismatch raises
  `RunnerRefused`; nothing is returned and nothing falls back.
- `run` (RN-2 to RN-8, AP2-8): `verify` first, then `--set` against the manifest's `purpose`
  (CL-E2-12), then RN-6 (WX-5 scope (3)): the run is refused when there is no rule 3 provider, when
  a `real` manifest is given any provider other than the product's (`product_rule3_input`; a
  synthetic run may use a synthetic provider), or when the frozen data of a question has no usable
  `weather` (`check_weather`: the bundle's `weather` is null, it does not read with the product
  readers, its snapshot is not `township`, its `SegmentTowns` do not match the frozen route catalog
  (DD-WX-7), its origin is not the question's `weather_origin` (BK-3), or the product refuses to
  build the rule 3 input from it); then every route snapshot of the manifest read with `routing.store.select_strict` from the
  manifest's own `FrozenEntry` list (RN-3: no other snapshot, no route engine). Only then is any
  transport called. The questions run in `run_order`, each with A1 -> A2 -> A3 before the next
  question (AP2-8, EM-5). Every answer and every request, reply, tool call and tool output is
  retained in the caller's directory, one file per question and group, written once (RN-8); the
  run record `run.json` comes last.
- `score` (the `oracle` step, RN-1): `oracle.judge` on every retained answer (OR-2, AP2-3,
  CL-E2-2), written once; no language model.
- `make_report` (the `report` step, RN-1): the retained run and the judgements are read back with
  their SHA-256, the judgements must equal the Oracle's for the same answers, then
  `metrics.compute` and `report.write_report` (AP2-1 to AP2-9 with the CL-E2-* disclosures).

Each step reads the previous step's output only through the SHA-256 the previous step printed, so
the chain freeze -> verify -> run -> oracle -> report cannot be fed a hand-written intermediate file.

A3, one question (RN-4, EA-3, RN-5, CL-E2-3, CL-E2-11 (d), CL-E2-13):

- `planner.run.start_plan` with a `PlanContext` built from the frozen files only: the Profile and
  the vocabulary; the Planner `LlmPlanner` over `transport.TaskInstructionTransport` (GR-3: the
  product prompts unchanged, TI after each) over a recorder of the caller's transport; a resolver
  that gives only the question's frozen route (`ResolvedRoute` of the strictly selected snapshot,
  with `freeze_e2.no_waypoints`, the same per-direction empty lists the frozen catalog was built
  with, CL-E2-13) and does not read the trip description; `pace` the verified research table with
  no tracks; `dusk`, `stations`, `road_events` from the question's data bundle (`tools.tl_inputs`;
  a missing value stays the TL UNKNOWN form, no default is added, H-4); `rule3` from the caller's
  provider (TL-4): for the command line the product's, `product_rule3_input(question, bundle)`, which
  builds `planner.rule3_provider.build_rule3_input` from the bundle's frozen `weather`
  (`tools.weather_inputs`: the township snapshot, the `SegmentTowns`, `EV-FORECAST`, `EV-AREA`), so A3
  gets rule 3's product result and the per-segment weather. A2's T7 is given the same
  `WeatherInputs` (SWX-AC2). The form: `data_mode = snapshot`, the question text as `free_text`, the other
  fields from the question's conditions. A clarification is not answered (`continue_plan` is never
  called).
- The projection copies, it never recomputes or rewrites a status (EA-3, H-4). The table:

  | A3 outcome | EA-1 |
  | --- | --- |
  | PlanResult `plan` | `plan`: the recommended candidate's `plan_status`, `departure_time`, `eta_typ_end`, `eta_safe_end`, its refuel checkpoints, rules 1 to 4, the items of its UNKNOWN rules (1 dusk, 2 station_hours, 3 forecast, 4 road_events); `civil_dusk_at` null (CL-E2-3) |
  | PlanResult `infeasible` | `refusal`, `no_answer_kind` null, `INFEASIBLE`; rules and items of the `representative` candidate (all null and empty without one); times and refuel lists empty; `explanation` the report's `summary` (CL-E2-11 (d)) |
  | `Clarification` | `no_answer` `clarification` |
  | `PlannerUnavailable` | the UNDERSTAND step's failure: `refusal` -> `refusal` `model_refusal`; `truncated` -> `no_answer` `truncated`; otherwise `no_answer` `invalid_output` |
  | `PreparationFailed` | `no_answer` `evaluation_failure` (EV-1: the catalog could not be built) |
  | PlanResult `evaluation_failed`, `output_validation_error` | `no_answer` `evaluation_failure`, `output_validation_error` |
  | PlanResult `route_error` (every code but UN-5's `not_in_gazetteer`), `FormBlocked`, an error raised by the run | stop: a frozen defect (EA-3, RN-6) |
  | `RefuelUnsupported`, `BreakBlocked` | `no_answer` `invalid_output` (CL-E2-21: an unusable reading of the question; the record keeps `product_outcome` `a3_refuel_unsupported` / `a3_break_blocked`) |
  | PlanResult `route_error` `not_in_gazetteer` of UN-5 (UNDERSTAND named a place outside the vocabulary, or no destination) | `no_answer` `invalid_output` (CL-E2-24 (2): the same principle; the record keeps `product_outcome` `a3_not_in_gazetteer`) |

  Every `no_answer` and `model_refusal` answer has the empty fields of CL-E2-11 (c).
- RN-5 (C-27-3) with CL-E2-23: whenever A3 built a route catalog (the PlanResult has a route), its
  `catalog_version`, read from the `EV-ETA` coverage text that the product writes with it (AS-6),
  is compared with the manifest's value for the route. When it differs, the catalog is rebuilt with
  `build_catalog` from the frozen inputs and A3's route name (RT-1, from its adopted route
  request, checked against its `EV-ROUTE` coverage): the same `catalog_version` keeps the answer and
  marks the record `route_name_differs` (counted in `run.json`); another one, or a name that
  cannot be read, stops the run (a frozen defect) and the outcome is not an A3 answer.
- RN-6: an UNDERSTAND, REPLAN or EXPLAIN step that failed with `api_error`, `unexpected_stop`,
  `model_mismatch`, `not_configured`, `budget` or `privacy_block` stops the run whatever the
  product made of it; the run is not retried.

Stops (RN-6, AP2-8; #51 C-3, #52 C-3): the run stops at the first group that does not give an
answer. The record keeps the reason as it happened (`detail`, for example `privacy_block` or
`a3_catalog_version`) and the reason of `metrics.STOP_REASONS` that the report uses (`reason`):
`budget`, the four infrastructure failures as they are, and every other reason as `frozen_defect`.
The questions completed by all three groups are counted; the answers of the question where the run
stopped are retained but not counted.

Spend (RN-7, AP2-8 with CL-E2-18): this module makes no `SpendAuthorization` and no transport; the
caller gives the transports (`run_e2.py` makes them from `--cap-usd` and `--authorization-ref`
only). With a ledger and its cap the run records the totals after each group and a reminder when
the estimate first reaches 80% of the cap; the ledger itself refuses a call that would pass the cap
(`budget`).

Privacy (H-2, NFR2): what is sent was checked by `groups.py` (A1, A2) and by the product (A3). The
retained files hold the requests, replies, tool calls and outputs, the answers, the PlanResult and
the ledger totals (and, when a stop came after requests were sent, `stop-<question>-<group>.json`
with what was sent and received); never a key, a header or an environment value, never a route snapshot (it holds
coordinates). A retention directory inside `experiments/e2/freeze/` or `experiments/freeze/` is
refused before anything is written. Every output made from synthetic data carries
"SYNTHETIC — not an E2 result" (and a Pilot output "PILOT — not an E2 result"); no output of this
module on synthetic data is an E2 result. The settings (the 10 model calls of A2, the 80% reminder) are MVP
settings, not validated.

Imports: the E2 modules of this folder and the product modules DD-E2-5(4) allows the Runner
(`planner`, `routing`, `routes`, `contracts`; `planner.rule3_provider` for A3's rule 3, `routes.towns.matches`
for DD-WX-7); `anthropic` is never imported here (the default client factory
of `transport.py` imports it only when a real client is made). No network of its own, no
environment variable, no log.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import os
import re
from collections.abc import Mapping
from fractions import Fraction
from pathlib import Path
from typing import Any, NamedTuple

import freeze_e2  # experiments/e2/freeze_e2.py (E2-3): the snapshot's route and BK-6's no-waypoints form
import groups  # experiments/e2/groups.py (E2-6): A1 and A2
import manifest as e2m  # experiments/e2/manifest.py (E2-3)
import oracle  # experiments/e2/oracle.py (E2-4)
import report as e2_report  # experiments/e2/report.py (E2-5), with its metrics.py
import tools  # experiments/e2/tools.py (E2-6): T1 to T6 and the TL inputs
import transport as e2_transport  # experiments/e2/transport.py (E2-6): A3's TI wrapper
from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.planner import run as planner_run
from moto_copilot.planner.assemble import route_name as assemble_route_name
from moto_copilot.planner.form import PlanForm
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.llm.transport import TransportFailure
from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary, RiderProfile, check_vocabulary_for_profile
from moto_copilot.planner.rule3_provider import build_rule3_input
from moto_copilot.planner.types import PaceInputs, ResolvedRoute, Rule3Input, StepFailure
from moto_copilot.routes.towns import matches as segment_towns_match
from moto_copilot.routing import FrozenEntry, SnapshotStore, SnapshotStoreError, StrictModeStop, select_strict
from moto_copilot.routing.adoption import FREEWAY_CHECK_METHOD

metrics = e2_report.metrics  # the very module report.py checked is experiments/e2/metrics.py (#51 C-5)

__all__ = [
    "BUDGET_REMINDER_SHARE",
    "GROUPS",
    "STEP_STOP_REASONS",
    "GroupOutcome",
    "RunResult",
    "RunnerRefused",
    "StrictRoute",
    "Transports",
    "Verified",
    "check_weather",
    "frozen_rebuild",
    "load_routes",
    "make_report",
    "metrics_stop_reason",
    "plan_form",
    "product_rule3_input",
    "profile_object",
    "project_a3",
    "read_run",
    "run",
    "run_a3",
    "score",
    "verify",
    "vocabulary_object",
]

REPO_ROOT = Path(__file__).resolve().parents[2]
TAIPEI = dt.timezone(dt.timedelta(hours=8))
GROUPS = oracle.GROUPS                        # ("A1", "A2", "A3"), the fixed group order (EM-5, AP2-8)
SETS = e2m.PURPOSES                           # ("formal", "pilot"): `--set` (RN-1)
RUN_FILE = "run.json"
RUN_FORMAT = "moto-e2-run/1"
RECORD_FORMAT = "moto-e2-run-record/1"
STOP_FORMAT = "moto-e2-run-stop/1"
JUDGEMENTS_FORMAT = "moto-e2-judgements/1"
NO_WRITE_DIRECTORIES = (e2m.FREEZE_DIRECTORY, e2m.E1_FREEZE_DIRECTORY)
"""RN-8: no output of the Runner is written into these (or below them)."""
BUDGET_REMINDER_SHARE = 0.8
"""AP2-8 with CL-E2-18: the reminder when the estimate reaches 80% of `--cap-usd` (a setting)."""
STEP_STOP_REASONS = ("api_error", "unexpected_stop", "model_mismatch", "not_configured", "budget", "privacy_block")
"""RN-6: a failure of these kinds in any A3 step stops the run (the same list as groups.STOP_REASONS)."""
_METRICS_AS_IS = ("budget", "api_error", "unexpected_stop", "model_mismatch", "not_configured")
FROZEN_DEFECT = "frozen_defect"
UNKNOWN_ITEM_OF_RULE = {"1": "dusk", "2": "station_hours", "3": "forecast", "4": "road_events"}  # CL-E2-3 (3)
_EV_ETA_COVERAGE = re.compile(r"配速行程 [0-9]+ 趟；路線目錄 (cat-[0-9a-f]{10})，[0-9]+ 個路段")
_RECORD_FILE = re.compile(r"(Q[0-9]{2}|P[0-9])-(A1|A2|A3)\.json")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_TOTALS_FIELDS = ("calls", "input_tokens", "output_tokens", "unknown_cost_calls", "estimated_usd", "stopped")


class RunnerRefused(Exception):
    """A step of the Runner was refused before it wrote anything (or, for `run`, before any
    transport was called). `reason` names the rule; the message never carries an id, a path, a
    name, a text or a value."""

    def __init__(self, reason: str, message: str):
        super().__init__(f"refused ({reason}): {message}")
        self.reason = reason


class _Stop(Exception):
    """RN-6: the question cannot be completed; the run stops after it (never an answer). `trace`
    holds what was sent and received before the stop, when there is any (RN-8)."""

    def __init__(self, detail: str, trace: dict | None = None):
        super().__init__(f"the run stopped: {detail}")
        self.detail = detail
        self.trace = trace


def metrics_stop_reason(detail: str) -> str:
    """The `metrics.STOP_REASONS` value of a stop (#51 C-3): `budget` and the four infrastructure
    failures as they are; every other reason (privacy_block, a frozen defect of RN-5 or EA-3, an
    A3 result the projection cannot read) is `frozen_defect` (C-3 is within contract)."""
    return detail if detail in _METRICS_AS_IS else FROZEN_DEFECT


# ================================================================ helpers

def _labels(manifest: Mapping) -> list[str]:
    out = []
    if manifest["data_origin"] == "synthetic":
        out.append(e2_report.SYNTHETIC_LABEL)
    if manifest["purpose"] == "pilot":
        out.append(e2_report.PILOT_LABEL)
    return out


def _json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def _inside(path: Path, directory: Path) -> bool:
    child = os.path.normcase(str(path.resolve()))
    parent = os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:  # different drives
        return False


def _in_no_write_directory(path: Path, repo_root: Path) -> bool:
    roots = {Path(repo_root).resolve(), REPO_ROOT}
    return any(_inside(path, root.joinpath(*relative.split("/"))) for root in roots for relative in NO_WRITE_DIRECTORIES)


def _check_output_file(path, repo_root, what: str) -> Path:
    path = Path(path)
    if _in_no_write_directory(path, repo_root):
        raise RunnerRefused("output_location", f"the {what} is never written into experiments/e2/freeze/ or "
                            "experiments/freeze/ (RN-8)")
    if not path.parent.is_dir():
        raise RunnerRefused("output_location", f"the folder of the {what} does not exist (it is never created here)")
    if path.exists():
        raise RunnerRefused("already_exists", f"the {what} already exists; it is not overwritten")
    return path


def _check_run_directory(out_dir, repo_root) -> Path:
    out = Path(out_dir)
    if _in_no_write_directory(out, repo_root):
        raise RunnerRefused("output_location", "the retention directory is never inside experiments/e2/freeze/ or "
                            "experiments/freeze/ (RN-8)")
    if not out.is_dir():
        raise RunnerRefused("output_location", "the retention directory does not exist (it is never created here)")
    if any(out.iterdir()):
        raise RunnerRefused("output_location", "the retention directory is not empty (files are written once)")
    return out


def _read_bytes(path: Path, what: str) -> bytes:
    if not path.is_file():
        raise RunnerRefused("missing_file", f"the {what} does not exist or is not a regular file")
    try:
        return path.read_bytes()
    except OSError:
        raise RunnerRefused("missing_file", f"the {what} cannot be read") from None


def _read_hashed(path: Path, sha256: Any, what: str) -> Any:
    """A JSON file written by this module, read once: its SHA-256 (raw bytes; these files are LF only,
    so rule B and rule T agree) must be `sha256`; then strict JSON."""
    if not (type(sha256) is str and _HEX64.fullmatch(sha256)):
        raise RunnerRefused("invalid_argument", f"the SHA-256 of the {what} is not 64 lowercase hex characters")
    data = _read_bytes(path, what)
    if fm.rule_b_sha256(data) != sha256:
        raise RunnerRefused("hash_mismatch", f"the {what}'s SHA-256 differs from the one given")
    try:
        return fm.parse_strict_json(data)
    except ValueError:
        raise RunnerRefused("invalid_file", f"the {what} is not strict UTF-8 JSON") from None


def _reached(estimate_usd, cap_usd) -> bool:
    """AP2-8: the estimate is at least `BUDGET_REMINDER_SHARE` of the cap, compared exactly on the
    decimal values as written (0.16 of a 0.2 cap is 80%, whatever the binary rounding of 0.8 * 0.2)."""
    def exact(value) -> Fraction:
        return Fraction(repr(float(value)))
    return exact(estimate_usd) >= exact(BUDGET_REMINDER_SHARE) * exact(cap_usd)


def _totals(ledger) -> dict | None:
    if ledger is None:
        return None
    totals = ledger.totals()
    return {name: getattr(totals, name) for name in _TOTALS_FIELDS}


# ================================================================ A3's Profile and vocabulary

def profile_object(profile: Mapping) -> RiderProfile:
    """BK-7: the frozen Profile as the product's `RiderProfile` (`start_anchor` is null in E2)."""
    if profile["start_anchor"] is not None:
        raise ValueError("an E2 Profile has no start anchor (BK-7)")
    return RiderProfile(version=profile["version"], tank_capacity_l=profile["tank_capacity_l"],
                        consumption_l_per_100km=profile["consumption_l_per_100km"],
                        reserve_pct=profile["reserve_pct"], refuel_duration_min=profile["refuel_duration_min"],
                        default_break_interval_min=profile["default_break_interval_min"],
                        default_break_duration_min=profile["default_break_duration_min"], start_anchor=None)


def vocabulary_object(vocabulary: Mapping) -> PlaceVocabulary:
    """BK-7: the frozen vocabulary as the product's `PlaceVocabulary`, which checks the codes and
    refuses a place or entry name equal to a fixed option text (CL-PLN-12, CL-PLN-13 (3); #49 C-9)."""
    return PlaceVocabulary(tuple(PlaceOption(o["ref_id"], o["kind"], o["name"], aliases=tuple(o["aliases"]),
                                             entries=tuple(tuple(e) for e in o["entries"]))
                                 for o in vocabulary["options"]))


# ================================================================ verify (RN-1, RN-2)

class Verified(NamedTuple):
    """What `verify` read, each parsed from the bytes whose hashes were compared."""

    manifest: dict
    manifest_sha256: str
    files: e2m.VerifiedE2Freeze
    frozen: oracle.Frozen
    pace_header: dict | None          # the E1 research table (None when the tables were not read)
    pace_categories: tuple | None
    profile: RiderProfile
    vocabulary: PlaceVocabulary


def _load_frozen(manifest: Mapping, tracked_dir, data_dir) -> oracle.Frozen:
    """OR-1 with the manifest's hashes (the FileRefs of `manifest.file_refs`)."""
    refs = e2m.file_refs(manifest, tracked_dir, data_dir)
    bundles = [oracle.FileRef(*r) for r in refs["bundle_files"]]
    catalogs = [oracle.FileRef(*r) for r in refs["catalog_files"]]
    if manifest["purpose"] == "pilot":
        return oracle.load_frozen_pilot(oracle.FileRef(*refs["pilot_file"]), oracle.FileRef(*refs["profile_file"]),
                                        bundles, catalogs)
    return oracle.load_frozen(oracle.FileRef(*refs["bank_file"]), oracle.FileRef(*refs["key_file"]),
                              oracle.FileRef(*refs["profile_file"]), bundles, catalogs)


def verify(*, manifest_path, manifest_sha256, tracked_dir, data_dir, snapshot_dir, research_dir=None,
           repo_root=REPO_ROOT, with_research: bool = True) -> Verified:
    """RN-2: every check of the module text, each before the next file is read. `research_dir` holds
    the E1 freeze's research pace table and derived segment table (RB-7); `with_research = False`
    (the oracle and report steps) leaves them unread. Raises RunnerRefused."""
    try:
        files = e2m.verify_manifest(manifest_path, manifest_sha256, repo_root=repo_root, tracked_dir=tracked_dir,
                                    data_dir=data_dir, snapshot_dir=snapshot_dir)
    except e2m.E2FreezeVerificationError as error:
        raise RunnerRefused("manifest", f"the E2 freeze does not verify ({error.reason})") from None
    header = categories = None
    if with_research:
        if research_dir is None:
            raise RunnerRefused("invalid_argument", "the research tables' folder is required")
        try:
            e1 = fm.verify_freeze(files.e1_manifest, research_dir, repo_root)
        except fm.FreezeVerificationError as error:
            raise RunnerRefused("e1_freeze", f"the E1 freeze does not verify ({error.reason})") from None
        header, categories = copy.deepcopy(e1.pace_header), tuple(copy.deepcopy(e1.pace_categories))
    manifest = files.manifest
    try:
        frozen = _load_frozen(manifest, tracked_dir, data_dir)
    except oracle.OracleInputError:
        raise RunnerRefused("frozen_files", "the frozen files do not load for the Oracle (OR-1)") from None
    if metrics.binding_violations(manifest, frozen):
        raise RunnerRefused("frozen_files", "the frozen files are not the ones the manifest names (NFR1)")
    try:
        profile = profile_object(files.profile)
        vocabulary = vocabulary_object(files.vocabulary)
        check_vocabulary_for_profile(vocabulary, profile)
    except (TypeError, ValueError):
        raise RunnerRefused("vocabulary", "the Profile or the vocabulary is not usable by A3 (PD-PRO, PD-VOC, "
                            "CL-PLN-13)") from None
    return Verified(manifest, files.sha256, files, frozen, header, categories, profile, vocabulary)


# ================================================================ RN-3: the frozen routes

class StrictRoute(NamedTuple):
    """One frozen route: its snapshot as `select_strict` read it, the adopted route built from it and
    the manifest's `catalog_version` for it (RN-5)."""

    route_id: str
    snapshot: dict
    route: Any
    catalog_version: str


def load_routes(manifest: Mapping, snapshot_dir) -> dict[str, StrictRoute]:
    """RN-3: each manifest route snapshot through `routing.store.select_strict` in the caller's
    directory, with the manifest's `FrozenEntry` list (the items without `route_id`): the file
    SHA-256, the request key and the current freeway check method must hold; no other snapshot is
    consulted and no route engine is called. Raises RunnerRefused (RN-6)."""
    entries = [FrozenEntry(i["request_key"], i["snapshot_id"], i["sha256"]) for i in manifest["route_snapshots"]]
    versions = {c["route_id"]: c["catalog_version"] for c in manifest["route_catalogs"]}
    try:
        store = SnapshotStore(snapshot_dir)
    except SnapshotStoreError:
        raise RunnerRefused("route_snapshot", "the snapshot folder does not exist") from None
    out = {}
    for item in manifest["route_snapshots"]:
        try:
            snapshot = select_strict(store, item["request_key"], FREEWAY_CHECK_METHOD, entries)
        except (StrictModeStop, SnapshotStoreError, ValueError) as error:
            reason = getattr(error, "reason", "invalid")
            raise RunnerRefused("route_snapshot", f"a frozen route snapshot was not selected in strict mode "
                                f"({reason})") from None
        if snapshot["snapshot_id"] != item["snapshot_id"]:
            raise RunnerRefused("route_snapshot", "the selected snapshot is not the manifest's")
        try:
            route = freeze_e2.adopted_route(snapshot)
        except freeze_e2.FreezeRefused:
            raise RunnerRefused("route_snapshot", "a frozen route snapshot cannot be read as a route") from None
        if route.route_id != item["route_id"] or item["route_id"] not in versions:
            raise RunnerRefused("route_snapshot", "a frozen route is not the manifest's route")
        out[item["route_id"]] = StrictRoute(item["route_id"], snapshot, route, versions[item["route_id"]])
    return out


# ================================================================ the groups

class GroupOutcome(NamedTuple):
    """One completed group on one question: the EA-1 answer (15 keys), the trace kept by RN-8, the
    number of model calls, and for A3 the real product outcome behind an `invalid_output` answer
    (CL-E2-21, CL-E2-24; else None) and whether only the route name made the catalog differ (CL-E2-23)."""

    answer: dict
    trace: dict
    model_calls: int
    product_outcome: str | None = None
    route_name_differs: bool = False


class Transports(NamedTuple):
    """The three transports of one run, made by the caller with one authorization (RN-7, GR-4):
    `a1.send(system, user_text)` (the product transport), `a2.send_turn(system, messages, tools)`
    (`transport.ToolTransport`), and `a3`, the transport under A3's TI wrapper (`send`)."""

    a1: Any
    a2: Any
    a3: Any


def _group_stop(stop: groups.GroupStop, recorder) -> _Stop:
    """RN-6 with RN-8: the stop, with what was sent and received before it (none when nothing was)."""
    return _Stop(stop.reason, {"calls": recorder.calls} if recorder.calls else None)


def _run_a1(question: Mapping, transport) -> GroupOutcome:
    recorder = _Recorder(transport)
    try:
        result = groups.run_a1(question, recorder)
    except groups.GroupStop as stop:
        raise _group_stop(stop, recorder) from None
    return GroupOutcome(groups.complete_answer(result.answer, "A1"), {"calls": list(result.trace)},
                        result.model_calls)


def _run_a2(question: Mapping, transport, toolbox) -> GroupOutcome:
    recorder = _TurnRecorder(transport)
    try:
        result = groups.run_a2(question, recorder, toolbox)
    except groups.GroupStop as stop:
        raise _group_stop(stop, recorder) from None
    return GroupOutcome(groups.complete_answer(result.answer, "A2"), {"calls": list(result.trace)},
                        result.model_calls)


class _TurnRecorder:
    """RN-8 for A2: records each request (system, messages, tools) and its reply; gives back what
    the transport gives. Only used when the question stops (otherwise `groups.py`'s trace, which
    also holds the tool outputs, is kept)."""

    __slots__ = ("_inner", "calls")

    def __init__(self, inner) -> None:
        self._inner = inner
        self.calls: list[dict] = []

    def send_turn(self, system, messages, tools):
        entry = {"call": len(self.calls) + 1,
                 "request": {"system": system, "messages": copy.deepcopy(messages), "tools": copy.deepcopy(tools)}}
        self.calls.append(entry)
        try:
            reply = self._inner.send_turn(system, messages, tools)
        except Exception:  # noqa: BLE001 - groups.py turns it into api_error; nothing of it is kept
            entry["reply"] = {"raised": True}
            raise
        if type(reply) is TransportFailure:
            entry["reply"] = {"failure": reply.reason}
        elif type(reply) is e2_transport.ToolTurn:
            entry["reply"] = {"stop": reply.stop, "content": copy.deepcopy(list(reply.content))}
        else:
            entry["reply"] = {"other": True}
        return reply


# ---------------------------------------------------------------- A3

class _Recorder:
    """RN-8: records each request as sent (for A3 under its TI wrapper: the product prompt with TI)
    and its reply; gives back what the transport gives. A1 uses it too, for a stop."""

    __slots__ = ("_inner", "calls")

    def __init__(self, inner) -> None:
        self._inner = inner
        self.calls: list[dict] = []

    def send(self, system, user_text):
        entry = {"call": len(self.calls) + 1, "request": {"system": system, "user": user_text}}
        self.calls.append(entry)
        try:
            reply = self._inner.send(system, user_text)
        except Exception:  # noqa: BLE001 - the product step turns it into api_error; nothing of it is kept
            entry["reply"] = {"raised": True}
            raise
        if type(reply) is str:
            entry["reply"] = {"text": reply}
        elif type(reply) is TransportFailure:
            entry["reply"] = {"failure": reply.reason}
        else:
            entry["reply"] = {"other": True}
        return reply

    def usage(self):
        return self._inner.usage()


class _ObservedSteps:
    """The Planner's three steps, passed through unchanged; each result's failure reason is kept so
    that RN-6 can stop on an infrastructure failure the product turned into an outcome."""

    __slots__ = ("_inner", "log")

    def __init__(self, inner) -> None:
        self._inner = inner
        self.log: list[dict] = []

    def _observe(self, step: str, call, request):
        entry = {"step": step, "failure": None}
        self.log.append(entry)
        try:
            out = call(request)
        except Exception:  # noqa: BLE001 - the product treats it as api_error; nothing of it is kept
            entry["failure"] = "api_error"
            raise
        if type(out) is StepFailure:
            entry["failure"] = out.reason
        return out

    def understand(self, request):
        return self._observe("understand", self._inner.understand, request)

    def replan(self, request):
        return self._observe("replan", self._inner.replan, request)

    def explain(self, request):
        return self._observe("explain", self._inner.explain, request)

    def stop_reason(self) -> str | None:
        for entry in self.log:
            if entry["failure"] in STEP_STOP_REASONS:
                return entry["failure"]
        return None

    def understand_failure(self) -> str | None:
        for entry in self.log:
            if entry["step"] == "understand":
                return entry["failure"]
        return None


class _FrozenResolver:
    """RN-4: the question's frozen route only; the route request is not read (§6.3: the route is
    given by the question's route code). `waypoints` is BK-6's no-waypoints form (CL-E2-13)."""

    __slots__ = ("_route", "_waypoints", "calls")

    def __init__(self, route: StrictRoute, waypoints) -> None:
        self._route, self._waypoints, self.calls = route, waypoints, 0

    def __call__(self, route_request, data_mode):
        self.calls += 1
        return ResolvedRoute(self._route.route, copy.deepcopy(self._route.snapshot), copy.deepcopy(self._waypoints))


def plan_form(question: Mapping) -> PlanForm:
    """RN-4: A3's form from the question: Snapshot Mode, the question text as the trip description."""
    return PlanForm(plan_date=dt.date.fromisoformat(question["plan_date"]),
                    earliest_departure=dt.datetime.fromisoformat(question["earliest_departure"]),
                    latest_arrival=dt.datetime.fromisoformat(question["latest_arrival"]),
                    start_fuel_pct=question["start_fuel_pct"], trip_type=question["trip_type"],
                    free_text=question["text"], target_gpx_ref=None, target_gpx_turnaround_km=None,
                    data_mode="snapshot")


def _a3_answer(question_id: str, outcome: str, kind: str | None, **fields) -> dict:
    answer = {"question_id": question_id, "group": "A3", "status_origin": "validator", "outcome": outcome,
              "no_answer_kind": kind, "plan_status": None, "departure_at": None, "arrival_end_typ_at": None,
              "arrival_end_safe_at": None, "refuel_checkpoint_ids": [], "refuel_station_names": [],
              "civil_dusk_at": None, "rule_results": {"1": None, "2": None, "3": None, "4": None},
              "unknown_items": [], "explanation": None}
    answer.update(fields)
    return answer


def _candidate_rules(candidate: Mapping | None) -> tuple[dict, list[str]]:
    """CL-E2-3 (2), (3): rules 1 to 4 of the source candidate and the items of its UNKNOWN rules."""
    rules = {"1": None, "2": None, "3": None, "4": None}
    if candidate is None:
        return rules, []
    for rule in candidate["rule_results"]:
        key = str(rule["rule_id"])
        if key in rules:
            rules[key] = rule["result"]
    return rules, [UNKNOWN_ITEM_OF_RULE[k] for k in ("1", "2", "3", "4") if rules[k] == "UNKNOWN"]


def _candidate(result: Mapping, plan_id) -> Mapping:
    found = [c for c in result["candidates"] if c["plan_id"] == plan_id]
    if len(found) != 1:
        raise _Stop("a3_result")
    return found[0]


def _catalog_version(result: Mapping) -> str | None:
    """RN-5: the catalog version A3 wrote into its `EV-ETA` evidence (AS-6), or None."""
    rows = [e for e in result["evidence"] if e.get("evidence_id") == "EV-ETA"]
    if len(rows) != 1 or type(rows[0].get("coverage")) is not str:
        return None
    match = _EV_ETA_COVERAGE.fullmatch(rows[0]["coverage"])
    return match.group(1) if match else None


def _a3_route_name(result: Mapping) -> str | None:
    """CL-E2-23 (2): the RT-1 name A3 gave its route catalog, from its adopted route request (the
    same `planner.assemble.route_name` the product called), checked against its `EV-ROUTE`
    coverage (`<name>；<trip type label>`); None when it cannot be read."""
    try:
        name = assemble_route_name(result["adopted_conditions"]["route_request"])
        rows = [e for e in result["evidence"] if e.get("evidence_id") == "EV-ROUTE"]
    except Exception:  # noqa: BLE001 - a name that cannot be read is None
        return None
    if len(rows) != 1 or type(rows[0].get("coverage")) is not str or not rows[0]["coverage"].startswith(name + "；"):
        return None
    return name


def _un5_not_in_gazetteer(result: Mapping) -> bool:
    """CL-E2-24 (2): whether a `route_error` PlanResult is UN-5's `not_in_gazetteer`: the code is
    `not_in_gazetteer` and UNDERSTAND named a place outside the vocabulary (the record lists it in
    `unresolved`) or no destination (the adopted route request has none). False for every other
    code, for a record that cannot be read, and for a `not_in_gazetteer` with neither (UN-5 never
    gives one; only a resolver could, and A3's frozen resolver never returns a route failure)."""
    try:
        record = result["route_error"]
        code, unresolved = record["code"], record["unresolved"]
        destination = result["adopted_conditions"]["route_request"]["destination"]
    except (KeyError, TypeError):
        return False
    if type(code) is not str or code != "not_in_gazetteer" or type(unresolved) is not list:
        return False
    return len(unresolved) > 0 or destination is None


def project_a3(question_id: str, outcome, *, route_id: str, catalog_version: str,
               understand_failure: str | None, rebuild=None, notes: dict | None = None) -> dict:
    """EA-3 with CL-E2-3, CL-E2-11 (d) and CL-E2-21: A3's outcome as EA-1 (the table of the module
    text). RN-5 with CL-E2-23: when A3's `catalog_version` is not the frozen one, `rebuild(name)`
    gives the `catalog_version` of the frozen inputs with A3's route name (None when it cannot be
    built); equal to A3's, the answer is kept and `notes["route_name_differs"]` is True. `notes`
    also gets `product_outcome` for CL-E2-21 and CL-E2-24. Raises `_Stop` for a frozen defect (RN-5, EA-3)."""
    notes = {} if notes is None else notes
    if isinstance(outcome, planner_run.Clarification):
        return _a3_answer(question_id, "no_answer", "clarification")
    if isinstance(outcome, planner_run.PlannerUnavailable):
        if understand_failure == "refusal":
            return _a3_answer(question_id, "refusal", "model_refusal")
        if understand_failure == "truncated":
            return _a3_answer(question_id, "no_answer", "truncated")
        return _a3_answer(question_id, "no_answer", "invalid_output")
    if isinstance(outcome, planner_run.PreparationFailed):
        return _a3_answer(question_id, "no_answer", "evaluation_failure")
    if isinstance(outcome, planner_run.FormBlocked):
        raise _Stop("a3_form_blocked")
    if isinstance(outcome, planner_run.RefuelUnsupported):      # CL-E2-21: an unusable reading, kept as such
        notes["product_outcome"] = "a3_refuel_unsupported"
        return _a3_answer(question_id, "no_answer", "invalid_output")
    if isinstance(outcome, planner_run.BreakBlocked):
        notes["product_outcome"] = "a3_break_blocked"
        return _a3_answer(question_id, "no_answer", "invalid_output")
    if not isinstance(outcome, planner_run.PlanOutcome):
        raise _Stop("a3_result")
    result = outcome.result
    kind = result["result_kind"]
    if kind == "route_error":
        if _un5_not_in_gazetteer(result):                # CL-E2-24 (2): an unusable reading, kept as such
            notes["product_outcome"] = "a3_not_in_gazetteer"
            return _a3_answer(question_id, "no_answer", "invalid_output")
        raise _Stop("a3_route_error")                    # every other route error: a frozen defect
    if result["route"] is not None:                       # RN-5: A3 built a route catalog
        if result["route"]["route_id"] != route_id:
            raise _Stop("a3_route_mismatch")
        built = _catalog_version(result)
        if built is None:
            raise _Stop("a3_catalog_version")
        if built != catalog_version:                      # CL-E2-23 (2): only the route name may differ
            name = _a3_route_name(result)
            if name is None:
                raise _Stop("a3_route_name")
            if rebuild is None or rebuild(name) != built:
                raise _Stop("a3_catalog_version")
            notes["route_name_differs"] = True
    if kind == "plan":
        candidate = _candidate(result, result["recommended_plan_id"])
        rules, items = _candidate_rules(candidate)
        explanation = result["explanation"]
        return _a3_answer(
            question_id, "plan", None, plan_status=candidate["plan_status"],
            departure_at=candidate["departure_time"], arrival_end_typ_at=candidate["eta_typ_end"],
            arrival_end_safe_at=candidate["eta_safe_end"],
            refuel_checkpoint_ids=[c["checkpoint_id"] for c in candidate["fuel_plan"]["checkpoints"]
                                   if c["refuel_planned"]],
            rule_results=rules, unknown_items=items,
            explanation=None if explanation is None else explanation["text"])
    if kind == "infeasible":
        report = result["infeasibility_report"]
        representative = report["representative"]
        candidate = None if representative is None else _candidate(result, representative["plan_id"])
        rules, items = _candidate_rules(candidate)
        return _a3_answer(question_id, "refusal", None, plan_status="INFEASIBLE", rule_results=rules,
                          unknown_items=items, explanation=report["summary"])
    if kind == "evaluation_failed":
        return _a3_answer(question_id, "no_answer", "evaluation_failure")
    if kind == "output_validation_error":
        return _a3_answer(question_id, "no_answer", "output_validation_error")
    raise _Stop("a3_result")


def _outcome_record(outcome) -> dict:
    """RN-8: what A3 gave, for the retention (the PlanResult or the questions; no route geometry)."""
    record = {"kind": type(outcome).__name__}
    if isinstance(outcome, planner_run.PlanOutcome):
        record["plan_result"] = outcome.result
    elif isinstance(outcome, planner_run.Clarification):
        record["clarification_request"] = outcome.request
    return record


_NO_WAYPOINTS = object()


def frozen_rebuild(route: StrictRoute, category_scheme: str, bundle: Mapping):
    """CL-E2-23 (2): `name -> catalog_version` of `routes.build_catalog` on the frozen inputs (the
    strictly selected snapshot's route, the manifest's `category_scheme`, the route's data bundle
    station list and `station_snapshot_version`, no waypoints) with the given name; None when the
    catalog cannot be built. The same function as the freeze script's BK-6 rebuild."""
    def rebuild(name: str) -> str | None:
        stations = bundle["stations"]
        try:
            record = freeze_e2._rebuild(route.route, category_scheme, stations["stations"],
                                        stations["station_snapshot_version"], name)
        except freeze_e2.FreezeRefused:
            return None
        return record["route"]["catalog_version"]
    return rebuild


# ================================================================ A3's rule 3 and the frozen weather (WX-5)

def product_rule3_input(question: Mapping, bundle: Mapping) -> Rule3Input:
    """TI-E2-R3, WX-5 scope (2): A3's product rule 3 provider for one question, built with
    `planner.rule3_provider.build_rule3_input` from the frozen `weather` of the question's data bundle
    (`tools.weather_inputs`): the township forecast snapshot, the route's `SegmentTowns`, `EV-FORECAST`
    and `EV-AREA` exactly as frozen. A bundle without weather, weather that does not read or is not
    `township`, a weather origin that is not the question's `weather_origin` (BK-3), or inputs the
    product refuses raise ValueError or TypeError with a fixed message; nothing is built then."""
    weather = tools.weather_inputs(bundle)
    if weather.origin != question["weather_origin"]:
        raise ValueError("the weather origin is not the question's weather_origin (BK-3)")
    return build_rule3_input(weather.snapshot, weather.segment_towns, forecast_evidence=weather.forecast_evidence,
                             area_evidence=weather.area_evidence)


def check_weather(questions, bundles: Mapping, catalogs: Mapping) -> None:
    """RN-6 (WX-5 scope (3)), before any transport call: every question's data bundle has `weather`
    (`no_weather` otherwise), and it is usable by A2's T7 and A3's product provider (`weather`
    otherwise): it reads with the product readers, its snapshot is `township`, its `SegmentTowns`
    match the question's frozen route catalog (`routes.towns.matches`, DD-WX-7), its origin is the
    question's `weather_origin`, and `product_rule3_input` builds from it. Raises RunnerRefused; the
    message names the rule only."""
    for question in questions:
        bundle = bundles[question["bundle_id"]]
        if bundle.get("weather") is None:
            raise RunnerRefused("no_weather", "a question's data bundle has no weather: A2's weather tool and "
                                "A3's rule 3 provider have no input (RN-6)")
        catalog = catalogs[question["route_id"]]
        usable = True
        try:
            weather = tools.weather_inputs(bundle)
            if not segment_towns_match(weather.segment_towns, catalog["route"], catalog["route_segments"]):
                usable = False
            else:
                product_rule3_input(question, bundle)
        except (TypeError, ValueError):
            usable = False
        if not usable:
            raise RunnerRefused("weather", "a question's frozen weather is not a township forecast for its route "
                                "that A2 and A3 can use (DD-WX-7, DD-WX-9, BK-3, RN-6)")


def run_a3(question: Mapping, *, route: StrictRoute, bundle: Mapping, profile: RiderProfile,
           vocabulary: PlaceVocabulary, pace: PaceInputs, rule3: Rule3Input, transport, now: dt.datetime,
           waypoints=_NO_WAYPOINTS, category_scheme: str | None = None) -> GroupOutcome:
    """A3 on one question (RN-4, EA-3, RN-5 with CL-E2-23, RN-6). `transport` is the transport under
    the TI wrapper; `waypoints` is `freeze_e2.no_waypoints(route.route)` unless given (CL-E2-13; the
    tests give other values to show that RN-5 stops); `category_scheme` is the manifest's (default:
    the verified pace table's, which `verify` binds to it). Raises `_Stop`."""
    question_id = question["question_id"]
    recorder = _Recorder(transport)
    steps = _ObservedSteps(LlmPlanner(e2_transport.TaskInstructionTransport(recorder)))
    if waypoints is _NO_WAYPOINTS:
        waypoints = freeze_e2.no_waypoints(route.route)
    resolver = _FrozenResolver(route, waypoints)
    outcome, failed = None, False
    try:
        dusk, stations, road_events = tools.tl_inputs(bundle)
        ctx = planner_run.PlanContext(profile=profile, vocabulary=vocabulary, planner=steps, resolve_route=resolver,
                                      pace=pace, dusk=dusk, stations=stations, road_events=road_events, rule3=rule3,
                                      request_id=f"E2-{question_id}-A3", now=now)
        outcome = planner_run.start_plan(plan_form(question), ctx)
    except Exception:  # noqa: BLE001 - a configuration or program error is a frozen defect, never an answer
        failed = True
    trace = {"calls": recorder.calls, "steps": steps.log, "resolver_calls": resolver.calls,
             "outcome": None if failed else _outcome_record(outcome)}
    stop = steps.stop_reason()
    if stop is not None:                                   # RN-6, whatever the product made of it
        raise _Stop(stop, trace)
    if failed:
        raise _Stop("a3_error", trace)
    notes: dict = {}
    scheme = pace.header["category_scheme"] if category_scheme is None else category_scheme
    try:
        answer = project_a3(question_id, outcome, route_id=route.route_id, catalog_version=route.catalog_version,
                            understand_failure=steps.understand_failure(),
                            rebuild=frozen_rebuild(route, scheme, bundle), notes=notes)
    except _Stop as error:
        raise _Stop(error.detail, trace) from None
    return GroupOutcome(answer, trace, len(recorder.calls), notes.get("product_outcome"),
                        notes.get("route_name_differs", False))


# ================================================================ run (RN-2 to RN-8, AP2-8)

class RunResult(NamedTuple):
    n_planned: int
    n_completed: int
    n_records: int
    run_sha256: str
    stop: dict | None
    budget_reminder: dict | None
    run_path: Path


def _record_file(question_id: str, group: str) -> str:
    return f"{question_id}-{group}.json"


def _stop_file(question_id: str, group: str) -> str:
    return f"stop-{question_id}-{group}.json"


def run(*, set_name: str, manifest_path, manifest_sha256, tracked_dir, data_dir, snapshot_dir, research_dir,
        out_dir, transports: Transports, rule3_provider, now: dt.datetime, ledger=None, cap_usd=None,
        repo_root=REPO_ROOT) -> RunResult:
    """RN-1 `run`: see the module text. `rule3_provider(question, bundle)` gives A3's `Rule3Input`
    (TL-4); `ledger` and `cap_usd` (both or neither) give the totals and the 80% reminder. Raises
    RunnerRefused before any transport call; a stop during the run is recorded, not raised."""
    out = _check_run_directory(out_dir, repo_root)
    if set_name not in SETS:
        raise RunnerRefused("invalid_argument", "--set is not formal or pilot")
    if type(transports) is not Transports:
        raise RunnerRefused("invalid_argument", "the transports are not a Transports")
    if (ledger is None) != (cap_usd is None):
        raise RunnerRefused("invalid_argument", "a ledger and its cap are given together or not at all")
    if not (isinstance(now, dt.datetime) and now.tzinfo is not None):
        raise RunnerRefused("invalid_argument", "the run time must be timezone-aware")
    v = verify(manifest_path=manifest_path, manifest_sha256=manifest_sha256, tracked_dir=tracked_dir,
               data_dir=data_dir, snapshot_dir=snapshot_dir, research_dir=research_dir, repo_root=repo_root)
    manifest = v.manifest
    if manifest["purpose"] != set_name:
        raise RunnerRefused("set_mismatch", "--set is not the manifest's purpose (RN-1, CL-E2-12)")
    if not callable(rule3_provider):
        raise RunnerRefused("no_rule3_provider", "A3 needs a rule 3 provider (TL-4, RN-6)")
    if manifest["data_origin"] == "real" and rule3_provider is not product_rule3_input:
        raise RunnerRefused("no_rule3_provider", "a real manifest is run only with the product's rule 3 provider "
                            "(W-VAL-R3, TI-E2-R3, RN-6)")
    questions = {q["question_id"]: q for q in v.frozen.questions}
    bundles = {b["bundle_id"]: b for b in v.files.bundles}
    catalogs = {c["route"]["route_id"]: c for c in v.files.catalogs}
    check_weather([questions[qid] for qid in manifest["run_order"]], bundles, catalogs)   # RN-6, before any call
    routes = load_routes(manifest, snapshot_dir)          # RN-3, before any call
    pace = PaceInputs(v.pace_header, v.pace_categories, {})
    labels = _labels(manifest)
    moment = now.astimezone(TAIPEI)

    records, completed, stop, reminder, route_name_differs = [], [], None, None, 0
    for question_id in manifest["run_order"]:
        question = questions[question_id]
        bundle = bundles[question["bundle_id"]]
        for group in GROUPS:
            try:
                if group == "A1":
                    done = _run_a1(question, transports.a1)
                elif group == "A2":
                    dusk, stations, road_events = tools.tl_inputs(bundle)
                    toolbox = tools.Toolbox(question=question, catalog=catalogs[question["route_id"]],
                                            profile=v.files.profile, pace_header=v.pace_header,
                                            pace_categories=v.pace_categories, dusk=dusk, stations=stations,
                                            road_events=road_events, weather=tools.weather_inputs(bundle))
                    done = _run_a2(question, transports.a2, toolbox)
                else:
                    rule3 = None
                    try:
                        rule3 = rule3_provider(question, bundle)
                    except Exception:  # noqa: BLE001 - no rule 3 input: A3 cannot run (TL-4)
                        rule3 = None
                    if type(rule3) is not Rule3Input:
                        raise _Stop("rule3_provider")
                    done = run_a3(question, route=routes[question["route_id"]], bundle=bundle, profile=v.profile,
                                  vocabulary=v.vocabulary, pace=pace, rule3=rule3, transport=transports.a3,
                                  now=moment, category_scheme=manifest["research_pace"]["category_scheme"])
                if oracle.ea1_violations(done.answer):         # AC(12): never retain a malformed answer
                    raise _Stop("answer_shape")
            except _Stop as error:
                stop = {"reason": metrics_stop_reason(error.detail), "detail": error.detail,
                        "question_id": question_id, "group": group, "file": None, "sha256": None}
                if error.trace is not None:               # RN-8: what was sent before the stop is kept
                    name = _stop_file(question_id, group)
                    kept = {"format": STOP_FORMAT, "labels": labels, "manifest_id": manifest["manifest_id"],
                            "manifest_sha256": v.manifest_sha256, "data_origin": manifest["data_origin"],
                            "purpose": manifest["purpose"], "question_id": question_id, "group": group,
                            "detail": error.detail, "trace": error.trace, "spend_estimate": _totals(ledger)}
                    stop["file"], stop["sha256"] = name, fm.write_text_once(out / name, _json_text(kept))
                break
            totals = _totals(ledger)
            record = {"format": RECORD_FORMAT, "labels": labels, "manifest_id": manifest["manifest_id"],
                      "manifest_sha256": v.manifest_sha256, "data_origin": manifest["data_origin"],
                      "purpose": manifest["purpose"], "question_id": question_id, "group": group,
                      "answer": done.answer, "model_calls": done.model_calls, "trace": done.trace,
                      "product_outcome": done.product_outcome, "route_name_differs": done.route_name_differs,
                      "spend_estimate": totals}
            name = _record_file(question_id, group)
            digest = fm.write_text_once(out / name, _json_text(record))
            records.append({"question_id": question_id, "group": group, "file": name, "sha256": digest})
            if done.route_name_differs:
                route_name_differs += 1
            if reminder is None and totals is not None and _reached(totals["estimated_usd"], cap_usd):
                reminder = {"question_id": question_id, "group": group, "share_of_cap": BUDGET_REMINDER_SHARE}
        if stop is not None:
            break
        completed.append(question_id)
    summary = {"format": RUN_FORMAT, "labels": labels, "manifest_id": manifest["manifest_id"],
               "manifest_sha256": v.manifest_sha256, "data_origin": manifest["data_origin"],
               "purpose": manifest["purpose"], "set": set_name, "run_at": moment.replace(microsecond=0).isoformat(),
               "run_order": list(manifest["run_order"]), "completed_question_ids": completed, "stop": stop,
               "budget_reminder": reminder, "route_name_differs_answers": route_name_differs, "records": records}
    path = out / RUN_FILE
    digest = fm.write_text_once(path, _json_text(summary))
    return RunResult(len(manifest["run_order"]), len(completed), len(records), digest, stop, reminder, path)


# ================================================================ the retained run, read back

def read_run(run_dir, run_sha256, verified: Verified) -> tuple[dict, list[dict]]:
    """The run record (its SHA-256 must be `run_sha256`) and every retained answer (each file's
    SHA-256 must be the record's), for the verified manifest. Raises RunnerRefused."""
    directory = Path(run_dir)
    summary = _read_hashed(directory / RUN_FILE, run_sha256, "run record")
    manifest = verified.manifest
    if type(summary) is not dict or summary.get("format") != RUN_FORMAT:
        raise RunnerRefused("invalid_file", "the run record is not a moto-e2-run/1 record")
    if summary.get("manifest_id") != manifest["manifest_id"] or summary.get("manifest_sha256") != verified.manifest_sha256:
        raise RunnerRefused("run_mismatch", "the run record is not a run of this E2 freeze manifest")
    if summary.get("run_order") != manifest["run_order"] or summary.get("set") != manifest["purpose"]:
        raise RunnerRefused("run_mismatch", "the run record's order or set is not the manifest's")
    stop = summary.get("stop")
    if stop is not None and (type(stop) is not dict or stop.get("reason") not in metrics.STOP_REASONS):
        raise RunnerRefused("invalid_file", "the run record's stop is not one of metrics.STOP_REASONS")
    answers = []
    for item in summary.get("records", []):
        name = item.get("file") if type(item) is dict else None
        match = _RECORD_FILE.fullmatch(name) if type(name) is str else None
        if match is None or (item["question_id"], item["group"]) != match.groups():
            raise RunnerRefused("invalid_file", "a run record entry is not <question_id>-<group>.json")
        record = _read_hashed(directory / name, item.get("sha256"), "retained answer")
        if type(record) is not dict or record.get("format") != RECORD_FORMAT \
                or record.get("manifest_sha256") != verified.manifest_sha256:
            raise RunnerRefused("invalid_file", "a retained answer is not a record of this run")
        answer = record.get("answer")
        if oracle.ea1_violations(answer) or (answer["question_id"], answer["group"]) != match.groups():
            raise RunnerRefused("invalid_file", "a retained answer is not a conforming EA-1 answer of its file")
        answers.append(answer)
    return summary, answers


# ================================================================ score (the oracle step) and report

class ScoreResult(NamedTuple):
    n_answers: int
    judgements_sha256: str


def _judgements(frozen: oracle.Frozen, answers: list) -> list[dict]:
    try:
        return [oracle.judge(frozen, a) for a in answers]
    except oracle.OracleInputError:
        raise RunnerRefused("judgement", "an answer cannot be judged by the Oracle") from None


def score(*, manifest_path, manifest_sha256, tracked_dir, data_dir, snapshot_dir, run_dir, run_sha256, out_path,
          repo_root=REPO_ROOT) -> ScoreResult:
    """RN-1 `oracle`: OR-2, AP2-3 and NC-3 (`oracle.judge`) on every retained answer, written once to
    `out_path` (outside the freeze folders). No language model. Raises RunnerRefused."""
    path = _check_output_file(out_path, repo_root, "judgements file")
    v = verify(manifest_path=manifest_path, manifest_sha256=manifest_sha256, tracked_dir=tracked_dir,
               data_dir=data_dir, snapshot_dir=snapshot_dir, repo_root=repo_root, with_research=False)
    _, answers = read_run(run_dir, run_sha256, v)
    doc = {"format": JUDGEMENTS_FORMAT, "labels": _labels(v.manifest), "manifest_id": v.manifest["manifest_id"],
           "manifest_sha256": v.manifest_sha256, "run_sha256": run_sha256, "judgements": _judgements(v.frozen, answers)}
    return ScoreResult(len(answers), fm.write_text_once(path, _json_text(doc)))


class ReportResult(NamedTuple):
    n_completed: int
    json_sha256: str
    markdown_sha256: str


def make_report(*, manifest_path, manifest_sha256, tracked_dir, data_dir, snapshot_dir, run_dir, run_sha256,
                judgements_path, judgements_sha256, json_out, markdown_out, repo_root=REPO_ROOT) -> ReportResult:
    """RN-1 `report`: AP2-1 to AP2-9 (`metrics.compute`, `report.document`, `report.write_report`)
    from the retained run and its judgements, which must equal the Oracle's. Raises RunnerRefused."""
    for target, what in ((json_out, "JSON report"), (markdown_out, "Markdown report")):
        _check_output_file(target, repo_root, what)
    v = verify(manifest_path=manifest_path, manifest_sha256=manifest_sha256, tracked_dir=tracked_dir,
               data_dir=data_dir, snapshot_dir=snapshot_dir, repo_root=repo_root, with_research=False)
    summary, answers = read_run(run_dir, run_sha256, v)
    judged = _read_hashed(Path(judgements_path), judgements_sha256, "judgements file")
    if type(judged) is not dict or judged.get("format") != JUDGEMENTS_FORMAT \
            or judged.get("manifest_sha256") != v.manifest_sha256 or judged.get("run_sha256") != run_sha256:
        raise RunnerRefused("judgements_mismatch", "the judgements file is not the oracle step of this run")
    if judged.get("judgements") != _judgements(v.frozen, answers):
        raise RunnerRefused("judgements_mismatch", "the judgements file differs from the Oracle's judgements")
    stop = summary["stop"]
    try:
        result = metrics.compute(v.frozen, answers, v.manifest, v.manifest_sha256,
                                 stop_reason=None if stop is None else stop["reason"])
    except metrics.MetricsInputError:
        raise RunnerRefused("metrics", "the retained run does not fit the frozen set (AP2-8)") from None
    try:
        shas = e2_report.write_report(e2_report.document(result), json_out, markdown_out)
    except (e2_report.ReportPathError, FileExistsError, OSError):
        raise RunnerRefused("output_location", "the report files could not be written once") from None
    return ReportResult(result["run"]["completed"]["n_total"], shas["json"], shas["markdown"])
