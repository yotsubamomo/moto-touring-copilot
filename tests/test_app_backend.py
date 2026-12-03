"""APP-1 (SPEC-APP v1 section 6.1): the backend seam `app/mtc_app/backend.py` (BE-1 to BE-5) and the
demo backend `app/mtc_demo/` (DM-1 to DM-6).

Every demo case goes through the real backend: `moto_copilot.planner.run.start_plan` (and
`continue_plan` after the questions) with `LlmPlanner(DemoTransport(...))`, the synthetic resolver
over `routing.get_route` in Snapshot Mode (synthetic snapshots in the DM-2 temporary directory) or
synthetic target GPX bytes, the synthetic pace tables built with `pace.build_pace_table`, and the
synthetic tool inputs of DM-3.

Everything is synthetic (E-3): positions are made by formula next to 0 deg N, 0 deg E; every name
starts with 「示範」. No test opens a network connection and no `anthropic.Anthropic` is made (E-4);
no `SpendAuthorization` is made and no API is called. The scripted Planner replies only show what
the program does with these replies; the results are not the language model's behaviour, not a
real run (AB-1, AB-9) and not an experiment result (E1 Lite, E2).
"""
from __future__ import annotations

import ast
import builtins
import copy
import io
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
from datetime import date, datetime, time
from pathlib import Path

import pytest

from app_support import APP_DIR, PLUS8, ROOT, SRC_DIR, NetworkUsed, no_network_no_llm, preset_form
from moto_copilot import plan
from moto_copilot.pace import build_pace_table
from moto_copilot.plan import texts
from moto_copilot.planner import run as RUN
from moto_copilot.planner.llm import prompts
from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem
from moto_copilot.planner.llm.transport import TransportFailure
from moto_copilot.planner.types import Rule3Context
from moto_copilot.routing import decode_polyline6

import mtc_app.backend as BE
import mtc_demo.backend as DB
from mtc_app.backend import (
    COMPONENT_CODES,
    COMPONENTS,
    CategoryCoverage,
    FormExtras,
    ProductBackend,
    ProfileSummary,
    profile_summary_from,
)
from mtc_demo import cases as C
from mtc_demo import fixtures as F
from mtc_demo.backend import DemoBackend
from mtc_demo.scripted import DemoScript, DemoTransport, Failure

assert no_network_no_llm  # the fixture is used by `guard` below

NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
SECRET = "SECRET-APP1-24.1234, 120.5678 C:\\rider\\ride.gpx"
MTC_APP_DIR = APP_DIR / "mtc_app"
MTC_DEMO_DIR = APP_DIR / "mtc_demo"
NEW_APP_FILES = sorted(MTC_APP_DIR.glob("*.py")) + sorted(MTC_DEMO_DIR.glob("*.py"))
RECORD = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-app.md"


@pytest.fixture(autouse=True)
def guard(no_network_no_llm):
    """E-4 for every test of this module (the fixture of tests/app_support.py)."""
    yield


def test_e4_the_network_guard_is_in_effect():
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(NetworkUsed):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()


def test_e4_the_anthropic_client_counter_is_in_effect(no_network_no_llm):
    import anthropic
    anthropic.Anthropic()
    assert no_network_no_llm == [1]
    no_network_no_llm.clear()


def no_chain(error: BaseException) -> None:
    assert error.__cause__ is None and error.__context__ is None


# ================================================================ counting transports (DM-5)

class CountingTransport(DemoTransport):
    """The demo transport with the LM-6 checks counted inside it (AC(4)): for every text it is
    given, whether it passes `planner.llm.privacy`. It keeps counts only, never the text."""

    __slots__ = ("passed", "failed")
    made: list = []

    def __init__(self, script):
        super().__init__(script)
        self.passed = 0
        self.failed = 0
        CountingTransport.made.append(self)

    def send(self, system, user_text):
        ok = type(user_text) is str and not serialized_problem(user_text) \
            and not outgoing_problem(json.loads(user_text))
        if ok:
            self.passed += 1
        else:
            self.failed += 1
        return super().send(system, user_text)

    def total(self) -> int:
        return sum(self.calls.values())


@pytest.fixture
def counting(monkeypatch):
    CountingTransport.made = []
    monkeypatch.setattr(DB, "DemoTransport", CountingTransport)
    yield CountingTransport.made
    for transport in CountingTransport.made:
        assert transport.failed == 0, "a text given to the transport did not pass LM-6"
        assert transport.passed == transport.total()
        calls = transport.calls
        assert transport.total() <= 4                                      # RN-3
        assert calls["understand"] <= 1 and calls["replan"] <= 2 and calls["explain"] <= 1
        assert calls["unknown"] == 0


# ================================================================ running a case

def form_of(backend: DemoBackend):
    return preset_form(backend.case.preset, backend.form_extras())


def plan_case(case_id: str, answers=None):
    """start_plan (and continue_plan after the questions) of one case; returns (first, final)."""
    backend = DemoBackend(case_id, clock=lambda: NOW)
    ctx = backend.new_context(request_id="REQ-APP1-" + str(len(case_id)), now=backend.now())
    first = RUN.start_plan(form_of(backend), ctx)
    final = first
    if isinstance(first, RUN.Clarification):
        assert answers is not None, "a case with questions needs answers"
        final = RUN.continue_plan(first.pending, answers, ctx)
    return first, final


def recommended(result: dict) -> dict:
    found = [c for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"]]
    assert len(found) == 1
    return found[0]


def strings_of(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings_of(k)
            yield from strings_of(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings_of(v)


def _coordinate_texts() -> frozenset[str]:
    values = [v for p in F.OUT[::25] + F.BACK[::10] + F.GPX_BACK[::25] for v in p]
    values += [v for d in F.DEFINITIONS.values() for v in d.values()]
    values += [s[k] for s in F.station_inputs("normal").stations for k in ("lat", "lon")]
    return frozenset(f"{v:.6f}" for v in values if abs(v) >= 1e-4)


COORDINATE_TEXTS = _coordinate_texts()


def assert_no_location(value) -> None:
    """H-2: no coordinate, GPX name or path anywhere in a result."""
    every = list(strings_of(value))
    for s in every:
        assert not plan.has_coordinate_pair(s)
        assert not plan.has_gpx_name(s) and not plan.starts_like_path(s)
    for written in COORDINATE_TEXTS:
        assert not any(written in s for s in every)


# ================================================================ AC(1): BE-2, BE-3

BE3_RECORD = ("`planner`「Planner（語言模型）的使用授權」；`vocabulary`「公路與地標詞彙表」；"
              "`profile`「Rider Profile 設定檔」；`pace`「個人配速表」；`resolver`「路線的解析」；"
              "`sources`「暮光終、加油站與路況的資料來源」；`rule3`「規則 3（降雨機率）的判定」")


def test_ac1_be3_the_codes_and_names_are_the_record_word_for_word():
    record = RECORD.read_text(encoding="utf-8")
    assert BE3_RECORD in record
    assert "；".join(f"`{code}`「{name}」" for code, name in COMPONENTS) == BE3_RECORD
    assert COMPONENT_CODES == ("planner", "vocabulary", "profile", "pace", "resolver", "sources", "rule3")


class _Counting:
    def __init__(self):
        self.env, self.files = 0, 0


@pytest.fixture
def io_counter(monkeypatch):
    """Counts every read of the environment and every file opened (any mode)."""
    counter = _Counting()
    real_environ = os.environ

    class CountingEnviron(dict):
        def __getitem__(self, key):
            counter.env += 1
            return real_environ[key]

        def get(self, key, default=None):
            counter.env += 1
            return real_environ.get(key, default)

        def __contains__(self, key):
            counter.env += 1
            return key in real_environ

    def getenv(key, default=None):
        counter.env += 1
        return real_environ.get(key, default)

    real_open, real_os_open = builtins.open, os.open

    def counted_open(*args, **kwargs):
        counter.files += 1
        return real_open(*args, **kwargs)

    def counted_os_open(*args, **kwargs):
        counter.files += 1
        return real_os_open(*args, **kwargs)

    monkeypatch.setattr(os, "environ", CountingEnviron())
    monkeypatch.setattr(os, "getenv", getenv)
    monkeypatch.setattr(builtins, "open", counted_open)
    monkeypatch.setattr(io, "open", counted_open)
    monkeypatch.setattr(os, "open", counted_os_open)
    for name in ("read_text", "read_bytes", "open", "write_text", "write_bytes"):
        real = getattr(Path, name)

        def wrapped(self, *args, _real=real, **kwargs):
            counter.files += 1
            return _real(self, *args, **kwargs)
        monkeypatch.setattr(Path, name, wrapped)
    yield counter


def test_ac1_be2_the_product_backend_lists_every_component_and_makes_nothing(io_counter):
    backend = ProductBackend()
    assert backend.mode == "product"
    assert backend.readiness() == COMPONENT_CODES
    assert backend.profile_summary() is None
    assert backend.vocabulary_names() is None
    assert backend.margin_basis() is None
    extras = backend.form_extras()
    assert type(extras) is FormExtras
    assert extras.target_gpx_ref is None and extras.target_gpx_label is None
    with pytest.raises(RuntimeError) as caught:
        backend.new_context(request_id="REQ-1", now=NOW)
    assert str(caught.value) == BE.NOT_READY_ERROR
    no_chain(caught.value)
    assert type(backend.now()) is datetime and backend.now().utcoffset().total_seconds() == 8 * 3600
    assert repr(backend) == "ProductBackend()"
    assert io_counter.env == 0 and io_counter.files == 0


def test_ac1_the_io_counter_counts_what_it_must(io_counter):
    os.environ.get("PATH")
    os.getenv("PATH")
    assert io_counter.env == 2
    (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert io_counter.files >= 1


def test_ac1_new_context_of_the_product_backend_is_refused_also_inside_a_handler():
    try:
        raise KeyError(SECRET)
    except KeyError:
        with pytest.raises(RuntimeError) as caught:
            ProductBackend().new_context(request_id="REQ-1", now=NOW)
    no_chain(caught.value)
    assert SECRET not in str(caught.value)


def test_ac1_the_product_backend_is_an_app_backend_and_has_no_demo_controls():
    for name in ("readiness", "profile_summary", "vocabulary_names", "margin_basis", "new_context",
                 "form_extras", "now"):
        assert callable(getattr(ProductBackend(), name))
        assert callable(getattr(DemoBackend(), name))
    assert not hasattr(ProductBackend(), "cases")


# ================================================================ BE-5

@pytest.mark.parametrize("ref, label", [("a" * 63, None), ("A" * 64, None), ("g" * 64, None),
                                        (b"a" * 64, None), (None, ""), (None, 3), (SECRET, None)])
def test_be5_form_extras_refuses_a_bad_value_without_echoing_it(ref, label):
    with pytest.raises(ValueError) as caught:
        FormExtras(ref, label)
    no_chain(caught.value)
    assert SECRET not in str(caught.value) and "aaa" not in str(caught.value)


def test_be5_form_extras_keeps_a_good_value_and_its_repr_shows_none_of_it():
    extras = FormExtras("0" * 64, "示範目標路線（合成）")
    assert extras.target_gpx_ref == "0" * 64
    assert "000" not in repr(extras) and "示範" not in repr(extras)


# ================================================================ AC(2): BE-4

def _rows(spec):
    """Synthetic derived rows: spec = {trip_id: [curvature, ...]}, 1 km per segment."""
    rows = []
    for t, (trip_id, curvatures) in enumerate(spec.items()):
        for i, c in enumerate(curvatures):
            rows.append({"trip_id": trip_id, "seg_index": i, "trip_role": "pace", "route_id": None,
                         "length_m": 1000.0 + 10 * i, "moving_time_s": 60.0 + i + t,
                         "stopped_time_s": 0.0, "short_stop_time_s": 0.0,
                         "curvature_deg_per_km": float(c), "seg_category": "C1", "quality": "ok",
                         "category_scheme": "curv-spike0-80-250", "ingest_version": "ingest-b1-1"})
    return rows


# Hand-worked: curvatures sorted are 10 10 20 | 300 310 320 | 700 710 720 (n = 9); c1_max is
# round(300 / 5) * 5 = 300 and c2_max is round(700 / 5) * 5 = 700. C1 (< 300): 10, 10, 20 -> 3
# segments from T901 and T902 (2 trips); C2 (< 700): 300, 310, 320 -> 3 segments from T901, T902
# and T903 (3 trips); C3: 700, 710, 720 -> 3 segments from T902 and T903 (2 trips). Lengths:
# T901 1000 + 1010 + 1020, T902 1000 + 1010 + 1020 + 1030, T903 1000 + 1010 -> 9100 m = 9.1 km.
SPEC = {"T901": [10, 20, 300], "T902": [10, 310, 700, 710], "T903": [320, 720]}
# One more row of a trip that is not in the pace table (it must not count) and one row that is not
# eligible (quality not ok).
EXTRA = [dict(_rows({"T950": [10]})[0], trip_role="pace"),
         dict(_rows({"T901": [10]})[0], seg_index=9, quality="gap")]


def _table(rows, trip_ids, min_segments=3):
    return build_pace_table(rows, trip_ids, pace_version="user-77", min_segments=min_segments,
                            built_at=datetime(2026, 11, 20, 9, 0, tzinfo=PLUS8))


def test_ac2_be4_the_counts_are_the_hand_worked_ones():
    rows = _rows(SPEC)
    header, categories = _table(rows + EXTRA[1:], ["T901", "T902", "T903"])
    assert header["category_scheme"] == "curv-tercile-300-700"
    summary = profile_summary_from(header, categories, rows + EXTRA[1:])
    assert type(summary) is ProfileSummary
    assert (summary.pace_version, summary.n_trips, summary.n_segments, summary.min_segments) == \
        ("user-77", 3, 9, 3)
    assert summary.total_km == pytest.approx(9.1)
    assert summary.categories == (CategoryCoverage("C1", 3, 2, True), CategoryCoverage("C2", 3, 3, True),
                                  CategoryCoverage("C3", 3, 2, True))


def test_ac2_be4_sufficient_is_n_segments_at_least_min_segments():
    rows = _rows(SPEC)
    header, categories = _table(rows, ["T901", "T902", "T903"], min_segments=4)
    summary = profile_summary_from(header, categories, rows)
    assert [c.sufficient for c in summary.categories] == [False, False, False]
    header, categories = _table(rows, ["T901", "T902", "T903"], min_segments=3)
    assert [c.sufficient for c in profile_summary_from(header, categories, rows).categories] == [True] * 3


def test_ac2_be4_only_the_pace_trips_rows_count():
    rows = _rows(SPEC)
    header, categories = _table(rows, ["T901", "T902", "T903"])
    with_other = rows + [dict(_rows({"T950": [10]})[0])]
    summary = profile_summary_from(header, categories, with_other)
    assert summary.total_km == pytest.approx(9.1) and summary.categories[0].n_trips == 2


@pytest.mark.parametrize("change", ["one row less", "one row more", "n_segments changed"])
def test_ac2_be4_timed_segments_that_differ_from_n_segments_are_refused(change):
    rows = _rows(SPEC)
    header, categories = _table(rows, ["T901", "T902", "T903"])
    categories = copy.deepcopy(categories)
    if change == "one row less":
        rows = rows[1:]
    elif change == "one row more":
        rows = rows + [dict(rows[0], seg_index=8)]
    else:
        categories[1]["n_segments"] += 1
    with pytest.raises(ValueError) as caught:
        profile_summary_from(header, categories, rows)
    assert str(caught.value) == "the timed segments of a category differ from the pace table's n_segments"
    no_chain(caught.value)


def test_ac2_be4_without_rows_total_km_and_the_trips_are_none():
    rows = _rows(SPEC)
    header, categories = _table(rows, ["T901", "T902", "T903"])
    summary = profile_summary_from(header, categories, None)
    assert summary.total_km is None
    assert [c.n_trips for c in summary.categories] == [None, None, None]
    assert [c.n_segments for c in summary.categories] == [3, 3, 3] and summary.n_segments == 9


def test_ac2_be4_the_repr_has_no_trip_code():
    rows = _rows(SPEC)
    header, categories = _table(rows, ["T901", "T902", "T903"])
    summary = profile_summary_from(header, categories, rows)
    shown = repr(summary) + "".join(repr(c) for c in summary.categories)
    assert "T90" not in shown and "user-77" not in shown
    assert not hasattr(summary, "trip_ids") and not hasattr(summary, "__dict__")


def _header_with(**changes):
    rows = _rows(SPEC)
    header, categories = _table(rows, ["T901", "T902", "T903"])
    header = dict(header, **changes)
    return header, categories, rows


@pytest.mark.parametrize("changes", [
    {"pace_version": SECRET[:0]}, {"pace_version": 5}, {"n_trips": -1}, {"n_trips": True},
    {"trip_ids": ["T901", "T902"]}, {"trip_ids": ["T901", "T901", "T902"]}, {"trip_ids": "T901"},
    {"min_segments": 0}, {"category_scheme": "curv-spike0-80-250"}, {"category_scheme": SECRET},
])
def test_ac2_be4_a_bad_header_is_refused_with_a_fixed_message(changes):
    header, categories, rows = _header_with(**changes)
    with pytest.raises((TypeError, ValueError)) as caught:
        profile_summary_from(header, categories, rows)
    no_chain(caught.value)
    assert "SECRET" not in str(caught.value) and "T90" not in str(caught.value)


@pytest.mark.parametrize("bad", ["not a list", "missing C3", "C1 twice", "a count that is a str",
                                 "an unknown category"])
def test_ac2_be4_bad_categories_are_refused(bad):
    header, categories, rows = _header_with()
    categories = copy.deepcopy(categories)
    if bad == "not a list":
        categories = SECRET
    elif bad == "missing C3":
        categories = categories[:2]
    elif bad == "C1 twice":
        categories[2]["seg_category"] = "C1"
    elif bad == "a count that is a str":
        categories[0]["n_segments"] = SECRET
    else:
        categories[0]["seg_category"] = SECRET
    with pytest.raises((TypeError, ValueError)) as caught:
        profile_summary_from(header, categories, rows)
    no_chain(caught.value)
    assert "SECRET" not in str(caught.value)


@pytest.mark.parametrize("bad", ["not a list", "a row that is not a mapping", "a row without curvature",
                                 "a negative length"])
def test_ac2_be4_rows_that_pace_timed_rows_refuses_are_refused_without_their_values(bad):
    header, categories, rows = _header_with()
    if bad == "not a list":
        rows = SECRET
    elif bad == "a row that is not a mapping":
        rows = rows + [SECRET]
    elif bad == "a row without curvature":
        rows = [dict(rows[0], curvature_deg_per_km=None, trip_id="T901")] + rows[1:]
    else:
        rows = [dict(rows[0], length_m=-1.0)] + rows[1:]
    with pytest.raises((TypeError, ValueError)) as caught:
        profile_summary_from(header, categories, rows)
    no_chain(caught.value)
    assert "SECRET" not in str(caught.value) and "T901" not in str(caught.value)


def test_ac2_be4_the_rows_are_classified_by_the_pace_tables_scheme_not_their_own_field():
    """`seg_category` of a derived row only selects it (pace.timed_rows); the category is the one
    of the pace table's thresholds (here every row says C1)."""
    rows = _rows(SPEC)
    assert {r["seg_category"] for r in rows} == {"C1"}
    header, categories = _table(rows, ["T901", "T902", "T903"])
    assert [c.n_segments for c in profile_summary_from(header, categories, rows).categories] == [3, 3, 3]


def test_ac2_the_demo_summaries_have_rows_and_one_of_them_a_category_without_enough_segments():
    full = DemoBackend("feasible-attached").profile_summary()
    assert (full.n_trips, full.n_segments, full.total_km) == (9, 54, 54.0)
    assert all(c.sufficient and c.n_trips == 9 for c in full.categories)
    thin = DemoBackend("default-margin").profile_summary()
    assert (thin.n_trips, thin.n_segments, thin.total_km, thin.min_segments) == (3, 18, 18.0, 2)
    assert [(c.category, c.n_segments, c.n_trips, c.sufficient) for c in thin.categories] == \
        [("C1", 6, 3, True), ("C2", 11, 3, True), ("C3", 1, 1, False)]


# ================================================================ AC(3): DM-4, the 17 items

ROUND_SEVERAL = {0: "示範車站", 1: "來回", 2: "示範山莊", 3: "去程"}

# item -> (case, answers, outcome type, result_kind, plan status, planner_text_status, stop reasons)
ITEMS = {
    1: ("feasible-attached", None, RUN.PlanOutcome, "plan", "FEASIBLE", "attached", ["found"]),
    2: ("conditional-rejected", None, RUN.PlanOutcome, "plan", "CONDITIONAL", "rejected", ["found"]),
    3: ("round-trip-break-direction", {0: "回程"}, RUN.PlanOutcome, "plan", "CONDITIONAL", "attached",
        [None, "found"]),
    4: ("one-round-several-questions", ROUND_SEVERAL, RUN.PlanOutcome, "plan", "CONDITIONAL", "attached",
        ["found"]),
    5: ("replan-found", None, RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", [None, "found"]),
    6: ("replan-infeasible", None, RUN.PlanOutcome, "infeasible", None, None, [None, None, "max_replans"]),
    7: ("not-in-gazetteer", None, RUN.PlanOutcome, "route_error", None, None, []),
    8: ("snapshot-missing", None, RUN.PlanOutcome, "route_error", None, None, []),
    9: ("evaluation-failed", None, RUN.PlanOutcome, "evaluation_failed", None, None, [None]),
    10: ("preparation-failed", None, RUN.PreparationFailed, None, None, None, None),
    11: ("planner-unavailable", None, RUN.PlannerUnavailable, None, None, None, None),
    12: ("refuel-unsupported", None, RUN.RefuelUnsupported, None, None, None, None),
    13: ("break-blocked", {}, RUN.BreakBlocked, None, None, None, None),
    14: ("form-blocked", None, RUN.FormBlocked, None, None, None, None),
    15: ("target-gpx", None, RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", ["found"]),
    16: ("coverage-zero", None, RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", ["found"]),
    17: ("default-margin", None, RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", ["found"]),
}
QUESTION_CASES = {"round-trip-break-direction", "one-round-several-questions", "break-blocked"}


def test_ac3_the_items_cover_the_17_of_dm4_and_every_case():
    assert sorted(ITEMS) == list(range(1, 18))
    assert {v[0] for v in ITEMS.values()} == {c.case_id for c in C.CASES}
    assert len({c.case_id for c in C.CASES}) == len(C.CASES)


@pytest.mark.parametrize("item", sorted(ITEMS))
def test_ac3_dm4_every_item_comes_from_the_real_backend(item, counting):
    case_id, answers, kind, result_kind, status, text_status, stops = ITEMS[item]
    first, final = plan_case(case_id, answers)
    assert len(counting) == 1                                          # one plan, one transport
    if case_id in QUESTION_CASES:
        assert isinstance(first, RUN.Clarification)
        assert plan.validate_plan_response(first.request) == []
        assert_no_location(first.request)
    else:
        assert not isinstance(first, RUN.Clarification)
    assert isinstance(final, kind)
    assert sum(isinstance(final, t) for t in RUN.OUTCOME_TYPES) == 1
    if kind is not RUN.PlanOutcome:
        return
    result = final.result
    assert plan.validate_plan_response(result) == []
    assert_no_location(result)
    assert result["result_kind"] == result_kind
    assert [r["stop_reason"] for r in result["replan_rounds"]] == stops
    if status is None:
        assert result["recommended_plan_id"] is None and result["explanation"] is None
    else:
        assert recommended(result)["plan_status"] == status
        assert result["explanation"]["planner_text_status"] == text_status


def test_ac3_item1_feasible_every_rule_passes_and_the_origin_is_the_start_anchor(counting):
    _, final = plan_case("feasible-attached")
    result = final.result
    rec = recommended(result)
    assert [(r["rule_id"], r["result"]) for r in rec["rule_results"]] == [(1, "PASS"), (2, "PASS"),
                                                                          (3, "PASS"), (4, "PASS")]
    assert result["adopted_conditions"]["route_request"]["origin"]["kind"] == "start_anchor"
    assert result["explanation"]["planner_text"] == "計畫狀態：FEASIBLE。"
    assert result["route"]["ridden_share_pct"] > 0


def test_concern_rs6_the_backend_keeps_the_planner_text_out_of_explanation_text(counting):
    """Evidence for the worklog concern on RS-6: in the phase-accepted backend (AS-4, SPEC-001 4.10
    `planner_text`: 「顯示在 `text` 之後」), `explanation.text` is the template only and the attached
    `planner_text` is not part of it, so `text` does not end with `planner_text` (the template here
    ends with the road names)."""
    _, final = plan_case("feasible-attached")
    explanation = final.result["explanation"]
    assert explanation["planner_text_status"] == "attached"
    assert not explanation["text"].endswith(explanation["planner_text"])
    assert explanation["text"].endswith("主要道路：示範公路一號、示範公路二號。")


def test_ac3_item2_rule4_is_unknown_without_a_road_source_and_the_planner_text_is_not_shown(counting):
    _, final = plan_case("conditional-rejected")
    result = final.result
    rules = {r["rule_id"]: r for r in recommended(result)["rule_results"]}
    assert rules[4]["result"] == "UNKNOWN" and rules[4]["reason_code"] == "R4_NO_SOURCE"
    assert result["explanation"]["planner_text"] is None
    assert "23:59" not in json.dumps(result["explanation"], ensure_ascii=False)
    assert result["adopted_conditions"]["route_request"]["trip_type"] == "one_way"


def test_ac3_item3_the_direction_question_and_the_same_station_on_both_legs(counting):
    first, final = plan_case("round-trip-break-direction", {0: "回程"})
    assert first.request["questions"] == [{
        "topic": "other", "options": ["去程", "回程", "不安排這段休息"],
        "text": texts.TX_BREAK_DIRECTION_QUESTION.format(source_text=C.BREAK_QUOTE)}]
    result = final.result
    rec = recommended(result)
    turnaround = result["route"]["turnaround_checkpoint_id"]
    stations = [c for c in rec["fuel_plan"]["checkpoints"] if c["kind"] == "fuel_station"]
    assert [c["refuel_planned"] for c in stations] == [True, True]
    assert stations[0]["checkpoint_id"] < turnaround < stations[1]["checkpoint_id"]   # outbound, return
    summary = result["replan_rounds"][1]["change_summary"]
    assert summary == "在示範加油站甲加油。在示範加油站甲加油。"                      # the same station
    rider = [b for b in result["adopted_conditions"]["breaks"] if b["purpose"] == "rest"]
    assert len(rider) == 1 and rider[0]["origin"] == "clarification" and rider[0]["duration_s"] == 1200
    assert rider[0]["after_checkpoint_id"] > turnaround                               # 回程


def test_ac3_item4_one_round_with_start_trip_type_place_and_the_conditional_direction(counting):
    first, final = plan_case("one-round-several-questions", ROUND_SEVERAL)
    questions = first.request["questions"]
    assert [q["topic"] for q in questions] == ["start_point", "trip_type", "other", "other"]
    assert questions[0]["options"] == ["示範出發點", "示範車站", "示範山莊", "示範山頂"]
    assert questions[1]["options"] == ["單向", "來回"]
    assert questions[2]["options"] == ["示範山莊", "不安排這段休息"]
    assert questions[3]["text"] == texts.TX_Q_DIR_PLACE.format(source_text="在示範湖畔休息 15 分鐘")
    assert questions[3]["options"] == ["去程", "回程", "不安排這段休息"]
    result = final.result
    assert result["adopted_conditions"]["route_request"]["trip_type"] == "round_trip"
    rider = [b for b in result["adopted_conditions"]["breaks"] if b["purpose"] == "rest"]
    assert len(rider) == 1 and rider[0]["after_checkpoint_id"] < result["route"]["turnaround_checkpoint_id"]


def test_ac3_item4_the_direction_question_may_stay_unanswered_when_the_place_is_not_a_waypoint(counting):
    _, final = plan_case("one-round-several-questions",
                         {0: "示範車站", 1: "來回", 2: "不安排這段休息"})
    assert isinstance(final, RUN.PlanOutcome) and final.result_kind == "plan"
    breaks = final.result["adopted_conditions"]["breaks"]
    assert [b for b in breaks if b["origin"] == "clarification"] == []     # only the Profile's default
    assert {b["origin"] for b in breaks} <= {"rider_profile"}


def test_ac3_items5_and_6_the_replanning(counting):
    _, found = plan_case("replan-found")
    rounds = found.result["replan_rounds"]
    assert [r["best_status"] for r in rounds] == ["INFEASIBLE", "CONDITIONAL"]
    assert counting[-1].calls["replan"] == 1
    _, infeasible = plan_case("replan-infeasible")
    report = infeasible.result["infeasibility_report"]
    assert report["representative"] is not None and report["alternatives"]
    assert counting[-1].calls == {"understand": 1, "replan": 2, "explain": 0, "unknown": 0}


def test_ac3_items7_to_9_route_errors_and_the_evaluation_failure(counting):
    _, gazetteer = plan_case("not-in-gazetteer")
    assert gazetteer.result["route_error"]["code"] == "not_in_gazetteer"
    assert gazetteer.result["route_error"]["unresolved"] == ["示範小鎮"]
    _, missing = plan_case("snapshot-missing")
    assert missing.result["route_error"]["code"] == "snapshot_missing"
    _, failed = plan_case("evaluation-failed")
    evaluation = failed.result["evaluation"]
    assert evaluation["completed"] is False and evaluation["candidates_evaluated"] == 8
    assert "08:00" in evaluation["failure"]


def test_ac3_items10_to_14_the_outcomes_that_are_not_a_plan(counting):
    assert plan_case("preparation-failed")[1].message == texts.TX_EVALUATION_FAILED
    assert plan_case("planner-unavailable")[1].message == texts.TX_PLANNER_UNAVAILABLE
    refuel = plan_case("refuel-unsupported")[1]
    assert refuel.messages == (texts.TX_REFUEL_UNSUPPORTED.format(source_text="在示範加油站乙加油"),)
    blocked = plan_case("break-blocked", {})[1]
    assert blocked.messages == (texts.TX_BREAK_UNPLACEABLE.format(source_text=C.BREAK_QUOTE),)
    form_blocked = plan_case("form-blocked")[1]
    assert form_blocked.codes == ("free_text_blocked",)
    assert counting[-1].total() == 0                                        # S26: no Planner call


def test_ac3_items15_to_17(counting):
    _, gpx = plan_case("target-gpx")
    route = gpx.result["route"]
    assert route["route_source"] == "target_gpx" and route["trip_type"] == "round_trip"
    assert gpx.result["adopted_conditions"]["route_request"]["target_gpx_ref"] == \
        DemoBackend("target-gpx").form_extras().target_gpx_ref
    _, zero = plan_case("coverage-zero")
    assert zero.result["route"]["ridden_share_pct"] == 0
    assert DemoBackend("default-margin").margin_basis() == "default"
    assert {DemoBackend(c.case_id).margin_basis() for c in C.CASES if c.case_id != "default-margin"} == \
        {"loo_rule"}


# ================================================================ AC(4): DM-5

def test_ac4_dm5_the_transport_tells_the_steps_and_gives_the_replies_in_order():
    script = DemoScript(understand=("u1",), replan=("r1", Failure("refusal"), "r3"), explain=())
    transport = DemoTransport(script)
    assert transport.send(prompts.REPLAN_SYSTEM, "{}") == "r1"
    assert transport.send(prompts.REPLAN_SYSTEM, "{}") == TransportFailure("refusal")
    assert transport.send(prompts.UNDERSTAND_SYSTEM, "{}") == "u1"
    assert transport.send(prompts.UNDERSTAND_SYSTEM, "{}") == TransportFailure("api_error")  # used up
    assert transport.send(prompts.EXPLAIN_SYSTEM, "{}") == TransportFailure("api_error")
    assert transport.send("another system", "{}") == TransportFailure("api_error")          # unknown
    assert transport.send(None, "{}") == TransportFailure("api_error")
    assert transport.send(prompts.REPLAN_SYSTEM, "{}") == "r3"
    assert transport.calls == {"understand": 2, "replan": 3, "explain": 1, "unknown": 2}


def test_ac4_dm5_the_transport_keeps_no_user_text():
    transport = DemoTransport(DemoScript(understand=("u",)))
    transport.send(prompts.UNDERSTAND_SYSTEM, SECRET)
    kept = [getattr(transport, name) for name in DemoTransport.__slots__]
    assert SECRET not in repr(kept) and SECRET not in repr(transport)
    assert not hasattr(transport, "__dict__")


def test_ac4_dm5_a_used_up_script_is_api_error_and_the_planner_is_unavailable(counting):
    backend = DemoBackend("feasible-attached", clock=lambda: NOW)
    ctx = backend.new_context(request_id="REQ-APP1-EMPTY", now=NOW)
    ctx_empty = RUN.PlanContext(**{**{f: getattr(ctx, f) for f in (
        "profile", "vocabulary", "resolve_route", "pace", "dusk", "stations", "road_events", "rule3",
        "request_id", "now")}, "planner": DB.LlmPlanner(CountingTransport(DemoScript()))})
    outcome = RUN.start_plan(form_of(backend), ctx_empty)
    assert isinstance(outcome, RUN.PlannerUnavailable)
    assert counting[-1].calls["understand"] == 1


@pytest.mark.parametrize("bad", [("u", 3), [b"u"], "u", (("u",),), (TransportFailure("refusal"),), None])
def test_ac4_dm5_a_script_holds_texts_and_failures_only(bad):
    with pytest.raises(TypeError):
        DemoScript(understand=bad)
    assert DemoScript(understand=("u", Failure("refusal"))).understand == ("u", Failure("refusal"))


def test_ac4_dm5_a_failure_reason_must_be_a_transport_reason():
    with pytest.raises(ValueError):
        Failure("not-a-reason")
    assert Failure("budget").reason == "budget"


def test_ac4_dm5_every_plan_of_every_case_sends_lm6_clean_texts_and_at_most_4_calls(counting):
    for item in sorted(ITEMS):
        case_id, answers = ITEMS[item][:2]
        plan_case(case_id, answers)
    assert len(counting) == len(ITEMS)
    assert sum(t.total() for t in counting) > len(ITEMS)
    # the checks themselves are in the `counting` fixture (LM-6, RN-3); here they must catch a leak
    leak = CountingTransport(DemoScript(explain=("x",)))
    leak.send(prompts.EXPLAIN_SYSTEM, json.dumps({"text": "24.1234, 120.5678"}))
    assert leak.failed == 1
    counting.remove(leak)


def test_ac4_dm5_the_demo_planner_is_a_new_llm_planner_over_a_new_transport_each_time():
    backend = DemoBackend("replan-found")
    a = backend.new_context(request_id="REQ-A", now=NOW)
    b = backend.new_context(request_id="REQ-B", now=NOW)
    assert type(a.planner) is DB.LlmPlanner and a.planner is not b.planner
    assert a.planner._transport is not b.planner._transport
    assert a.pace is b.pace and a.profile is b.profile and a.vocabulary is b.vocabulary


# ================================================================ AC(5): DM-3

def _injected(ctx):
    return [ctx.dusk.evidence, ctx.stations.evidence, ctx.road_events.evidence, ctx.rule3.evidence]


def test_ac5_dm3_every_injected_evidence_is_simulated():
    seen = 0
    for case in C.CASES:
        ctx = DemoBackend(case.case_id).new_context(request_id="REQ-EV", now=NOW)
        for row in _injected(ctx):
            if row is None:
                continue
            seen += 1
            assert row["source_type"] == "simulated" and row["simulated"] is True
            assert plan.validate_evidence(row) == []
    assert seen >= 3 * len(C.CASES)


def test_ac5_dm3_the_injected_evidence_rows_of_the_results_are_simulated(counting):
    _, final = plan_case("feasible-attached")
    rows = {r["evidence_id"]: r for r in final.result["evidence"]}
    for evidence_id in ("EV-DUSK", "EV-STATION", "EV-ROAD", "EV-FORECAST"):
        assert rows[evidence_id]["source_type"] == "simulated" and rows[evidence_id]["simulated"] is True


def _rule3_context(departure="2026-11-22T08:00:00+08:00"):
    return Rule3Context(route={"route_id": "RS-0000000000"}, route_segments=(), checkpoints=(),
                        eta_header={"plan_id": "P0-20261122-0800", "departure_time": departure},
                        eta_segments=(), trip_type="round_trip", plan_date=date(2026, 11, 22))


@pytest.mark.parametrize("kind, result", [("pass", "PASS"), ("fail", "FAIL"), ("unknown", "UNKNOWN")])
def test_ac5_dm3_the_synthetic_rule3_gives_rule_results_that_pass_the_check(kind, result):
    out = F.demo_rule3(kind).evaluate(_rule3_context())
    assert plan.validate_rule_result(out) == []
    assert out["rule_id"] == 3 and out["result"] == result and out["evidence_ids"] == ["EV-FORECAST"]
    assert "示範用的合成規則 3" in out["reason"]
    assert (out["manual_check_guidance"] is None) == (result != "UNKNOWN")


def test_ac5_dm3_the_synthetic_rule3_raises_only_at_the_given_departure():
    rule3 = F.demo_rule3("pass", raise_at="08:00")
    with pytest.raises(F.DemoRule3Failure):
        rule3.evaluate(_rule3_context())
    assert rule3.evaluate(_rule3_context("2026-11-22T08:15:00+08:00"))["result"] == "PASS"
    with pytest.raises(ValueError):
        F.demo_rule3("maybe")


def test_h4_the_synthetic_rule3_is_only_in_mtc_demo():
    """H-4 3.4 item 1: the only code of `app/` that makes a RuleResult is the demo's synthetic rule
    3 in `mtc_demo/fixtures.py`; `mtc_app` makes none and names no reason code."""
    for path in NEW_APP_FILES:
        source = path.read_text(encoding="utf-8")
        makes = "reason_code_entry" in source or re.search(r'"R[1-5]_[A-Z_]+"', source)
        assert bool(makes) == (path == MTC_DEMO_DIR / "fixtures.py"), path.name
    fixtures_doc = ast.get_docstring(ast.parse((MTC_DEMO_DIR / "fixtures.py").read_text(encoding="utf-8")))
    assert "NOT an implementation of rule 3" in fixtures_doc


# ================================================================ AC(6): DM-2

def test_ac6_dm2_the_snapshots_are_only_in_one_mtc_demo_temporary_directory(monkeypatch):
    made = []
    real_mkdtemp = tempfile.mkdtemp

    def recording_mkdtemp(*args, **kwargs):
        path = real_mkdtemp(*args, **kwargs)
        made.append((kwargs.get("prefix"), path))
        return path

    monkeypatch.setattr(F, "_STATE", {})
    monkeypatch.setattr(tempfile, "mkdtemp", recording_mkdtemp)
    written = []
    real_open = builtins.open

    def guarded_open(file, mode="r", *args, **kwargs):
        if any(flag in mode for flag in "wxa+"):
            written.append(Path(file).resolve())
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(io, "open", guarded_open)
    store = F.snapshot_store(True)
    empty = F.snapshot_store(False)
    assert F.snapshot_store(True) is store                              # once per process
    assert len(made) == 1 and made[0][0] == "mtc-demo-"
    root = Path(made[0][1]).resolve()
    assert root.name.startswith("mtc-demo-") and root.parent == Path(tempfile.gettempdir()).resolve()
    assert written and all(root in p.parents for p in written)
    assert Path(empty.directory).resolve().parent == root
    assert len(store.snapshot_ids()) == 3 and empty.snapshot_ids() == []
    assert not any(str(ROOT.resolve()) in str(p) for p in written)


def _status() -> str:
    out = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=all",
                          "--", "app", "tests"], capture_output=True, text=True, check=True)
    return "\n".join(line for line in out.stdout.splitlines() if "__pycache__" not in line)


def test_ac6_dm2_running_every_case_adds_no_file_to_the_repository(counting):
    before = _status()
    for item in sorted(ITEMS):
        plan_case(*ITEMS[item][:2])
    assert _status() == before


def test_ac6_dm2_the_temporary_directory_is_removed_at_exit():
    probe = tempfile.mkdtemp(prefix="mtc-demo-")
    (Path(probe) / "SN-0000000000.json").write_bytes(b"{}")
    F._remove_directory(probe)
    assert not Path(probe).exists()


# ================================================================ AC(7): DM-1

def _all_points():
    points = list(F.OUT) + list(F.BACK) + list(F.GPX_BACK)
    points += [(d["lat"], d["lon"]) for d in F.DEFINITIONS.values()]
    points += [(s["lat"], s["lon"]) for s in F.station_inputs("normal").stations]
    for kind in ("loo", "default", "far"):
        for track in F.pace_world(kind).inputs.tracks.values():
            points += [(p.lat, p.lon) for p in track]
    for snapshot in F.snapshot_store(True).snapshots():
        for leg in snapshot["legs"]:
            points += decode_polyline6(leg["shape"])
            points += [(loc["lat"], loc["lon"]) for loc in leg["request"]["locations"]]
    gpx = F.gpx_bytes("out_and_back").decode("utf-8")
    points += [(float(a), float(b)) for a, b in re.findall(r'lat="([^"]+)" lon="([^"]+)"', gpx)]
    return points


def test_ac7_dm1_every_coordinate_is_at_most_1_degree():
    points = _all_points()
    assert len(points) > 1000
    assert all(abs(lat) <= 1 and abs(lon) <= 1 for lat, lon in points)


def _place_names():
    names = [o.name for o in F.VOCABULARY.options] + [F.PROFILE.start_anchor.name]
    names += [s["name"] for s in F.station_inputs("normal").stations]
    names += list(F.ROAD_NAMES) + list(F.GPX_LABELS.values())
    for snapshot in F.snapshot_store(True).snapshots():
        for leg in snapshot["legs"]:
            names += leg["road_names"]
    return names


def test_ac7_dm1_every_place_name_starts_with_shifan():
    names = _place_names()
    assert len(names) >= 10
    assert all(type(n) is str and n.startswith("示範") for n in names)
    assert all(c.label.startswith("示範：") for c in C.CASES)


def test_ac7_dm1_every_name_in_every_result_that_is_a_place_starts_with_shifan(counting):
    _, final = plan_case("feasible-attached")
    result = final.result
    request = result["adopted_conditions"]["route_request"]
    places = [request["origin"], request["destination"]] + request["via"]
    assert all(p["name"].startswith("示範") for p in places)
    assert all(n.startswith("示範") for n in result["route"]["road_names"])


_DRIVE = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]")


def _module_strings(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
            yield node.value if isinstance(node.value, str) else node.value.decode("utf-8", "replace")


# CL-ING-7 (2) (decision-20261203-issue81-qda): DD-ING-13's TX-ING-NONE-SELECTED names the file type,
# not a path; only a string exactly equal to it is exempt from the `.gpx` assertion.
NONE_SELECTED_TEXT = "還沒有選取任何 .gpx 檔。"


def test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter():
    from mtc_app.texts import TX_ING_NONE_SELECTED

    assert NONE_SELECTED_TEXT == TX_ING_NONE_SELECTED
    every = [s for path in NEW_APP_FILES for s in _module_strings(path)]
    for case in C.CASES:
        every += [case.preset.free_text, case.label] + [
            s for s in case.script.understand + case.script.replan + case.script.explain if type(s) is str]
    assert len(every) > 100
    exempted = set()
    for s in every:
        if s == NONE_SELECTED_TEXT:
            exempted.add(s)
        else:
            assert ".gpx" not in s.lower(), s[:40]
        assert _DRIVE.search(s) is None, s[:40]
        assert not plan.starts_like_path(s), s[:40]
    assert len(exempted) <= 1


def test_ac7_dm1_the_checks_catch_what_they_must():
    assert _DRIVE.search(SECRET) and ".gpx" in SECRET.lower()
    assert plan.has_coordinate_pair("24.1234, 120.5678")


def test_ac7_dm1_the_pace_trips_are_made_by_formula_and_nothing_is_read_from_data():
    for kind in ("loo", "default", "far"):
        header = F.pace_world(kind).inputs.header
        assert header["trip_ids"] == [f"T9{k:02d}" for k in range(1, header["n_trips"] + 1)]
    for path in NEW_APP_FILES:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        modules = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        modules |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        assert not any(m.startswith(("tests", "test_", "app_support", "routing_synthetic", "experiments"))
                       for m in modules), path.name
        code_strings = [s for s in _module_strings(path) if not s.startswith(("\n", '"""')) and len(s) < 200]
        assert not any("data/" in s or "data\\" in s for s in code_strings), path.name


# ================================================================ DM-6

def test_dm6_the_demo_backend():
    backend = DemoBackend()
    assert backend.mode == "demo" and backend.readiness() == ()
    assert backend.case_id == C.CASES[0].case_id
    assert DemoBackend.cases() is C.CASES and backend.cases() is C.CASES
    assert backend.vocabulary_names() == ("示範車站", "示範山莊", "示範山頂")
    assert backend.form_extras() == FormExtras(None, None)
    gpx = DemoBackend("target-gpx").form_extras()
    assert re.fullmatch(r"[0-9a-f]{64}", gpx.target_gpx_ref) and gpx.target_gpx_label == "示範目標路線（合成）"
    assert DemoBackend(clock=lambda: NOW).now() == NOW
    default_now = DemoBackend().now()
    assert default_now.utcoffset().total_seconds() == 8 * 3600
    with pytest.raises(AttributeError):
        backend.x = 1
    with pytest.raises(AttributeError):
        backend._case = C.CASES[1]
    assert repr(backend) == f"DemoBackend(case_id={C.CASES[0].case_id!r})"


@pytest.mark.parametrize("bad", [SECRET, "", 3, b"feasible-attached"])
def test_dm6_an_unknown_case_is_refused_without_echoing_it(bad):
    with pytest.raises((TypeError, ValueError)) as caught:
        DemoBackend(bad)
    no_chain(caught.value)
    assert "SECRET" not in str(caught.value)


def test_dm6_a_clock_that_is_not_callable_is_refused():
    with pytest.raises(TypeError):
        DemoBackend(clock=NOW)


def test_dm6_the_reprs_show_nothing_of_the_inputs():
    case = C.case_by_id("break-blocked")
    shown = repr(case) + repr(case.preset) + repr(case.script) + repr(DemoTransport(case.script)) \
        + repr(F.DemoResolver(F.snapshot_store(True), None)) + repr(F.pace_world("loo"))
    assert "示範" not in shown and "休息" not in shown and "T90" not in shown


def test_dm6_the_resolver_refuses_the_normal_mode_and_unknown_places():
    resolver = F.DemoResolver(F.snapshot_store(True), None)
    request = {"trip_type": "round_trip", "origin": {"kind": "landmark", "ref_id": "DEMO-ORIGIN",
                                                     "name": "示範車站", "entry_ref_id": None},
               "destination": {"kind": "landmark", "ref_id": "DEMO-DEST", "name": "示範山頂",
                               "entry_ref_id": None}, "via": [], "target_gpx_ref": None,
               "target_gpx_turnaround_km": None}
    assert resolver(request, "live").code == "routing_unavailable"
    assert resolver(dict(request, origin=dict(request["origin"], ref_id="DEMO-X")), "snapshot").code == \
        "routing_unavailable"
    assert resolver(request, "snapshot").code == "snapshot_missing"           # no snapshot without the via
    assert resolver(dict(request, target_gpx_ref="0" * 64), "snapshot").code == "routing_unavailable"


# ================================================================ E-8: AST

STDLIB = set(sys.stdlib_module_names)
BASE_ALLOWED = {"streamlit", "moto_copilot.plan", "moto_copilot.planner.run", "moto_copilot.planner.form",
                "moto_copilot.planner.types", "moto_copilot.planner.profile"}
# BE-4 names `pace.timed_rows` for `profile_summary_from` in backend.py; the classification uses
# the same module's `classify` (recorded as a concern for the Design Authority in the worklog).
BACKEND_PACE = {"classify", "timed_rows"}
DEMO_EXTRA = {"moto_copilot.planner.llm.steps": None, "moto_copilot.planner.llm.prompts": None,
              "moto_copilot.planner.llm.transport": {"TransportFailure"},
              "moto_copilot.routing": None, "moto_copilot.pace": {"build_pace_table", "timed_rows"}}
FORBIDDEN_MODULES = ("anthropic", "experiments", "ui0_", "moto_copilot.ingest", "moto_copilot.routing.valhalla",
                     "moto_copilot.routing.http_transport", "requests", "httpx", "urllib", "http", "socket",
                     "logging", "dotenv")


def _imports(path: Path):
    """(module, names) of every import of a file; relative imports are resolved in its package."""
    package = path.parent.name
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, None
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                module = package + ("." + module if module else "")
            yield module, {a.name for a in node.names}


def _allowed(path: Path, module: str, names) -> bool:
    top = module.split(".")[0]
    if top in STDLIB and top not in ("logging", "socket", "urllib", "http"):
        return True
    package = path.parent.name
    if module == package or module.startswith(package + "."):
        return True
    if module == "__future__":
        return True
    if module in BASE_ALLOWED or module.startswith("moto_copilot.plan."):
        return True
    if package == "mtc_app" and path.name == "backend.py" and module == "moto_copilot.pace":
        return names is not None and names <= BACKEND_PACE
    # DD-ING-1 (SPEC-ING; CL-ING-7 (1), decision-20261203-issue81-qda): backend.py may import the history
    # package and its submodules, any name, except the seed command line `moto_copilot.history.__main__`.
    if (package == "mtc_app" and path.name == "backend.py"
            and (module == "moto_copilot.history" or module.startswith("moto_copilot.history."))
            and module != "moto_copilot.history.__main__"):
        return True
    if package == "mtc_demo":
        if module == "mtc_app" or module.startswith("mtc_app."):
            return True
        if module == "moto_copilot.planner.llm" and names is not None:
            return names <= {"prompts", "steps"}
        if module in DEMO_EXTRA:
            limit = DEMO_EXTRA[module]
            return limit is None or (names is not None and names <= limit)
    return False


def test_e8_dd_app3_the_imports_are_the_allowed_ones():
    seen = 0
    for path in NEW_APP_FILES:
        for module, names in _imports(path):
            seen += 1
            assert _allowed(path, module, names), (path.name, module)
            assert not any(module == f or module.startswith(f + ".") or module.startswith("ui0_")
                           for f in FORBIDDEN_MODULES), (path.name, module)
            if path.parent.name == "mtc_app":
                assert not module.startswith("mtc_demo") and not module.startswith("moto_copilot.planner.llm")
    assert seen > 20


def test_e8_the_import_check_catches_what_it_must():
    backend = MTC_APP_DIR / "backend.py"
    demo = MTC_DEMO_DIR / "fixtures.py"
    assert not _allowed(backend, "mtc_demo.fixtures", {"x"})
    assert not _allowed(backend, "moto_copilot.planner.llm.steps", {"LlmPlanner"})
    assert not _allowed(backend, "moto_copilot.pace", {"build_pace_table"})
    assert not _allowed(MTC_APP_DIR / "__init__.py", "moto_copilot.pace", {"timed_rows"})
    assert not _allowed(backend, "moto_copilot.routing", {"get_route"})
    assert not _allowed(demo, "moto_copilot.planner.llm.transport", {"AnthropicTransport"})
    assert not _allowed(demo, "moto_copilot.ingest", {"IngestParams"})
    assert not _allowed(demo, "logging", None)
    assert not _allowed(demo, "tests.routing_synthetic", None)
    assert not _allowed(MTC_APP_DIR / "page.py", "moto_copilot.history.store", {"ProfileStore"})   # CL-ING-7 (1)
    assert not _allowed(MTC_DEMO_DIR / "backend.py", "moto_copilot.history", None)
    assert not _allowed(backend, "moto_copilot.history.__main__", None)


FORBIDDEN_NAMES = {"open", "write_text", "write_bytes", "print", "getenv", "secrets", "exception",
                   "unsafe_allow_html", "SpendAuthorization", "AnthropicTransport", "ValhallaClient",
                   "environ", "dotenv", "logging", "putenv", "popen", "exec", "eval"}
# DM-2: the only writes of `mtc_demo` (the snapshot store, its empty subdirectory) and the removal
# of that directory at exit, all in these functions of fixtures.py.
WRITE_CALLS = {"mkdtemp", "mkdir", "put", "rmtree", "register"}
WRITE_PLACES = {"snapshot_store", "_remove_directory"}


def _names(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            yield node.id
        elif isinstance(node, ast.Attribute):
            yield node.attr
        elif isinstance(node, ast.keyword) and node.arg:
            yield node.arg
        elif isinstance(node, ast.alias):
            yield node.name.split(".")[-1]
            if node.asname:
                yield node.asname


def test_e8_dd_app5_and_dd_app3_no_forbidden_name_and_no_mention_of_the_paid_or_http_clients():
    for path in NEW_APP_FILES:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        found = set(_names(tree)) & FORBIDDEN_NAMES
        assert not found, (path.name, found)
        for word in ("SpendAuthorization", "AnthropicTransport", "ValhallaClient", "st.secrets",
                     "unsafe_allow_html", "os.environ", "dotenv", "urllib", "httpx", "import requests",
                     "os.system", "subprocess"):
            assert word not in source, (path.name, word)


def test_e8_dm2_mtc_demo_writes_only_in_the_snapshot_store():
    found = []
    for path in sorted(MTC_DEMO_DIR.glob("*.py")) + sorted(MTC_APP_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for function in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.Module))]:
            for node in ast.walk(function):
                if isinstance(node, ast.Call):
                    func = node.func
                    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                    if name in WRITE_CALLS and not isinstance(function, ast.Module):
                        found.append((path.name, function.name, name))
    assert found and all(p == "fixtures.py" and f in WRITE_PLACES for p, f, _ in found), found
    assert {n for _, _, n in found} == WRITE_CALLS


def test_e8_get_route_is_called_only_in_snapshot_mode_or_for_target_gpx_bytes():
    calls = []
    for path in NEW_APP_FILES:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "get_route":
                calls.append(node)
    assert len(calls) == 2
    for node in calls:
        keywords = {k.arg: k.value for k in node.keywords}
        assert "client" not in keywords
        first = node.args[0]
        gpx = isinstance(first, ast.Call) and getattr(first.func, "id", None) == "TargetGpxRequest"
        snapshot = isinstance(keywords.get("snapshot_mode"), ast.Constant) and keywords["snapshot_mode"].value is True
        assert gpx or snapshot


def test_e8_mtc_app_init_imports_no_submodule():
    for package in (MTC_APP_DIR, MTC_DEMO_DIR):
        tree = ast.parse((package / "__init__.py").read_text(encoding="utf-8"))
        assert [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))] == []


def test_e8_the_new_files_use_lf():
    """The committed bytes are LF, whatever the checkout's line endings (TI-APP-EOL-1)."""
    from app_support import assert_committed_lf

    for path in NEW_APP_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]:
        assert_committed_lf(path)


# ================================================================ E-9: what an import loads

E9_SCRIPT = r"""
import sys
sys.path[:0] = [{src!r}, {app!r}]
import importlib
for name in {modules!r}:
    importlib.import_module(name)
loaded = sorted(sys.modules)
bad = [m for m in loaded if m == "anthropic" or m.startswith("anthropic.")
       or m.startswith("experiments") or m.startswith("ui0_") or any(m == f or m.startswith(f + ".") for f in {forbidden!r})]
print("BAD", bad)
print("HAS_RUN", "moto_copilot.planner.run" in sys.modules)
"""


def _loaded_after(modules, forbidden):
    script = E9_SCRIPT.format(src=str(SRC_DIR), app=str(APP_DIR), modules=list(modules),
                              forbidden=list(forbidden))
    out = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=str(ROOT),
                         timeout=120)
    assert out.returncode == 0, out.stderr[-400:]
    return out.stdout


def test_e9_importing_mtc_app_loads_no_llm_no_demo_and_no_skeleton():
    modules = ["mtc_app"] + ["mtc_app." + p.stem for p in sorted(MTC_APP_DIR.glob("*.py")) if p.stem != "__init__"]
    out = _loaded_after(modules, ["moto_copilot.planner.llm", "mtc_demo", "ui0_mock_app", "ui0_scenarios",
                                  "ui0_texts", "ui0_guard"])
    assert "BAD []" in out and "HAS_RUN True" in out


def test_e9_importing_mtc_demo_loads_no_anthropic_no_skeleton_and_no_experiments():
    modules = ["mtc_demo"] + ["mtc_demo." + p.stem for p in sorted(MTC_DEMO_DIR.glob("*.py")) if p.stem != "__init__"]
    out = _loaded_after(modules, [])
    assert "BAD []" in out


def test_e9_the_check_catches_what_it_must():
    out = _loaded_after(["mtc_app.backend", "moto_copilot.planner.llm.steps"], ["moto_copilot.planner.llm"])
    assert "BAD []" not in out and "moto_copilot.planner.llm" in out
