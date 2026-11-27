"""W-PLN-LIVE-1: a technical check of the Planner's three language model steps with the real API
(`docs/governance/records/decisions/decision-20261128-w-pln-live.md` sections 3 to 5; R-37-LIVE-1;
D-1, D-2 of `decision-20261127-acceptor-authorizations.md`; H-1, H-3).

    PYTHONPATH="src;app" .venv/Scripts/python.exe experiments/pln_live/live_check.py \
        --cap-usd <amount, at most 2.40> \
        --authorization-ref docs/governance/records/decisions/decision-20261128-w-pln-live.md \
        --out experiments/pln_live/results/live-<YYYYMMDD>-<NN>.json

What it is. The 17 synthetic cases of the demo entry point (`mtc_demo.cases.CASES`) are each run
once through `moto_copilot.planner.run`, with the same synthetic inputs the demo builds
(`mtc_demo.fixtures`; the form as FI-4 composes it, Snapshot Mode) but with the product Planner
`LlmPlanner(AnthropicTransport(authorization))` instead of the demo's scripted transport. When a
case reaches the one round of questions, the case's preset answers (DM-4 (3), (4), (13); see
`PRESET_ANSWERS`) are given to `continue_plan` once; a case without preset answers is recorded as
a clarification and ends there. The result is a JSON report: a technical check, not an E2 result,
not AB-1 or AB-9 and not a validation of the product.

Spend (H-1):

- The one `SpendAuthorization` of a run is made in `run` and only there, and only from
  `--cap-usd` and `--authorization-ref` given together on the command line (R-37-LIVE-1, D-2).
  Nothing is read from an environment variable or a settings file to make it; it is never copied
  or serialised. Every case's transport is made with that one object, so all of them share its one
  ledger (CL-PLN-20). Without both options, or with a value that is refused, no authorization and
  no transport are made and nothing is sent.
- `--cap-usd` must be a plain decimal number greater than 0 and at most `CAP_LIMIT_USD` (US$2.40,
  80% of the US$3.00 sub-amount). The cross-run total (R0 of section 4: min(2.40, 3.00 - spent so
  far)) is the executing session's; this program does not keep totals across runs.
- `--authorization-ref` must name an existing file below `docs/governance/records/` of this
  repository (as given, relative to the repository root, or absolute).
- `--out` must name a new `.json` file below `experiments/pln_live/results/` of this repository;
  an existing file is refused. All three are checked before anything else is read.

The key. When the environment has no (non-empty) `ANTHROPIC_API_KEY`, the repository root's `.env`
is read for that one variable only (the C3 smoke test's way); no other variable of the file is
used. The value is put into this process's environment for the SDK and is never printed, written
or returned. With no key at all, the run is refused before anything is sent. The endpoint and the
request parameters are the product transport's (LM-1, LM-3): `https://api.anthropic.com` only.

Output. Standard output has counts and the estimated cost only. A refusal is one line on standard
error with a fixed text, never a value. The report is written once, to the new file, after the
cases (also when a run is interrupted: then `interrupted` is true and the exception is raised
again). It holds, per case, the outcome class, each step's reply status (`ok` or the
`StepFailure` reason), the rule 5 results (`planner_text_status` and each attempt's origin and
result; `untraceable_values` are not kept), the preset answers sent with their DM-4 source
(`clarification.applied_answers`, CL-LIVE-2) and the ledger's estimate; never a key, a header, an
environment value, a prompt or a reply text. The cost is an estimate from token counts and the
price table, not a bill.

Limits (also written in the report): the tool inputs are the demo's synthetic data (the demo's rule
3 is a fixed result, not rule 3); OBS-ALT-5 (a token count too large for a float leaves the
reservation in flight) is not handled, because the real API cannot report such a count.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from moto_copilot.planner import run as planner_run
from moto_copilot.planner.form import PlanForm
from moto_copilot.planner.llm.budget import MAX_TOKENS, MODEL, SpendAuthorization, ledger_for
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.llm.transport import API_URL, EFFORT, AnthropicTransport
from moto_copilot.planner.types import StepFailure

from mtc_demo import fixtures
from mtc_demo.cases import CASES

__all__ = [
    "CAP_LIMIT_USD",
    "PRESET_ANSWERS",
    "PRESET_SOURCES",
    "REPORT_TITLE",
    "Refused",
    "case_context",
    "case_form",
    "load_api_key",
    "main",
    "run",
]

REPO_ROOT = Path(__file__).resolve().parents[2]
CAP_LIMIT_USD = Decimal("2.40")
"""D-2: 80% of the W-PLN-LIVE-1 sub-amount US$3.00 (decision record section 5)."""
AUTHORIZATION_DIRECTORY = ("docs", "governance", "records")
RESULTS_DIRECTORY = ("experiments", "pln_live", "results")
KEY_NAME = "ANTHROPIC_API_KEY"
PROG = "live_check.py"
REPORT_TITLE = "W-PLN-LIVE-1 技術檢查（不是 E2 的結果，也不是產品的驗證）"
REPORT_STATEMENT = ("以真實 API 對示範入口的 17 個合成案例各執行一次 Planner 的三個步驟的技術檢查。"
                    "它不是 E2 的結果，不是 AB-1 或 AB-9 的實際執行，也不是產品的驗證；"
                    "結果只描述這一次執行中回覆的狀態與估計費用。")
LIMITATIONS = (
    "工具輸入（路線快照、配速表、日落、加油站、路況、規則 3）都是示範入口的合成資料；示範用的規則 3 是固定結果，不是規則 3 的實作。",
    "費用是依 token 數與價格表的估計，不是帳單；實際帳單由 acceptor 在 Console 確認。",
    "每個案例只執行一次，沒有重試；結果不代表語言模型在其他輸入或其他時間的行為。",
    "追問的回覆：案例預設的回覆依問題的選項比對（PRESET_ANSWERS）；沒有預設回覆，或有必答題沒有對應的預設值時，不執行 continue_plan。",
    "OBS-ALT-5：usage 的 token 數大到無法轉成浮點數時，預留會留在在途；真實 API 不會回報這種數值，本工具不處理。",
)

PRESET_ANSWERS = {
    "round-trip-break-direction": ("回程",),
    "one-round-several-questions": ("示範車站", "來回", "示範山莊", "去程"),
    "break-blocked": (),
}
"""The preset answers of the cases that reach the one round of questions (DM-4 (3), (4), (13), as
the demo's end-to-end test answers them). Each question with options gets the first preset value
that is one of its options; a question without options gets none. `break-blocked` replies with
nothing (its direction question left empty, DM-4 (13)). A case not listed has no preset answers."""

PRESET_SOURCES = {
    "round-trip-break-direction": "DM-4 (3)",
    "one-round-several-questions": "DM-4 (4)",
    "break-blocked": "DM-4 (13)",
}
"""CL-LIVE-2: the DM-4 item each case's preset answers come from, written into the report with
every answer that was sent (`applied_answers`)."""

_DECIMAL = re.compile(r"[0-9]+(\.[0-9]+)?")
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "


class Refused(Exception):
    """A refusal before anything is sent: `code` and a fixed `text` that shows no value."""

    def __init__(self, code: str, text: str) -> None:
        super().__init__(code)
        self.code = code
        self.text = text


# ================================================================ the command line

class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed."""

    def error(self, message: str):
        raise Refused("invalid_arguments", _safe_argument_error(self, message))


def _safe_argument_error(parser: argparse.ArgumentParser, message: str) -> str:
    known = {option for action in parser._actions for option in action.option_strings}
    known |= {action.dest for action in parser._actions}
    match = _ARGUMENT_ERROR.fullmatch(message)
    if match and all(name in known for name in match.group(1).split("/")):
        return f"argument {match.group(1)}: missing or invalid value (value not shown)"
    if message.startswith(_REQUIRED_ERROR):
        names = message[len(_REQUIRED_ERROR):].split(", ")
        if all(name in known for name in names):
            return f"{_REQUIRED_ERROR}{', '.join(names)}"
    return "unrecognized or extra arguments (not shown); see --help"


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="W-PLN-LIVE-1 technical check (not an E2 result). "
                                             "Prints counts and the estimated cost only.")
    parser.add_argument("--cap-usd", help="the authorized amount in US$, at most 2.40")
    parser.add_argument("--authorization-ref", help="the record of the authorization, below docs/governance/records/")
    parser.add_argument("--out", help="a new .json file below experiments/pln_live/results/")
    return parser


# ================================================================ the checks (before anything is read)

def _inside(path: Path, directory: Path) -> bool:
    child = os.path.normcase(str(path.resolve()))
    parent = os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent and child != parent
    except ValueError:  # different drives
        return False


def _repo_path(text: str, repo_root: Path) -> Path:
    path = Path(text)
    return path if path.is_absolute() else repo_root / path


def check_cap(text) -> float:
    """`--cap-usd`: a plain decimal number greater than 0 and at most `CAP_LIMIT_USD`."""
    if type(text) is not str or not _DECIMAL.fullmatch(text):
        raise Refused("cap", "--cap-usd is not a plain decimal amount (value not shown)")
    try:
        amount = Decimal(text)
    except InvalidOperation:  # pragma: no cover - the pattern admits only decimals
        raise Refused("cap", "--cap-usd is not a plain decimal amount (value not shown)") from None
    if not amount > 0:
        raise Refused("cap", "--cap-usd must be greater than 0")
    if amount > CAP_LIMIT_USD:
        raise Refused("cap", "--cap-usd is above 2.40 (80% of the US$3.00 sub-amount, D-2)")
    return float(amount)


def check_authorization_ref(text, repo_root: Path) -> str:
    """`--authorization-ref`: an existing file below `docs/governance/records/`; returned as its
    path relative to the repository root."""
    records = repo_root.joinpath(*AUTHORIZATION_DIRECTORY)
    path = _repo_path(text, repo_root) if type(text) is str and text else None
    if path is None or not (_inside(path, records) and path.is_file()):
        raise Refused("authorization_ref",
                      "--authorization-ref is not an existing file below docs/governance/records/")
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def check_out(text, repo_root: Path) -> Path:
    """`--out`: a new `.json` file below `experiments/pln_live/results/`."""
    results = repo_root.joinpath(*RESULTS_DIRECTORY)
    path = _repo_path(text, repo_root) if type(text) is str and text else None
    if path is None or not _inside(path, results) or path.suffix != ".json":
        raise Refused("out", "--out is not a .json file below experiments/pln_live/results/")
    if path.exists() or path.is_symlink():
        raise Refused("out", "--out already exists; the report is written once, to a new file")
    return path.resolve()


def load_api_key(repo_root: Path) -> bool:
    """When the environment has no non-empty `ANTHROPIC_API_KEY`, read that one variable from the
    repository root's `.env` (the C3 smoke test's way) into this process's environment. Returns
    whether a key is now set; the value is never returned, printed or written."""
    if os.environ.get(KEY_NAME):
        return True
    env_file = repo_root / ".env"
    if not env_file.is_file():
        return False
    lines = []
    try:
        lines = env_file.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        lines = []
    for line in lines:
        key, sep, value = line.strip().partition("=")
        if sep and key.strip() == KEY_NAME and value.strip():
            os.environ[KEY_NAME] = value.strip().strip('"').strip("'")
    return bool(os.environ.get(KEY_NAME))


# ================================================================ one case

def case_form(case) -> PlanForm:
    """FI-4: the `PlanForm` the demo composes from a case's preset (times in `+08:00`, an empty
    trip description is None, the case's synthetic target GPX, Snapshot Mode)."""
    preset = case.preset

    def at(clock) -> datetime:
        return datetime.combine(preset.plan_date, clock, tzinfo=fixtures.PLUS8)

    gpx_ref = fixtures.gpx_ref(case.target_gpx) if case.target_gpx is not None else None
    return PlanForm(plan_date=preset.plan_date, earliest_departure=at(preset.earliest_departure),
                    latest_arrival=at(preset.latest_arrival), start_fuel_pct=preset.start_fuel_pct,
                    trip_type=preset.trip_type, free_text=preset.free_text or None,
                    target_gpx_ref=gpx_ref, target_gpx_turnaround_km=None, data_mode="snapshot")


def case_context(case, planner, *, request_id: str, now: datetime) -> planner_run.PlanContext:
    """DM-6 `new_context` of the case, with `planner` in place of the demo's scripted Planner."""
    tools = case.tools
    return planner_run.PlanContext(
        profile=fixtures.PROFILE,
        vocabulary=fixtures.VOCABULARY,
        planner=planner,
        resolve_route=fixtures.DemoResolver(fixtures.snapshot_store(case.snapshot_present), case.target_gpx),
        pace=fixtures.pace_world(tools.pace).inputs,
        dusk=fixtures.dusk_input(),
        stations=fixtures.station_inputs(tools.stations),
        road_events=fixtures.road_events_input(tools.road_source),
        rule3=fixtures.demo_rule3(tools.rule3, tools.rule3_raise_at),
        request_id=request_id,
        now=now,
    )


class _StepRecorder:
    """The `PlannerSteps` given to the run: each step is the `LlmPlanner`'s own, called once with
    the same request; its result is returned unchanged. Only the step name and the reply status
    (`ok` or the `StepFailure` reason) are kept."""

    __slots__ = ("_planner", "steps")

    def __init__(self, planner: LlmPlanner) -> None:
        self._planner = planner
        self.steps: list[dict] = []

    def _call(self, step: str, request):
        try:
            output = getattr(self._planner, step)(request)
        except BaseException:
            self.steps.append({"step": step, "reply": "raised"})
            raise
        reply = output.reason if type(output) is StepFailure else "ok"
        self.steps.append({"step": step, "reply": reply})
        return output

    def understand(self, request):
        return self._call("understand", request)

    def replan(self, request):
        return self._call("replan", request)

    def explain(self, request):
        return self._call("explain", request)


def _outcome_record(outcome) -> dict:
    record = {"outcome": type(outcome).__name__, "result_kind": None, "rule5": None}
    if type(outcome) is planner_run.PlanOutcome:
        result = outcome.result
        record["result_kind"] = result["result_kind"]
        explanation = result.get("explanation")
        attempts = [{"attempt": a["attempt"], "text_origin": a["text_origin"], "result": a["result"]}
                    for a in result.get("rule5_log") or []]
        if attempts or explanation is not None:
            record["rule5"] = {
                "planner_text_status": explanation["planner_text_status"] if explanation else None,
                "attempts": attempts,
            }
    elif type(outcome) is planner_run.FormBlocked:
        record["form_errors"] = list(outcome.codes)
    return record


def preset_answers(case_id: str, questions: list) -> dict | None:
    """The answers of `PRESET_ANSWERS` for these questions, or None when the case has no preset
    answers or a question that must be answered (every question except the place and direction
    questions of a break, which have the topic `other` and options) gets no preset value."""
    values = PRESET_ANSWERS.get(case_id)
    if values is None:
        return None
    answers = {}
    for number, question in enumerate(questions):
        options = question.get("options")
        chosen = next((v for v in values if options is not None and v in options), None)
        if chosen is not None:
            answers[number] = chosen
        elif not (question.get("topic") == "other" and options is not None):
            return None
    return answers


def applied_answers(case_id: str, answers: dict | None) -> list:
    """CL-LIVE-2: each answer given to `continue_plan`, by question number, with the preset string
    sent and its DM-4 source; an empty list when nothing is given."""
    if not answers:
        return []
    source = PRESET_SOURCES[case_id]
    return [{"question": number, "answer": answers[number], "source": source} for number in sorted(answers)]


def run_case(case, authorization: SpendAuthorization, *, now: datetime, client_factory=None) -> dict:
    """One case: `start_plan`, then (with preset answers) `continue_plan` once."""
    ledger = ledger_for(authorization)
    before = ledger.totals()
    recorder = _StepRecorder(LlmPlanner(AnthropicTransport(authorization, client_factory=client_factory)))
    ctx = case_context(case, recorder, request_id=uuid.uuid4().hex, now=now)
    record = {"case_id": case.case_id, "outcome": None, "result_kind": None, "rule5": None,
              "clarification": None, "steps": recorder.steps}
    stage = "start_plan"
    try:
        outcome = planner_run.start_plan(case_form(case), ctx)
        if type(outcome) is planner_run.Clarification:
            questions = outcome.request["questions"]
            answers = preset_answers(case.case_id, questions)
            record["clarification"] = {
                "questions": len(questions),
                "topics": [q["topic"] for q in questions],
                "answered": answers is not None,
                "answered_questions": sorted(answers) if answers is not None else [],
                "applied_answers": applied_answers(case.case_id, answers),
            }
            if answers is not None:
                stage = "continue_plan"
                outcome = planner_run.continue_plan(outcome.pending, answers, ctx)
        record.update(_outcome_record(outcome))
    except Exception as error:  # noqa: BLE001 - a program error: its class is kept, not its text
        record.update({"outcome": "error", "error_type": type(error).__name__, "stage": stage})
    after = ledger.totals()
    record["calls"] = after.calls - before.calls
    record["estimated_usd"] = round(after.estimated_usd - before.estimated_usd, 6)
    return record


# ================================================================ the report

def _usage(authorization: SpendAuthorization) -> dict:
    totals = ledger_for(authorization).totals()
    return {"calls": totals.calls, "input_tokens": totals.input_tokens,
            "output_tokens": totals.output_tokens, "unknown_cost_calls": totals.unknown_cost_calls,
            "estimated_usd": round(totals.estimated_usd, 6), "stopped": totals.stopped,
            "in_flight": totals.in_flight}


def _counts(cases: list) -> dict:
    counts: dict[str, int] = {}
    for record in cases:
        counts[record["outcome"]] = counts.get(record["outcome"], 0) + 1
    return dict(sorted(counts.items()))


def _report(authorization: SpendAuthorization, cases: list, *, started_at: datetime,
            finished_at: datetime, interrupted: bool) -> dict:
    return {
        "title": REPORT_TITLE,
        "kind": "technical_check",
        "is_e2_result": False,
        "is_product_validation": False,
        "statement": REPORT_STATEMENT,
        "work_item": "W-PLN-LIVE-1",
        "authorization_ref": authorization.reference,
        "cap_usd": authorization.cap_usd,
        "request": {"endpoint": API_URL, "model": MODEL, "max_tokens": MAX_TOKENS, "effort": EFFORT},
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "interrupted": interrupted,
        "cases_planned": len(CASES),
        "cases_run": len(cases),
        "outcome_counts": _counts(cases),
        "usage": _usage(authorization),
        "usage_note": "估計，不是帳單",
        "cases": cases,
        "limitations": list(LIMITATIONS),
    }


def _write(path: Path, report: dict) -> None:
    text = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="\n") as handle:   # written once, to a new file
        handle.write(text)


def _print_counts(report: dict, out) -> None:
    usage = report["usage"]
    print(f"cases run: {report['cases_run']} of {report['cases_planned']}", file=out)
    for name, n in report["outcome_counts"].items():
        print(f"outcome {name}: {n}", file=out)
    print(f"calls: {usage['calls']} (cost unknown, counted as the worst case: {usage['unknown_cost_calls']})",
          file=out)
    print(f"estimated cost (an estimate, not a bill): US${usage['estimated_usd']:.6f}", file=out)


# ================================================================ main

def _now() -> datetime:
    return datetime.now(fixtures.PLUS8)


def run(argv=None, *, repo_root: Path = REPO_ROOT, client_factory=None, clock=None,
        stdout=None, stderr=None) -> int:
    """The program (see the module text). Returns the exit code: 0 after the report is written, 2
    when refused (nothing made, nothing sent). `client_factory` and `clock` are for tests with a
    scripted client; the command line passes neither."""
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    clock = _now if clock is None else clock
    repo_root = Path(repo_root)
    try:
        args = _parser().parse_args(sys.argv[1:] if argv is None else list(argv))
        if args.cap_usd is None or args.authorization_ref is None:
            raise Refused("no_authorization", "--cap-usd and --authorization-ref are both required; "
                          "no transport is made without them")
        if args.out is None:
            raise Refused("out", "--out is required")
        cap = check_cap(args.cap_usd)
        reference = check_authorization_ref(args.authorization_ref, repo_root)
        out_path = check_out(args.out, repo_root)
        if not load_api_key(repo_root):
            raise Refused("no_key", "no ANTHROPIC_API_KEY in the environment or the repository root's .env")
    except Refused as refusal:
        print(f"refused ({refusal.code}): {refusal.text}; nothing was sent", file=err)
        return 2
    authorization = SpendAuthorization(cap, reference)    # the one object of this run (R-37-LIVE-1)
    started_at = clock()
    cases: list[dict] = []
    current = None
    try:
        for case in CASES:
            current = case.case_id
            cases.append(run_case(case, authorization, now=clock(), client_factory=client_factory))
    except BaseException:
        report = _report(authorization, cases, started_at=started_at, finished_at=clock(), interrupted=True)
        report["interrupted_case"] = current
        _write(out_path, report)
        _print_counts(report, out)
        raise
    report = _report(authorization, cases, started_at=started_at, finished_at=clock(), interrupted=False)
    _write(out_path, report)
    _print_counts(report, out)
    return 0


def main(argv=None) -> int:
    return run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
