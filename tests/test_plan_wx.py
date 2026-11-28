"""WX-3 (Issue #66; SPEC-WX v1 section 6.3, DD-WX-5, DD-WX-6, DD-WX-12, DD-WX-13): the plan side of
the per-segment weather: the WeatherSegment Schema (SPEC-001 4.8), the checks V-17 to V-20 and the
weather references of V-5, `R3_AREA_UNMAPPED` in TB-2, `EV-AREA` in TB-5, and the fixed texts of
rule 3 and of the `EV-AREA` / `EV-FORECAST` coverage.

Every object here is made up: the PlanResults are the synthetic ones of tests/test_plan_con2.py
with synthetic weather segments added (times on a synthetic day, invented rain probabilities). No
test reads `data/` or `.env`, opens a GPX, makes a network request or calls an LLM. The texts are
compared word for word with SPEC-001 and SPEC-WX (`docs/`), so a change on either side fails here.
"""
from __future__ import annotations

import copy
import re
import subprocess
import sys

import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
from moto_copilot import plan
from moto_copilot.plan import schema as S
from moto_copilot.plan import tables, texts
from moto_copilot.plan import validate as V
from moto_copilot.plan.validate import (
    validate_plan_response,
    validate_rule_result,
    validate_weather_segments,
)
from moto_copilot.validator import make_rule_result

SPEC_4_8 = con1._section(con1.SPEC, "### 4.8", "### 4.9")
WX_DD_13 = con1.WX_DD_13
MESSAGE = re.compile(r"^V-(1[0-9]|20|[1-9]): [^:]+: [^:]+$")

T0 = "2026-11-21T"


def t(hms: str) -> str:
    return f"{T0}{hms}+08:00"


# ================================================================ synthetic weather

def seg(i: int, pct: int | None = 20, *, in_range: bool = False, arrival=("09:00:00", "09:10:00"),
        period=("06:00:00", "18:00:00"), hours: int = 12) -> dict:
    """One synthetic WeatherSegment; `pct` None gives the DD-WX-6 nulls."""
    has = pct is not None
    return {
        "seg_index": i,
        "arrival_typ": None if arrival is None else t(arrival[0]),
        "arrival_safe": None if arrival is None else t(arrival[1]),
        "pop_pct": pct,
        "pop_class": tables.pop_class_of(pct) if has else None,
        "forecast_period_start": t(period[0]) if has else None,
        "forecast_period_end": t(period[1]) if has else None,
        "forecast_resolution_h": hours if has else None,
        "in_rule3_range": in_range,
        "evidence_id": "EV-FORECAST" if has else None,
    }


PCTS = (0, 39, 40, None, 69, 70, 100)


def weather(pcts=PCTS) -> list[dict]:
    n = len(pcts)
    return [seg(i, p, in_range=i >= n - 2) for i, p in enumerate(pcts)]


def forecast_evidence() -> dict:
    return {"evidence_id": "EV-FORECAST", "source": "合成的預報", "source_type": "snapshot",
            "fetched_at": None, "snapshot_at": t("05:00:00"), "built_at": None,
            "version": "synthetic-forecast-1", "coverage": "合成的涵蓋範圍", "simulated": False}


def area_evidence() -> dict:
    return {"evidence_id": "EV-AREA", "source": "合成的界線檔", "source_type": "snapshot",
            "fetched_at": None, "snapshot_at": t("00:00:00"), "built_at": None,
            "version": "synthetic-areas-1", "coverage": texts.TX_EV_AREA_COVERAGE, "simulated": False}


def wx_result(pcts=PCTS) -> dict:
    """con2's synthetic plan result with EV-FORECAST and EV-AREA and weather in every candidate."""
    r = con2.plan_result()
    r["evidence"] += [forecast_evidence(), area_evidence()]
    for cand in r["candidates"]:
        cand["weather"] = weather(pcts)
    return r


def _ids(messages) -> set[str]:
    return {m.split(":", 1)[0] for m in messages}


def rejected(r, vid: str, path: str | None = None) -> list[str]:
    messages = validate_plan_response(r)
    assert messages, f"expected {vid}"
    assert vid in _ids(messages), messages
    for m in messages:
        assert MESSAGE.match(m), m
    if path is not None:
        assert any(m.startswith(f"{vid}: {path}: ") for m in messages), messages
    return messages


def seg_of(r, i=0, k=0) -> dict:
    return r["candidates"][i]["weather"][k]


# ================================================================ Schema (SPEC-001 4.8; WX-3 (1))

def _spec_4_8_fields() -> list[tuple[str, str, bool]]:
    out = []
    for row in con1._rows(SPEC_4_8):
        if len(row) == 3 or not row[0].startswith("`"):
            continue
        name, kind, nullable = con1._codes(row[0])[0], row[1], row[2]
        out.append((name, kind, nullable == "是"))
    return out


def test_ac1_weather_segment_has_the_ten_fields_of_spec_001_4_8_closed():
    fields = _spec_4_8_fields()
    assert len(fields) == 10
    assert list(S.WEATHER_SEGMENT["properties"]) == [f[0] for f in fields]
    assert S.WEATHER_SEGMENT["required"] == [f[0] for f in fields]
    assert S.WEATHER_SEGMENT["additionalProperties"] is False
    for name, kind, nullable in fields:
        schema = S.WEATHER_SEGMENT["properties"][name]
        is_nullable = "anyOf" in schema and {"type": "null"} in schema["anyOf"]
        assert is_nullable is nullable, name
    assert S.CANDIDATE["properties"]["weather"] == {"type": "array", "items": S.WEATHER_SEGMENT}
    assert S.WEATHER_SEGMENT["properties"]["pop_class"]["anyOf"][0] == {
        "enum": ["LOW", "MEDIUM", "HIGH_ALERT"]}


def test_dd_wx_12_the_schema_version_stays_0_2():
    assert tables.PLAN_SCHEMA_VERSION == "0.2"
    assert wx_result()["plan_schema_version"] == "0.2"


def test_ac1_a_result_with_weather_passes():
    r = wx_result()
    assert validate_plan_response(r) == []
    assert [s["pop_class"] for s in r["candidates"][0]["weather"]] == [
        "LOW", "LOW", "MEDIUM", None, "MEDIUM", "HIGH_ALERT", "HIGH_ALERT"]


@pytest.mark.parametrize("field,value", [
    ("pop_pct", 101), ("pop_pct", -1), ("pop_pct", 50.0), ("pop_pct", True), ("pop_pct", "20"),
    ("pop_class", "HIGH"), ("pop_class", "low"), ("seg_index", -1), ("seg_index", 0.0),
    ("seg_index", None), ("in_rule3_range", None), ("in_rule3_range", 0),
    ("forecast_resolution_h", 3.0), ("forecast_resolution_h", "3"),
    ("arrival_typ", "2026-11-21T09:00:00"), ("arrival_safe", "2026-11-21T09:00:00+09:00"),
    ("forecast_period_start", "2026-02-30T06:00:00+08:00"), ("evidence_id", "ev-forecast"),
    ("evidence_id", ""),
], ids=repr)
def test_ac1_schema_values_are_v1(field, value):
    """The Schema itself rejects the value at the field's own path (not only the fixed message for an
    object the checks cannot process)."""
    r = wx_result()
    seg_of(r)[field] = value
    messages = rejected(r, "V-1", f"candidates/0/weather/0/{field}")
    assert V.UNCHECKABLE not in messages
    assert validate_weather_segments([dict(seg_of(r))], 1)[0].startswith(f"V-1: 0/{field}: ")


def test_ac1_schema_extra_and_missing_fields_are_v1():
    r = wx_result()
    seg_of(r)["town_code"] = "99900001"           # DD-WX-8: WeatherSegment has no township field
    rejected(r, "V-1", "candidates/0/weather/0")
    r = wx_result()
    del seg_of(r)["forecast_resolution_h"]
    rejected(r, "V-1", "candidates/0/weather/0")
    r = wx_result()
    r["candidates"][0]["weather"] = {"0": seg(0)}
    rejected(r, "V-1")


# ================================================================ V-17

def test_ac1_v17_seg_index_in_order_from_0():
    for change in ((0, 1), (1, 0), (6, 5)):
        r = wx_result()
        seg_of(r, 0, change[0])["seg_index"] = change[1]
        rejected(r, "V-17", f"candidates/0/weather/{change[0]}/seg_index")
    r = wx_result()
    r["candidates"][1]["weather"] = [seg(i + 1) for i in range(len(PCTS))]   # starts at 1
    rejected(r, "V-17", "candidates/1/weather/0/seg_index")


def test_ac1_v17_empty_weather_passes_and_lengths_must_agree_within_one_result():
    r = wx_result()
    r["candidates"][1]["weather"] = []
    assert validate_plan_response(r) == []
    r = wx_result()
    r["candidates"][1]["weather"] = weather(PCTS[:-1])
    rejected(r, "V-17", "candidates")


def test_ac1_v17_validate_weather_segments_checks_the_route_segment_count():
    w = weather()
    n = len(w)
    assert validate_weather_segments(w, n) == []
    assert validate_weather_segments([], n) == []
    for count in (n - 1, n + 1, 1):
        assert validate_weather_segments(w, count) == [
            "V-17: (root): must be empty or hold exactly one segment for each segment of the route"]
    assert validate_weather_segments(w[:-1], n) == [
        "V-17: (root): must be empty or hold exactly one segment for each segment of the route"]
    swapped = copy.deepcopy(w)
    swapped[0]["seg_index"], swapped[1]["seg_index"] = 1, 0
    assert validate_weather_segments(swapped, n) == [
        "V-17: 0/seg_index: seg_index must be 0 to n - 1 in order",
        "V-17: 1/seg_index: seg_index must be 0 to n - 1 in order"]


@pytest.mark.parametrize("value,count", [
    (None, 3), ("x", 3), ({}, 3), ([1], 1), ([seg(0)], 0), ([seg(0)], True), ([seg(0)], 1.0),
    ([seg(0)], None), ([{"seg_index": 10 ** 5000}], 1),
], ids=["none", "str", "dict", "int-item", "zero", "bool", "float", "none-count", "huge"])
def test_validate_weather_segments_never_raises(value, count):
    messages = validate_weather_segments(value, count)
    assert messages and all(m.startswith(("V-1: ", "V-17: ")) for m in messages)
    assert not any("10000" in m for m in messages)


# ================================================================ V-18

@pytest.mark.parametrize("pct,cls", [(0, "LOW"), (39, "LOW"), (40, "MEDIUM"), (69, "MEDIUM"),
                                     (70, "HIGH_ALERT"), (100, "HIGH_ALERT")])
def test_ac1_v18_the_class_bands_of_spec_001_4_8(pct, cls):
    assert tables.pop_class_of(pct) == cls
    r = wx_result()
    seg_of(r).update(pop_pct=pct, pop_class=cls)
    assert validate_plan_response(r) == []
    for other in {"LOW", "MEDIUM", "HIGH_ALERT"} - {cls}:
        seg_of(r)["pop_class"] = other
        rejected(r, "V-18", "candidates/0/weather/0/pop_class")


def test_ac1_v18_the_bands_are_the_spec_text():
    assert "`LOW`（0–39）、`MEDIUM`（40–69）、`HIGH_ALERT`（70–100）" in SPEC_4_8
    assert tables.POP_CLASS_BANDS == (("LOW", 0, 39), ("MEDIUM", 40, 69), ("HIGH_ALERT", 70, 100))
    assert tables.POP_CLASSES == ("LOW", "MEDIUM", "HIGH_ALERT")


@pytest.mark.parametrize("value", [None, True, False, 39.0, -1, 101, "40"], ids=repr)
def test_pop_class_of_refuses_anything_but_an_int_0_to_100(value):
    """NFR4: a missing rain probability has no class; it is never LOW."""
    with pytest.raises((TypeError, ValueError)) as error:
        tables.pop_class_of(value)
    assert "39.0" not in str(error.value) and "101" not in str(error.value)


def test_ac1_v18_pop_pct_and_pop_class_are_null_together():
    r = wx_result()
    seg_of(r, 0, 3)["pop_class"] = "LOW"           # pop_pct null, a class given (no default LOW)
    rejected(r, "V-18", "candidates/0/weather/3/pop_class")
    r = wx_result()
    seg_of(r)["pop_class"] = None
    rejected(r, "V-18", "candidates/0/weather/0/pop_class")


# ================================================================ V-19

@pytest.mark.parametrize("field,value", [
    ("forecast_period_start", t("06:00:00")), ("forecast_period_end", t("18:00:00")),
    ("forecast_resolution_h", 12), ("evidence_id", "EV-FORECAST")])
def test_ac1_v19_with_pop_pct_null_the_period_fields_are_null(field, value):
    r = wx_result()
    seg_of(r, 0, 3)[field] = value
    rejected(r, "V-19", f"candidates/0/weather/3/{field}")


@pytest.mark.parametrize("field", ["forecast_period_start", "forecast_period_end",
                                   "forecast_resolution_h", "evidence_id"])
def test_ac1_v19_with_pop_pct_the_period_fields_have_a_value(field):
    r = wx_result()
    seg_of(r)[field] = None
    rejected(r, "V-19", f"candidates/0/weather/0/{field}")


@pytest.mark.parametrize("start,end,ok", [
    ("06:00:00", "18:00:00", True), ("06:00:00", "06:00:00", False), ("18:00:00", "06:00:00", False),
    ("06:00:00.5", "06:00:00.50", False), ("06:00:00.4999999999", "06:00:00.5", True),
    ("06:00:00.5", "06:00:00.4999999999", False)])
def test_ac1_v19_the_start_is_earlier_than_the_end(start, end, ok):
    r = wx_result()
    seg_of(r).update(forecast_period_start=t(start), forecast_period_end=t(end))
    if ok:
        assert validate_plan_response(r) == []
    else:
        rejected(r, "V-19", "candidates/0/weather/0/forecast_period_end")


@pytest.mark.parametrize("hours,ok", [(1, True), (3, True), (12, True), (0, False), (-3, False)])
def test_ac1_v19_the_length_is_a_positive_int(hours, ok):
    r = wx_result()
    seg_of(r)["forecast_resolution_h"] = hours
    if ok:
        assert validate_plan_response(r) == []
    else:
        rejected(r, "V-19", "candidates/0/weather/0/forecast_resolution_h")


@pytest.mark.parametrize("evidence_id", ["EV-DUSK", "EV-AREA", "EV-ETA"])
def test_ac1_v19_the_evidence_is_ev_forecast(evidence_id):
    r = wx_result()
    seg_of(r)["evidence_id"] = evidence_id
    rejected(r, "V-19", "candidates/0/weather/0/evidence_id")


# ================================================================ V-20

def test_ac1_v20_arrival_times():
    r = wx_result()
    seg_of(r).update(arrival_typ=t("09:10:00"), arrival_safe=t("09:10:00"))   # equal is allowed
    assert validate_plan_response(r) == []
    seg_of(r).update(arrival_typ=t("09:10:00.000001"), arrival_safe=t("09:10:00"))
    rejected(r, "V-20", "candidates/0/weather/0/arrival_typ")
    r = wx_result()
    seg_of(r).update(arrival_typ=t("10:00:00"), arrival_safe=t("09:00:00"))
    rejected(r, "V-20", "candidates/0/weather/0/arrival_typ")
    for typ, safe in ((None, t("09:00:00")), (t("09:00:00"), None)):
        r = wx_result()
        seg_of(r).update(arrival_typ=typ, arrival_safe=safe)
        rejected(r, "V-20", "candidates/0/weather/0/arrival_safe")


def test_ac1_v20_both_null_is_the_unknown_eta():
    """DD-WX-4: an unknown ETA gives null arrival times and a null rain probability."""
    r = wx_result()
    for cand in r["candidates"]:
        cand["weather"] = [seg(i, None, arrival=None, in_range=i >= 5) for i in range(7)]
    assert validate_plan_response(r) == []


# ================================================================ V-5 (SPEC-001 S6)

def test_ac1_v5_the_weather_evidence_must_be_in_the_result():
    r = wx_result()
    r["evidence"] = [e for e in r["evidence"] if e["evidence_id"] != "EV-FORECAST"]
    messages = rejected(r, "V-5", "candidates/0/weather/0/evidence_id")
    assert not any("weather/3" in m for m in messages)        # a null evidence_id points nowhere


def test_every_check_of_the_weather_together():
    r = wx_result()
    s = seg_of(r)
    s.update(seg_index=4, pop_class="HIGH_ALERT", forecast_resolution_h=0,
             arrival_typ=t("10:00:00"))
    assert _ids(validate_plan_response(r)) == {"V-17", "V-18", "V-19", "V-20"}


# ================================================================ AC(2): the existing results

@pytest.mark.parametrize("kind", list(con2.BUILDERS))
def test_ac2_the_existing_synthetic_results_with_empty_weather_still_pass(kind):
    r = con2.BUILDERS[kind]()
    assert all(c["weather"] == [] for c in r["candidates"])
    assert validate_plan_response(r) == []


@pytest.mark.parametrize("builder", [con2.target_gpx_result, con2.trip_result, con2.one_way_result])
def test_ac2_the_other_synthetic_results_still_pass(builder):
    r = builder()
    assert all(c["weather"] == [] for c in r["candidates"])
    assert validate_plan_response(r) == []


# ================================================================ AC(4): R3_AREA_UNMAPPED

def test_ac4_r3_area_unmapped_is_in_tb2_at_its_spec_001_5_2_position():
    codes = list(tables.REASON_CODES)
    assert tables.REASON_CODES["R3_AREA_UNMAPPED"] == tables.ReasonCode(3, "UNKNOWN",
                                                                         frozenset({"NO_SOURCE"}))
    rule3 = [c for c in codes if c.startswith("R3_")]
    assert rule3 == ["R3_NO_ALERT_IN_RANGE", "R3_ALERT_IN_RANGE", "R3_OUT_OF_COVERAGE",
                     "R3_FORECAST_UNAVAILABLE", "R3_AREA_UNMAPPED", "R3_ETA_UNKNOWN"]
    # SPEC-001 5.2's fixed order of the rule 3 reasons ends with R3_AREA_UNMAPPED.
    assert ("`R3_ETA_UNKNOWN`、`R3_FORECAST_UNAVAILABLE`、`R3_OUT_OF_COVERAGE`、`R3_AREA_UNMAPPED`"
            in con1.SPEC_5_2)


def test_ac4_an_r3_area_unmapped_rule_result_passes_with_the_no_source_guidance():
    reason = texts.TX_REASON["R3_AREA_UNMAPPED"]
    rr = make_rule_result(3, "R3_AREA_UNMAPPED", reason, ["EV-FORECAST", "EV-AREA"], "NO_SOURCE")
    assert validate_rule_result(rr) == []
    assert rr["result"] == "UNKNOWN" and rr["reason_class"] == "NO_SOURCE"
    guide = rr["manual_check_guidance"]
    assert guide == tables.guidance(3, "NO_SOURCE") == "出發前查看氣象署的最新預報，確認抵達時段的降雨機率。"
    row = next(r for r in con1._rows(con1.SPEC_5_3) if r[0] == "3" and "R3_AREA_UNMAPPED" in r[2])
    assert "`NO_SOURCE`" in row[1] and row[3] == guide           # SPEC-001 5.3, the existing text
    for other in ("SOURCE_ERROR", "OUT_OF_COVERAGE", "UPSTREAM_UNKNOWN", None):
        with pytest.raises(ValueError):
            make_rule_result(3, "R3_AREA_UNMAPPED", reason, [], other)
    with pytest.raises(ValueError):
        make_rule_result(1, "R3_AREA_UNMAPPED", reason, [], "NO_SOURCE")


def test_ac4_an_r3_area_unmapped_candidate_passes_the_schema():
    r = wx_result()
    rr = make_rule_result(3, "R3_AREA_UNMAPPED", texts.TX_REASON["R3_AREA_UNMAPPED"],
                          ["EV-FORECAST", "EV-AREA"], "NO_SOURCE")
    cand = r["candidates"][1]                      # con2's CONDITIONAL candidate (not recommended)
    assert cand["plan_status"] == "CONDITIONAL"
    cand["rule_results"][2] = copy.deepcopy(rr)
    assert validate_plan_response(r) == []
    rr_bad = copy.deepcopy(rr)
    rr_bad["reason_class"] = "SOURCE_ERROR"
    cand["rule_results"][2] = rr_bad
    rejected(r, "V-4", "candidates/1/rule_results/2/reason_class")


# ================================================================ TB-5: EV-AREA

def test_ev_area_is_in_tb5_after_ev_forecast_and_a_snapshot_row_passes():
    assert tables.EVIDENCE_IDS.index("EV-AREA") == tables.EVIDENCE_IDS.index("EV-FORECAST") + 1
    assert plan.validate_evidence(area_evidence()) == []
    row = next(r for r in con1._rows(con1.SPEC_6) if r[0].startswith("`EV-AREA`"))
    assert row[2] == "`snapshot`"


# ================================================================ H-3: the texts of DD-WX-13

def _dd13_reason_texts() -> dict[str, str]:
    return dict(re.findall(r"`(R3_[A-Z_]+)`「([^」]+)」", WX_DD_13))


def test_h3_rule3_reason_templates_are_dd_wx_13_word_for_word():
    quoted = _dd13_reason_texts()
    assert set(quoted) == {"R3_NO_ALERT_IN_RANGE", "R3_ALERT_IN_RANGE", "R3_OUT_OF_COVERAGE",
                           "R3_FORECAST_UNAVAILABLE", "R3_AREA_UNMAPPED"}
    for code, text in quoted.items():
        assert texts.TX_REASON[code] == text, code
        assert con1._fields(text) == set(), code
    assert "`R3_ETA_UNKNOWN` 與 `R1_ETA_UNKNOWN` 共用模板" in WX_DD_13
    assert texts.TX_REASON["R3_ETA_UNKNOWN"] == texts.TX_REASON["R1_ETA_UNKNOWN"]
    assert con1._fields(texts.TX_REASON["R3_ETA_UNKNOWN"]) == {"eta_unknown_detail"}
    assert {c for c in texts.TX_REASON if c.startswith("R3_")} == {
        c for c, e in tables.REASON_CODES.items() if e.rule_id == 3}


def test_h3_the_evidence_coverage_texts_are_dd_wx_13_word_for_word():
    area = re.search(r"`EV-AREA` 的 `coverage`：「([^」]+)」", WX_DD_13).group(1)
    forecast = re.search(r"`EV-FORECAST` 的 `coverage`：「([^」]+)」", WX_DD_13).group(1)
    assert texts.TX_EV_AREA_COVERAGE == area
    assert texts.TX_EV_FORECAST_COVERAGE == forecast
    assert con1._fields(forecast) == {"start", "end", "h"}
    assert "（多種長度時列出，以「、」連接）" in WX_DD_13
    assert texts.TX_EV_FORECAST_HOURS_SEPARATOR == "、"
    assert texts.TX_EV_FORECAST_COVERAGE.format(start="06:00", end="18:00", h="3、12") == (
        "預報涵蓋 06:00–18:00；預報時段 3、12 小時一筆。")
    assert "不是 API" in texts.TX_EV_AREA_COVERAGE        # a local file, never labelled an API


def test_h3_the_forecast_period_note_is_now_used_with_the_weather_table():
    """WX-3 (4): only the note's description changes; its text is checked against SPEC-001 5.5 in
    test_plan_con1 (test_5_5_fixed_notes_equal_spec_in_table_order)."""
    assert texts.TX_FORECAST_PERIOD_NOTE.startswith("降雨機率是所列預報時段的數值")
    source = (con1.PLAN_DIR / "texts.py").read_text(encoding="utf-8")
    after = source.split("TX_FORECAST_PERIOD_NOTE = (", 1)[1]
    docstring = after.split('"""', 2)[1]
    assert "天氣表有降雨機率時使用" in docstring
    assert "v1 does not use it" not in source


# ================================================================ AC(7): the wording

def test_ac7_the_high_rain_reminder_is_never_called_an_official_warning():
    alert = texts.TX_REASON["R3_ALERT_IN_RANGE"]
    assert "本專題自訂的分類" in alert and "不是氣象署的警特報" in alert
    for name, value in con1._all_text_values():
        if "警特報" in value:
            for sentence in re.split(r"[。\n]", value):
                if "警特報" in sentence:
                    assert re.search(r"不是[^。]*警特報", sentence), name
    for filename in ("texts.py", "tables.py", "schema.py", "validate.py"):
        source = (con1.PLAN_DIR / filename).read_text(encoding="utf-8")
        assert con1._wording_violations(source, con1.WORDING_ALLOWED) == [], filename


def test_ac7_rule3_texts_have_no_forbidden_word_other_than_the_negated_warning():
    for code in ("R3_NO_ALERT_IN_RANGE", "R3_ALERT_IN_RANGE", "R3_OUT_OF_COVERAGE",
                 "R3_FORECAST_UNAVAILABLE", "R3_AREA_UNMAPPED"):
        text = texts.TX_REASON[code]
        for word in ("P90", "百分位", "分位數", "Google", "驗證過", "已驗證", "官方"):
            assert word not in text, (code, word)


# ================================================================ the package boundary

def test_the_plan_package_still_imports_no_planner_validator_or_client():
    code = ("import sys; import moto_copilot.plan; "
            "bad = [m for m in sys.modules if m.startswith(('moto_copilot.planner', "
            "'moto_copilot.validator', 'moto_copilot.sources', 'moto_copilot.routes', "
            "'anthropic', 'urllib.request', 'http.client', 'socket'))]; print(sorted(bad))")
    prefix = f"import sys; sys.path.insert(0, {str(con1.SRC_DIR)!r}); "
    out = subprocess.run([sys.executable, "-I", "-c", prefix + code],
                         capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]"


def test_new_public_names_are_where_the_callers_import_them():
    assert V.validate_weather_segments is validate_weather_segments
    assert callable(tables.pop_class_of)
    assert "validate_weather_segments" not in plan.__all__       # plan/__init__.py is not changed
