"""WX-4 (Issue #67; SPEC-WX v1 section 6.4 scope (1), CL-WX-5, CL-WX-6 (3)): `planner.weather`, the
per-segment weather (`segment_weather`, DD-WX-4 to DD-WX-6, DD-WX-9) and the dusk county of a route
(`dusk_county_names`, `dusk_for_route`).

Everything is synthetic: the forecast snapshots, the segment towns, the ETA rows, the township areas
and the dusk tables are made up in this file. The township codes (`999...`), names (`合成...`),
datasets' reply hashes and rain probabilities are invented; the township squares lie a few
kilometres from 0 deg N, 0 deg E (open ocean) and are no real boundary. No test opens a network
connection, reads `data/`, `.env` or any boundary or forecast file, or creates an LLM client. The
results show what the program does with these synthetic inputs only.
"""
from __future__ import annotations

import ast
import json
import math
import socket
import subprocess
import sys
import types
from datetime import date, datetime, time, timedelta, timezone

import pytest

import test_plan_con1 as con1
import test_planner_pln3 as pln3
from moto_copilot.plan import tables
from moto_copilot.planner import weather as W
from moto_copilot.planner.types import DuskInput
from moto_copilot.planner.weather import SegmentWeather, dusk_county_names, dusk_for_route, segment_weather
from moto_copilot.routes.towns import SegmentArea, SegmentTowns, TownsError, load_town_areas
from moto_copilot.sources import dusk as D
from moto_copilot.sources.forecast import ForecastLocation, ForecastPeriod, ForecastSnapshot, ForecastSource

SRC_DIR = con1.SRC_DIR
WEATHER_PY = SRC_DIR / "moto_copilot" / "planner" / "weather.py"
PLUS8 = timezone(timedelta(hours=8))
BASE = datetime(2026, 11, 22, 0, 0, tzinfo=PLUS8)
DAY = date(2026, 11, 22)
RID = "RS-0123456789"
SECRET = "SECRET-WX4 24.1234, 120.5678"
DENY = ("moto_copilot.validator", "moto_copilot.planner.llm", "moto_copilot.planner.evaluate",
        "moto_copilot.planner.replan", "moto_copilot.planner.assemble", "moto_copilot.sources.cwa",
        "moto_copilot.routing.http_transport", "anthropic", "http.client", "urllib.request", "socket",
        "ssl")


# ================================================================ no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_CLIENTS: list[int] = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a WX-4 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    _CLIENTS.clear()
    yield
    assert _CLIENTS == [], "an anthropic.Anthropic client was created"


def test_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


# ================================================================ synthetic builders

SHORT, LONG = "F-D0047-021", "F-D0047-023"          # a township 3-hour and 1-week dataset id
COUNTY_SHORT = "F-D0047-089"                         # the county 3-hour dataset id
SNAP_AT = (datetime(2026, 11, 21, 9, 0, tzinfo=PLUS8), datetime(2026, 11, 21, 8, 30, tzinfo=PLUS8))
FAKE_SHA = ("a" * 64, "b" * 64)
A, B, C = "99900101", "99900102", "99900203"         # invented township codes (digits, as Geocode)


def hour(h: float) -> datetime:
    return BASE + timedelta(hours=h)


def stamp(h: float) -> str:
    return hour(h).isoformat()


def loc(code: str, *specs) -> ForecastLocation:
    """`specs`: (start hour from 2026-11-22 00:00, length in hours, pop[, dataset id])."""
    periods = []
    for spec in specs:
        start, length, pop = spec[:3]
        dataset = spec[3] if len(spec) > 3 else SHORT
        periods.append(ForecastPeriod(hour(start), hour(start + length), pop, dataset))
    return ForecastLocation(code, f"合成地點{code[-3:]}", tuple(periods))


def three_hourly(code: str, pops, start: int = 0, dataset: str = SHORT) -> ForecastLocation:
    return loc(code, *[(start + 3 * i, 3, p, dataset) for i, p in enumerate(pops)])


def snap(*locations, datasets=(SHORT,), level="township") -> ForecastSnapshot:
    sources = tuple(ForecastSource(d, SNAP_AT[i], FAKE_SHA[i]) for i, d in enumerate(datasets))
    return ForecastSnapshot(level, sources, tuple(locations))


def area(i: int, codes=(A,), tested: int = 11, unmapped: int = 0) -> SegmentArea:
    counties = tuple(sorted({c[:5] for c in codes}))
    return SegmentArea(i, tuple(codes), counties, tested, unmapped)


def towns_of(*areas, route_id: str = RID) -> SegmentTowns:
    ends = tuple((1000.0 * (k + 1), 0.0001 * k, 0.0003 * k) for k in range(len(areas)))
    return SegmentTowns(route_id, "c" * 64, tuple(areas), ends)


def eta(*arrivals, status: str = "ok", route_id: str = RID):
    """`arrivals`: (eta_typ, eta_safe) per segment (strings or None)."""
    header = {"plan_id": "P0-20261122-0600", "route_id": route_id, "status": status}
    rows = [{"plan_id": "P0-20261122-0600", "seg_index": i, "eta_typ": typ, "eta_safe": safe}
            for i, (typ, safe) in enumerate(arrivals)]
    return header, rows


def window(a: float, b: float) -> tuple[str, str]:
    return stamp(a), stamp(b)


def one(seg_area: SegmentArea, snapshot: ForecastSnapshot, arrival=None) -> SegmentWeather:
    header, rows = eta(arrival or window(7, 7.5))
    [result] = segment_weather(header, rows, towns_of(seg_area), snapshot)
    return result


def nulls(w: SegmentWeather) -> tuple:
    return (w.pop_pct, w.pop_class, w.forecast_period_start, w.forecast_period_end,
            w.forecast_resolution_h, w.evidence_id)


# ================================================================ AC(1): the DD-WX-5 branches

@pytest.mark.parametrize("pop, cls", [(0, "LOW"), (39, "LOW"), (40, "MEDIUM"), (69, "MEDIUM"),
                                      (70, "HIGH_ALERT"), (100, "HIGH_ALERT")])
def test_ac1_step7_a_rain_probability_and_its_class_by_the_bands(pop, cls):
    w = one(area(0), snap(three_hourly(A, [10, 10, pop, 10, 10])), window(7, 8))
    assert (w.pop_pct, w.pop_class, w.null_reason) == (pop, cls, None)
    assert (w.forecast_period_start, w.forecast_period_end) == (stamp(6), stamp(9))
    assert (w.forecast_resolution_h, w.evidence_id) == (3, "EV-FORECAST")
    assert (w.arrival_typ, w.arrival_safe) == window(7, 8)


@pytest.mark.parametrize("pop", [70, 85])
def test_ac1_step4_partially_unmapped_with_high_alert_elsewhere_is_high_alert(pop):
    w = one(area(0, (A,), tested=11, unmapped=3), snap(three_hourly(A, [10, 10, pop, 10])))
    assert (w.pop_pct, w.pop_class, w.null_reason) == (pop, "HIGH_ALERT", None)
    assert w.forecast_period_start == stamp(6) and w.forecast_resolution_h == 3


def test_ac1_step6_partially_unmapped_without_high_alert_is_null_area_unmapped():
    w = one(area(0, (A,), tested=11, unmapped=3), snap(three_hourly(A, [10, 10, 69, 10])))
    assert nulls(w) == (None,) * 6 and w.null_reason == "AREA_UNMAPPED"
    assert (w.arrival_typ, w.arrival_safe) == window(7, 7.5)


def test_ac1_step2_a_segment_without_township_is_null_area_unmapped_and_never_queried(monkeypatch):
    called = []
    monkeypatch.setattr(W, "pop_for", lambda *a: called.append(1))
    w = one(area(0, (), tested=11, unmapped=11), snap(three_hourly(A, [90] * 8)))
    assert nulls(w) == (None,) * 6 and w.null_reason == "AREA_UNMAPPED" and called == []


def test_ac1_a_township_that_is_not_in_the_forecast_is_area_unmapped():
    w = one(area(0, (C,)), snap(three_hourly(A, [10] * 8)))
    assert nulls(w) == (None,) * 6 and w.null_reason == "AREA_UNMAPPED"


@pytest.mark.parametrize("pops, expected", [([10, 10, 30], "OUT_OF_COVERAGE"), ([10, 10, 75], 75)])
def test_ac1_an_arrival_window_that_crosses_the_end_of_the_coverage(pops, expected):
    # periods 00:00 to 09:00; the window 08:00 to 09:30 runs past the end
    w = one(area(0), snap(three_hourly(A, pops)), window(8, 9.5))
    if expected == "OUT_OF_COVERAGE":
        assert nulls(w) == (None,) * 6 and w.null_reason == "OUT_OF_COVERAGE"
    else:   # FAIL priority: a used value of 70 or more counts although a part is not covered
        assert (w.pop_pct, w.pop_class, w.forecast_period_end) == (75, "HIGH_ALERT", stamp(9))


def test_ac1_a_window_over_two_forecast_periods_takes_the_higher_and_both_ends():
    w = one(area(0), snap(three_hourly(A, [10, 10, 20, 55, 10])), window(8, 10))
    assert (w.pop_pct, w.pop_class) == (55, "MEDIUM")
    assert (w.forecast_period_start, w.forecast_period_end, w.forecast_resolution_h) == (stamp(6), stamp(12), 3)


def test_ac1_a_window_ending_exactly_at_a_period_start_uses_that_period():
    # pop_for: the window is closed, periods are half-open, so 09:00 is in [09:00, 12:00)
    w = one(area(0), snap(three_hourly(A, [10, 10, 20, 60])), window(8, 9))
    assert (w.pop_pct, w.forecast_period_end) == (60, stamp(12))


def test_ac1_several_townships_take_the_highest():
    snapshot = snap(three_hourly(A, [10, 10, 20, 10]), three_hourly(B, [10, 10, 45, 10]))
    w = one(area(0, (A, B)), snapshot)
    assert (w.pop_pct, w.pop_class) == (45, "MEDIUM")


def test_ac1_a_blank_value_is_forecast_unavailable_unless_another_used_value_is_high():
    blank = snap(three_hourly(A, [10, 10, None, 10]), three_hourly(B, [10, 10, 20, 10]))
    w = one(area(0, (A, B)), blank)
    assert nulls(w) == (None,) * 6 and w.null_reason == "FORECAST_UNAVAILABLE"
    high = snap(three_hourly(A, [10, 10, None, 10]), three_hourly(B, [10, 10, 70, 10]))
    w = one(area(0, (A, B)), high)
    assert (w.pop_pct, w.pop_class) == (70, "HIGH_ALERT")


def test_ac1_step1_an_unknown_eta_gives_null_arrivals_and_null_rain_on_every_segment():
    header, rows = eta((None, None), (None, None), status="unknown")
    out = segment_weather(header, rows, towns_of(area(0), area(1)), snap(three_hourly(A, [95] * 8)))
    for w in out:
        assert (w.arrival_typ, w.arrival_safe) == (None, None)
        assert nulls(w) == (None,) * 6 and w.null_reason == "ETA_UNKNOWN"


@pytest.mark.parametrize("seg_area, snapshot, arrival, reason", [
    # A missing (AREA_UNMAPPED) and B blank (FORECAST_UNAVAILABLE): the first of the fixed order
    (area(0, (C, B)), snap(three_hourly(B, [10, 10, None, 10])), window(7, 7.5), "FORECAST_UNAVAILABLE"),
    # partially unmapped and not covered: OUT_OF_COVERAGE comes before AREA_UNMAPPED
    (area(0, (A,), unmapped=2), snap(three_hourly(A, [10, 10, 10])), window(8, 9.5), "OUT_OF_COVERAGE"),
    # a missing township and a part not covered
    (area(0, (C, A)), snap(three_hourly(A, [10, 10, 10])), window(8, 9.5), "OUT_OF_COVERAGE"),
])
def test_ac1_several_reasons_on_one_segment_take_the_first_of_the_fixed_order(seg_area, snapshot, arrival,
                                                                             reason):
    w = one(seg_area, snapshot, arrival)
    assert nulls(w) == (None,) * 6 and w.null_reason == reason


def test_ac1_no_missing_value_is_ever_low():
    cases = [one(area(0, (), unmapped=11), snap(three_hourly(A, [5] * 8))),
             one(area(0, (C,)), snap(three_hourly(A, [5] * 8))),
             one(area(0), snap(three_hourly(A, [5, 5, None, 5]))),
             one(area(0), snap(three_hourly(A, [5, 5, 5])), window(8, 9.5)),
             one(area(0, unmapped=1), snap(three_hourly(A, [5] * 8)))]
    for w in cases:
        assert w.pop_pct is None and w.pop_class is None and w.null_reason in W.NULL_REASONS


# ================================================================ DD-WX-6, TI-70-3: forecast_resolution_h

def test_dd_wx_6_three_and_twelve_hour_periods_used_together_give_12():
    snapshot = snap(loc(A, (0, 3, 10), (3, 3, 10), (6, 3, 20), (9, 3, 10),
                        (12, 12, 50, LONG), (24, 12, 10, LONG)), datasets=(SHORT, LONG))
    w = one(area(0), snapshot, window(11, 13))
    assert (w.pop_pct, w.forecast_resolution_h) == (50, 12)
    assert (w.forecast_period_start, w.forecast_period_end) == (stamp(9), stamp(24))


def test_ti_70_3_a_shorter_first_period_counts_with_its_own_length():
    # SRC-9: the first 1-week period is 6 hours (06:00 to 12:00), then 12-hour periods
    snapshot = snap(loc(A, (6, 6, 30, LONG), (12, 12, 40, LONG), (24, 12, 10, LONG)), datasets=(LONG,))
    alone = one(area(0), snapshot, window(7, 8))
    assert (alone.pop_pct, alone.forecast_resolution_h) == (30, 6)
    assert (alone.forecast_period_start, alone.forecast_period_end) == (stamp(6), stamp(12))
    both = one(area(0), snapshot, window(11, 13))
    assert (both.pop_pct, both.forecast_resolution_h) == (40, 12)       # not the source's 12 by default
    assert (both.forecast_period_start, both.forecast_period_end) == (stamp(6), stamp(24))


def test_dd_wx_6_the_period_fields_cover_every_period_used_of_every_township():
    snapshot = snap(three_hourly(A, [10, 10, 20, 10, 10]), three_hourly(B, [30, 10, 10], start=3))
    w = one(area(0, (A, B)), snapshot, window(7, 8))
    assert (w.forecast_period_start, w.forecast_period_end) == (stamp(6), stamp(9))
    w = one(area(0, (A, B)), snapshot, window(5, 8))
    assert (w.pop_pct, w.forecast_period_start, w.forecast_period_end) == (30, stamp(3), stamp(9))


# ================================================================ DD-WX-4, TI-66-1: arrival times

def test_dd_wx_4_the_arrival_times_are_the_eta_strings_as_given():
    typ, safe = "2026-11-22T07:00:00.250000+08:00", "2026-11-22T07:20:30.5+08:00"
    header, rows = eta((typ, safe))
    [w] = segment_weather(header, rows, towns_of(area(0)), snap(three_hourly(A, [10] * 4)))
    assert (w.arrival_typ, w.arrival_safe) == (typ, safe)
    assert w.as_weather_segment(True)["arrival_safe"] == safe


def test_dd_wx_4_the_rows_may_come_in_any_order_and_the_result_is_in_seg_index_order():
    header, rows = eta(window(7, 7.5), window(8, 8.5), window(9, 9.5))
    out = segment_weather(header, list(reversed(rows)), towns_of(area(0), area(1), area(2)),
                          snap(three_hourly(A, [10, 10, 20, 30, 40])))
    assert [w.seg_index for w in out] == [0, 1, 2]
    assert [w.pop_pct for w in out] == [20, 20, 30]


def test_the_weather_segment_form_is_the_ten_fields_of_spec_001_4_8():
    w = one(area(0), snap(three_hourly(A, [10, 10, 50])))
    segment = w.as_weather_segment(False)
    assert type(segment) is dict and list(segment) == [
        "seg_index", "arrival_typ", "arrival_safe", "pop_pct", "pop_class", "forecast_period_start",
        "forecast_period_end", "forecast_resolution_h", "in_rule3_range", "evidence_id"]
    assert segment["in_rule3_range"] is False and segment is not w.as_weather_segment(False)
    with pytest.raises(TypeError):
        w.as_weather_segment(1)


# ================================================================ AC(4), DD-WX-9: only township snapshots

def test_ac4_a_county_snapshot_is_refused():
    county = snap(three_hourly(A, [10] * 4, dataset=COUNTY_SHORT), datasets=(COUNTY_SHORT,), level="county")
    assert county.level == "county" and not county.for_rule3
    header, rows = eta(window(7, 7.5))
    with pytest.raises(ValueError, match="township"):
        segment_weather(header, rows, towns_of(area(0)), county)


# ================================================================ argument checks (fail closed)

@pytest.mark.parametrize("change", [
    "route_id", "status", "missing_row", "extra_row", "duplicate_row", "bool_index", "unknown_with_times",
    "ok_without_times", "ok_half_times", "safe_before_typ", "other_offset", "not_a_date", "rows_not_list",
    "row_not_dict", "header_not_dict"])
def test_rows_that_do_not_fit_are_refused_without_a_value_in_the_message(change):
    header, rows = eta(window(7, 7.5), window(8, 8.5))
    towns = towns_of(area(0), area(1))
    if change == "route_id":
        header["route_id"] = "RS-9999999999"
    elif change == "status":
        header["status"] = "partial"
    elif change == "missing_row":
        rows.pop()
    elif change == "extra_row":
        rows.append(dict(rows[0], seg_index=2))
    elif change == "duplicate_row":
        rows[1] = dict(rows[0])
    elif change == "bool_index":
        rows[1]["seg_index"] = True
    elif change == "unknown_with_times":
        header["status"] = "unknown"
    elif change == "ok_without_times":
        rows[0].update(eta_typ=None, eta_safe=None)
    elif change == "ok_half_times":
        rows[0]["eta_safe"] = None
    elif change == "safe_before_typ":
        rows[0].update(eta_typ=stamp(8), eta_safe=stamp(7))
    elif change == "other_offset":
        rows[0]["eta_typ"] = "2026-11-21T23:00:00+00:00"
    elif change == "not_a_date":
        rows[0]["eta_typ"] = "2026-02-30T07:00:00+08:00"
    elif change == "rows_not_list":
        rows = {0: rows[0], 1: rows[1]}
    elif change == "row_not_dict":
        rows[0] = list(rows[0].items())
    elif change == "header_not_dict":
        header = list(header.items())
    with pytest.raises((TypeError, ValueError)) as error:
        segment_weather(header, rows, towns, snap(three_hourly(A, [10] * 4)))
    message = str(error.value)
    assert message.startswith("weather: ") and "2026" not in message and "RS-" not in message


def test_wrong_argument_types_are_refused():
    header, rows = eta(window(7, 7.5))
    good = snap(three_hourly(A, [10] * 4))
    with pytest.raises(TypeError):
        segment_weather(header, rows, towns_of(area(0)), {"level": "township"})
    with pytest.raises(TypeError):
        segment_weather(header, rows, {"route_id": RID}, good)


_FIELDS = ("seg_index", "arrival_typ", "arrival_safe", "pop_pct", "pop_class", "forecast_period_start",
           "forecast_period_end", "forecast_resolution_h", "evidence_id", "null_reason")
_WITH = dict(zip(_FIELDS, (0, stamp(7), stamp(7.5), 20, "LOW", stamp(6), stamp(9), 3, "EV-FORECAST", None)))
_NULL = dict(zip(_FIELDS, (0, stamp(7), stamp(7.5), None, None, None, None, None, None, "FORECAST_UNAVAILABLE")))


@pytest.mark.parametrize("base, changes", [
    (_NULL, dict(pop_class="LOW")),
    (_NULL, dict(null_reason=None)),
    (_NULL, dict(null_reason="LOW")),
    (_NULL, dict(forecast_resolution_h=3)),
    (_NULL, dict(evidence_id="EV-FORECAST")),
    (_NULL, dict(forecast_period_start=stamp(6))),
    (_WITH, dict(pop_class="MEDIUM")),
    (_WITH, dict(pop_pct=True)),
    (_WITH, dict(pop_pct=101, pop_class="HIGH_ALERT")),
    (_WITH, dict(null_reason="AREA_UNMAPPED")),
    (_WITH, dict(evidence_id="EV-AREA")),
    (_WITH, dict(evidence_id=None)),
    (_WITH, dict(forecast_resolution_h=0)),
    (_WITH, dict(forecast_resolution_h=None)),
    (_WITH, dict(forecast_period_end=stamp(6))),
    (_WITH, dict(forecast_period_start="06:00")),
    (_WITH, dict(arrival_safe=None)),
    (_WITH, dict(arrival_typ=None, arrival_safe=None)),
    (_WITH, dict(arrival_typ="07:00")),
    (_WITH, dict(seg_index=-1)),
    (_WITH, dict(seg_index=True)),
])
def test_segment_weather_values_are_checked_when_built(base, changes):
    SegmentWeather(**base)
    with pytest.raises(ValueError):
        SegmentWeather(**dict(base, **changes))


def test_an_eta_unknown_segment_has_no_arrival_and_a_known_one_has_both():
    SegmentWeather(0, None, None, None, None, None, None, None, None, "ETA_UNKNOWN")
    with pytest.raises(ValueError):
        SegmentWeather(0, stamp(7), stamp(8), None, None, None, None, None, None, "ETA_UNKNOWN")
    with pytest.raises(ValueError):
        SegmentWeather(0, None, None, None, None, None, None, None, None, "AREA_UNMAPPED")


def test_the_result_is_the_same_for_the_same_input():
    snapshot = snap(three_hourly(A, [10, 10, 85, 10]), three_hourly(B, [10, 10, None, 10]))
    header, rows = eta(window(7, 7.5), window(8, 8.5))
    towns = towns_of(area(0, (A,)), area(1, (B,)))
    assert segment_weather(header, rows, towns, snapshot) == segment_weather(header, rows, towns, snapshot)


# ================================================================ CL-WX-5: the dusk county

X_M = 1000.0
COUNTY_X, COUNTY_Y = "合成縣甲", "合成市乙"


def xy(x_m: float, y_m: float) -> tuple[float, float]:
    """(lat, lon) x metres east and y metres north of 0 deg N, 0 deg E (the formula of
    tests/test_integration_rte.py)."""
    radius = 6_371_000.0
    return math.degrees(y_m / radius), math.degrees(x_m / radius)


def square(x0: float, y0: float, x1: float, y1: float) -> list:
    corners = [xy(x0, y0), xy(x1, y0), xy(x1, y1), xy(x0, y1), xy(x0, y0)]
    return [[[float(lon), float(lat)] for lat, lon in corners]]


def areas_bytes(towns) -> bytes:
    """A `moto-town-areas/1` snapshot of synthetic squares: (code, name, county code, county name,
    (x0, y0, x1, y1) in metres)."""
    document = {"format": "moto-town-areas/1",
                "source": {"dataset": "SYNTHETIC test areas of tests/test_planner_weather.py",
                           "resource_url": "synthetic://tests/test_planner_weather.py",
                           "raw_sha256": "0" * 64, "retrieved": "2031-01-01",
                           "license": "SYNTHETIC test data, no source", "layer": "SYNTHETIC_LAYER_0000001",
                           "ignored_layers": []},
                "towns": [{"town_code": code, "town_name": name, "county_code": ccode, "county_name": cname,
                           "polygons": [square(*box)]} for code, name, ccode, cname, box in towns]}
    return json.dumps(document, ensure_ascii=False).encode("utf-8")


# Two counties: X has two townships side by side (0..1000 m and 1000..2000 m), Y one (2000..3000 m).
GRID = [("99900101", "合成鄉一", "99901", COUNTY_X, (0.0, 0.0, X_M, X_M)),
        ("99900102", "合成鄉二", "99901", COUNTY_X, (X_M, 0.0, 2 * X_M, X_M)),
        ("99900203", "合成鄉三", "99902", COUNTY_Y, (2 * X_M, 0.0, 3 * X_M, X_M))]
AREAS = load_town_areas(areas_bytes(GRID))


def route_ending_at(x_m: float, y_m: float, n: int = 3) -> list[dict]:
    lat, lon = xy(x_m, y_m)
    out = [{"seg_index": i, "route_id": RID, "cum_length_m": 1000.0 * (i + 1),
            "end_lat": xy(100.0 * i, 500.0)[0], "end_lon": xy(100.0 * i, 500.0)[1]} for i in range(n)]
    out[-1].update(end_lat=lat, end_lon=lon)
    return out


@pytest.mark.parametrize("x, y, expected", [
    (500.0, 500.0, (COUNTY_X,)),                      # inside a township of X
    (1500.0, 500.0, (COUNTY_X,)),                     # the other township of X: one name, no repeat
    (2000.0, 500.0, tuple(sorted((COUNTY_X, COUNTY_Y)))),  # on a county boundary: both, sorted
    (1000.0, 500.0, (COUNTY_X,)),                     # on a boundary inside one county: one name
    (-150.0, 500.0, (COUNTY_X,)),                     # 150 m outside: the nearest township (DD-WX-2)
    (3150.0, 500.0, (COUNTY_Y,)),
    (-250.0, 500.0, ()),                              # 250 m outside: unmapped
    (1500.0, 5000.0, ()),
])
def test_ac9_dusk_county_names_of_the_route_end(x, y, expected):
    names = dusk_county_names(AREAS, route_ending_at(x, y))
    assert names == expected and type(names) is tuple
    assert names == tuple(sorted(names))


def test_ac9_only_the_last_segment_counts_and_a_tuple_of_records_is_taken():
    records = route_ending_at(2500.0, 500.0)
    records[0].update(end_lat=xy(500.0, 500.0)[0], end_lon=xy(500.0, 500.0)[1])
    assert dusk_county_names(AREAS, tuple(records)) == (COUNTY_Y,)


@pytest.mark.parametrize("change", ["order", "missing_end", "bool_index", "not_dict", "empty", "nan"])
def test_ac9_route_records_that_do_not_fit_are_refused_without_a_coordinate(change):
    records = route_ending_at(500.0, 500.0)
    if change == "order":
        records[0], records[1] = records[1], records[0]
    elif change == "missing_end":
        del records[-1]["end_lon"]
    elif change == "bool_index":
        records[0]["seg_index"] = False
    elif change == "not_dict":
        records[1] = list(records[1].items())
    elif change == "empty":
        records = []
    elif change == "nan":
        records[-1]["end_lat"] = float("nan")
    with pytest.raises((TypeError, ValueError)) as error:
        dusk_county_names(AREAS, records)
    assert "0.00" not in str(error.value) and "nan" not in str(error.value).lower()


def test_ac9_an_end_point_out_of_range_is_refused_by_locate_without_the_value():
    records = route_ending_at(500.0, 500.0)
    records[-1]["end_lat"] = 91.25
    with pytest.raises(TownsError) as error:
        dusk_county_names(AREAS, records)
    assert error.value.reason == "invalid_point" and "91.25" not in str(error.value)
    with pytest.raises(TypeError):
        dusk_county_names({"towns": []}, records)


TABLE_AT = datetime(2026, 11, 21, 12, 0, tzinfo=PLUS8)


def table(**days) -> D.DuskTable:
    """County name -> the time of civil dusk on DAY (a `time`, or None for an unusable value)."""
    counties = tuple(D.DuskCounty(name, (D.DuskDay(DAY, value),)) for name, value in days.items())
    return D.DuskTable(TABLE_AT, "d" * 64, counties)


T1, T2 = time(17, 21, 5), time(17, 26, 40)


def test_ac10_no_county_is_no_source():
    assert dusk_for_route(table(**{COUNTY_X: T1}), (), DAY, data_mode="snapshot") == DuskInput(None, "NO_SOURCE", None)


def test_ac10_one_county_is_dusk_for():
    got = dusk_for_route(table(**{COUNTY_X: T1, COUNTY_Y: T2}), (COUNTY_Y,), DAY, data_mode="snapshot")
    assert got == D.dusk_for(table(**{COUNTY_X: T1, COUNTY_Y: T2}), COUNTY_Y, DAY, data_mode="snapshot")
    assert got.civil_dusk == datetime.combine(DAY, T2, tzinfo=PLUS8) and got.unknown_class is None
    assert got.evidence["evidence_id"] == "EV-DUSK" and COUNTY_Y in got.evidence["coverage"]


@pytest.mark.parametrize("days, expected", [
    ({COUNTY_X: T1}, "NO_SOURCE"),              # the county is not in the table
    ({COUNTY_Y: None}, "SOURCE_ERROR"),          # the day has no usable value
])
def test_ac10_one_county_without_a_value(days, expected):
    got = dusk_for_route(table(**days), (COUNTY_Y,), DAY, data_mode="snapshot")
    assert (got.civil_dusk, got.unknown_class, got.evidence) == (None, expected, None)


def test_ac10_one_county_on_another_date_is_no_source():
    got = dusk_for_route(table(**{COUNTY_X: T1}), (COUNTY_X,), DAY + timedelta(days=1), data_mode="snapshot")
    assert got == D.no_source()


@pytest.mark.parametrize("names", [(COUNTY_X, COUNTY_Y), (COUNTY_Y, COUNTY_X)])
def test_ac10_two_counties_with_values_take_the_earliest_and_its_evidence(names):
    for early, late in ((COUNTY_X, COUNTY_Y), (COUNTY_Y, COUNTY_X)):
        got = dusk_for_route(table(**{early: T1, late: T2}), names, DAY, data_mode="snapshot")
        assert got.civil_dusk == datetime.combine(DAY, T1, tzinfo=PLUS8)
        assert got == D.dusk_for(table(**{early: T1, late: T2}), early, DAY, data_mode="snapshot")
        assert early in got.evidence["coverage"] and late not in got.evidence["coverage"]


@pytest.mark.parametrize("days, expected", [
    ({COUNTY_X: T1}, "NO_SOURCE"),                      # Y is not in the table
    ({COUNTY_X: T1, COUNTY_Y: None}, "SOURCE_ERROR"),    # Y's day has no value
    ({COUNTY_X: None}, "SOURCE_ERROR"),                  # X has no value and Y is not in the table
    ({COUNTY_X: None, COUNTY_Y: None}, "SOURCE_ERROR"),
    ({}, "NO_SOURCE"),
])
def test_ac10_two_counties_with_one_missing_are_unknown(days, expected):
    tab = table(**days) if days else table(合成縣丙=T1)
    got = dusk_for_route(tab, (COUNTY_X, COUNTY_Y), DAY, data_mode="snapshot")
    assert (got.civil_dusk, got.unknown_class, got.evidence) == (None, expected, None)


def test_ac10_live_mode_gives_live_api_evidence():
    got = dusk_for_route(table(**{COUNTY_X: T1}), (COUNTY_X,), DAY, data_mode="live")
    assert got.evidence["source_type"] == "live_api" and got.evidence["fetched_at"] == TABLE_AT.isoformat()


@pytest.mark.parametrize("args", [
    ({"table": "t"}, TypeError), ({"names": [COUNTY_X]}, TypeError), ({"names": (COUNTY_X, 3)}, TypeError),
    ({"names": (COUNTY_X, COUNTY_X)}, ValueError), ({"plan_date": datetime(2026, 11, 22)}, TypeError),
    ({"data_mode": "offline"}, ValueError), ({"data_mode": None}, ValueError),
    ({"names": (), "plan_date": "2026-11-22"}, TypeError), ({"names": (), "data_mode": "x"}, ValueError)])
def test_ac10_wrong_arguments_are_refused(args):
    changes, kind = args
    values = {"table": table(**{COUNTY_X: T1}), "names": (COUNTY_X,), "plan_date": DAY, "data_mode": "snapshot"}
    values.update(changes)
    with pytest.raises(kind):
        dusk_for_route(values["table"], values["names"], values["plan_date"], data_mode=values["data_mode"])


# ================================================================ AC(11): rule 1 through the planner

@pytest.mark.parametrize("unknown_class", ["NO_SOURCE", "SOURCE_ERROR"])
def test_ac11_no_dusk_and_an_eta_within_the_deadline_make_rule_1_unknown(tmp_path, unknown_class):
    resolved = pln3.routing_resolved(tmp_path, "round_trip")
    prepared = pln3.prepared_of(resolved)
    _, segments, _ = prepared.records()
    # the synthetic route ends at 0 deg N, 0 deg E; these townships are 50 km away, so it is unmapped
    far = load_town_areas(areas_bytes([("99900901", "合成鄉九", "99909", "合成縣九",
                                        (50_000.0, 50_000.0, 51_000.0, 51_000.0))]))
    names = dusk_county_names(far, segments)
    assert names == ()
    if unknown_class == "NO_SOURCE":
        dusk = dusk_for_route(table(**{COUNTY_X: T1}), names, pln3.DAY, data_mode="snapshot")
    else:
        dusk = dusk_for_route(table(**{COUNTY_X: None}), (COUNTY_X,), pln3.DAY, data_mode="snapshot")
    assert dusk.unknown_class == unknown_class
    result = pln3.run(prepared, dusk=dusk)
    assert result.completed and result.candidates
    within = 0
    for cand in result.candidates:
        rule1 = cand["rule_results"][0]
        assert rule1["rule_id"] == 1 and "EV-DUSK" not in rule1["evidence_ids"]
        if datetime.fromisoformat(cand["eta_safe_end"]) <= pln3.at(17):
            within += 1
            assert rule1["result"] == "UNKNOWN"          # never PASS by default
            assert (rule1["reason_code"], rule1["reason_class"]) == ("R1_DUSK_UNAVAILABLE", unknown_class)
        else:   # over the latest arrival: FAIL whatever the dusk
            assert (rule1["result"], rule1["reason_code"]) == ("FAIL", "R1_OVER_LATEST_ARRIVAL")
    assert within > 0


# ================================================================ AC(7): the import closure (CL-WX-6 (3))

def _imports(path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names.append("." * node.level + (node.module or ""))
        elif isinstance(node, ast.Import):
            names.extend(a.name for a in node.names)
    return names


def test_ac7_the_module_imports_are_the_listed_ones():
    assert sorted(_imports(WEATHER_PY)) == sorted([
        "__future__", "math", "re", "collections.abc", "dataclasses", "datetime", "..plan.tables",
        "..routes.towns", "..sources.dusk", "..sources.forecast", ".types"])


def test_ac7_the_import_closure_has_none_of_the_deny_list():
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "before = set(sys.modules)\n"
            "import moto_copilot.planner.weather\n"
            "print(json.dumps(sorted(set(sys.modules) - before)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert "moto_copilot.planner.weather" in loaded and "moto_copilot.routes.towns" in loaded
    bad = [m for m in loaded if any(m == d or m.startswith(d + ".") for d in DENY)]
    assert bad == []
    assert not any(m.startswith("moto_copilot.planner.rule3_provider") for m in loaded)


def test_ac7_the_module_uses_no_file_environment_print_or_log():
    source = WEATHER_PY.read_text(encoding="utf-8")
    tree = ast.parse(source)
    called = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not called & {"open", "print", "eval", "exec", "__import__"}
    assert not attrs & {"environ", "getenv", "read_text", "read_bytes", "write_text", "write_bytes",
                        "getLogger", "urlopen"}


# ================================================================ AC(8), DD-WX-8: no place in the output

def test_ac8_the_weather_holds_no_township_code_name_or_coordinate():
    snapshot = snap(three_hourly(A, [10, 10, 85, 10]), three_hourly(B, [10, 10, 20, 10]))
    header, rows = eta(window(7, 7.5), window(8, 8.5), window(8, 8.5))
    towns = towns_of(area(0, (A,)), area(1, (A, B), unmapped=2), area(2, ()))
    out = segment_weather(header, rows, towns, snapshot)
    text = json.dumps([w.as_weather_segment(True) for w in out], ensure_ascii=False) + repr(out)
    for secret in (A, B, A[:5], "合成地點", "0.0001", "0.0003", "1000.0"):
        assert secret not in text


def test_ac8_messages_and_reprs_hold_no_secret():
    header, rows = eta((SECRET, SECRET))
    with pytest.raises(ValueError) as error:
        segment_weather(header, rows, towns_of(area(0)), snap(three_hourly(A, [10] * 4)))
    assert "SECRET" not in str(error.value) and "24.12" not in str(error.value)


# ================================================================ wording (§6.0)

def test_wording_of_the_module():
    source = WEATHER_PY.read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == []
    assert tables.POP_CLASS_BANDS[2] == ("HIGH_ALERT", W.HIGH_POP_PCT, 100)
