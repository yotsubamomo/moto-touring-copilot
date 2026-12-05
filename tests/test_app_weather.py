"""SPEC-CONF v1 CONF-4 (Issue #85): the segment weather table and the route attribution of
`app/mtc_app/results.py` (DD-CONF-12, which replaces RS-14; DD-CONF-13 (2); DD-CONF-18; Q-CONF-3 = (A),
D-42).

Headless Streamlit AppTest (no server is started) of the result area alone (`tests/app_support.py`
`result_test`) and of `app/demo.py` / `app/main.py`. Everything is synthetic: the PlanResults are the
demo backend's synthetic results with synthetic WeatherSegments put into the recommended candidate
(times on the synthetic day 2030-06-01), each checked with `plan.validate_plan_response`. Every test
runs under the network guard, the loopback-only socketpair and the `anthropic.Anthropic` construction
counter of `tests/app_support.py`; no real API, no LLM and no network is used.
"""
from __future__ import annotations

import copy
import re
import socket
from datetime import datetime

import pytest

from app_support import (
    PLUS8,
    RESULTS,
    NetworkUsed,
    ROOT,
    apptest_socketpair,
    app_test,
    no_network_no_llm,
    node_strings,
    preset_form,
    result_test,
    walk,
)
from moto_copilot import plan
from moto_copilot.plan import fmt_time, texts as plan_texts, validate_plan_response
from moto_copilot.planner import run as RUN

import mtc_app.form as F
import mtc_app.page as P
import mtc_app.results as R
import mtc_app.session as S
import mtc_app.texts as T
import mtc_demo.backend as DB
from mtc_demo.backend import DemoBackend

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
SECRET = "ZQX-CONF4-SECRET 0.1234, 0.5678"
RECORD = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-conf.md"
ANSWERS = {"round-trip-break-direction": {0: "回程"},
           "one-round-several-questions": {0: "示範車站", 1: "來回", 2: "示範山莊", 3: "去程"}}
# The expected words, written out here (not read from `mtc_app.texts`), so that a wrong constant fails.
CLASS_WORDS = {"LOW": "低降雨機率", "MEDIUM": "中降雨機率", "HIGH_ALERT": "高降雨機率提醒", None: "UNKNOWN"}
COLUMNS = ["區段", "抵達時段", "採用的預報時段", "時段長度", "降雨機率", "分類"]
GROUPS = {"round_trip": ("去程", "回程（規則 3 的範圍：折返點之後的全部回程）"),
          "one_way": ("規則 3 的範圍以外", "最後 20%（規則 3 的範圍）")}
OSM_LINKS = ("https://www.openstreetmap.org/copyright", "https://www.openstreetmap.org/fixthemap")


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """The network guard and the Anthropic counter for every test (as in `test_app_results.py`); the
    demo's clock is fixed."""
    monkeypatch.setattr(DB, "_default_clock", lambda: NOW)
    RESULTS.clear()
    yield
    RESULTS.clear()


def test_the_guard_is_in_effect():
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


# ================================================================ synthetic segments (2030-06-01, +08:00)

def _t(hhmm: str) -> str:
    return f"2030-06-01T{hhmm}:00+08:00"


def seg(i, in_range, arrival=None, pop=None, cls=None, period=None, hours=None) -> dict:
    """One WeatherSegment (SPEC-001 4.8): with a rain probability, a period, a length and EV-FORECAST
    (V-19); without, all of them null."""
    typ, safe = arrival if arrival else (None, None)
    start, end = period if period else (None, None)
    return {"seg_index": i, "arrival_typ": typ and _t(typ), "arrival_safe": safe and _t(safe),
            "pop_pct": pop, "pop_class": cls,
            "forecast_period_start": start and _t(start), "forecast_period_end": end and _t(end),
            "forecast_resolution_h": hours, "in_rule3_range": in_range,
            "evidence_id": None if pop is None else "EV-FORECAST"}


AM, NOON = ("09:00", "12:00"), ("12:00", "15:00")


def round_trip_weather() -> list[dict]:
    """Outbound 0–3, return 4–8; LOW, MEDIUM, HIGH_ALERT and null; 3 and 4 have the same values but a
    different rule 3 range; 2 and 3 differ only in the period; 7 and 8 only in the length."""
    return [
        seg(0, False, ("09:10", "09:15"), 20, "LOW", AM, 3),
        seg(1, False, ("09:15", "09:25"), 20, "LOW", AM, 3),
        seg(2, False, ("09:25", "09:40"), 75, "HIGH_ALERT", AM, 3),
        seg(3, False, ("11:50", "12:10"), 75, "HIGH_ALERT", NOON, 3),
        seg(4, True, ("12:10", "12:30"), 75, "HIGH_ALERT", NOON, 3),
        seg(5, True, ("12:30", "12:50")),
        seg(6, True, ("12:50", "13:05")),
        seg(7, True, ("13:05", "13:20"), 45, "MEDIUM", NOON, 3),
        seg(8, True, ("13:20", "13:30"), 45, "MEDIUM", NOON, 6),
    ]


ROUND_TRIP_TABLES = [
    [["第 1–2 段", "09:10–09:25", "09:00–12:00", "3 小時", "20%", "低降雨機率"],
     ["第 3 段", "09:25–09:40", "09:00–12:00", "3 小時", "75%", "高降雨機率提醒"],
     ["第 4 段", "11:50–12:10", "12:00–15:00", "3 小時", "75%", "高降雨機率提醒"]],
    [["第 5 段", "12:10–12:30", "12:00–15:00", "3 小時", "75%", "高降雨機率提醒"],
     ["第 6–7 段", "12:30–13:05", "UNKNOWN", "—", "UNKNOWN", "UNKNOWN"],
     ["第 8 段", "13:05–13:20", "12:00–15:00", "3 小時", "45%", "中降雨機率"],
     ["第 9 段", "13:20–13:30", "12:00–15:00", "6 小時", "45%", "中降雨機率"]],
]


def one_way_weather() -> list[dict]:
    """Outside rule 3's range 0–2, the last 20 % 3–5; 0 and 1 differ only in the probability (both
    LOW); 2 has no arrival and no forecast."""
    return [
        seg(0, False, ("10:00", "10:05"), 20, "LOW", AM, 3),
        seg(1, False, ("10:05", "10:12"), 30, "LOW", AM, 3),
        seg(2, False),
        seg(3, True, ("12:05", "12:20"), 45, "MEDIUM", NOON, 3),
        seg(4, True, ("12:20", "12:40"), 45, "MEDIUM", NOON, 3),
        seg(5, True, ("12:40", "12:55"), 80, "HIGH_ALERT", NOON, 3),
    ]


ONE_WAY_TABLES = [
    [["第 1 段", "10:00–10:05", "09:00–12:00", "3 小時", "20%", "低降雨機率"],
     ["第 2 段", "10:05–10:12", "09:00–12:00", "3 小時", "30%", "低降雨機率"],
     ["第 3 段", "—", "UNKNOWN", "—", "UNKNOWN", "UNKNOWN"]],
    [["第 4–5 段", "12:05–12:40", "12:00–15:00", "3 小時", "45%", "中降雨機率"],
     ["第 6 段", "12:40–12:55", "12:00–15:00", "3 小時", "80%", "高降雨機率提醒"]],
]


# ================================================================ results and the result area

_CACHE: dict = {}


def demo_result(case_id: str) -> tuple[dict, str]:
    """The demo case's PlanResult through `run.start_plan` (as `test_app_results.py`); a deep copy."""
    if case_id not in _CACHE:
        backend = DemoBackend(case_id, clock=lambda: NOW)
        ctx = backend.new_context(request_id="b" * 32, now=backend.now())
        outcome = RUN.start_plan(preset_form(backend.case.preset, backend.form_extras()), ctx)
        if isinstance(outcome, RUN.Clarification):
            outcome = RUN.continue_plan(outcome.pending, ANSWERS[case_id], ctx)
        assert isinstance(outcome, RUN.PlanOutcome)
        _CACHE[case_id] = (outcome.result, backend.margin_basis())
    result, meta = _CACHE[case_id]
    return copy.deepcopy(result), meta


def with_weather(trip_type: str, weather: list[dict]) -> tuple[dict, str]:
    """A synthetic PlanResult of that trip type whose recommended candidate has `weather`; it passes
    `validate_plan_response` (AC(1))."""
    case_id = {"round_trip": "feasible-attached", "one_way": "conditional-rejected"}[trip_type]
    result, meta = demo_result(case_id)
    assert result["route"]["trip_type"] == trip_type
    R.recommended(result)["weather"] = weather
    problems = validate_plan_response(result)
    assert not problems, problems
    return result, meta


def show(result: dict, meta=None, *, fails: bool = False):
    RESULTS.clear()
    RESULTS.update(result=result, meta=meta, mode="demo")
    at = result_test().run()
    assert bool(at.exception) is fails, [e.value for e in at.exception][:1]
    return at


def plain(text: str) -> str:
    return re.sub(r"\\(.)", r"\1", text)


def kind(node) -> str:
    return type(node).__name__


def text_of(node):
    for name in ("value", "body", "label"):
        try:
            found = getattr(node, name)
        except Exception:  # noqa: BLE001 - a node without that field
            continue
        if isinstance(found, str):
            return plain(found)
    return None


SKIP = ("ElementTree", "Block", "Tab", "Column", "Expander", "SpecialBlock")


def leaves(node) -> list[tuple[str, object]]:
    out = []
    for n in walk(node):
        k = kind(n)
        if k in ("Table", "Dataframe"):
            out.append((k, n.value))
        elif k not in SKIP:
            value = text_of(n)
            if value is not None:
                out.append((k, value))
    return out


def weather_area(at) -> list[tuple[str, object]]:
    """The leaves of Trip Result from the 「天氣」 subheader to the 「來源證據」 subheader."""
    items = leaves(at.tabs[0])
    start = items.index(("Subheader", "天氣"))
    end = items.index(("Subheader", "來源證據"))
    return items[start + 1:end]


def route_area(at) -> list[tuple[str, object]]:
    every = list(walk(at._tree))
    first_tab = [i for i, n in enumerate(every) if kind(n) == "Tab"][0]
    out = []
    for n in every[:first_tab]:
        k = kind(n)
        if k not in SKIP and k not in ("Table", "Dataframe", "Metric"):
            value = text_of(n)
            if value is not None:
                out.append((k, value))
    return out


def frames(items) -> list:
    return [v for k, v in items if k == "Dataframe"]


def rows_of(frame) -> list[list[str]]:
    return [[str(v) for v in row] for row in frame.values.tolist()]


def texts_of(items, wanted: str) -> list[str]:
    return [v for k, v in items if k == wanted]


def strings_of(items) -> str:
    found = []
    for k, v in items:
        if k == "Dataframe":
            found += [str(c) for c in v.columns] + [" ".join(r) for r in rows_of(v)]
        else:
            found.append(str(v))
    return "\n".join(found)


# ================================================================ AC(1): groups, names and every cell

def _expected_cells(segments: list[dict]) -> dict[str, str]:
    """The cells of a row of `segments` from their fields, computed here: the arrival is the first
    segment's typical to the last segment's conservative time; every other cell is each segment's own
    value (they must all be the same)."""
    first, last = segments[0], segments[-1]
    cells = {"抵達時段": "—" if first["arrival_typ"] is None or last["arrival_safe"] is None
             else f"{fmt_time(first['arrival_typ'])}–{fmt_time(last['arrival_safe'])}"}
    for name, one in (
        ("採用的預報時段", lambda s: "UNKNOWN" if s["forecast_period_start"] is None
         else f"{fmt_time(s['forecast_period_start'])}–{fmt_time(s['forecast_period_end'])}"),
        ("時段長度", lambda s: "—" if s["forecast_resolution_h"] is None else f"{s['forecast_resolution_h']} 小時"),
        ("降雨機率", lambda s: "UNKNOWN" if s["pop_pct"] is None else f"{s['pop_pct']}%"),
        ("分類", lambda s: CLASS_WORDS[s["pop_class"]]),
    ):
        values = {one(s) for s in segments}
        assert len(values) == 1, (name, values)                     # no average, no maximum: one value
        cells[name] = values.pop()
    return cells


def check_every_cell(at, trip_type: str, weather: list[dict]) -> None:
    """AC(1), AC(2): the group names; each row covers adjacent segments of one group, every cell is the
    formatted field; every segment is in exactly one row; adjacent rows of a group differ in a value."""
    items = weather_area(at)
    names = [v for k, v in items if k == "Markdown" and v.startswith("**")]
    tables = frames(items)
    expected_names = [name for in_range, name in zip((False, True), GROUPS[trip_type])
                      if any(s["in_rule3_range"] is in_range for s in weather)]
    assert names == [f"**{n}**" for n in expected_names]
    assert len(tables) == len(expected_names)
    seen = []
    for name, frame in zip(expected_names, tables):
        in_range = GROUPS[trip_type].index(name) == 1
        assert [str(c) for c in frame.columns] == COLUMNS
        previous = None
        for row in rows_of(frame):
            cells = dict(zip(COLUMNS, row))
            found = re.fullmatch(r"第 (\d+)(?:–(\d+))? 段", cells["區段"])
            a = int(found.group(1))
            b = int(found.group(2) or a)
            assert a < b or found.group(2) is None
            members = weather[a - 1:b]
            assert [s["seg_index"] for s in members] == list(range(a - 1, b))
            assert all(s["in_rule3_range"] is in_range for s in members)       # AC(2): one range per row
            assert {k: v for k, v in cells.items() if k != "區段"} == _expected_cells(members)
            if previous is not None and previous[0] + 1 == a - 1:             # D-42: equal neighbours merge
                before, after = weather[previous[0]], weather[a - 1]
                assert any(before[f] != after[f] for f in ("forecast_period_start", "forecast_period_end",
                                                             "forecast_resolution_h", "pop_pct", "pop_class"))
            previous = (b - 1,)
            seen += [s["seg_index"] for s in members]
    assert seen == list(range(len(weather)))


@pytest.mark.parametrize("trip_type, make, tables", [("round_trip", round_trip_weather, ROUND_TRIP_TABLES),
                                                     ("one_way", one_way_weather, ONE_WAY_TABLES)])
def test_ac1_ac2_the_groups_and_every_cell_of_both_trip_types(trip_type, make, tables):
    weather = make()
    classes = {s["pop_class"] for s in weather}
    assert classes == {"LOW", "MEDIUM", "HIGH_ALERT", None}
    result, meta = with_weather(trip_type, weather)
    at = show(result, meta)
    items = weather_area(at)
    assert [rows_of(f) for f in frames(items)] == tables                       # the whole table, written out
    check_every_cell(at, trip_type, weather)
    assert T.TX_APP_WEATHER_NONE not in texts_of(items, "Info")


def test_ac1_a_null_rain_probability_is_unknown_and_never_low():
    """H-4: a segment without a rain probability is UNKNOWN in both cells, never 「低降雨機率」, even
    when its neighbours are LOW."""
    weather = [seg(0, False, ("09:00", "09:10"), 10, "LOW", AM, 3), seg(1, False, ("09:10", "09:20")),
               seg(2, True, ("09:20", "09:30")), seg(3, True, ("09:30", "09:40"), 0, "LOW", AM, 3)]
    result, meta = with_weather("one_way", weather)
    at = show(result, meta)
    rows = [r for f in frames(weather_area(at)) for r in rows_of(f)]
    assert rows == [["第 1 段", "09:00–09:10", "09:00–12:00", "3 小時", "10%", "低降雨機率"],
                    ["第 2 段", "09:10–09:20", "UNKNOWN", "—", "UNKNOWN", "UNKNOWN"],
                    ["第 3 段", "09:20–09:30", "UNKNOWN", "—", "UNKNOWN", "UNKNOWN"],
                    ["第 4 段", "09:30–09:40", "09:00–12:00", "3 小時", "0%", "低降雨機率"]]
    low_rows = [r for r in rows if r[5] == "低降雨機率"]
    assert [r[4] for r in low_rows] == ["10%", "0%"]                             # only segments with a value


def test_ac2_merging_is_only_of_adjacent_equal_segments_unit():
    """D-42 on `weather_runs` directly: equal adjacent segments merge; a different period, length,
    probability, class or rule 3 range, or a gap in `seg_index`, starts a new row."""
    base = dict(in_range=False, arrival=("09:00", "09:10"), pop=20, cls="LOW", period=AM, hours=3)
    same = [seg(0, **base), seg(1, **base), seg(2, **base)]
    assert [[s["seg_index"] for s in run] for run in R.weather_runs(same)] == [[0, 1, 2]]
    for change in (dict(period=NOON), dict(hours=1), dict(pop=30), dict(pop=45, cls="MEDIUM"),
                   dict(in_range=True)):
        other = seg(1, **{**base, **change})
        runs = R.weather_runs([seg(0, **base), other, seg(2, **base)])
        assert [[s["seg_index"] for s in run] for run in runs] == [[0], [1], [2]], change
    gap = [seg(0, **base), seg(2, **base)]
    assert [[s["seg_index"] for s in run] for run in R.weather_runs(gap)] == [[0], [2]]


def test_ac2_one_range_per_row_even_with_equal_values():
    """Segments 4 and 5 (seg_index 3, 4) of the round trip have the same values and are adjacent, but
    one is outbound and one is in rule 3's range: two rows in two groups."""
    result, meta = with_weather("round_trip", round_trip_weather())
    tables = [rows_of(f) for f in frames(weather_area(show(result, meta)))]
    assert tables[0][-1][0] == "第 4 段" and tables[1][0][0] == "第 5 段"
    assert tables[0][-1][2:] == tables[1][0][2:]


# ================================================================ AC(3): the alert, the badge and the outbound sentence

def badge_and_caption(items) -> tuple[list[str], list[str]]:
    badges = [v for k, v in items if k == "Markdown" and "-badge[" in v]
    return badges, texts_of(items, "Caption")


def test_ac3_round_trip_with_an_outbound_alert_has_the_outbound_sentence_badge_and_caption():
    result, meta = with_weather("round_trip", round_trip_weather())
    items = weather_area(show(result, meta))
    assert texts_of(items, "Warning") == [plan_texts.TX_OUTBOUND_HIGH_RAIN]
    badges, captions = badge_and_caption(items)
    assert badges == [":yellow-badge[高降雨機率提醒]"]
    position = items.index(("Markdown", badges[0]))
    assert items[position + 1] == ("Markdown", "第 3 段、第 4 段、第 5 段")      # the rows, in order
    assert ("「高降雨機率提醒」是降雨機率 70% 以上的路段。"
            "它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。") in captions       # DD-CONF-12 (3)
    kinds = [k for k, _ in items]
    assert max(i for i, k in enumerate(kinds) if k == "Dataframe") < position      # under the tables


def test_ac3_only_the_return_or_a_one_way_trip_has_no_outbound_sentence():
    weather = round_trip_weather()
    for s in weather[:4]:
        s.update(pop_pct=20, pop_class="LOW")
    result, meta = with_weather("round_trip", weather)
    items = weather_area(show(result, meta))
    assert not texts_of(items, "Warning")
    assert badge_and_caption(items)[0] == [":yellow-badge[高降雨機率提醒]"]
    assert ("Markdown", "第 5 段") in items
    result, meta = with_weather("one_way", one_way_weather())
    items = weather_area(show(result, meta))
    assert not texts_of(items, "Warning")
    assert badge_and_caption(items)[0] == [":yellow-badge[高降雨機率提醒]"] and ("Markdown", "第 6 段") in items
    one_way = one_way_weather()
    one_way[0].update(pop_pct=90, pop_class="HIGH_ALERT")                          # outside the range
    result, meta = with_weather("one_way", one_way)
    assert not texts_of(weather_area(show(result, meta)), "Warning")


def test_ac3_without_an_alert_no_badge_and_no_alert_caption():
    weather = one_way_weather()
    weather[5].update(pop_pct=60, pop_class="MEDIUM")
    result, meta = with_weather("one_way", weather)
    items = weather_area(show(result, meta))
    badges, captions = badge_and_caption(items)
    assert not badges and not texts_of(items, "Warning")
    assert not [c for c in captions if "高降雨機率提醒" in c]
    assert "高降雨機率提醒" not in strings_of(items)


# ================================================================ AC(4): the notes and an empty `weather`

def test_ac4_the_period_note_with_a_probability_and_the_horizon_note_always():
    result, meta = with_weather("one_way", one_way_weather())
    captions = texts_of(weather_area(show(result, meta)), "Caption")
    assert captions[-2:] == [plan_texts.TX_FORECAST_PERIOD_NOTE, T.TX_CONF_HORIZON]
    nothing = [seg(i, i >= 2, ("09:00", "09:10") if i else None) for i in range(3)]
    result, meta = with_weather("one_way", nothing)
    items = weather_area(show(result, meta))
    captions = texts_of(items, "Caption")
    assert plan_texts.TX_FORECAST_PERIOD_NOTE not in captions
    assert captions == [T.TX_CONF_HORIZON]
    assert [r[4:] for f in frames(items) for r in rows_of(f)] == [["UNKNOWN", "UNKNOWN"]] * 2


def test_ac4_an_empty_weather_shows_the_none_text_and_no_table():
    for trip_type in ("round_trip", "one_way"):
        result, meta = with_weather(trip_type, [])
        items = weather_area(show(result, meta))
        assert items == [("Info", T.TX_APP_WEATHER_NONE)]                       # no table, no note
        assert T.TX_CONF_HORIZON not in strings_of(items)


def test_ac4_the_new_texts_are_word_for_word_dd_conf_18_and_dd_conf_12():
    record = RECORD.read_text(encoding="utf-8")
    assert f"TX-CONF-HORIZON「{T.TX_CONF_HORIZON}」" in record
    assert f"TX-CONF-OSM「{T.TX_CONF_OSM}」" in record
    for word in (*GROUPS["round_trip"], *GROUPS["one_way"], *COLUMNS, *CLASS_WORDS.values(), "第 {a} 段",
                 "第 {a}–{b} 段", "{h} 小時"):
        assert f"「{word}」" in record, word
    assert (T.TX_WX_GROUP_RETURN, T.TX_WX_GROUP_OUTSIDE, T.TX_WX_GROUP_LAST) == (
        GROUPS["round_trip"][1], *GROUPS["one_way"])
    assert dict(T.TX_WX_CLASSES) == {k: v for k, v in CLASS_WORDS.items() if k is not None}
    assert T.TX_WX_HIGH_CAPTION == "「高降雨機率提醒」是降雨機率 70% 以上的路段。"
    assert "『高降雨機率提醒』是降雨機率 70% 以上的路段。" in record
    import ui0_texts                                      # tests only; app/mtc_app does not import it (E-9)
    assert T.TX_WX_HIGH_NOTE == ui0_texts.HIGH_RAIN_CLASSIFICATION_NOTE
    assert T.TX_WX_HIGH_NOTE.encode("utf-8") == ui0_texts.HIGH_RAIN_CLASSIFICATION_NOTE.encode("utf-8")


# ================================================================ AC(5): TX-CONF-OSM in the route block

def test_ac5_a_routing_route_ends_its_block_with_the_osm_attribution():
    result, meta = demo_result("feasible-attached")
    assert result["route"]["route_source"] == "routing"
    items = route_area(show(result, meta))
    assert items[-1] == ("Caption", T.TX_CONF_OSM)
    assert items[-2] == ("Caption", plan_texts.TX_RIGHT_OF_WAY_ROUTING)
    for link in OSM_LINKS:
        assert T.TX_CONF_OSM.count(link) == 1
    assert [link for link in re.findall(r"https://\S+", T.TX_CONF_OSM)] == list(OSM_LINKS)


def test_ac5_a_target_gpx_route_has_no_osm_attribution():
    result, meta = demo_result("target-gpx")
    assert result["route"]["route_source"] == "target_gpx"
    at = show(result, meta)
    strings = "\n".join(v for _, v in route_area(at))
    assert "OpenStreetMap" not in strings and not [link for link in OSM_LINKS if link in strings]
    assert ("Caption", plan_texts.TX_RIGHT_OF_WAY_GPX_OR_TRIP) in route_area(at)


# ================================================================ AC(6): both entries as before

def stored(at, key):
    try:
        return at.session_state[key]
    except KeyError:
        return None


def demo_plan(case_id: str):
    """`app/demo.py`: load the case, press 「規劃」 and answer the questions (as `test_app_results.py`)."""
    at = app_test("demo.py").run()
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key=F.K_PLAN).click().run()
    if isinstance(stored(at, S.OUTCOME), RUN.Clarification) and case_id in ANSWERS:
        for number, answer in ANSWERS[case_id].items():
            key = S.question_key(at.session_state[S.PENDING_CTX].request_id, number)
            [r for r in at.radio if r.key == key][0].set_value(answer)
        at.run()
        [b for b in at.button if (b.key or "").endswith("-reply")][0].click().run()
    assert not at.exception
    return at


@pytest.mark.parametrize("case_id", [case.case_id for case in DemoBackend.cases()])
def test_ac6_every_demo_case_plans_as_before_with_no_weather_table(case_id):
    at = demo_plan(case_id)
    outcome = stored(at, S.OUTCOME)
    assert T.TX_APP_INTERNAL not in [plain(e.value) for e in at.error]
    assert not [n for n in walk(at._tree) if kind(n) == "Dataframe" and "區段" in [str(c) for c in n.value.columns]]
    assert T.TX_CONF_HORIZON not in "\n".join(s for n in walk(at._tree) for s in node_strings(n))
    if isinstance(outcome, RUN.PlanOutcome):
        result = outcome.result
        for candidate in result["candidates"]:
            assert candidate["weather"] == []                                  # the demo has no weather
        if result["result_kind"] == "plan":
            assert T.TX_APP_WEATHER_NONE in texts_of(weather_area(at), "Info")
        route = result["route"]
        if route is not None:
            osm = [v for k, v in route_area(at) if k == "Caption" and v == T.TX_CONF_OSM]
            assert len(osm) == (1 if route["route_source"] == "routing" else 0)


def test_ac6_the_formal_entry_still_cannot_plan():
    at = app_test("main.py").run()
    at.button(key=F.K_PLAN).click().run()
    assert not at.exception
    assert stored(at, S.OUTCOME) is None or isinstance(stored(at, S.OUTCOME), S.NotReady)
    head = T.TX_APP_NOT_READY.split("{")[0]
    assert [w for w in at.warning if plain(w.value).startswith(head)]
    assert not [n for n in walk(at._tree) if kind(n) == "Dataframe"]


# ================================================================ AC(7): the wording scan (E-7 plus 「一週」)

FORBIDDEN = ("P90", "百分位", "分位數", "Google Maps", "已驗證", "經過驗證", "一週", "官方")
NEGATION = re.compile(r"不是[^。]*警特報")


def check_wording(text: str) -> None:
    for word in FORBIDDEN:
        assert word not in text, word
    for sentence in re.split(r"(?<=。)", text):
        if "警特報" in sentence:
            assert NEGATION.search(sentence), sentence[:40]


def test_ac7_the_check_catches_what_it_must():
    for bad in ("保守估計是 P90", "這是官方的警特報", "高降雨機率提醒是警特報。", "可以判定一週內的天氣", "已驗證的折返判斷"):
        with pytest.raises(AssertionError):
            check_wording(bad)
    check_wording("它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。")


# CL-CONF-8 (decision-20261203-issue85-qda §3): the judgement of the three module-string scans
# (test_app_page.py test_e7_no_forbidden_wording_in_the_page_texts and test_r40_2_no_forbidden_wording,
# test_app_results.py test_e7_no_forbidden_wording_in_results_or_texts), the same as check_wording.
CL_CONF_8_EXPRESSION = 'assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text)'


def cl_conf_8_accepts(text: str) -> bool:
    return "警特報" not in re.sub(r"不是[^。]*警特報", "", text)


def test_ac7_cl_conf_8_the_scan_judgement_rejects_and_accepts_what_it_must():
    import inspect

    import test_app_page
    import test_app_results

    for function in (test_app_page.test_e7_no_forbidden_wording_in_the_page_texts,
                     test_app_page.test_r40_2_no_forbidden_wording,
                     test_app_results.test_e7_no_forbidden_wording_in_results_or_texts):
        assert CL_CONF_8_EXPRESSION in inspect.getsource(function), function.__name__
    for bad in ("這是官方的警特報", "高降雨機率提醒是警特報。", "它不是預報。它是警特報。"):
        assert not cl_conf_8_accepts(bad), bad
    assert cl_conf_8_accepts("它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。")
    assert cl_conf_8_accepts(T.TX_WX_HIGH_NOTE)
    assert "警特報" in T.TX_WX_HIGH_NOTE                                           # the scan sees it


def test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies():
    """CL-CONF-9, CL-CONF-11 (decision-20261204-issue86-qda §3.4): the sixth and seventh pairs of
    `test_app_results.AUTHORIZED_LINES` (the guard of R-41-1) cover
    only lines inside the bodies of the two CL-CONF-8 functions of `tests/test_app_page.py` (no `def`
    line, nothing at module level). The guard itself cannot see a pair that grows by the same line on
    both sides, so this is checked here."""
    import ast

    import test_app_results

    page = (ROOT / "tests" / "test_app_page.py").read_bytes().decode("utf-8").replace("\r\n", "\n")
    lines = page.split("\n")
    functions = {n.name: n for n in ast.parse(page).body if isinstance(n, ast.FunctionDef)}
    pairs = test_app_results.AUTHORIZED_LINES[5:7]
    assert len(test_app_results.AUTHORIZED_LINES) == 8
    for (old, new), name in zip(pairs, ("test_e7_no_forbidden_wording_in_the_page_texts",
                                        "test_r40_2_no_forbidden_wording")):
        function = functions[name]
        body = "\n".join(lines[function.lineno:function.end_lineno]) + "\n"       # after the def line
        assert page.count(new) == 1 and new in body, name
        for text in (old, new):
            assert text.endswith("\n")
            for line in text[:-1].split("\n"):
                assert line.startswith("    ") and not line.lstrip().startswith("def "), (name, line)

def test_ac7_the_weather_screens_and_the_new_texts_have_no_forbidden_wording():
    screens = []
    for trip_type, make in (("round_trip", round_trip_weather), ("one_way", one_way_weather)):
        result, meta = with_weather(trip_type, make())
        at = show(result, meta)
        screens.append("\n".join(s for n in walk(at._tree) for s in node_strings(n)))
        screens.append(strings_of(leaves(at._tree)))
    for screen in screens:
        check_wording(screen)
    for name in dir(T):
        if name.startswith(("TX_WX_", "TX_CONF_", "LABEL_WX_")):
            item = getattr(T, name)
            for text in (item.values() if hasattr(item, "values") else [item]):
                check_wording(text)


def test_ac1_nfr1_every_time_and_percentage_of_the_weather_area_traces_to_a_segment():
    for trip_type, make in (("round_trip", round_trip_weather), ("one_way", one_way_weather)):
        weather = make()
        result, meta = with_weather(trip_type, weather)
        text = strings_of(weather_area(show(result, meta)))
        times = {fmt_time(s[f]) for s in weather for f in ("arrival_typ", "arrival_safe", "forecast_period_start",
                                                           "forecast_period_end") if s[f] is not None}
        pcts = {str(s["pop_pct"]) for s in weather if s["pop_pct"] is not None}
        found = re.findall(r"(?<!\d)(\d{2}:\d{2})(?!\d)", text)
        assert found and set(found) <= times
        shown = re.findall(r"(?<![\d.])(\d+)%", text)
        assert set(shown) <= pcts | {"70"}                                         # 70: the fixed caption
        assert shown.count("70") == 1


# ================================================================ AC(9): ER-1 (TI-APP-ERR-2)

def _inject_weather(monkeypatch):
    """Through the page, the recommended candidate of the demo's round trip gets synthetic segments."""
    real = R.recommended

    def recommended(result):
        candidate = real(result)
        candidate["weather"] = round_trip_weather()
        return candidate

    monkeypatch.setattr(R, "recommended", recommended)


def test_ac9_control_the_injected_segments_reach_the_weather_table_through_the_page(monkeypatch):
    _inject_weather(monkeypatch)
    at = demo_plan("feasible-attached")
    assert not at.error
    assert [rows_of(f) for f in frames(weather_area(at))] == ROUND_TRIP_TABLES


@pytest.mark.parametrize("target", ["weather_row", "weather_runs", "weather_groups"])
def test_ac9_an_exception_in_the_weather_formatting_shows_only_the_internal_text(monkeypatch, target):
    def boom(*args, **kwargs):
        raise KeyError(SECRET)

    _inject_weather(monkeypatch)
    monkeypatch.setattr(R, target, boom)
    at = demo_plan("feasible-attached")
    assert [plain(e.value) for e in at.error] == [T.TX_APP_INTERNAL]
    everything = "\n".join(s for n in walk(at._tree) for s in node_strings(n))
    assert "ZQX-CONF4-SECRET" not in everything and not plan.has_coordinate_pair(everything)
    for key in S.RESULT_KEYS:
        assert stored(at, key) is None
    infos = [plain(n.value) for number in (0, 1) for n in walk(at.tabs[number]) if kind(n) == "Info"]
    assert infos == [T.TX_APP_IDLE, T.TX_APP_IDLE]                                 # no partial result
    for number in (0, 1):                                                          # the result area is empty
        assert not [n for n in walk(at.tabs[number]) if kind(n) in ("Dataframe", "Table", "Metric")]
    assert not [n for n in walk(at._tree) if kind(n) == "Metric" and n.label in (
        T.LABEL_DISTANCE, T.TX_APP_CARD_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE, T.LABEL_CARD_MARGIN)]
    assert not [n for n in walk(at._tree) if kind(n) == "Dataframe"]
    assert T.TX_CONF_OSM not in everything and T.TITLE_WEATHER not in everything


def test_ac9_bad_segments_fail_closed_in_the_result_area():
    for change in (dict(pop_class="SEVERE"), dict(pop_pct=None), dict(in_rule3_range=None),
                   dict(forecast_resolution_h=True), dict(seg_index=5)):
        result, meta = with_weather("one_way", one_way_weather())
        R.recommended(result)["weather"][0].update(change)
        show(result, meta, fails=True)
    result, meta = with_weather("one_way", one_way_weather())
    with pytest.raises(ValueError):
        R.weather_groups(R.recommended(result), "loop")
