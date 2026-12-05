"""The demo cases (SPEC-APP v1 DM-4; APP-1).

Each `DemoCase` is an input to the real backend, not a written result: `preset` fills the form,
`script` gives the scripted Planner replies of UNDERSTAND, REPLAN and EXPLAIN in order, `tools`
chooses the synthetic tool inputs of DM-3, `snapshot_present` chooses the store of the synthetic
route snapshots (or the empty one), and `target_gpx` names a synthetic target route GPX. Whatever
the program does with these inputs comes from `moto_copilot.planner.run`.

Everything is synthetic (DM-1) and every label starts with 「示範：」. The scripted replies only show
how the program handles these replies; they are not a language model's behaviour, and the
results are not a real run, not AB-1 or AB-9 and not an experiment result.

DM-4 coverage (each item by at least one case; a case may cover several):
(1) `feasible-attached`; (2) `conditional-rejected`; (3) `round-trip-break-direction`;
(4) `one-round-several-questions`; (5) `replan-found`; (6) `replan-infeasible`;
(7) `not-in-gazetteer`; (8) `snapshot-missing`; (9) `evaluation-failed`;
(10) `preparation-failed`; (11) `planner-unavailable`; (12) `refuel-unsupported`;
(13) `break-blocked` (leave the direction question unanswered); (14) `form-blocked`;
(15) `target-gpx`; (16) `coverage-zero`; (17) `default-margin`.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, time

from .fixtures import DEMO_DAY
from .scripted import DemoScript, Failure

__all__ = ["CASES", "DemoCase", "DemoPreset", "DemoTools", "case_by_id"]


@dataclass(frozen=True, slots=True, repr=False)
class DemoPreset:
    """The form values a case fills in (FI-1): the trip description, the date, the earliest
    departure, the deadline, the start fuel (%) and the trip type (None, `one_way` or
    `round_trip`)."""

    free_text: str
    plan_date: date
    earliest_departure: time
    latest_arrival: time
    start_fuel_pct: float | None
    trip_type: str | None

    def __repr__(self) -> str:
        return "DemoPreset()"


@dataclass(frozen=True, slots=True)
class DemoTools:
    """DM-3 variations: a road events source or none; the demo's synthetic rule 3 (`pass`, `fail`
    or `unknown`, and the candidate departure "HH:MM" at which it raises, or None); the pace
    table (`loo`, `default` or `far`); the stations (`normal` or `broken`)."""

    road_source: bool = False
    rule3: str = "pass"
    rule3_raise_at: str | None = None
    pace: str = "loo"
    stations: str = "normal"


@dataclass(frozen=True, slots=True, repr=False)
class DemoCase:
    """DM-4: one demo case (see the module text)."""

    case_id: str
    label: str
    preset: DemoPreset
    script: DemoScript
    tools: DemoTools
    snapshot_present: bool
    target_gpx: str | None

    def __post_init__(self) -> None:
        if type(self.label) is not str or not self.label.startswith("示範："):
            raise ValueError("a demo case label starts with 示範：")

    def __repr__(self) -> str:
        return f"DemoCase(case_id={self.case_id!r})"


# ================================================================ the scripted replies

def _understand(**changes) -> str:
    reply = {"trip_type": "round_trip", "origin": {"ref_id": "DEMO-ORIGIN"},
             "destination": {"ref_id": "DEMO-DEST", "entry_ref_id": None},
             "via": [{"ref_id": "DEMO-VIA"}], "route_text": None, "unresolved_names": [],
             "break_requests": [], "rest_policy": "none", "conflicts": [], "refuel_requests": []}
    reply.update(changes)
    return json.dumps(reply, ensure_ascii=False)


def _explain(text: str) -> str:
    return json.dumps({"text": text}, ensure_ascii=False)


def _replan(*changes: tuple[str, str, int | None]) -> str:
    return json.dumps({"changes": [{"kind": kind, "checkpoint_id": checkpoint, "to_duration_min": minutes}
                                   for kind, checkpoint, minutes in changes]})


# The checkpoint codes of the synthetic round trip 示範車站 -> 示範山莊 -> 示範山頂 (its route code
# is the hash of its synthetic snapshot): CP02 示範加油站乙 (outbound), CP03 示範山莊 (outbound),
# CP04 示範加油站甲 (outbound) and CP06 示範加油站甲 (return): the same station on both legs.
_ROUND_TRIP = "RS-0d274224ac"

ROUND_TEXT = "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"
BREAK_QUOTE = "在示範山莊休息 20 分鐘"
BREAK_TEXT = "從示範車站出發，經示範山莊到示範山頂來回，" + BREAK_QUOTE + "。"
_BREAK_REPLY = _understand(rest_policy="default", break_requests=[
    {"place": "DEMO-VIA", "direction": None, "duration_min": 20, "source_text": BREAK_QUOTE}])


def _preset(free_text: str, *, fuel: float | None = 80.0, trip_type: str | None = None) -> DemoPreset:
    return DemoPreset(free_text=free_text, plan_date=DEMO_DAY, earliest_departure=time(6, 0),
                      latest_arrival=time(17, 0), start_fuel_pct=fuel, trip_type=trip_type)


def _case(case_id, label, preset, script, tools=None, *, snapshot_present=True, target_gpx=None):
    return DemoCase(case_id, label, preset, script, tools if tools is not None else DemoTools(),
                    snapshot_present, target_gpx)


_SEVERAL_QUOTE = "在示範湖畔休息 15 分鐘"
_ZERO_TEXT = ROUND_TEXT
_REFUEL_QUOTE = "在示範加油站乙加油"

CASES: tuple[DemoCase, ...] = (
    _case("feasible-attached", "示範：可行的計畫（附上 Planner 的補充說明）",
          _preset("從示範出發點出發，經示範山莊到示範山頂來回，整趟不休息。"),
          DemoScript(understand=(_understand(origin={"ref_id": "DEMO-ANCHOR"}),),
                     explain=(_explain("計畫狀態：FEASIBLE。"),)),
          DemoTools(road_source=True)),
    _case("conditional-rejected", "示範：有條件可行（補充說明沒有通過規則 5）",
          _preset("從示範車站出發，經示範山莊到示範山頂，單程，整趟不休息。"),
          DemoScript(understand=(_understand(trip_type="one_way"),),
                     explain=(_explain("保守抵達 23:59。"),))),
    _case("round-trip-break-direction", "示範：來回行程的休息需要選擇方向（同一座加油站在去程與回程）",
          _preset(BREAK_TEXT, fuel=21.0),
          DemoScript(understand=(_BREAK_REPLY,),
                     replan=(_replan(("add_refuel", _ROUND_TRIP + "-CP04", None),
                                     ("add_refuel", _ROUND_TRIP + "-CP06", None)),),
                     explain=(_explain("計畫狀態：CONDITIONAL。"),))),
    _case("one-round-several-questions", "示範：同一輪追問起點、行程型態與休息地點",
          _preset("經示範山莊到示範山頂，" + _SEVERAL_QUOTE + "。"),
          DemoScript(understand=(_understand(trip_type=None, origin=None, rest_policy="default",
                                             break_requests=[{"place": None, "direction": None,
                                                              "duration_min": 15,
                                                              "source_text": _SEVERAL_QUOTE}]),),
                     explain=(_explain("計畫狀態：CONDITIONAL。"),))),
    _case("replan-found", "示範：重新規劃後找到可行的出發時間",
          _preset(ROUND_TEXT, fuel=21.0),
          DemoScript(understand=(_understand(),),
                     replan=(_replan(("add_refuel", _ROUND_TRIP + "-CP02", None)),),
                     explain=(_explain("計畫狀態：CONDITIONAL。"),))),
    _case("replan-infeasible", "示範：重新規劃兩次之後仍然不可行",
          _preset(ROUND_TEXT, fuel=21.0),
          DemoScript(understand=(_understand(),),
                     replan=(_replan(("add_break", _ROUND_TRIP + "-CP03", 5)),
                             _replan(("change_break_duration", _ROUND_TRIP + "-CP03", 10))))),
    _case("not-in-gazetteer", "示範：行程描述中的地點不在清單內",
          _preset("從示範車站出發，經示範小鎮到示範山頂來回。"),
          DemoScript(understand=(_understand(via=[], unresolved_names=["示範小鎮"]),))),
    _case("snapshot-missing", "示範：沒有對應的路線快照",
          _preset(ROUND_TEXT),
          DemoScript(understand=(_understand(),)), snapshot_present=False),
    _case("evaluation-failed", "示範：評估在中途失敗",
          _preset(ROUND_TEXT),
          DemoScript(understand=(_understand(),)), DemoTools(rule3_raise_at="08:00")),
    _case("preparation-failed", "示範：路線目錄無法建立",
          _preset(ROUND_TEXT),
          DemoScript(understand=(_understand(),)), DemoTools(stations="broken")),
    _case("planner-unavailable", "示範：Planner 拒絕回覆",
          _preset(ROUND_TEXT),
          DemoScript(understand=(Failure("refusal"),))),
    _case("refuel-unsupported", "示範：行程描述指定了加油的地點",
          _preset("從示範車站出發，經示範山莊到示範山頂來回，" + _REFUEL_QUOTE + "。"),
          DemoScript(understand=(_understand(refuel_requests=[_REFUEL_QUOTE]),))),
    _case("break-blocked", "示範：休息無法排入（方向題不回答）",
          _preset(BREAK_TEXT),
          DemoScript(understand=(_BREAK_REPLY,))),
    _case("form-blocked", "示範：行程描述含門牌的寫法",
          _preset("從示範路 12 號出發，經示範山莊到示範山頂來回。"),
          DemoScript()),
    _case("target-gpx", "示範：目標路線 GPX 的來回行程",
          _preset("", trip_type="round_trip"),
          DemoScript(understand=(_understand(trip_type=None, origin=None, destination=None, via=[]),),
                     explain=(_explain("計畫狀態：CONDITIONAL。"),)),
          target_gpx="out_and_back"),
    _case("coverage-zero", "示範：配速資料沒有涵蓋這條路線",
          _preset(_ZERO_TEXT),
          DemoScript(understand=(_understand(),), explain=(_explain("計畫狀態：CONDITIONAL。"),)),
          DemoTools(pace="far")),
    _case("default-margin", "示範：配速表使用預設的安全餘裕",
          _preset(ROUND_TEXT),
          DemoScript(understand=(_understand(),), explain=(_explain("計畫狀態：CONDITIONAL。"),)),
          DemoTools(pace="default")),
)


def case_by_id(case_id: str | None) -> DemoCase:
    """The case with this `case_id`; None is the first case. An unknown code is a ValueError."""
    if case_id is None:
        return CASES[0]
    for case in CASES:
        if case.case_id == case_id:
            return case
    error = ValueError("unknown demo case")
    raise error
