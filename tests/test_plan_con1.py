"""CON-1 (Issue #28; SPEC-CON v1 TB-*, TX-*, DF-*, DD-CON-1 to DD-CON-3): fixed tables, fixed
texts and display formats of `moto_copilot.plan`.

The verbatim checks read the source documents (SPEC-001 5.1 to 5.5 and 6, SPEC-CON 4.4(b),
SPEC-VAL 4.3) and compare table cells with the constants, so a change on either side fails here.
No test opens a GPX, reads `data/`, makes a network request or calls an LLM; every value is made up.
"""
from __future__ import annotations

import ast
import io
import json
import math
import os
import re
import string
import subprocess
import sys
import tokenize
from collections.abc import Mapping
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import MappingProxyType

import pytest

from moto_copilot import plan
from moto_copilot.contracts import schemas as contract_schemas
from moto_copilot.plan import display, tables, texts

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
PLAN_DIR = SRC_DIR / "moto_copilot" / "plan"
SPEC_001 = ROOT / "docs" / "spec" / "SPEC-001-plan-schema.md"
SPEC_CON = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-con.md"
SPEC_VAL = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-val.md"
SPEC_WX = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-wx.md"
UI0_TABLE = ROOT / "docs" / "cr" / "CR-01-appendix" / "ui0_decision_table.md"


# ---------------------------------------------------------------- reading the source documents

def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _section(text: str, start: str, end: str) -> str:
    """The text from the line that starts with `start` up to the next line that starts with `end`."""
    lines = text.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith(start))
    last = next(i for i in range(first + 1, len(lines)) if lines[i].startswith(end))
    return "\n".join(lines[first:last])


def _rows(section: str) -> list[list[str]]:
    """Body rows of the Markdown tables in `section` (header and separator rows dropped)."""
    rows, header_next = [], True
    for line in section.splitlines():
        if not line.startswith("|"):
            header_next = True
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if set(line.replace("|", "").strip()) <= {"-", " "}:
            continue
        if header_next:
            header_next = False
            continue
        rows.append(cells)
    return rows


def _unbacktick(text: str) -> str:
    """SPEC-001 writes placeholders as {`name`}; the constants write {name}."""
    return re.sub(r"\{`([a-z_]+)`\}", r"{\1}", text)


def _codes(cell: str) -> list[str]:
    return re.findall(r"`([A-Za-z0-9_]+)`", cell)


def _quoted(cell: str) -> list[str]:
    return re.findall(r"「(.*?)」", cell)


def _fields(template: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(template) if name is not None}


SPEC = _read(SPEC_001)
SPEC_5_1 = _section(SPEC, "### 5.1", "### 5.2")
SPEC_5_2 = _section(SPEC, "### 5.2", "### 5.3")
SPEC_5_3 = _section(SPEC, "### 5.3", "### 5.4")
SPEC_5_5 = _section(SPEC, "### 5.5", "## 6.")
SPEC_6 = _section(SPEC, "## 6.", "## 7.")
CON_4_4B = _section(_read(SPEC_CON), "**(b)", "### 4.5")
VAL_4_3 = _section(_read(SPEC_VAL), "### 4.3", "### 4.4")
# SPEC-WX WX-3: DD-WX-13 writes rule 3's TX_REASON texts and the EV-AREA / EV-FORECAST coverage.
WX_DD_13 = next(line for line in _read(SPEC_WX).splitlines() if line.startswith("| DD-WX-13 |"))


def _con_rows() -> dict[str, tuple[str, str]]:
    return {row[0]: (row[1], row[2]) for row in _rows(CON_4_4B)}


def _val_rows() -> dict[str, str]:
    return {row[0]: row[1] for row in _rows(VAL_4_3)}


# ================================================================ AC(1): TB-1, TB-3, 5.5 verbatim
# Method: the expected values are read from docs/spec/SPEC-001-plan-schema.md by section heading and
# table row, not typed into this file.

def test_tb1_reason_classes_equal_spec_5_1_in_order():
    expected = {_codes(row[0])[0]: row[1] for row in _rows(SPEC_5_1)}
    assert len(expected) == 5
    assert list(tables.REASON_CLASSES.items()) == list(expected.items())


def _spec_guidance() -> dict[tuple[int, str], str]:
    expected = {}
    for rule_cell, class_cell, _code_cell, text in _rows(SPEC_5_3):
        for rule_id in (int(n) for n in rule_cell.split("、")):
            for reason_class in _codes(class_cell):
                expected[(rule_id, reason_class)] = text
    return expected


def test_tb3_guidance_table_equals_spec_5_3():
    expected = _spec_guidance()
    assert len(expected) == 11
    assert dict(tables.GUIDANCE) == expected


def test_manual_check_suffix_equals_spec_5_3():
    (suffix,) = re.findall(r"介面固定附上一句：「(.*?)」", SPEC_5_3)
    assert tables.MANUAL_CHECK_SUFFIX == suffix
    # The suffix is appended by the interface; it is not part of any guidance text (TB-3).
    assert all(tables.MANUAL_CHECK_SUFFIX not in text for text in tables.GUIDANCE.values())


# The three tables of 5.5, each after its bold title: fixed notes, route errors, rider breaks.
SPEC_5_5_TABLES = [chunk for chunk in SPEC_5_5.split("\n**") if "\n|" in chunk]


def test_5_5_fixed_notes_equal_spec_in_table_order():
    rows = _rows(SPEC_5_5_TABLES[0])
    constants = [
        texts.TX_RIGHT_OF_WAY_ROUTING, texts.TX_RIGHT_OF_WAY_GPX_OR_TRIP, texts.TX_LEG_LENGTH_DIFF,
        texts.TX_COVERAGE_POSITIVE, texts.TX_COVERAGE_ZERO, texts.TX_COVERAGE_NULL,
        texts.TX_ETA_NOTE, texts.TX_DEFAULT_MARGIN, texts.TX_OUTBOUND_HIGH_RAIN,
        texts.TX_EVALUATION_FAILED, texts.TX_REST_POLICY["default"], texts.TX_REST_POLICY["none"],
        texts.TX_INPUT_GUARD, texts.TX_FORECAST_PERIOD_NOTE,
    ]
    assert len(rows) == len(constants) == 14
    assert [_unbacktick(row[2]) for row in rows] == constants
    # The conditions that select each text, as the rows write them.
    assert "`route_source = routing`" in rows[0][1]
    assert "`target_gpx`" in rows[1][1] and "`trip`" in rows[1][1]
    assert "大於 0" in rows[3][1] and "等於 0" in rows[4][1] and "`null`" in rows[5][1]
    assert rows[10][1].endswith("`default`") and rows[11][1].endswith("`none`")


def test_5_5_route_errors_equal_spec_message_and_actions():
    rows = _rows(SPEC_5_5_TABLES[1])
    assert len(rows) == 7
    expected = [(_codes(row[0])[0], _unbacktick(row[1]), _unbacktick(row[2])) for row in rows]
    actual = [(code, *texts.ROUTE_ERROR_TEXTS[code]) for code in texts.ROUTE_ERROR_CODES[:5]]
    actual += [("target_gpx_not_round_trip", *texts.ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP[case])
               for case in ("end_not_at_start", "turnaround_unconfirmed")]
    assert actual == expected
    assert "終點沒有回到起點" in rows[5][0] and "無法確認折返點" in rows[6][0]
    # Six codes (4.13); every code has its text and nothing else does.
    assert list(dict.fromkeys(code for code, _, _ in expected)) == list(texts.ROUTE_ERROR_CODES)
    assert set(texts.ROUTE_ERROR_TEXTS) == set(texts.ROUTE_ERROR_CODES) - {"target_gpx_not_round_trip"}


def test_5_5_rider_break_texts_and_options_equal_spec():
    rows = _rows(SPEC_5_5_TABLES[2])
    assert len(rows) == 6
    assert _unbacktick(rows[0][2]) == texts.TX_BREAK_PLACE_QUESTION
    assert _quoted(rows[1][2]) == [texts.TX_OPT_TURNAROUND, texts.TX_OPT_NO_BREAK]
    assert _unbacktick(rows[2][2]) == texts.TX_BREAK_DIRECTION_QUESTION
    assert _quoted(rows[3][2]) == [texts.TX_OPT_OUTBOUND, texts.TX_OPT_RETURN, texts.TX_OPT_NO_BREAK]
    assert "行程型態也在同一輪追問時" in rows[4][0]
    assert _unbacktick(rows[4][2]) == texts.TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN
    assert "表單層級" in rows[5][0]
    assert _unbacktick(rows[5][2]) == texts.TX_BREAK_UNPLACEABLE


# ================================================================ AC(2): TB-2

def _spec_reason_rows() -> list[tuple[str, int, str, frozenset[str]]]:
    rows = []
    for rule_cell, code_cell, result, class_cell, _condition in _rows(SPEC_5_2):
        classes = frozenset() if class_cell == "—" else frozenset(_codes(class_cell))
        rows.append((_codes(code_cell)[0], int(rule_cell), result, classes))
    return rows


def test_tb2_is_spec_5_2_with_r3_area_unmapped():
    """SPEC-WX WX-3 adds `R3_AREA_UNMAPPED` (UNKNOWN, NO_SOURCE) at its SPEC-001 5.2 position."""
    spec_rows = _spec_reason_rows()
    assert len(spec_rows) == 22
    expected = list(spec_rows)
    assert ("R3_AREA_UNMAPPED", 3, "UNKNOWN", frozenset({"NO_SOURCE"})) in expected
    actual = [(code, *entry) for code, entry in tables.REASON_CODES.items()]
    assert actual == expected
    assert tables.REASON_CODES["R1_DUSK_UNAVAILABLE"].reason_classes == {"SOURCE_ERROR", "NO_SOURCE"}


@pytest.mark.parametrize("code", ["R3_UNMAPPED", "R3_UNKNOWN", "r1_within_limit", "",
                                  " R1_WITHIN_LIMIT", "R1_WITHIN_LIMIT\n"])
def test_looking_up_a_code_outside_tb2_is_an_error(code):
    assert code not in tables.REASON_CODES
    with pytest.raises(ValueError) as error:
        tables.reason_code_entry(code)
    assert "TB-2" in str(error.value)
    with pytest.raises(KeyError):
        tables.REASON_CODES[code]


@pytest.mark.parametrize("code", [None, 1, ("R1_WITHIN_LIMIT",)])
def test_looking_up_a_non_string_code_is_an_error(code):
    with pytest.raises(ValueError):
        tables.reason_code_entry(code)


def test_reason_code_entry_returns_the_tb2_row():
    for code, entry in tables.REASON_CODES.items():
        assert tables.reason_code_entry(code) is entry


def test_tb2_rows_are_consistent_with_results_and_rules():
    """H-4: UNKNOWN rows and only UNKNOWN rows allow reason classes; every class is a TB-1 class;
    rule 5 has only PASS and FAIL; rules 1 to 4 each have a PASS, a FAIL and an UNKNOWN row."""
    by_rule: dict[int, set[str]] = {}
    for entry in tables.REASON_CODES.values():
        assert entry.result in ("PASS", "FAIL", "UNKNOWN")
        assert type(entry.rule_id) is int and 1 <= entry.rule_id <= 5
        assert isinstance(entry.reason_classes, frozenset)
        assert bool(entry.reason_classes) == (entry.result == "UNKNOWN")
        assert entry.reason_classes <= set(tables.REASON_CLASSES)
        by_rule.setdefault(entry.rule_id, set()).add(entry.result)
    assert by_rule == {1: {"PASS", "FAIL", "UNKNOWN"}, 2: {"PASS", "FAIL", "UNKNOWN"},
                       3: {"PASS", "FAIL", "UNKNOWN"}, 4: {"PASS", "FAIL", "UNKNOWN"},
                       5: {"PASS", "FAIL"}}
    for code, entry in tables.REASON_CODES.items():
        assert code.startswith(f"R{entry.rule_id}_")


def test_every_unknown_code_has_guidance_for_each_allowed_class():
    """H-4: an UNKNOWN RuleResult can always be given its guidance (V-4 depends on it)."""
    for entry in tables.REASON_CODES.values():
        for reason_class in entry.reason_classes:
            assert tables.guidance(entry.rule_id, reason_class) == tables.GUIDANCE[
                (entry.rule_id, reason_class)]


def test_the_tables_cannot_be_changed_at_run_time():
    with pytest.raises(TypeError):
        tables.REASON_CODES["R3_AREA_UNMAPPED"] = tables.ReasonCode(3, "UNKNOWN", frozenset())
    with pytest.raises(TypeError):
        tables.GUIDANCE[(5, "NO_SOURCE")] = "x"
    with pytest.raises(TypeError):
        tables.REASON_CLASSES["X"] = "x"
    with pytest.raises(AttributeError):
        tables.REASON_CODES["R1_WITHIN_LIMIT"].reason_classes.add("NO_SOURCE")
    for mapping in (texts.TX_REST_POLICY, texts.ROUTE_ERROR_TEXTS, texts.ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP,
                    texts.CONFLICT_FIELD_LABELS, texts.TX_CHG, texts.TX_ALT, texts.TX_REASON,
                    tables.SOURCE_TYPES, tables.DEADLINE_LABELS, tables.TRIP_TYPE_LABELS,
                    tables.CATEGORY_NAMES, tables.CHECKPOINT_KIND_LABELS):
        with pytest.raises(TypeError):
            mapping["x"] = "x"


# ================================================================ AC(3): guidance

def test_guidance_returns_the_spec_text_for_every_pair_in_5_3():
    for (rule_id, reason_class), text in _spec_guidance().items():
        assert tables.guidance(rule_id, reason_class) == text


def test_guidance_for_any_other_pair_is_an_error():
    listed = set(_spec_guidance())
    classes = list(tables.REASON_CLASSES) + ["UNKNOWN", "PASS", "no_source", ""]
    checked = 0
    for rule_id in range(0, 7):
        for reason_class in classes:
            if (rule_id, reason_class) in listed:
                continue
            with pytest.raises(ValueError) as error:
                tables.guidance(rule_id, reason_class)
            assert "TB-3" in str(error.value)
            checked += 1
    assert checked == 7 * len(classes) - 11


@pytest.mark.parametrize("rule_id, reason_class", [(True, "NO_SOURCE"), ("4", "NO_SOURCE"),
                                                    (4.0, "NO_SOURCE"), (4, None), (None, None)])
def test_guidance_rejects_wrong_types(rule_id, reason_class):
    """`True == 1` in Python; a bool must not find rule 1's guidance."""
    with pytest.raises(TypeError):
        tables.guidance(rule_id, reason_class)


# ================================================================ AC(4): SPEC-CON 4.4(b) verbatim
# Method: the expected values are read from derivation-spec-con.md 4.4(b) and
# derivation-spec-val.md 4.3 by table row ID; the field names are also written out below.

SINGLE_TEXTS = {
    "TX-Q-START": ("TX_Q_START", set()),
    "TX-Q-ENTRY": ("TX_Q_ENTRY", {"road_name"}),
    "TX-Q-TRIP": ("TX_Q_TRIP", set()),
    "TX-Q-BDUR": ("TX_Q_BDUR", {"source_text"}),
    "TX-Q-DDUR": ("TX_Q_DDUR", set()),
    "TX-Q-DINT": ("TX_Q_DINT", set()),
    "TX-Q-DIR-PLACE": ("TX_Q_DIR_PLACE", {"source_text"}),
    "TX-BREAK-ENDPOINT": ("TX_BREAK_ENDPOINT", {"source_text"}),
    "TX-REFUEL-UNSUPPORTED": ("TX_REFUEL_UNSUPPORTED", {"source_text"}),
    "TX-PLANNER-UNAVAILABLE": ("TX_PLANNER_UNAVAILABLE", set()),
    "TX-CONFLICT": ("TX_CONFLICT", {"free_text_value", "field_label"}),
    "TX-CONFLICT-GPX": ("TX_CONFLICT_GPX", {"free_text_value"}),
    "TX-EVAL-FAIL": ("TX_EVAL_FAIL", {"step"}),
    "TX-INF-SUMMARY": ("TX_INF_SUMMARY", {"n"}),
    "TX-INF-RULE": ("TX_INF_RULE", {"rule_id", "count"}),
}


@pytest.mark.parametrize("row_id", sorted(SINGLE_TEXTS))
def test_4_4b_single_texts_are_verbatim_with_their_field_names(row_id):
    name, field_names = SINGLE_TEXTS[row_id]
    constant = getattr(texts, name)
    assert constant == _con_rows()[row_id][1]
    assert _fields(constant) == field_names


def test_4_4b_table_has_no_row_without_a_check():
    covered = set(SINGLE_TEXTS) | {"TX-STEP-\\*", "TX-CHG-\\*", "TX-CPLABEL", "TX-ALT-R1～R4",
                                   "TX-EXPL-\\*", "TX-REASON-\\*"}
    assert set(_con_rows()) == covered


def test_tx_q_trip_options_and_conflict_labels():
    usage = _con_rows()["TX-Q-TRIP"][0]
    assert re.findall(r"TX-OPT-ONE「(.*?)」", usage) == [texts.TX_OPT_ONE]
    assert re.findall(r"TX-OPT-ROUND「(.*?)」", usage) == [texts.TX_OPT_ROUND]
    assert (texts.TX_OPT_ONE, texts.TX_OPT_ROUND) == (tables.TRIP_TYPE_LABELS["one_way"],
                                                      tables.TRIP_TYPE_LABELS["round_trip"])
    usage = _con_rows()["TX-CONFLICT"][0]
    labels = usage.split("`{field_label}`：")[1].split("、")
    assert list(texts.CONFLICT_FIELD_LABELS.values()) == labels
    # The keys are ConflictNotice `field` (SPEC-001 4.1) without `target_gpx_ref`, in enum order.
    (field_line,) = [line for line in SPEC.splitlines() if line.startswith("| `field` | enum")]
    enum = _codes(field_line.split(" | ")[3].split("。")[0])
    assert list(texts.CONFLICT_FIELD_LABELS) == [f for f in enum if f != "target_gpx_ref"]


def test_tx_step_values():
    steps = [texts.TX_STEP_CATALOG, texts.TX_STEP_COVERAGE, texts.TX_STEP_ETA, texts.TX_STEP_FUEL,
             texts.TX_STEP_RULES]
    assert _quoted(_con_rows()["TX-STEP-\\*"][1]) == steps
    assert [_fields(s) for s in steps] == [set(), set(), {"time"}, {"time"}, {"time"}]
    assert texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_CATALOG) == "評估在路線目錄的準備失敗或中止。"


def test_tx_chg_pieces():
    cell = _con_rows()["TX-CHG-\\*"][1]
    assert re.findall(r"`([a-z_]+)`「(.*?)」", cell) == list(texts.TX_CHG.items())
    (kind_line,) = [line for line in SPEC.splitlines()
                    if line.startswith("| `kind` | enum | 否 | `add_refuel`")]
    assert list(texts.TX_CHG) == _codes(kind_line.split(" | ")[3])
    assert {k: _fields(v) for k, v in texts.TX_CHG.items()} == {
        "add_refuel": {"name"}, "remove_refuel": {"name"}, "add_break": {"name", "to_min"},
        "remove_break": {"name"}, "change_break_duration": {"name", "from_min", "to_min"}}
    assert "沒有分隔字元" in _con_rows()["TX-CHG-\\*"][0] and texts.TX_CHG_SEPARATOR == ""


def test_tx_cplabel_rule():
    cell = _con_rows()["TX-CPLABEL"][1]
    assert _quoted(cell) == [texts.TX_CPLABEL_FUEL_STATION_SUFFIX]
    assert _fields(texts.TX_CPLABEL_FUEL_STATION_SUFFIX) == {"checkpoint_id"}
    label = texts.checkpoint_label
    assert label("合成站 A", "fuel_station", "R01-CP03") == "合成站 A"
    assert label(None, "fuel_station", "R01-CP03") == "加油站（R01-CP03）"
    for kind, text in tables.CHECKPOINT_KIND_LABELS.items():
        if kind != "fuel_station":
            assert label(None, kind, "R01-CP01") == text
    with pytest.raises(ValueError):
        label(None, "gas", "R01-CP01")
    with pytest.raises(TypeError):
        label(3, "start", "R01-CP01")
    with pytest.raises(TypeError):
        label(None, "fuel_station", None)


def test_tx_alt_texts():
    cell = _con_rows()["TX-ALT-R1～R4"][1]
    assert [(int(n), t) for n, t in re.findall(r"R(\d)「(.*?)」", cell)] == list(texts.TX_ALT.items())
    assert all(_fields(t) == set() for t in texts.TX_ALT.values())


def test_tx_expl_pieces():
    cell = _con_rows()["TX-EXPL-\\*"][1]
    pieces = re.findall(r"(S\d[a-z]?)(?:（[^「」]*）)?「(.*?)」", cell)
    assert pieces == [("S1", texts.TX_EXPL_S1), ("S2a", texts.TX_EXPL_S2A), ("S2b", texts.TX_EXPL_S2B),
                      ("S3", texts.TX_EXPL_S3), ("S3r", texts.TX_EXPL_S3R), ("S4", texts.TX_EXPL_S4),
                      ("S5", texts.TX_EXPL_S5)]
    assert "S2b（終點的 ETA 是 `null`）" in cell and "S3r（有道路名稱）" in cell
    tail = cell.split(texts.TX_EXPL_S5)[1]
    assert _quoted(tail) == [texts.TX_EXPL_RULE_ITEM, texts.TX_EXPL_LIST_SEPARATOR]
    assert [_fields(t) for t in (texts.TX_EXPL_S1, texts.TX_EXPL_S2A, texts.TX_EXPL_S2B,
                                 texts.TX_EXPL_S3, texts.TX_EXPL_S3R, texts.TX_EXPL_S4,
                                 texts.TX_EXPL_S5, texts.TX_EXPL_RULE_ITEM)] == [
        {"plan_status"}, {"departure", "eta_typ", "eta_safe", "time_limit", "margin"},
        {"departure"}, {"distance_km"}, {"distance_km", "roads"}, {"names"}, {"rules"}, {"n"}]


REASON_FIELDS = {
    "R1_WITHIN_LIMIT": {"eta_safe_end", "time_limit"},
    "R1_OVER_LATEST_ARRIVAL": {"eta_safe_end", "deadline_label", "latest_arrival"},
    "R1_OVER_CIVIL_DUSK": {"eta_safe_end", "civil_dusk"},
    "R1_DUSK_UNAVAILABLE": {"eta_safe_end", "deadline_label", "latest_arrival"},
    "R1_ETA_UNKNOWN": {"eta_unknown_detail"},
    "R2_ETA_UNKNOWN": {"eta_unknown_detail"},
    "R2_FUEL_OK": {"reserve_l"},
    "R2_BELOW_RESERVE": {"cp", "fuel_l", "reserve_l"},
    "R2_STATION_CLOSED": {"cp", "arrival_typ", "arrival_safe"},
    "R2_STATION_HOURS_UNKNOWN": {"cp"},
    "R2_PROFILE_INCOMPLETE": {"missing"},
    "R4_NO_EVENT": {"plan_date"},
    "R4_ROAD_EVENT": {"n"},
    "R4_NO_SOURCE": set(),
    "R5_TRACEABLE": set(),
    "R5_UNTRACEABLE": {"k"},
}


def test_tx_reason_templates_equal_spec_val_4_3():
    expected = {}
    for code_cell, text in _val_rows().items():
        for code in _codes(code_cell) if code_cell.startswith("`") else []:
            expected[code] = text.split("（")[0] if code in ("R2_FUEL_OK", "R2_PROFILE_INCOMPLETE") else text
    not_rule3 = {c: t for c, t in texts.TX_REASON.items() if tables.REASON_CODES[c].rule_id != 3}
    assert not_rule3 == expected
    assert {code: _fields(t) for code, t in not_rule3.items()} == REASON_FIELDS
    # Every reason code of rules 1, 2, 4 and 5 has a SPEC-VAL 4.3 template; rule 3's come from
    # SPEC-WX DD-WX-13 (W-CON-WX) and are compared with it in test_plan_wx.py.
    assert set(not_rule3) == {c for c, e in tables.REASON_CODES.items() if e.rule_id != 3}
    assert set(texts.TX_REASON) == set(tables.REASON_CODES)


def test_tx_reason_variants_and_parts():
    rows = _val_rows()
    fuel_ok = rows["`R2_FUEL_OK`"]
    assert "沒有計畫加油站時省略「，計畫加油站…」一句，改以「。」結尾" in fuel_ok
    full = texts.TX_REASON["R2_FUEL_OK"]
    assert texts.TX_REASON_R2_FUEL_OK_NO_STATIONS == full[: full.index("，計畫加油站")] + "。"
    assert _fields(texts.TX_REASON_R2_FUEL_OK_NO_STATIONS) == {"reserve_l"}
    assert _quoted(rows["`R2_PROFILE_INCOMPLETE`"].split("（`{missing}`")[1]) == [
        texts.TX_REASON_MISSING_TANK, texts.TX_REASON_MISSING_CONSUMPTION, texts.TX_REASON_MISSING_BOTH]
    detail = rows["ETA 未知的細節（`eta_unknown_detail`）"]
    assert _quoted(detail) == [texts.TX_REASON_ETA_DETAIL_PART, texts.TX_REASON_ETA_DETAIL_SEPARATOR]
    assert _fields(texts.TX_REASON_ETA_DETAIL_PART) == {"category_name", "k"}
    assert "依 C1、C2、C3" in detail
    assert texts.TX_REASON_ETA_DETAIL_PART.format(category_name=tables.CATEGORY_NAMES["C2"], k=3) == (
        "中曲率（一般彎道）的路段配速資料還差 3 個路段")


FIELDS_5_5 = {
    "TX_LEG_LENGTH_DIFF": {"leg_length_diff_pct"},
    "TX_COVERAGE_POSITIVE": {"ridden_share_pct"},
    "TX_BREAK_PLACE_QUESTION": {"source_text"},
    "TX_BREAK_DIRECTION_QUESTION": {"source_text"},
    "TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN": {"source_text"},
    "TX_BREAK_UNPLACEABLE": {"source_text"},
}


def _all_text_values():
    """(name, text) for every text constant in plan.texts, including mapping values."""
    for name in dir(texts):
        value = getattr(texts, name)
        if not name.isupper() or name.startswith("_"):
            continue
        if isinstance(value, str):
            yield name, value
        elif hasattr(value, "items"):
            for key, item in value.items():
                for i, text in enumerate(item if isinstance(item, tuple) else (item,)):
                    yield f"{name}[{key!r}][{i}]", text


def test_every_text_formats_with_exactly_its_field_names():
    for name, text in _all_text_values():
        assert isinstance(text, str), name
        fields = _fields(text)
        assert all(re.fullmatch(r"[a-z_]+", f) for f in fields), name
        filled = text.format(**{f: "值" for f in fields})
        assert "{" not in filled and "}" not in filled, name
    for name, field_names in FIELDS_5_5.items():
        assert _fields(getattr(texts, name)) == field_names
    assert _fields(texts.ROUTE_ERROR_TEXTS["not_in_gazetteer"].message) == {"unresolved"}
    with pytest.raises(KeyError):
        texts.TX_CONFLICT.format(free_text_value="x")


def test_texts_have_no_backticks_or_surrounding_spaces():
    for name, text in _all_text_values():
        assert text or name == "TX_CHG_SEPARATOR", name
        assert "`" not in text and text == text.strip(), name


TEXT_CONSTANT_NAMES = {
    "TX_RIGHT_OF_WAY_ROUTING", "TX_RIGHT_OF_WAY_GPX_OR_TRIP", "TX_LEG_LENGTH_DIFF",
    "TX_COVERAGE_POSITIVE", "TX_COVERAGE_ZERO", "TX_COVERAGE_NULL", "TX_ETA_NOTE",
    "TX_DEFAULT_MARGIN", "TX_OUTBOUND_HIGH_RAIN", "TX_EVALUATION_FAILED", "TX_REST_POLICY",
    "TX_INPUT_GUARD", "TX_FORECAST_PERIOD_NOTE", "ROUTE_ERROR_CODES", "ROUTE_ERROR_TEXTS",
    "TX_GUARD_FILE",  # decision-20261120-issue29-qda R-29-3; compared verbatim in test_plan_con2
    "ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP", "TX_BREAK_PLACE_QUESTION", "TX_BREAK_DIRECTION_QUESTION",
    "TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN", "TX_BREAK_UNPLACEABLE", "TX_OPT_TURNAROUND",
    "TX_OPT_NO_BREAK", "TX_OPT_OUTBOUND", "TX_OPT_RETURN",
    *(name for name, _ in SINGLE_TEXTS.values()),
    "TX_OPT_ONE", "TX_OPT_ROUND", "CONFLICT_FIELD_LABELS", "TX_STEP_CATALOG", "TX_STEP_COVERAGE",
    "TX_STEP_ETA", "TX_STEP_FUEL", "TX_STEP_RULES", "TX_CHG", "TX_CHG_SEPARATOR",
    "TX_CPLABEL_FUEL_STATION_SUFFIX", "TX_ALT", "TX_EXPL_S1", "TX_EXPL_S2A", "TX_EXPL_S2B",
    "TX_EXPL_S3", "TX_EXPL_S3R", "TX_EXPL_S4", "TX_EXPL_S5", "TX_EXPL_RULE_ITEM",
    "TX_EXPL_LIST_SEPARATOR", "TX_REASON", "TX_REASON_R2_FUEL_OK_NO_STATIONS",
    "TX_REASON_MISSING_TANK", "TX_REASON_MISSING_CONSUMPTION", "TX_REASON_MISSING_BOTH",
    "TX_REASON_ETA_DETAIL_PART", "TX_REASON_ETA_DETAIL_SEPARATOR",
    # SPEC-WX DD-WX-13 (WX-3); compared verbatim in test_plan_wx.py
    "TX_EV_AREA_COVERAGE", "TX_EV_FORECAST_COVERAGE", "TX_EV_FORECAST_HOURS_SEPARATOR",
}


def test_texts_module_has_no_text_constant_that_is_not_checked_above():
    """Every public constant of plan.texts is one of the texts compared with a source above."""
    public = {n for n in dir(texts) if n.isupper() and not n.startswith("_")}
    assert public == TEXT_CONSTANT_NAMES


# ================================================================ TB-4 to TB-7

def test_tb4_source_types_equal_spec_6():
    rows = [row for row in _rows(SPEC_6) if len(row) == 5 and row[0].startswith("`")]
    expected = {}
    for type_cell, _label, time_cell, _color, _use in rows:
        named = re.findall(r"`([a-z_]+)` 必填", time_cell)
        expected[_codes(type_cell)[0]] = named[0] if named and named[0] != "version" else None
        if "`version` 必填" in time_cell:
            assert _codes(type_cell)[0] in tables.VERSION_REQUIRED_SOURCE_TYPES
    assert dict(tables.SOURCE_TYPES) == expected
    assert len(expected) == 5 and tables.VERSION_REQUIRED_SOURCE_TYPES == {"local_config"}
    assert set(tables.SOURCE_TIME_FIELDS) == {v for v in expected.values() if v}


def test_tb5_evidence_ids_equal_spec_6_with_ev_area():
    """SPEC-WX WX-3 adds `EV-AREA` at its SPEC-001 6 position."""
    rows = [row for row in _rows(SPEC_6) if len(row) == 4 and row[0].startswith("`EV-")]
    spec_ids = [re.findall(r"`(EV-[A-Z0-9-]+)`", row[0])[0] for row in rows]
    assert len(spec_ids) == 8
    assert "EV-AREA" in spec_ids
    assert list(tables.EVIDENCE_IDS) == spec_ids
    for evidence_id in tables.EVIDENCE_IDS + ("EV-X1-2",):
        assert re.search(tables.EVIDENCE_ID_PATTERN, evidence_id)
    for bad in ("EV-", "EV-eta", "ev-ETA", "XEV-ETA", "EV-ETA\n", "EV-ETA ", "EV_ETA", "EV-ＥＴＡ"):
        assert re.search(tables.EVIDENCE_ID_PATTERN, bad) is None, bad


def test_tb6_labels():
    assert "介面顯示為「最晚回到出發點時間」；單向行程顯示為「最晚抵達終點時間」" in SPEC
    assert dict(tables.DEADLINE_LABELS) == {"round_trip": "最晚回到出發點時間",
                                            "one_way": "最晚抵達終點時間"}
    assert set(tables.DEADLINE_LABELS) == set(tables.TRIP_TYPE_LABELS) == set(contract_schemas.TRIP_TYPES)
    assert dict(tables.TRIP_TYPE_LABELS) == {"one_way": "單向", "round_trip": "來回"}
    (u5,) = [line for line in _read(UI0_TABLE).splitlines() if line.startswith("| U-5 |")]
    assert "、".join(tables.CATEGORY_NAMES.values()) + "。" in u5
    assert list(tables.CATEGORY_NAMES) == contract_schemas.CATEGORIES
    assert dict(tables.CHECKPOINT_KIND_LABELS) == {"start": "起點", "end": "終點", "turnaround": "折返點",
                                                   "fuel_station": "加油站", "waypoint": "途經點"}


def test_tb7_settings():
    assert tables.PLAN_SCHEMA_VERSION == "0.2"
    assert "這一版是 `\"0.2\"`" in SPEC
    assert (tables.CANDIDATE_STEP_MIN, tables.MAX_REPLANS) == (15, 2)
    assert type(tables.CANDIDATE_STEP_MIN) is int and type(tables.MAX_REPLANS) is int


def test_package_exports():
    for name in plan.__all__:
        assert hasattr(plan, name), name
    assert plan.guidance is tables.guidance and plan.fmt_time is display.fmt_time
    assert plan.texts is texts


# ================================================================ AC(5): DF-1 to DF-7

TZ_PLUS_8 = timezone(timedelta(hours=8))


def test_df1_examples_from_the_ticket():
    assert display.fmt_time("2026-11-20T10:15:59+08:00") == "10:15"
    assert display.fmt_time(datetime(2026, 11, 20, 10, 15, 59, tzinfo=TZ_PLUS_8)) == "10:15"
    assert display.fmt_time(datetime(2026, 11, 20, 2, 15, tzinfo=timezone.utc)) == "10:15"
    with pytest.raises(ValueError):
        display.fmt_time(datetime(2026, 11, 20, 10, 15))


def test_df1_more_cases():
    f = display.fmt_time
    assert f("2026-11-20T10:15:59.999999+08:00") == "10:15"  # seconds are dropped, not rounded
    assert f("2026-11-20T23:59:59.9+08:00") == "23:59"
    assert f("2026-11-20T00:00:00+08:00") == "00:00"
    assert f("2026-11-20T09:05:00+08:00") == "09:05"
    assert f(datetime(2026, 11, 20, 17, 30, tzinfo=timezone(timedelta(hours=-5)))) == "06:30"
    assert f(datetime(2026, 11, 20, 20, 0, tzinfo=timezone.utc)) == "04:00"  # next day in +08:00
    for bad in ("2026-11-20T10:15:59", "2026-11-20T02:15:59+00:00", "2026-11-20T02:15:59Z",
                "2026-11-20 10:15:59+08:00", "2026-11-20T10:15+08:00", "2026-11-20T10:15:59+08:00\n",
                "２０２６-11-20T10:15:59+08:00", "10:15", ""):
        with pytest.raises(ValueError):
            f(bad)
    for not_real in ("2026-02-30T10:15:00+08:00", "2026-11-20T24:00:00+08:00",
                     "2026-11-20T10:60:00+08:00"):
        with pytest.raises(ValueError):
            f(not_real)
    for wrong_type in (date(2026, 11, 20), 1763604900, None, True):
        with pytest.raises(TypeError):
            f(wrong_type)


def test_df2_minutes():
    f = display.fmt_minutes
    assert f(119) == "1"
    assert (f(0), f(59), f(60), f(120), f(3599), f(3600)) == ("0", "0", "1", "2", "59", "60")
    assert (f(119.999), f(120.0), f(0.0), f(-0.0)) == ("1", "2", "0", "0")
    assert f(10 ** 12) == str(10 ** 12 // 60)
    # floor of the exact value, not of a rounded float quotient
    just_below = math.nextafter(120.0, 0.0)
    assert f(just_below) == "1"
    for negative in (-1, -0.001, -60):
        with pytest.raises(ValueError):
            f(negative)


NUMBER_FORMATS = (display.fmt_minutes, display.fmt_pct, display.fmt_pct1, display.fmt_km,
                  display.fmt_liters)


@pytest.mark.parametrize("fmt", NUMBER_FORMATS)
def test_non_finite_bool_and_non_numbers_are_errors(fmt):
    for value in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            fmt(value)
    for value in (True, False, "12", None, [1], complex(1, 0)):
        with pytest.raises(TypeError):
            fmt(value)


def test_df3_df4_percentages():
    assert display.fmt_pct(2.5) == "3"
    assert display.fmt_pct(2.45) == "2"
    assert display.fmt_pct1(2.45) == "2.5"
    assert (display.fmt_pct(0.5), display.fmt_pct(1.5), display.fmt_pct(73), display.fmt_pct(73.0),
            display.fmt_pct(99.5), display.fmt_pct(0)) == ("1", "2", "73", "73", "100", "0")
    assert (display.fmt_pct1(3), display.fmt_pct1(2.44), display.fmt_pct1(0.05),
            display.fmt_pct1(2.35), display.fmt_pct1(1e-7)) == ("3.0", "2.4", "0.1", "2.4", "0.0")


def test_df5_df6_kilometres_and_litres():
    assert display.fmt_km(12345) == "12.3"
    assert display.fmt_km(12350) == "12.4"
    assert (display.fmt_km(0), display.fmt_km(49), display.fmt_km(50), display.fmt_km(1000),
            display.fmt_km(12349.99), display.fmt_km(250000.0)) == (
        "0.0", "0.0", "0.1", "1.0", "12.3", "250.0")
    assert (display.fmt_liters(3), display.fmt_liters(2.25), display.fmt_liters(2.35),
            display.fmt_liters(12.04), display.fmt_liters(0.05)) == ("3.0", "2.3", "2.4", "12.0", "0.1")


def test_df7_dates():
    assert display.fmt_date(date(2026, 11, 20)) == "2026-11-20"
    assert display.fmt_date("2026-11-20") == "2026-11-20"
    assert display.fmt_date(date(2026, 1, 2)) == "2026-01-02"
    for bad in ("2026-02-30", "2026-1-2", "2026-11-20\n", "2026/11/20", "20261120", ""):
        with pytest.raises(ValueError):
            display.fmt_date(bad)
    for wrong_type in (datetime(2026, 11, 20, 10, 0, tzinfo=TZ_PLUS_8), 20261120, None):
        with pytest.raises(TypeError):
            display.fmt_date(wrong_type)


def test_sc1_patterns_used_by_df1_and_df7():
    assert re.search(display.DATETIME_PATTERN, "2026-11-20T10:15:59.5+08:00")
    assert re.search(display.DATETIME_PATTERN, "2026-11-20T10:15:59+08:00\n") is None
    assert re.search(display.DATE_PATTERN, "2026-11-20")
    assert re.search(display.DATE_PATTERN, "2026-11-20\n") is None


def test_error_messages_do_not_echo_the_value():
    """DD-CON-2: messages name the format and the rule, not the input."""
    cases = [
        (display.fmt_time, "2031-07-19T13:47:22+09:00", ("2031", "13:47", "+09:00")),
        (display.fmt_time, "2031-02-30T13:47:22+08:00", ("2031", "13:47")),
        (display.fmt_time, datetime(2031, 7, 19, 13, 47), ("2031", "13:47", "13")),
        (display.fmt_minutes, -98765.4321, ("98765", "4321")),
        (display.fmt_pct, "73.4567", ("73.4567",)),
        (display.fmt_date, "2031-02-30", ("2031",)),
        (tables.guidance, (9, "NO_SOURCE"), ("9",)),
        (tables.reason_code_entry, "R3_AREA_NOT_A_CODE", ("R3_AREA_NOT_A_CODE", "AREA")),
        (texts.checkpoint_label, (None, "secret_kind_7731", "R01-CP03"), ("secret", "7731")),
    ]
    for function, argument, fragments in cases:
        arguments = argument if isinstance(argument, tuple) else (argument,)
        with pytest.raises((TypeError, ValueError)) as error:
            function(*arguments)
        message = str(error.value)
        for fragment in fragments:
            assert fragment not in message, (function.__name__, message)
        assert error.value.__cause__ is None


# ---------------------------------------------------------------- R1-28-01: fixed-table lookups

SENTINELS = ("SYNTHETIC_SENTINEL_7731", (9, "SYNTHETIC_SENTINEL_7731"), 7731, ("SENTINEL", 7731))


def _public_values():
    """(qualified name, value) of every public constant of plan, plan.tables and plan.texts."""
    seen = {}
    for module, prefix in ((plan, "plan"), (tables, "plan.tables"), (texts, "plan.texts")):
        for name in dir(module):
            if name.startswith("_"):
                continue
            value = getattr(module, name)
            if isinstance(value, (Mapping, tuple, list, frozenset, set)) and not isinstance(value, type):
                seen.setdefault(id(value), (f"{prefix}.{name}", value))
    return list(seen.values())


def _public_mappings():
    return [(name, value) for name, value in _public_values() if isinstance(value, Mapping)]


def test_the_public_mappings_are_all_fixed_tables():
    """Every public mapping of the package is a FixedTable (no dict or MappingProxyType that would
    raise a KeyError carrying the key)."""
    mappings = _public_mappings()
    names = {name.rsplit(".", 1)[1] for name, _ in mappings}
    assert names == {
        "REASON_CLASSES", "REASON_CODES", "GUIDANCE", "SOURCE_TYPES", "DEADLINE_LABELS",
        "TRIP_TYPE_LABELS", "CATEGORY_NAMES", "CHECKPOINT_KIND_LABELS", "TX_REST_POLICY",
        "ROUTE_ERROR_TEXTS", "ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP", "CONFLICT_FIELD_LABELS", "TX_CHG",
        "TX_ALT", "TX_REASON"}
    for name, value in mappings:
        assert isinstance(value, plan.FixedTable), name
        assert not isinstance(value, (dict, MappingProxyType)), name


def _assert_no_echo(error: BaseException, where: str) -> None:
    shown = [str(error), repr(error), repr(error.args)]
    shown += [str(arg) for arg in error.args]
    for text in shown:
        assert "SENTINEL" not in text and "7731" not in text, (where, text)
    assert error.__cause__ is None and error.__context__ is None, where


@pytest.mark.parametrize("sentinel", SENTINELS, ids=repr)
def test_a_missing_key_in_any_public_table_does_not_echo_the_key(sentinel):
    """DD-CON-2 (R1-28-01): t[missing] raises a KeyError whose str, repr and args hold no part of
    the key. The error is a KeyError (and LookupError), as before."""
    for name, table in _public_mappings():
        with pytest.raises(KeyError) as error:
            table[sentinel]
        assert isinstance(error.value, plan.FixedTableKeyError), name
        assert isinstance(error.value, LookupError), name
        _assert_no_echo(error.value, name)
        assert name.rsplit(".", 1)[1] in str(error.value), name  # the message names the table


def test_the_reviewer_reproduction_no_longer_echoes():
    for lookup in (lambda: plan.REASON_CODES["SYNTHETIC_SENTINEL_7731"],
                   lambda: plan.GUIDANCE[9, "SYNTHETIC_SENTINEL_7731"]):
        with pytest.raises(KeyError) as error:
            lookup()
        _assert_no_echo(error.value, "reproduction")


def test_public_sequences_do_not_echo_a_missing_value():
    for name, value in _public_values():
        if isinstance(value, tuple) and not isinstance(value, Mapping):
            with pytest.raises(ValueError) as error:
                value.index("SYNTHETIC_SENTINEL_7731")
            _assert_no_echo(error.value, name)
            with pytest.raises(IndexError) as error:
                value[7731]
            _assert_no_echo(error.value, name)


def test_present_keys_behave_as_before_in_every_public_table():
    """`t[k]`, `t.get(k)`, `k in t`, iteration order, len and equality are unchanged for the keys
    that are in the table; a missing key gives get() -> default and `in` -> False."""
    marker = object()
    for name, table in _public_mappings():
        items = list(table.items())
        assert items and len(table) == len(items), name
        assert list(table) == [key for key, _ in items] == list(table.keys()), name
        assert list(table.values()) == [value for _, value in items], name
        for key, value in items:
            assert table[key] is value and table.get(key) is value and table.get(key, marker) is value
            assert key in table, name
        for sentinel in SENTINELS:
            assert sentinel not in table, name
            assert table.get(sentinel) is None and table.get(sentinel, marker) is marker, name
        assert table == dict(items) and dict(table) == dict(items), name
        with pytest.raises(TypeError):
            table[items[0][0]] = items[0][1]
        with pytest.raises(TypeError):
            del table[items[0][0]]
        with pytest.raises(AttributeError):
            table.extra = 1
    assert list(tables.REASON_CODES)[0] == "R1_WITHIN_LIMIT"
    assert list(tables.REASON_CODES)[-1] == "R5_UNTRACEABLE"
    assert list(tables.GUIDANCE)[0] == (1, "SOURCE_ERROR")


def test_fixed_table_takes_a_private_copy():
    source = {"a": 1}
    table = plan.FixedTable("TEST", source)
    source["b"] = 2
    assert list(table) == ["a"] and repr(table) == "FixedTable(TEST)"


# ================================================================ AC(6): imports, files, logging

ALLOWED_THIRD_PARTY = ("jsonschema",)
ALLOWED_PROJECT = ("moto_copilot.plan", "moto_copilot.contracts.schemas")
FORBIDDEN_STDLIB = {"logging", "os", "pathlib", "io", "shutil", "tempfile", "socket", "ssl", "urllib",
                    "http", "ftplib", "smtplib", "subprocess", "importlib", "builtins", "pickle",
                    "shelve", "sqlite3", "glob", "fileinput", "asyncio", "multiprocessing"}
FORBIDDEN_NAMES = {"open", "print", "exec", "eval", "compile", "__import__", "breakpoint", "input"}
FORBIDDEN_ATTRIBUTES = {"write", "write_text", "write_bytes", "writelines", "open", "mkdir",
                        "makedirs", "unlink", "remove", "rename", "touch", "import_module",
                        "basicConfig", "getLogger"}


def _plan_imports(source: str, module: str) -> list[str]:
    """Module names imported by a module of moto_copilot.plan (relative imports resolved). For
    `from X import Y` the name is X.Y, so `from moto_copilot.contracts import validate` is caught."""
    package = module.split(".")[:-1]
    names = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                prefix = ".".join(package[: len(package) - (node.level - 1)])
                base = f"{prefix}.{base}" if base else prefix
            names += [f"{base}.{alias.name}" for alias in node.names]
    return names


def _import_violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in ALLOWED_PROJECT):
                bad.append(name)
        elif top in FORBIDDEN_STDLIB:
            bad.append(name)
        elif top not in sys.stdlib_module_names and top not in ALLOWED_THIRD_PARTY:
            bad.append(name)
    return bad


def _io_violations(source: str) -> list[str]:
    bad = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            bad.append(node.id)
        elif isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRIBUTES:
            bad.append("." + node.attr)
    return bad


def test_the_static_checker_catches_what_it_must():
    source = """
from __future__ import annotations
import re, math, decimal, datetime
from . import tables
from .texts import TX_Q_START
from moto_copilot.contracts.schemas import CATEGORIES
from moto_copilot.contracts import schemas
import jsonschema
from .. import pace
from ..contracts import validate
from moto_copilot.contracts import validate as v2
import moto_copilot.validator
import moto_copilot.planner.llm
import anthropic
import httpx
import logging
import os.path
from pathlib import Path
import importlib
log = logging.getLogger(__name__)
f = open("x", "w")
f.write("x")
Path("x").write_text("x")
print("x")
"""
    names = _plan_imports(source, "moto_copilot.plan.display")
    assert sorted(_import_violations(names)) == sorted([
        "moto_copilot.pace", "moto_copilot.contracts.validate", "moto_copilot.contracts.validate",
        "moto_copilot.validator", "moto_copilot.planner.llm", "anthropic", "httpx", "logging",
        "os.path", "pathlib.Path", "importlib"])
    assert "moto_copilot.plan.tables" in names and "moto_copilot.plan.texts.TX_Q_START" in names
    assert sorted(_io_violations(source)) == sorted(["open", "print", ".getLogger", ".write",
                                                     ".write_text"])


def _plan_modules() -> list[Path]:
    return sorted(PLAN_DIR.glob("*.py"))


def test_plan_modules_exist():
    names = {p.name for p in _plan_modules()}
    assert {"__init__.py", "tables.py", "texts.py", "display.py"} <= names


@pytest.mark.parametrize("path", _plan_modules(), ids=lambda p: p.name)
def test_plan_imports_only_what_dd_con_1_allows(path):
    module = "moto_copilot.plan." + (path.stem if path.stem != "__init__" else "__init__")
    names = _plan_imports(path.read_text(encoding="utf-8"), module)
    assert _import_violations(names) == [], path.name


@pytest.mark.parametrize("path", _plan_modules(), ids=lambda p: p.name)
def test_plan_opens_and_writes_no_file_and_logs_nothing(path):
    assert _io_violations(path.read_text(encoding="utf-8")) == [], path.name


def test_plan_has_no_subpackages_outside_the_static_check():
    assert [p.name for p in PLAN_DIR.iterdir() if p.is_dir() and p.name != "__pycache__"] == []


RUNTIME_FORBIDDEN = ("moto_copilot.planner", "moto_copilot.validator", "moto_copilot.sources",
                     "moto_copilot.routing", "moto_copilot.routes", "moto_copilot.pace",
                     "moto_copilot.ingest", "experiments", "anthropic", "openai", "httpx", "requests",
                     "urllib3", "aiohttp", "streamlit")


def test_importing_plan_loads_no_forbidden_module():
    """Fresh interpreter: importing moto_copilot.plan loads none of the forbidden packages."""
    code = (
        "import json, sys\n"
        "before = set(sys.modules)\n"
        "import moto_copilot.plan as plan\n"
        "print(json.dumps({'added': sorted(set(sys.modules) - before), 'file': plan.__file__}))\n"
    )
    env = {**os.environ, "PYTHONPATH": str(SRC_DIR)}
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env,
                          check=True, cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert Path(report["file"]).resolve() == PLAN_DIR / "__init__.py"
    added = report["added"]
    assert {"moto_copilot.plan.tables", "moto_copilot.plan.texts", "moto_copilot.plan.display"} <= set(added)
    for name in added:
        assert not any(name == f or name.startswith(f + ".") for f in RUNTIME_FORBIDDEN), name


# ================================================================ AC(7): E-7 wording

FORBIDDEN_WORDS = ("P90", "百分位", "分位數", "警特報", "Google", "驗證過", "已驗證")
NEGATION = re.compile(r"不|沒有|非")


def _text_pieces(source: str) -> list[str]:
    """Every string constant (docstrings included) and every comment of a Python source."""
    pieces = [node.value for node in ast.walk(ast.parse(source))
              if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    pieces += [token.string for token in tokenize.generate_tokens(io.StringIO(source).readline)
               if token.type == tokenize.COMMENT]
    return pieces


def _wording_violations(source: str, allowed_text: str) -> list[str]:
    """Every occurrence of a forbidden word (ASCII words ignoring case) must sit in a sentence that
    is word for word in `allowed_text` (SPEC-001 5.5) and is a negative sentence."""
    bad = []
    for piece in _text_pieces(source):
        for sentence in re.split(r"[。\n]", piece):
            core = sentence.strip()
            for word in FORBIDDEN_WORDS:
                if word.lower() in core.lower():
                    if not (core in allowed_text and NEGATION.search(core)):
                        bad.append(word)
    return bad


def test_the_wording_scanner_catches_and_allows_correctly():
    spec = "這個估計不是 P90，也不是官方警特報。"
    assert _wording_violations('X = "這個估計不是 P90，也不是官方警特報。"', spec) == []
    assert _wording_violations('X = "某值是 P90。"', spec) == ["P90"]
    assert _wording_violations('X = "比 google 準"', spec) == ["Google"]
    assert _wording_violations('X = "門檻已驗證"', spec) == ["已驗證"]
    assert _wording_violations('X = "這是官方警特報"', "這是官方警特報") == ["警特報"]  # not negative


# The sentences a forbidden word may appear in (negative only): SPEC-001 5.5, and SPEC-WX DD-WX-13
# for rule 3's 「…不是氣象署的警特報」 (WX-3 AC(7)).
WORDING_ALLOWED = SPEC_5_5 + "\n" + WX_DD_13


@pytest.mark.parametrize("filename", ["texts.py", "tables.py", "display.py", "__init__.py"])
def test_plan_wording_follows_e7(filename):
    source = (PLAN_DIR / filename).read_text(encoding="utf-8")
    assert _wording_violations(source, WORDING_ALLOWED) == [], filename


def test_spec_5_5_has_no_forbidden_word_so_no_exception_is_in_use():
    """The 5.5 source itself has none of the words, so no exception is in use today."""
    assert [w for w in FORBIDDEN_WORDS if w.lower() in SPEC_5_5.lower()] == []
