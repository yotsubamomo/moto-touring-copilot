"""The turnaround position command line (SPEC-CONF DD-CONF-16; W-TGPX-TURN, B2; CONF-6).

    python -m moto_copilot.product plan --config C --gpx PATH --trip-type round_trip|one_way
        --date YYYY-MM-DD --earliest HH:MM --deadline HH:MM --fuel PCT
        [--turnaround-km KM] [--text TEXT] [--json OUT]

One plan with a target route GPX, in Snapshot Mode, through the same backend as the formal entry
(DD-CONF-15: `backend.load_backend(C, env_file=backend.ENTRY_ENV_FILE)`):

1. The arguments. A missing or malformed argument, or a value that is not a date, a time or a
   number, is a parameter error (exit 2); nothing else runs.
2. The backend and its readiness (BE-1). A component that is not ready (also a configuration file
   that cannot be used) is a setting error (exit 2): only the component codes are shown.
3. The target route GPX (DD-CONF-8): `read_target_gpx(PATH)` opens only that one path; a file that
   cannot be read, or more than 50 MB, is TX-CONF-GPX-UNREADABLE (exit 2).
4. The rider's turnaround position (`--turnaround-km`, a round trip only). A value that is not a
   number, not more than 0, or not less than the track's total length is the PlanForm error
   `turnaround_invalid` (exit 2) before the Planner is called. The total length and the legality
   are those of `routing.target_gpx` itself (the same rule that cuts the track, CL-R1-18, CL-R1-22),
   so a track whose end is not at its start keeps its own route error. Without a position, the
   existing rule applies: a track that is clearly out and back turns at its farthest point;
   otherwise the plan ends with the route error `target_gpx_not_round_trip`. That out-and-back
   rule is a heuristic with conservative thresholds; it has not been validated with real rides.
5. The `PlanForm` (`target_gpx_ref` = the SHA-256 of the bytes, `target_gpx_turnaround_km`,
   `data_mode = "snapshot"`) and `planner.run.start_plan` with `new_context`.

The outcome:

- a PlanResult (exit 0): it is checked with `plan.validate_plan_response`; standard output has
  only the result kind, the plan status (of the recommended plan, `-` without one) and the route
  error code (`-` without one); `--json OUT` writes the PlanResult (UTF-8 JSON) to that path only;
- the questions of a clarification (exit 3; CL-CONF-13): standard output has only the questions
  and their options; this command does not ask them (there is no interaction). Only reviewed
  question texts are shown: a question of one of the five quoting templates of `plan.texts` (the
  break's place, its direction, its length) is shown with the quoted part of the trip description
  replaced by the fixed `TX_CLI_QUOTE_HIDDEN`; the three questions without a quote (trip type,
  default break length, default break interval) are shown as they are; the options are shown as
  they are. Any other question means that nothing is shown on standard output: a fixed text on
  standard error, exit 4 (all questions or none);
- a form error (exit 2): the FM-2 codes on standard error;
- another outcome without a PlanResult: its kind on standard error, exit 2 for the rider's input
  (`refuel_unsupported`, `break_blocked`), exit 4 otherwise (`planner_unavailable`,
  `preparation_failed`);
- a program error (exit 4): a fixed text on standard error, nothing of the exception.

Standard output and standard error never carry a path, a file name, a coordinate, the trip
description, a setting value or a key. The `--json` file holds the PlanResult only (no path and no
file name; the trip description is its `adopted_conditions.free_text`). Nothing here logs, reads an
environment variable or opens a network connection (the Planner's transport does, only when a plan
calls it). B2 is unchanged: the command line comes first; the interface's turnaround field is a
Should.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import uuid
from datetime import date, datetime, time, timedelta, timezone

from ..plan import validate_plan_response
from ..plan.texts import (
    TX_BREAK_DIRECTION_QUESTION,
    TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN,
    TX_BREAK_PLACE_QUESTION,
    TX_Q_BDUR,
    TX_Q_DDUR,
    TX_Q_DINT,
    TX_Q_DIR_PLACE,
    TX_Q_TRIP,
)
from ..planner import run
from ..planner.form import PlanForm
from ..routing.target_gpx import (
    TARGET_GPX_NOT_ROUND_TRIP,
    TURNAROUND_UNCONFIRMED,
    TargetGpxError,
    target_gpx_route_from_bytes,
)
from . import backend as _backend

__all__ = [
    "EXIT_CLARIFICATION",
    "EXIT_OK",
    "EXIT_PROGRAM",
    "EXIT_USAGE",
    "TX_CLI_FORM",
    "TX_CLI_GPX_UNREADABLE",
    "TX_CLI_JSON_UNWRITABLE",
    "TX_CLI_NO_RESULT",
    "TX_CLI_NOT_READY",
    "TX_CLI_PROGRAM",
    "TX_CLI_QUOTE_HIDDEN",
    "TX_CLI_USAGE",
    "main",
]

EXIT_OK, EXIT_USAGE, EXIT_CLARIFICATION, EXIT_PROGRAM = 0, 2, 3, 4

PLUS8 = timezone(timedelta(hours=8))
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TIME = re.compile(r"[0-9]{2}:[0-9]{2}")

# ---------------------------------------------------------------- fixed texts (DD-CONF-18: the CLI's)
TX_CLI_GPX_UNREADABLE = "讀不到這個路徑的目標路線 GPX：請確認路徑正確、檔案不超過 50 MB。"
"""TX-CONF-GPX-UNREADABLE (DD-CONF-18), the same text as the formal entry's."""
TX_CLI_USAGE = "參數錯誤：{name}。請以 --help 查看用法。"
TX_CLI_NOT_READY = "設定錯誤：下列元件沒有就緒：{codes}"
TX_CLI_FORM = "表單錯誤：{codes}"
TX_CLI_NO_RESULT = "沒有產生 PlanResult：{kind}"
TX_CLI_PROGRAM = "程式錯誤：這次規劃沒有完成。"
TX_CLI_JSON_UNWRITABLE = "無法寫入 --json 指定的檔案。"
TX_CLI_QUOTE_HIDDEN = "（這裡引用的行程描述不在命令列顯示）"
"""CL-CONF-13 point 1: put in place of the quoted part of the trip description in a question."""

# CL-CONF-13 point 2: the questions this command may show (imported, never copied as literals).
_FIXED_QUESTIONS = (TX_Q_TRIP, TX_Q_DDUR, TX_Q_DINT)
_QUOTING_TEMPLATES = (
    TX_BREAK_PLACE_QUESTION,
    TX_BREAK_DIRECTION_QUESTION,
    TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN,
    TX_Q_DIR_PLACE,
    TX_Q_BDUR,
)
_QUOTE_FIELD = "{source_text}"

_TURNAROUND_INVALID = "turnaround_invalid"
_NO_VALUE = "-"
_INPUT_OUTCOMES = {run.RefuelUnsupported: "refuel_unsupported", run.BreakBlocked: "break_blocked"}
_OTHER_OUTCOMES = {run.PlannerUnavailable: "planner_unavailable", run.PreparationFailed: "preparation_failed"}


class _UsageError(Exception):
    """A parameter error; its only argument is the argument's name (never its value)."""


class _Parser(argparse.ArgumentParser):
    """argparse whose errors carry no value: the message of `error` (which may quote a value) is
    dropped."""

    def error(self, message):  # noqa: ARG002 - the message may hold a value; it is not shown
        raise _UsageError("參數不完整或無法辨識")


def _parser() -> _Parser:
    parser = _Parser(prog="python -m moto_copilot.product",
                     description="以目標路線 GPX 規劃一次行程（Snapshot Mode）。")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    plan = commands.add_parser("plan", help="以目標路線 GPX 規劃一次行程")
    plan.add_argument("--config", required=True, help="設定檔（moto-app-config/1）")
    plan.add_argument("--gpx", required=True, help="目標路線 GPX")
    plan.add_argument("--trip-type", required=True, choices=("round_trip", "one_way"))
    plan.add_argument("--date", required=True, help="YYYY-MM-DD")
    plan.add_argument("--earliest", required=True, help="最早可出發時間，HH:MM")
    plan.add_argument("--deadline", required=True, help="最晚抵達時間，HH:MM")
    plan.add_argument("--fuel", required=True, help="出發油量（%%）")
    plan.add_argument("--turnaround-km", default=None,
                      help="折返位置：距起點的軌跡里程（公里，大於 0、小於軌跡總長；只用於來回）")
    plan.add_argument("--text", default=None, help="行程描述")
    plan.add_argument("--json", default=None, help="PlanResult 的 JSON 輸出檔")
    return parser


# ---------------------------------------------------------------- the values of the arguments

def _plan_date(text: str) -> date:
    if _DATE.fullmatch(text) is None:
        raise _UsageError("--date")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise _UsageError("--date") from None


def _clock(text: str, name: str) -> time:
    if _TIME.fullmatch(text) is None:
        raise _UsageError(name)
    try:
        return time(int(text[:2]), int(text[3:]))
    except ValueError:
        raise _UsageError(name) from None


def _number(text: str) -> float | None:
    """`float(text)`, or None when the text is not a number."""
    try:
        return float(text)
    except ValueError:
        return None


class _Inputs:
    __slots__ = ("config", "gpx", "trip_type", "plan_date", "earliest", "deadline", "fuel", "km",
                 "km_given", "text", "json")

    def __init__(self, args) -> None:
        self.config, self.gpx, self.trip_type = args.config, args.gpx, args.trip_type
        self.plan_date = _plan_date(args.date)
        self.earliest = datetime.combine(self.plan_date, _clock(args.earliest, "--earliest"), tzinfo=PLUS8)
        self.deadline = datetime.combine(self.plan_date, _clock(args.deadline, "--deadline"), tzinfo=PLUS8)
        self.fuel = _number(args.fuel)
        if self.fuel is None:
            raise _UsageError("--fuel")
        self.km_given = args.turnaround_km is not None
        self.km = _number(args.turnaround_km) if self.km_given else None
        self.text = args.text if args.text else None
        self.json = args.json


# ---------------------------------------------------------------- output

def _out(line: str) -> None:
    sys.stdout.write(line + "\n")


def _err(line: str) -> None:
    sys.stderr.write(line + "\n")


def _plan_status(result: dict) -> str:
    plan_id = result["recommended_plan_id"]
    for candidate in result["candidates"]:
        if plan_id is not None and candidate["plan_id"] == plan_id:
            return candidate["plan_status"]
    return _NO_VALUE


def _write_json(target: str, result: dict) -> bool:
    data = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    written = False
    try:
        with open(target, "wb") as handle:              # only the caller's path, nothing expanded
            handle.write(data)
        written = True
    except (OSError, ValueError):
        written = False
    return written


def _plan_result(outcome: run.PlanOutcome, json_target: str | None) -> int:
    result = outcome.result
    if validate_plan_response(result):                   # AS-7 once more, before anything is shown
        _err(TX_CLI_PROGRAM)
        return EXIT_PROGRAM
    error = result["route_error"]
    _out(f"result_kind: {result['result_kind']}")
    _out(f"plan_status: {_plan_status(result)}")
    _out(f"route_error: {error['code'] if error is not None else _NO_VALUE}")
    if json_target is not None and not _write_json(json_target, result):
        _err(TX_CLI_JSON_UNWRITABLE)
        return EXIT_USAGE
    return EXIT_OK


def _question_text(text: str) -> str | None:
    """CL-CONF-13 point 2: the text to show for a question, or None when it may not be shown.

    A text equal to one of the three questions without a quote is shown as it is. Otherwise the
    text matches a quoting template when it starts with the template's prefix, ends with its
    suffix and is longer than both (the quote is not empty); exactly one template must match, and
    the template is shown with `TX_CLI_QUOTE_HIDDEN` as its quote. Only the prefix and the suffix
    are compared: the quote itself is never taken out, returned or kept."""
    if text in _FIXED_QUESTIONS:
        return text
    matched = []
    for template in _QUOTING_TEMPLATES:
        prefix, suffix = template.split(_QUOTE_FIELD)    # not exactly two parts: a program error
        if len(text) > len(prefix) + len(suffix) and text.startswith(prefix) \
                and text.endswith(suffix):
            matched.append(template)
    if len(matched) != 1:
        return None
    return matched[0].format(source_text=TX_CLI_QUOTE_HIDDEN)


def _questions(outcome: run.Clarification) -> int:
    """CL-CONF-13 point 3: every line is made first; one question that may not be shown means no
    line on standard output, `TX_CLI_PROGRAM` on standard error and exit 4."""
    lines = []
    for number, question in enumerate(outcome.request["questions"], start=1):
        text = _question_text(question["text"])
        if text is None:
            _err(TX_CLI_PROGRAM)
            return EXIT_PROGRAM
        lines.append(f"{number}. {text}")
        for option in question["options"] or ():
            lines.append(f"   - {option}")
    for line in lines:
        _out(line)
    return EXIT_CLARIFICATION


def _outcome(outcome, json_target: str | None) -> int:
    kind = type(outcome)
    if kind is run.PlanOutcome:
        return _plan_result(outcome, json_target)
    if kind is run.Clarification:
        return _questions(outcome)
    if kind is run.FormBlocked:
        _err(TX_CLI_FORM.format(codes=", ".join(outcome.codes)))
        return EXIT_USAGE
    if kind in _INPUT_OUTCOMES:
        _err(TX_CLI_NO_RESULT.format(kind=_INPUT_OUTCOMES[kind]))
        return EXIT_USAGE
    if kind in _OTHER_OUTCOMES:
        _err(TX_CLI_NO_RESULT.format(kind=_OTHER_OUTCOMES[kind]))
        return EXIT_PROGRAM
    _err(TX_CLI_PROGRAM)
    return EXIT_PROGRAM


# ---------------------------------------------------------------- the plan

def _held_bytes(backend, ref: str) -> bytes | None:
    """The bytes `read_target_gpx` just read (the backend's holder; nothing is read again).

    CL-CONF-15: the only access of this module to a private member of another module's object is
    this one read of `backend._staged` (then its public `get`); nothing is assigned, deleted or
    called through another private member. A value that is not `bytes` is a program error."""
    return backend._staged.get(ref)


def _turnaround_is_illegal(data: bytes, km: float) -> bool:
    """CL-R1-18, CL-R1-22 through `routing.target_gpx` itself: the round trip with the rider's
    position is refused only for the position (`turnaround_unconfirmed` while a position is given:
    not more than 0, not less than the total length, or not finite). A track that is not a target
    route, or whose end is not at its start, keeps its own route error (the plan reports it)."""
    got = target_gpx_route_from_bytes(data, "round_trip", km)
    return type(got) is TargetGpxError and got.code == TARGET_GPX_NOT_ROUND_TRIP \
        and got.case == TURNAROUND_UNCONFIRMED


def _run(inputs: _Inputs, *, env_file, client_factory, clock) -> int:
    backend = _backend.load_backend(inputs.config, env_file=env_file, client_factory=client_factory,
                                    clock=clock)
    missing = tuple(backend.readiness())
    if missing:
        _err(TX_CLI_NOT_READY.format(codes=", ".join(missing)))
        return EXIT_USAGE
    extras = backend.read_target_gpx(inputs.gpx)
    if type(extras) is not _backend.FormExtras or extras.target_gpx_ref is None:
        _err(TX_CLI_GPX_UNREADABLE)
        return EXIT_USAGE
    km = inputs.km
    if inputs.km_given:
        if km is None:                                   # not a number
            _err(TX_CLI_FORM.format(codes=_TURNAROUND_INVALID))
            return EXIT_USAGE
        if inputs.trip_type == "round_trip":
            data = _held_bytes(backend, extras.target_gpx_ref)
            if type(data) is not bytes:
                _err(TX_CLI_PROGRAM)
                return EXIT_PROGRAM
            if _turnaround_is_illegal(data, km):
                _err(TX_CLI_FORM.format(codes=_TURNAROUND_INVALID))
                return EXIT_USAGE
    form = PlanForm(plan_date=inputs.plan_date, earliest_departure=inputs.earliest,
                    latest_arrival=inputs.deadline, start_fuel_pct=inputs.fuel, trip_type=inputs.trip_type,
                    free_text=inputs.text, target_gpx_ref=extras.target_gpx_ref,
                    target_gpx_turnaround_km=km, data_mode="snapshot")
    ctx = backend.new_context(request_id=uuid.uuid4().hex, now=backend.now())
    return _outcome(run.start_plan(form, ctx), inputs.json)


def main(argv: list[str] | None = None, *, env_file=_backend.ENTRY_ENV_FILE, client_factory=None,
         clock=None) -> int:
    """DD-CONF-16 (see the module text). `env_file`, `client_factory` and `clock` go to
    `backend.load_backend`; the command line gives the formal entry's `ENTRY_ENV_FILE` and the
    defaults (tests give a `.env` of their own temporary folder and a scripted `client_factory`).
    Returns the exit code."""
    code = EXIT_PROGRAM
    try:
        args = _parser().parse_args(argv)
        inputs = _Inputs(args)
    except _UsageError as error:
        _err(TX_CLI_USAGE.format(name=error.args[0]))
        return EXIT_USAGE
    except SystemExit as done:                           # --help
        return done.code if type(done.code) is int else EXIT_USAGE
    failed = False
    try:
        code = _run(inputs, env_file=env_file, client_factory=client_factory, clock=clock)
    except Exception:  # noqa: BLE001 - nothing of the exception is kept or shown
        failed = True
    if failed:
        _err(TX_CLI_PROGRAM)
        return EXIT_PROGRAM
    return code


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
