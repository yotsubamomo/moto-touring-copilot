"""PLN-1 (SPEC-PLN v1, section 6.1; R-29-PLN1-1): the form check (`planner.form`, FM-1, FM-2) and
the input protection of the trip description (`planner.guard`, GD-1 to GD-5).

All data is synthetic: invented public-style place names, invented numbers, invented hashes. No
ride data, no real address, no network, no language model.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import inspect
import json
import math
import random
import re
import socket
import subprocess
import sys
import time
import types
import unicodedata
from datetime import date, datetime, timedelta, timezone, tzinfo

import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
from moto_copilot import plan, planner
from moto_copilot.plan import texts
from moto_copilot.planner import form as F
from moto_copilot.planner import guard as G
from moto_copilot.planner import (
    FORM_ERROR_CODES,
    FormCheck,
    FormError,
    PlanForm,
    check_form,
    check_free_text,
    has_file_name_or_path,
    has_floor_number,
    has_high_precision_decimal,
    has_street_number,
)

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
PLANNER_DIR = SRC_DIR / "moto_copilot" / "planner"
PLN1_FILES = ("__init__.py", "guard.py", "form.py")

PLUS8 = timezone(timedelta(hours=8))
DAY = date(2026, 11, 21)
GPX_REF = "0123456789abcdef" * 4


# ================================================================ E-4: no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: `socket.socket.connect` and `socket.create_connection` raise; `anthropic` is a fake
    module whose `Anthropic` counts every construction, and the count must stay 0."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a PLN-1 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    _ANTHROPIC_CLIENTS.clear()
    yield
    assert _ANTHROPIC_CLIENTS == [], "an anthropic.Anthropic client was created"


def test_e4_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(_NetworkUsed):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()


def test_e4_the_anthropic_client_counter_is_in_effect():
    import anthropic
    anthropic.Anthropic()
    assert _ANTHROPIC_CLIENTS == [1]
    _ANTHROPIC_CLIENTS.clear()  # so the fixture's own check passes; the counter itself works


# ================================================================ helpers

def form(**changes) -> PlanForm:
    values = dict(
        plan_date=DAY,
        earliest_departure=datetime(2026, 11, 21, 8, 0, tzinfo=PLUS8),
        latest_arrival=datetime(2026, 11, 21, 17, 0, tzinfo=PLUS8),
        start_fuel_pct=80.0,
        trip_type="round_trip",
        free_text="從合成出發錨點走台 9 線到合成山莊，來回。",
        target_gpx_ref=None,
        target_gpx_turnaround_km=None,
        data_mode="snapshot",
    )
    values.update(changes)
    return PlanForm(**values)


def codes(f: PlanForm) -> tuple[str, ...]:
    return check_form(f).codes


def full_width(text: str) -> str:
    """ASCII digits, letters, punctuation and spaces as their full-width forms (NFKC undoes it)."""
    out = []
    for ch in text:
        if ch == " ":
            out.append("\u3000")
        elif "!" <= ch <= "~":
            out.append(chr(ord(ch) + 0xFEE0))
        else:
            out.append(ch)
    return "".join(out)


# ================================================================ AC(1): GD-1 to GD-3 (S26)

# (text, the predicate that blocks it). GD-1 to GD-3 and S26 / SPEC-001 7.12 cases, then more.
BLOCKED_ADDRESS = [
    ("中正路 123 號", "GD-1"),            # S26, GD-1
    ("中正路一段 123 號", "GD-1"),         # S26, GD-1
    ("中正路100巷5弄3號", "GD-1"),         # GD-1
    ("中正路 123-1 號", "GD-1"),           # GD-1
    ("123 號 5 樓", "GD-2"),               # S26, GD-2
    ("24.1234, 120.5678", "GD-3"),         # S26 (pair), GD-3
    ("120.5678 24.1234", "GD-3"),          # GD-3, the other order
    ("合成街 8 號", "GD-1"),
    ("合成大道 5 號", "GD-1"),
    ("合成路 12 巷 3 號", "GD-1"),
    ("合成巷 7 號", "GD-1"),
    ("合成弄 2 號", "GD-1"),
    ("合成段 9 號", "GD-1"),
    ("合成路三段 45 號", "GD-1"),
    ("合成路十二巷之 6 號", "GD-1"),
    ("合成路一百 3 號", "GD-1"),
    ("合成路 45 號 3 樓", "GD-1"),
    ("123號5樓", "GD-2"),
    ("在 7 號 12 樓集合", "GD-2"),
    ("24.1234,120.5678", "GD-3"),
    ("24.1234、120.5678", "GD-3"),
    ("24.1234/120.5678", "GD-3"),
    ("-24.123 -120.456", "GD-3"),
    ("出發點 120.12345, 23.98765 附近", "GD-3"),
]

NOT_BLOCKED = [
    "國道 3 號",                  # S26, GD-1
    "從中正路上國道 3 號",          # GD-1
    "台 9 線",                    # S26
    "台 9 線 120.5 公里處",         # GD-3
    "12.5, 30.25",                # GD-3
    "11/28 出發",                 # R-29-PLN1-1
    "去/回",                      # R-29-PLN1-1
    "不要走國道 1 號",
    "走台 3 線到合成山莊",
    "合成路口右轉上國道 3 號",
    "24.12, 120.56",
    "24.1234 公里 120.5678",
    "200.1234, 300.5678",
    "合成路一段",
    "3 號 樓",
    "9 樓",
    "合成山莊休息 30 分鐘",
    "從合成出發錨點走台 9 線到合成山莊，來回。",
    "ride gpx",
    "a/b",
    "合成:\\x 不是開頭",
    "版本 1.2.3",
]


@pytest.mark.parametrize("text, gd", BLOCKED_ADDRESS)
def test_ac1_blocked_addresses_and_coordinates(text, gd):
    assert check_free_text(text) == ("free_text_blocked",)
    assert codes(form(free_text=text)) == ("free_text_blocked",)
    predicate = {"GD-1": has_street_number, "GD-2": has_floor_number,
                 "GD-3": plan.has_coordinate_pair}[gd]
    assert predicate(text)


@pytest.mark.parametrize("text, gd", BLOCKED_ADDRESS)
def test_ac1_full_width_versions_are_blocked_too(text, gd):
    wide = full_width(text)
    assert wide != text
    assert check_free_text(wide) == ("free_text_blocked",)
    assert codes(form(free_text=wide)) == ("free_text_blocked",)


@pytest.mark.parametrize("text", NOT_BLOCKED)
def test_ac1_public_road_descriptions_are_not_blocked(text):
    assert check_free_text(text) == ()
    assert codes(form(free_text=text)) == ()
    assert not has_street_number(text) and not has_floor_number(text)
    assert not plan.has_coordinate_pair(text) and not has_file_name_or_path(text)


@pytest.mark.parametrize("text", NOT_BLOCKED)
def test_ac1_full_width_public_road_descriptions_are_not_blocked(text):
    assert check_free_text(full_width(text)) == ()


def test_gd1_at_most_16_characters_between_the_street_word_and_the_number():
    assert has_street_number("合成路" + " " * 16 + "3號")
    assert not has_street_number("合成路" + " " * 17 + "3號")
    assert has_street_number("合成路" + "一" * 16 + "3號")
    # R-33 changed this assertion (was `not`): CL-PLN-7 makes 一 a digit, so 一 x 17 + 3 is the
    # last number (no length limit, CL-PLN-5), not 17 filler characters.
    assert has_street_number("合成路" + "一" * 17 + "3號")
    assert not has_street_number("合成路" + "之" * 17 + "3號")  # 17 filler characters (R-33)
    assert has_street_number("合成路" + "之-" * 8 + "3 號")
    assert not has_street_number("合成路" + "之-" * 8 + "之3 號")
    # Digits may also be in the 16 characters; then any run of digits completes the number.
    assert has_street_number("合成路" + "1" * 40 + "號")


# R-33 (CL-PLN-7): 〇零兩千 added; 零兩〇 moved here from the next test (they are digits now).
@pytest.mark.parametrize("ch", list(" 0123456789〇零一二兩三四五六七八九十百千段巷弄之-"))
def test_gd1_each_allowed_character_may_be_between(ch):
    assert has_street_number(f"合成路{ch}3號")


@pytest.mark.parametrize("ch", list("上下左右口與和,.、/A"))
def test_gd1_other_characters_end_the_house_number_context(ch):
    assert not has_street_number(f"合成路{ch}3號")


def test_gd1_the_number_must_be_digits_and_then_hao():
    # R-33 changed this assertion (was `not`): CL-PLN-7 makes Chinese numerals GD-1 digits.
    assert has_street_number("合成路三號")
    assert not has_street_number("合成路 3 線")
    assert not has_street_number("合成道 3 號")       # 道 alone is not a street word (大道 is)
    assert has_street_number("合成路 3\u3000號")
    assert has_street_number("合成路 3\t號")


def test_gd2_floor_context():
    assert has_floor_number("1號2樓") and has_floor_number("１２ 號 ３ 樓")
    assert not has_floor_number("號 5 樓") and not has_floor_number("12 號 樓")
    assert not has_floor_number("12 號之 5 樓")


def test_gd3_uses_the_same_function_as_v9():
    """GD-3 is `plan.has_coordinate_pair` (R-29-PLN1-1): the guard module imports that function
    and defines no coordinate test of its own."""
    assert G.has_coordinate_pair is plan.has_coordinate_pair
    assert G.has_coordinate_pair is plan.validate.has_coordinate_pair
    tree = ast.parse((PLANNER_DIR / "guard.py").read_text(encoding="utf-8"))
    defined = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    assert not any("coord" in name or "pair" in name for name in defined)


def test_gd3_gd5_the_guard_calls_the_plan_predicates(monkeypatch):
    """With each `plan` predicate replaced inside `guard`, the guard follows the replacement, so
    it has no other test for coordinates, `.gpx` or paths."""
    monkeypatch.setattr(G, "has_coordinate_pair", lambda text: False)
    assert check_free_text("24.1234, 120.5678") == ()
    monkeypatch.setattr(G, "has_coordinate_pair", lambda text: True)
    assert check_free_text("台 9 線") == ("free_text_blocked",)
    monkeypatch.setattr(G, "has_coordinate_pair", plan.has_coordinate_pair)
    monkeypatch.setattr(G, "has_gpx_name", lambda text: False)
    assert check_free_text("ride.gpx") == ()
    monkeypatch.setattr(G, "has_gpx_name", lambda text: True)
    assert check_free_text("台 9 線") == ("free_text_has_file_name",)
    monkeypatch.setattr(G, "has_gpx_name", plan.has_gpx_name)
    monkeypatch.setattr(G, "starts_like_path", lambda text: False)
    assert check_free_text("去程 /tmp/a 休息") == ()
    seen = []
    monkeypatch.setattr(G, "starts_like_path", lambda text: seen.append(text) or False)
    check_free_text("去程\u3000/tmp/a\t休息")
    assert seen == ["去程", "/tmp/a", "休息"]  # every piece split at Unicode white space, after NFKC


def test_guard_codes_are_in_order_and_both_can_be_present():
    assert check_free_text("中正路 1 號 ride.gpx") == ("free_text_blocked", "free_text_has_file_name")
    assert codes(form(free_text="中正路 1 號 ride.gpx")) == ("free_text_blocked",
                                                            "free_text_has_file_name")


# ================================================================ R-29-PLN1-1: GD-5

FILE_NAME_BLOCKED = ["ride.gpx", "RIDE.GPX", "/home/x", "去程 /tmp/a 休息", r"C:\Users\x",
                     # more cases
                     "上傳了 合成.Gpx 檔", "\\\\server\\x", r"d:\x", "  /開頭有空白", "x\u3000/y",
                     "ride.gpx.bak", "去程\t/tmp/a"]


@pytest.mark.parametrize("text", FILE_NAME_BLOCKED)
def test_r29_pln1_1_file_names_and_paths_are_blocked(text):
    assert check_free_text(text) == ("free_text_has_file_name",)
    assert has_file_name_or_path(text)
    result = check_form(form(free_text=text))
    assert result.errors == (FormError("free_text_has_file_name", texts.TX_GUARD_FILE),)


@pytest.mark.parametrize("text", FILE_NAME_BLOCKED)
def test_r29_pln1_1_full_width_file_names_and_paths_are_blocked(text):
    assert check_free_text(full_width(text)) == ("free_text_has_file_name",)


@pytest.mark.parametrize("text", ["台 9 線", "國道 3 號", "11/28 出發", "去/回"])
def test_r29_pln1_1_these_are_not_blocked(text):
    assert check_free_text(text) == ()
    assert check_form(form(free_text=text)).ok


def test_r29_pln1_1_the_message_is_tx_guard_file():
    assert G.GUARD_MESSAGES["free_text_has_file_name"] is texts.TX_GUARD_FILE
    row = next(line for line in con2.DECISION_QDA.read_text(encoding="utf-8").splitlines()
               if line.startswith("| R-29-3 |"))
    assert f"「{texts.TX_GUARD_FILE}」" in row


# ================================================================ AC(2): message, no Planner, no echo

U2_TEXT = ("行程描述中有看起來像門牌地址或座標的內容，系統沒有送出這段文字。"
           "請改用公路或地標的名稱描述；起點在住家附近時，請用出發錨點。")


def test_ac2_the_message_is_u2_word_for_word():
    """U-2 (`docs/cr/CR-01-appendix/ui0_decision_table.md`, the `| U-2 |` row of the second table)
    and SPEC-001 5.5 (the 「行程描述的輸入保護」 row) are read from the documents."""
    table = (ROOT / "docs" / "cr" / "CR-01-appendix" / "ui0_decision_table.md").read_text(
        encoding="utf-8")
    u2_rows = [line for line in table.splitlines() if line.startswith("| U-2 |") and "「" in line]
    assert len(u2_rows) == 1 and f"「{U2_TEXT}」" in u2_rows[0]
    spec = con1.SPEC_001.read_text(encoding="utf-8")
    row = next(line for line in spec.splitlines() if line.startswith("| 行程描述的輸入保護"))
    assert row.rstrip(" |").endswith(U2_TEXT)
    assert texts.TX_INPUT_GUARD == U2_TEXT
    result = check_form(form(free_text="中正路 123 號"))
    assert result.errors == (FormError("free_text_blocked", U2_TEXT),)
    assert G.GUARD_MESSAGES["free_text_blocked"] is texts.TX_INPUT_GUARD


def test_ac2_check_form_needs_no_planner():
    """`check_form` takes only the form (PLN-6 proves with a counting fake PlannerSteps that no
    Planner is called); E-9 below shows that nothing of the LLM part is imported."""
    assert list(inspect.signature(check_form).parameters) == ["form"]
    assert check_form(form(free_text="中正路 123 號")).codes == ("free_text_blocked",)


def test_ac2_only_the_guard_codes_carry_a_text():
    result = check_form(form(start_fuel_pct=None, free_text="中正路 1 號 /x", trip_type=None,
                             target_gpx_turnaround_km=-1.0))
    for error in result.errors:
        assert error.message == G.GUARD_MESSAGES.get(error.code)
    assert {e.code for e in result.errors if e.message is None} == {
        "start_fuel_missing", "turnaround_without_gpx", "turnaround_invalid"}


SENTINEL = "ZQX合成哨兵路 987 號 24.98765, 121.54321 sentinel.gpx /sentinel"
SENTINEL_PARTS = ("ZQX", "哨兵", "987", "24.98765", "121.54321", "sentinel")


def _no_sentinel(text: str) -> None:
    for part in SENTINEL_PARTS:
        assert part not in text


def test_ac2_the_result_keeps_no_part_of_the_trip_description():
    f = form(free_text=SENTINEL)
    result = check_form(f)
    assert result.codes == ("free_text_blocked", "free_text_has_file_name")
    _no_sentinel(repr(result))
    _no_sentinel(str(result))
    for error in result.errors:
        _no_sentinel(repr(error))
        _no_sentinel(json.dumps(dataclasses.asdict(error), ensure_ascii=False))
    assert [f.name for f in dataclasses.fields(FormCheck)] == ["errors"]
    assert [f.name for f in dataclasses.fields(FormError)] == ["code", "message"]
    assert not hasattr(result, "__dict__")  # slots: nothing else can be attached
    _no_sentinel(repr(f))  # the form's repr leaves the trip description out
    assert f.free_text == SENTINEL


def test_ac2_the_result_of_a_passing_text_keeps_nothing_either():
    text = "ZQX合成哨兵山莊，走台 9 線"
    result = check_form(form(free_text=text))
    assert result.ok and result.errors == () and "哨兵" not in repr(result)


def _bad_forms():
    good = dict(plan_date=DAY, earliest_departure=datetime(2026, 11, 21, 8, tzinfo=PLUS8),
                latest_arrival=datetime(2026, 11, 21, 17, tzinfo=PLUS8), start_fuel_pct=50,
                trip_type=None, free_text=SENTINEL, target_gpx_ref=None,
                target_gpx_turnaround_km=None, data_mode="live")
    bad = {
        "plan_date": ["ZQX-2026-11-21", datetime(2026, 11, 21, tzinfo=PLUS8), None, 20261121],
        "earliest_departure": ["ZQX08:00", date(2026, 11, 21), None, 8.0],
        "latest_arrival": ["ZQX17:00", None, date(2026, 11, 21)],
        "start_fuel_pct": ["ZQX50", True, False, [50], complex(1, 0)],
        "trip_type": ["ZQXround", 1, "ROUND_TRIP", "", b"one_way"],
        "free_text": [b"ZQX", 987, ["ZQX"], ("ZQX",)],
        "target_gpx_ref": [b"ZQX" * 20, 987, ["ZQX"]],
        "target_gpx_turnaround_km": ["ZQX12", True, [12.0]],
        "data_mode": ["ZQXlive", None, "LIVE", 1],
    }
    for name, values in bad.items():
        for value in values:
            yield name, {**good, name: value}


@pytest.mark.parametrize("name, values", list(_bad_forms()),
                         ids=[f"{n}-{i}" for i, (n, _) in enumerate(_bad_forms())])
def test_ac2_malformed_forms_raise_fixed_messages_without_the_trip_description(name, values):
    with pytest.raises((TypeError, ValueError)) as info:
        PlanForm(**values)
    error = info.value
    assert error.__cause__ is None and error.__context__ is None
    assert f"PlanForm.{name}" in str(error)
    _no_sentinel(str(error))
    _no_sentinel(repr(error.args))
    assert all(type(a) is str for a in error.args)


class _StrSub(str):
    pass


@pytest.mark.parametrize("call", [
    lambda: check_form(None),
    lambda: check_form(dataclasses.asdict(form())),
    lambda: check_form(SENTINEL),
    lambda: check_free_text(None),
    lambda: check_free_text(b"ZQX"),
    lambda: check_free_text(_StrSub(SENTINEL)),
    lambda: has_street_number(987),
    lambda: has_floor_number(["ZQX"]),
    lambda: has_file_name_or_path(_StrSub("/ZQX")),
    lambda: has_high_precision_decimal(24.98765),
    lambda: PlanForm(plan_date=DAY),
    lambda: form(free_text=_StrSub(SENTINEL)),
])
def test_ac2_other_malformed_calls_raise_fixed_messages(call):
    with pytest.raises(TypeError) as info:
        call()
    error = info.value
    assert error.__cause__ is None and error.__context__ is None
    _no_sentinel(str(error))


def test_ac2_a_form_changed_after_construction_is_checked_again():
    f = form(free_text=SENTINEL)
    object.__setattr__(f, "start_fuel_pct", "ZQX")
    with pytest.raises(TypeError) as info:
        check_form(f)
    assert str(info.value) == "PlanForm.start_fuel_pct must be an int, a float or None"
    g = form()
    object.__setattr__(g, "earliest_departure", datetime(2026, 11, 20, 15, 30, tzinfo=timezone.utc))
    assert codes(g) == ("departure_not_on_plan_date",)  # converted to +08:00 again: 11-20 23:30
    object.__setattr__(g, "earliest_departure", datetime(2026, 11, 21, 16, 30, tzinfo=timezone.utc))
    assert codes(g) == ("departure_not_on_plan_date", "deadline_not_after_departure")


class _BrokenZone(tzinfo):
    def utcoffset(self, dt):
        raise RuntimeError("ZQX987 broken zone")

    def dst(self, dt):
        return None


class _OddZone(tzinfo):
    def utcoffset(self, dt):
        return "ZQX"

    def dst(self, dt):
        return None


@pytest.mark.parametrize("value", [
    datetime(2026, 11, 21, 8, tzinfo=_BrokenZone()),
    datetime(2026, 11, 21, 8, tzinfo=_OddZone()),
    datetime.max.replace(tzinfo=timezone.utc),
    datetime.min.replace(tzinfo=timezone(timedelta(hours=1))),
])
def test_ac2_unreadable_time_zones_raise_fixed_messages(value):
    with pytest.raises(ValueError) as info:
        form(earliest_departure=value)
    error = info.value
    assert error.__cause__ is None and error.__context__ is None
    assert str(error).startswith("PlanForm.earliest_departure ")
    assert "ZQX" not in str(error) and "987" not in str(error) and "9999" not in str(error)


# ================================================================ AC(3): FM-1, FM-2

# (changes to the default form, expected codes). One case per code at least; then more.
FM2_CASES = [
    ({"start_fuel_pct": None}, ("start_fuel_missing",)),
    ({"start_fuel_pct": 100.5}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": -0.1}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": 101}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": math.nan}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": math.inf}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": -math.inf}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": 10 ** 400}, ("start_fuel_out_of_range",)),
    ({"start_fuel_pct": -(10 ** 400)}, ("start_fuel_out_of_range",)),
    ({"free_text": None}, ("no_route_input",)),
    ({"free_text": "   "}, ("no_route_input",)),
    ({"free_text": "\u3000\t\n"}, ("no_route_input",)),
    ({"free_text": ""}, ("no_route_input",)),
    ({"free_text": "合成" * 500 + "多"}, ("free_text_too_long",)),
    ({"free_text": " " * 1001}, ("no_route_input", "free_text_too_long")),
    ({"free_text": "中正路 123 號"}, ("free_text_blocked",)),
    ({"free_text": "ride.gpx"}, ("free_text_has_file_name",)),
    ({"target_gpx_ref": GPX_REF.upper()}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_ref": GPX_REF[:-1]}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_ref": GPX_REF + "0"}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_ref": GPX_REF[:-1] + "g"}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_ref": GPX_REF + "\n"}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_ref": full_width(GPX_REF)}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_ref": ""}, ("target_gpx_ref_invalid",)),
    ({"target_gpx_turnaround_km": 12.5}, ("turnaround_without_gpx",)),
    ({"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": 0}, ("turnaround_invalid",)),
    ({"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": -3.0}, ("turnaround_invalid",)),
    ({"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": math.nan}, ("turnaround_invalid",)),
    ({"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": math.inf}, ("turnaround_invalid",)),
    ({"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": -(10 ** 400)}, ("turnaround_invalid",)),
    ({"target_gpx_turnaround_km": 0.0}, ("turnaround_without_gpx", "turnaround_invalid")),
    ({"earliest_departure": datetime(2026, 11, 22, 0, 30, tzinfo=PLUS8),
      "latest_arrival": datetime(2026, 11, 22, 9, 0, tzinfo=PLUS8)},
     ("departure_not_on_plan_date",)),
    ({"earliest_departure": datetime(2026, 11, 21, 16, 30, tzinfo=timezone.utc),  # 11-22 00:30
      "latest_arrival": datetime(2026, 11, 22, 9, 0, tzinfo=PLUS8)},
     ("departure_not_on_plan_date",)),
    ({"latest_arrival": datetime(2026, 11, 21, 8, 0, tzinfo=PLUS8)},
     ("deadline_not_after_departure",)),
    ({"latest_arrival": datetime(2026, 11, 21, 7, 59, tzinfo=PLUS8)},
     ("deadline_not_after_departure",)),
    ({"latest_arrival": datetime(2026, 11, 21, 0, 0, tzinfo=timezone.utc)},  # 08:00 +08:00
     ("deadline_not_after_departure",)),
    ({"latest_arrival": datetime(2026, 11, 22, 8, 0, 0, 1, tzinfo=PLUS8)}, ("window_over_24h",)),
    ({"latest_arrival": datetime(2026, 11, 23, 8, 0, tzinfo=PLUS8)}, ("window_over_24h",)),
    ({"earliest_departure": datetime(2026, 11, 21, 8, 0)}, ("naive_datetime",)),
    ({"latest_arrival": datetime(2026, 11, 21, 17, 0)}, ("naive_datetime",)),
    ({"earliest_departure": datetime(2026, 11, 21, 8, 0),
      "latest_arrival": datetime(2026, 11, 21, 7, 0)}, ("naive_datetime",)),
]

FM2_PASSING = [
    {},
    {"start_fuel_pct": 0},
    {"start_fuel_pct": 0.0},
    {"start_fuel_pct": -0.0},
    {"start_fuel_pct": 100},
    {"start_fuel_pct": 100.0},
    {"start_fuel_pct": 37.5},
    {"free_text": None, "target_gpx_ref": GPX_REF},
    {"free_text": "  ", "target_gpx_ref": GPX_REF},
    {"free_text": "", "target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": 12.5},
    {"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": 1},
    {"target_gpx_ref": GPX_REF, "target_gpx_turnaround_km": 10 ** 400},
    {"free_text": "合成" * 500},
    {"trip_type": None},
    {"trip_type": "one_way", "data_mode": "live"},
    {"latest_arrival": datetime(2026, 11, 21, 8, 0, 0, 1, tzinfo=PLUS8)},
    {"latest_arrival": datetime(2026, 11, 22, 8, 0, tzinfo=PLUS8)},       # exactly 24 hours
    {"earliest_departure": datetime(2026, 11, 21, 0, 0, tzinfo=PLUS8)},
    {"earliest_departure": datetime(2026, 11, 21, 23, 59, tzinfo=PLUS8),
     "latest_arrival": datetime(2026, 11, 22, 6, 0, tzinfo=PLUS8)},
    {"earliest_departure": datetime(2026, 11, 20, 16, 0, tzinfo=timezone.utc)},  # 11-21 00:00
]


@pytest.mark.parametrize("changes, expected", FM2_CASES)
def test_ac3_each_code(changes, expected):
    result = check_form(form(**changes))
    assert result.codes == expected
    assert not result.ok


@pytest.mark.parametrize("changes", FM2_PASSING)
def test_ac3_passing_forms(changes):
    result = check_form(form(**changes))
    assert result.ok and result.errors == () and result.codes == ()


def test_ac3_every_code_has_a_case():
    seen = {code for _, expected in FM2_CASES for code in expected}
    assert seen == set(FORM_ERROR_CODES)
    assert len(FORM_ERROR_CODES) == len(set(FORM_ERROR_CODES)) == 13


def test_ac3_all_errors_are_returned_together():
    one = form(start_fuel_pct=None, free_text=" " * 1001, target_gpx_turnaround_km=-1.0,
               earliest_departure=datetime(2026, 11, 22, 1, 0, tzinfo=PLUS8),
               latest_arrival=datetime(2026, 11, 21, 9, 0, tzinfo=PLUS8))
    assert codes(one) == ("start_fuel_missing", "no_route_input", "free_text_too_long",
                          "turnaround_without_gpx", "turnaround_invalid",
                          "departure_not_on_plan_date", "deadline_not_after_departure")
    two = form(start_fuel_pct=math.nan, free_text="合成路 1 號 /x" + "多" * 1000,
               target_gpx_ref="X", target_gpx_turnaround_km=math.inf,
               latest_arrival=datetime(2026, 11, 23, 9, 0, tzinfo=PLUS8))
    assert codes(two) == ("start_fuel_out_of_range", "free_text_too_long", "free_text_blocked",
                          "free_text_has_file_name", "target_gpx_ref_invalid",
                          "turnaround_invalid", "window_over_24h")
    three = form(earliest_departure=datetime(2026, 11, 22, 8, 0),
                 latest_arrival=datetime(2026, 11, 21, 7, 0, tzinfo=PLUS8),
                 start_fuel_pct=None)
    assert codes(three) == ("start_fuel_missing", "naive_datetime")


def test_ac3_the_errors_follow_the_code_order():
    result = check_form(form(start_fuel_pct=None, free_text=None, target_gpx_turnaround_km=1.0,
                             latest_arrival=datetime(2026, 11, 21, 17, 0)))
    order = [FORM_ERROR_CODES.index(c) for c in result.codes]
    assert order == sorted(order) and len(set(result.codes)) == len(result.codes)


def test_ac3_h4_start_fuel_is_required_and_never_defaulted():
    """H-4: no default for `start_fuel_pct` (or any field), `None` is an error, 0 is legal."""
    assert all(f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING
               for f in dataclasses.fields(PlanForm))
    values = {f.name: getattr(form(), f.name) for f in dataclasses.fields(PlanForm)}
    del values["start_fuel_pct"]
    with pytest.raises(TypeError):
        PlanForm(**values)
    f = form(start_fuel_pct=None)
    assert f.start_fuel_pct is None
    assert check_form(f).codes == ("start_fuel_missing",)
    assert f.start_fuel_pct is None  # not replaced by a full tank
    assert check_form(form(start_fuel_pct=0)).ok


def test_fm1_fields_and_conversion_to_plus_8():
    assert [f.name for f in dataclasses.fields(PlanForm)] == [
        "plan_date", "earliest_departure", "latest_arrival", "start_fuel_pct", "trip_type",
        "free_text", "target_gpx_ref", "target_gpx_turnaround_km", "data_mode"]
    f = form(earliest_departure=datetime(2026, 11, 21, 0, 15, tzinfo=timezone.utc),
             latest_arrival=datetime(2026, 11, 21, 3, 0, tzinfo=timezone(timedelta(hours=-5))))
    assert f.earliest_departure.utcoffset() == timedelta(hours=8)
    assert f.earliest_departure == datetime(2026, 11, 21, 8, 15, tzinfo=PLUS8)
    assert (f.earliest_departure.hour, f.earliest_departure.minute) == (8, 15)
    assert f.latest_arrival.utcoffset() == timedelta(hours=8)
    assert (f.latest_arrival.day, f.latest_arrival.hour) == (21, 16)
    naive = form(earliest_departure=datetime(2026, 11, 21, 8, 0))
    assert naive.earliest_departure.tzinfo is None
    with pytest.raises(dataclasses.FrozenInstanceError):
        f.start_fuel_pct = 100.0


def test_fm1_closed_value_sets():
    assert F.TRIP_TYPES == (None, "one_way", "round_trip")
    assert F.DATA_MODES == ("live", "snapshot")
    assert F.FREE_TEXT_MAX_CHARS == 1000 and F.MAX_WINDOW == timedelta(hours=24)


def test_fm2_the_length_is_counted_on_the_text_as_written():
    ligature = "\u337f"  # NFKC turns this one character into four
    assert check_form(form(free_text=ligature * 1000)).ok
    assert check_form(form(free_text=ligature * 1001)).codes == ("free_text_too_long",)


# ================================================================ R-33: CL-PLN-5 to CL-PLN-7

# CL-PLN-5: decision-20261121-issue33-qda 2.1, rows 1 to 6 of the case table. Row 7 was routed
# as BLOCKED-33-1; the corrected row 7 and two more rows (decision 7.1, CL-PLN-8) are
# CL_PLN_5_CORRECTED below. Row 6 is blocked from 段 (12 spaces), as decision 7.1 reads it.
CL_PLN_5_CASES = [
    ("合成路" + " " * 16 + "7號", True),
    ("合成路" + " " * 17 + "7號", False),
    ("合成路" + "1" * 40 + "號", True),
    ("合成路7" + " " * 40 + "號", True),
    ("合成路100巷5弄3號", True),
    ("合成路一段" + " " * 12 + "123 號", True),
]


@pytest.mark.parametrize("text, blocked", CL_PLN_5_CASES)
def test_r33_cl_pln_5_the_16_characters_are_filler_only(text, blocked):
    assert has_street_number(text) is blocked
    assert check_free_text(text) == (("free_text_blocked",) if blocked else ())


# CL-PLN-6: decision 2.2. The two allowed over-blocks, and the road writings P1 to P6 of SPEC-VAL
# R5-4 (also with Chinese numerals), alone and after a street name.
ALLOWED_OVER_BLOCKS = ["合成路 3 號線", "快速道路 1 號"]
ROAD_WRITINGS = [
    "國道 3 號", "國道3號", "國道三號",                         # P1
    "台 9 線", "臺9線", "台7甲線", "台三線",                    # P2
    "縣道 118", "縣道118線", "縣道一一八",                      # P3
    "市道 101", "市道101甲線",                                  # P4
    "鄉道", "鄉道投 71 線",                                     # P5
    "投71線",                                                   # P6
]
ROAD_AFTER_STREET = [
    "從合成路上國道 3 號", "從合成路上國道三號", "合成路國道 3 號", "合成路 國道3號",
    "合成路接台 9 線", "合成路接台三線", "合成路台9線", "合成段臺 9 線",
    "合成路往縣道 118", "合成路往縣道一一八", "合成街縣道118線",
    "合成路接市道 101", "合成巷市道101甲線",
    "合成路轉鄉道投 71 線", "合成路鄉道",
    "合成路接投71線", "合成大道 投71線",
]


@pytest.mark.parametrize("text", ALLOWED_OVER_BLOCKS)
def test_r33_cl_pln_6_allowed_over_blocks_are_blocked(text):
    assert check_free_text(text) == ("free_text_blocked",)
    assert has_street_number(text)


@pytest.mark.parametrize("text", ROAD_WRITINGS + ROAD_AFTER_STREET)
def test_r33_cl_pln_6_road_writings_are_not_blocked(text):
    assert check_free_text(text) == ()
    assert check_form(form(free_text=text)).ok
    assert check_free_text(full_width(text)) == ()


# CL-PLN-7 point 1: Chinese numerals as GD-1 and GD-2 digits.
CHINESE_BLOCKED = [("合成路一二三號", "GD-1"), ("合成路三十五號", "GD-1"), ("合成路一段三號", "GD-1"),
                   ("三號五樓", "GD-2"), ("一二三號 五樓", "GD-2"),
                   # more cases
                   ("合成路〇零兩千號", "GD-1"), ("合成路千 3號", "GD-1"), ("合成路 12 巷三號", "GD-1"),
                   ("合成街二十 號", "GD-1"), ("十二號 3 樓", "GD-2"), ("12號三樓", "GD-2")]
CHINESE_NOT_BLOCKED = ["國道三號", "從合成路上國道三號", "台三線", "縣道一一八", "第三號出口",
                       # more cases
                       "三號", "合成路三線", "三號樓", "合成路口三號", "合成路一段"]


@pytest.mark.parametrize("text, gd", CHINESE_BLOCKED)
def test_r33_cl_pln_7_chinese_numeral_house_numbers_are_blocked(text, gd):
    assert check_free_text(text) == ("free_text_blocked",)
    assert {"GD-1": has_street_number, "GD-2": has_floor_number}[gd](text)


@pytest.mark.parametrize("text", CHINESE_NOT_BLOCKED)
def test_r33_cl_pln_7_chinese_numeral_road_writings_are_not_blocked(text):
    assert check_free_text(text) == ()
    assert not has_street_number(text) and not has_floor_number(text)


@pytest.mark.parametrize("ch", list("〇零兩千"))
def test_r33_cl_pln_7_the_new_filler_characters(ch):
    """Followed by white space, so the character is filler and not part of the last number."""
    assert has_street_number(f"合成路{ch} 3號")


# CL-PLN-7 point 2, GD-6: other Nd digits.
GD6_BLOCKED = ["合成路 ١٢٣ 號", "١٢٣ 號 ٥ 樓", "合成路 १२३ 號", "٣",
               # more cases
               "合成山莊 ๓ 點", "走台 9 線 ৯", "٢٥.٣٤٥٦,١٢١.٦٧٨٩"]


@pytest.mark.parametrize("text", GD6_BLOCKED)
def test_r33_gd6_other_digits_are_blocked_with_u2(text):
    assert check_free_text(text) == ("free_text_blocked",)
    assert check_form(form(free_text=text)).errors == (FormError("free_text_blocked", U2_TEXT),)


def test_r33_gd6_digits_that_nfkc_makes_ascii_are_gd1_not_gd6():
    assert check_free_text("合成山莊 𝟙𝟚𝟛 公里") == ()      # mathematical digits: NFKC gives 123
    assert check_free_text("合成路 𝟙𝟚𝟛 號") == ("free_text_blocked",)
    assert check_free_text("合成山莊 ３ 公里") == ()


def test_r33_has_high_precision_decimal_stays_ascii():
    assert not has_high_precision_decimal("٢٤.١٢٣٤٥")
    assert not has_high_precision_decimal("२४.१२३४५")
    assert has_high_precision_decimal("24.12345")


# CL-PLN-7 point 3, GD-7: the view without Cf, Co and Cn characters.
GD7_BLOCKED = [
    ("合成路\u200b123號", ("free_text_blocked",)),           # R1 section 6
    ("合成路12\u200b3號", ("free_text_blocked",)),           # R1 section 6
    ("\u200b/home/synthetic", ("free_text_has_file_name",)),  # R1 section 6
    ("ride.g\u200bpx", ("free_text_has_file_name",)),         # R1 section 6
    ("25.3456\u200b,121.6789", ("free_text_blocked",)),      # R1 section 6
    # more cases: other Cf characters, Co (private use) and Cn (unassigned)
    ("合成路\u2060123號", ("free_text_blocked",)),
    ("合成路\ufeff123號", ("free_text_blocked",)),
    ("1\u00ad號2樓", ("free_text_blocked",)),
    ("合成路\ue000123號", ("free_text_blocked",)),
    ("ride.g\u0378px", ("free_text_has_file_name",)),
    ("\U000e0001C:\\synthetic", ("free_text_has_file_name",)),
    ("去程 \u200d/tmp/a 休息", ("free_text_has_file_name",)),
    ("合成路\u200b1號 \u200b/x", ("free_text_blocked", "free_text_has_file_name")),
    ("5\u200b24.1234, 120.5678", ("free_text_blocked",)),     # only the first view has the pair
]
GD7_NOT_BLOCKED = ["👨\u200d👩\u200d👧 合成山莊休息", "合成山莊\u200b休息 30 分鐘",
                   "走台 9 線\u200d到合成山莊", "\ufeff國道 3 號", "🏍\ufe0f 去/回"]


@pytest.mark.parametrize("text, expected", GD7_BLOCKED)
def test_r33_gd7_hidden_characters_do_not_hide_a_pattern(text, expected):
    assert check_free_text(text) == expected
    assert check_form(form(free_text=text)).codes == expected


def test_r33_gd7_the_public_predicates_use_both_views():
    assert has_street_number("合成路\u200b123號")
    assert has_floor_number("1\u200b號2\u200b樓")
    assert has_file_name_or_path("\u200b/home/synthetic") and has_file_name_or_path("ride.g\u200bpx")
    assert not has_street_number("合成山莊\u200b休息")


def test_r33_gd7_both_views_matter():
    """「5」+U+200B+「24.1234, 120.5678」 is a pair only on the first view (on the second the number
    is 524.1234); 「合成路」+U+200B+「123號」 only on the second."""
    assert plan.has_coordinate_pair("5\u200b24.1234, 120.5678")
    assert not plan.has_coordinate_pair("524.1234, 120.5678")
    assert not has_street_number("合成路\u200b") and not G._STREET_NUMBER.search("合成路\u200b123號")


@pytest.mark.parametrize("text", GD7_NOT_BLOCKED)
def test_r33_gd7_hidden_characters_alone_are_not_blocked(text):
    assert check_free_text(text) == ()
    f = form(free_text=text)
    assert check_form(f).ok
    assert f.free_text == text  # the text that is sent is not changed


def test_r33_gd7_removes_exactly_the_cl_pln_8_categories():
    """R-33-8 rewrote this test (it was `test_r33_gd7_removes_only_cf_co_cn`, which asserted that
    Mn and So stay): CL-PLN-8 removes Cf, Co, Cn, M* and S*, and keeps punctuation, letters,
    digits and white space."""
    assert G._HIDDEN_CATEGORIES == {"Cf", "Co", "Cn", "Mn", "Mc", "Me", "Sm", "Sc", "Sk", "So"}
    removed = {"Cf": "\u200b", "Co": "\ue000", "Cn": "\u0378", "Mn": "\u0301", "Mc": "\u0903",
               "Me": "\u20dd", "Sm": "+", "Sc": "$", "Sk": "^", "So": "\u2605"}
    for category, ch in removed.items():
        assert unicodedata.category(ch) == category
        assert G._without_hidden(f"a{ch}b") == "ab", category
    kept = {"Po": "/", "Pd": "-", "Ps": "(", "Pe": ")", "Lo": "路", "Ll": "x", "Nd": "3", "Zs": " "}
    for category, ch in kept.items():
        assert unicodedata.category(ch) == category
        assert G._without_hidden(f"a{ch}b") == f"a{ch}b", category
    assert G._views("合成山莊\u0301") == ("合成山莊\u0301", "合成山莊")
    assert G._views("a\u200bb") == ("a\u200bb", "ab")
    assert G._views("合成山莊") == ("合成山莊",)


def test_r33_gd7_gd3_and_gd5_still_call_the_plan_functions_on_both_views(monkeypatch):
    pair_inputs, path_inputs = [], []
    monkeypatch.setattr(G, "has_coordinate_pair", lambda t: pair_inputs.append(t) or False)
    monkeypatch.setattr(G, "starts_like_path", lambda t: path_inputs.append(t) or False)
    check_free_text("25.3456\u200b,121.6789 \u200b/x")
    assert pair_inputs == ["25.3456\u200b,121.6789 \u200b/x", "25.3456,121.6789 /x"]
    assert path_inputs == ["25.3456\u200b,121.6789", "\u200b/x", "25.3456,121.6789", "/x"]


def test_r33_gd7_on_generated_texts():
    """3000 seeded random texts over an alphabet with Cf, Co, Cn and Nd characters and Chinese
    numerals: each one that passes GD-1 to GD-7 has none of the three V-9 problems on either view
    and no other Nd digit, and every 10th is also checked through `validate_plan_response`."""
    rng = random.Random(20261122)
    alphabet = ["/", "\\", ":", ".", "C", "g", "p", "x", "gpx", " ", "\u3000", "1", "2", "24", "120",
                ",", "路", "號", "樓", "段", "一", "三", "十", "百", "兩", "〇", "台", "線", "國道",
                "\u200b", "\u200d", "\ufeff", "\u00ad", "\ue000", "\u0378", "٣", "१", "👨"]
    passed = 0
    for i in range(3000):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 10)))
        if check_free_text(text):
            continue
        passed += 1
        for view in G._views(unicodedata.normalize("NFKC", text)):
            assert not plan.has_coordinate_pair(view), text
            assert not plan.has_gpx_name(view), text
            assert not plan.starts_like_path(view), text
        assert not G._OTHER_DIGIT.search(unicodedata.normalize("NFKC", text)), text
        if i % 10 == 0:
            assert plan.validate_plan_response(_with_free_text(text)) == [], text
    assert passed > 300


# decision-20261121-issue33-qda 7.1 (R-33-7): the corrected row 7 and two more rows.
CL_PLN_5_CORRECTED = [
    ("合成路一段" + " " * 15 + "123 號", True),    # from 段: 15 filler characters
    ("段" + " " * 15 + "123 號", True),            # the street word alone
    ("合成路一段" + " " * 17 + "123 號", False),   # 17 from 段, 19 from 路
]


@pytest.mark.parametrize("text, blocked", CL_PLN_5_CORRECTED)
def test_r33_7_corrected_rows_any_street_word_counts(text, blocked):
    assert has_street_number(text) is blocked
    assert check_free_text(text) == (("free_text_blocked",) if blocked else ())


# decision 7.2 (R-33-8, CL-PLN-8): marks and symbols do not hide a pattern.
CL_PLN_8_BLOCKED = [
    ("合成路\u0301123號", ("free_text_blocked",)),        # decision 7.2
    ("合成路★123號", ("free_text_blocked",)),              # decision 7.2
    ("合成路🏍123號", ("free_text_blocked",)),             # decision 7.2
    ("25.3456★,121.6789", ("free_text_blocked",)),        # decision 7.2
    ("ride.g★px", ("free_text_has_file_name",)),          # decision 7.2
    # more cases: one per other category, and a floor number
    ("合成路\u0903123號", ("free_text_blocked",)),        # Mc
    ("合成路\u20dd123號", ("free_text_blocked",)),        # Me
    ("合成路+123號", ("free_text_blocked",)),              # Sm
    ("合成路$123號", ("free_text_blocked",)),              # Sc
    ("合成路^123號", ("free_text_blocked",)),              # Sk
    ("1★號2★樓", ("free_text_blocked",)),
    ("★/home/synthetic", ("free_text_has_file_name",)),
]
CL_PLN_8_NOT_BLOCKED = ["台 9 線 🏍 出發",                 # decision 7.2
                        "合成山莊 ★★★ 推薦", "走台 9 線 ☕ 休息", "國道 3 號 → 合成山莊",
                        "合成山莊\u0301休息", "🏍 合成路 → 台 9 線"]
# decision 7.2 and 2.3: known writings that still pass (punctuation or a bracket is kept).
CL_PLN_8_KNOWN_LIMITS = ["合成路（123號）", "合成路,123號", "去程/tmp/x", "（/home/x）", "合成路 123"]


@pytest.mark.parametrize("text, expected", CL_PLN_8_BLOCKED)
def test_r33_8_marks_and_symbols_do_not_hide_a_pattern(text, expected):
    assert check_free_text(text) == expected
    assert check_form(form(free_text=text)).codes == expected


@pytest.mark.parametrize("text", CL_PLN_8_NOT_BLOCKED)
def test_r33_8_marks_and_symbols_alone_are_not_blocked(text):
    assert check_free_text(text) == ()
    f = form(free_text=text)
    assert check_form(f).ok and f.free_text == text  # the text that is sent is not changed


@pytest.mark.parametrize("text", CL_PLN_8_KNOWN_LIMITS)
def test_r33_8_known_limits_still_pass(text):
    """Pins the stated limit (decision 7.2): these pass GD; the module docstring names them."""
    assert check_free_text(text) == ()


def test_r33_8_the_docstring_names_the_known_limits():
    doc = " ".join(G.__doc__.split())
    for phrase in ("「合成路（123號）」", "「去程/tmp/x」", "「（/home/x）」", "a house number written without 號",
                   "Punctuation (`P*`) is kept", "`Mn`, `Mc`, `Me`", "`Sm`, `Sc`, `Sk`, `So`"):
        assert phrase in doc, phrase


R33_TEXTS = ([t for t, _ in CL_PLN_5_CASES] + ALLOWED_OVER_BLOCKS + ROAD_WRITINGS
             + [full_width(t) for t in ROAD_WRITINGS] + ROAD_AFTER_STREET
             + [t for t, _ in CHINESE_BLOCKED] + CHINESE_NOT_BLOCKED + GD6_BLOCKED
             + [t for t, _ in GD7_BLOCKED] + GD7_NOT_BLOCKED
             + [t for t, _ in CL_PLN_5_CORRECTED] + [t for t, _ in CL_PLN_8_BLOCKED]
             + CL_PLN_8_NOT_BLOCKED + CL_PLN_8_KNOWN_LIMITS)


# ================================================================ R-29-PLN1-1: V-9 consistency

OTHER_PASSING_TEXTS = [
    "合成山莊 24.12345 公里",            # AC(4): a high-precision decimal alone is not a form error
    "ZQX合成哨兵山莊，走台 9 線",         # AC(2)
    "㍿" * 1000, "㍿" * 1001,    # FM-2 length
]


def _candidate_texts() -> list[str]:
    """Every trip description used in this module's GD and FM-2 cases."""
    texts_ = [t for t, _ in BLOCKED_ADDRESS] + [full_width(t) for t, _ in BLOCKED_ADDRESS]
    texts_ += NOT_BLOCKED + [full_width(t) for t in NOT_BLOCKED]
    texts_ += FILE_NAME_BLOCKED + [full_width(t) for t in FILE_NAME_BLOCKED]
    texts_ += ["台 9 線", "國道 3 號", "11/28 出發", "去/回"]
    texts_ += [c.get("free_text", form().free_text) for c, _ in FM2_CASES]
    texts_ += [c.get("free_text", form().free_text) for c in FM2_PASSING]
    texts_ += OTHER_PASSING_TEXTS
    texts_ += R33_TEXTS
    return list(dict.fromkeys(t for t in texts_ if t is not None))


def _passing_texts() -> list[str]:
    """R-29-PLN1-1: the cases among them that pass GD-1 to GD-5."""
    return [t for t in _candidate_texts() if check_free_text(t) == ()]


def test_r29_pln1_1_the_passing_set_is_what_the_cases_say():
    passing = set(_passing_texts())
    assert set(NOT_BLOCKED) | {full_width(t) for t in NOT_BLOCKED} <= passing
    assert not passing & {t for t, _ in BLOCKED_ADDRESS}
    assert not passing & set(FILE_NAME_BLOCKED)
    assert {"", "   ", "合成" * 500, "合成" * 500 + "多", " " * 1001} <= passing
    # R-33 changed this assertion (54 -> 104), and R-33-7/R-33-8 again (104 -> 116): cases added.
    assert len(passing) == 116


def _with_free_text(text: str) -> dict:
    result = con2.plan_result()
    result["adopted_conditions"]["free_text"] = text
    return result


def test_r33_the_passing_set_includes_the_r33_cases():
    passing = set(_passing_texts())
    assert set(ROAD_WRITINGS + ROAD_AFTER_STREET + CHINESE_NOT_BLOCKED + GD7_NOT_BLOCKED) <= passing
    assert {full_width(t) for t in ROAD_WRITINGS} <= passing
    assert {t for t, blocked in CL_PLN_5_CASES if not blocked} <= passing
    blocked = ({t for t, b in CL_PLN_5_CASES if b} | set(ALLOWED_OVER_BLOCKS) | set(GD6_BLOCKED)
               | {t for t, _ in CHINESE_BLOCKED} | {t for t, _ in GD7_BLOCKED})
    assert not passing & blocked


def test_r33_8_the_passing_set_includes_the_cl_pln_8_cases():
    passing = set(_passing_texts())
    assert set(CL_PLN_8_NOT_BLOCKED + CL_PLN_8_KNOWN_LIMITS) <= passing
    assert {t for t, blocked in CL_PLN_5_CORRECTED if not blocked} <= passing
    assert not passing & ({t for t, _ in CL_PLN_8_BLOCKED}
                          | {t for t, blocked in CL_PLN_5_CORRECTED if blocked})


def test_v9_consistency_the_fixture_passes_unchanged():
    assert plan.validate_plan_response(con2.plan_result()) == []


@pytest.mark.parametrize("text", _passing_texts())
def test_r29_pln1_1_every_passing_text_gives_no_v9_violation(text):
    assert check_free_text(text) == ()
    assert plan.validate_plan_response(_with_free_text(text)) == []


@pytest.mark.parametrize("text", FILE_NAME_BLOCKED[:5] + ["24.1234, 120.5678"])
def test_v9_consistency_the_check_is_sensitive(text):
    """The same synthetic PlanResult with a blocked text does get V-9 (when the text starts like a
    path or has `.gpx` or a pair), so the passing cases above are not passing by construction."""
    found = plan.validate_plan_response(_with_free_text(text))
    if text == "去程 /tmp/a 休息":   # V-9 only looks at the start of a string; GD-5 looks at pieces
        assert found == []
    else:
        assert found and all(v.startswith("V-9: adopted_conditions/free_text: ") for v in found)


def test_v9_consistency_on_generated_texts():
    """5000 seeded random texts over an alphabet of path, file-name, number and Chinese pieces:
    each one that passes GD-1 to GD-5 has none of the three V-9 problems as a whole string, and
    every 10th is also checked through `validate_plan_response`. Claims only these texts."""
    rng = random.Random(20261121)
    alphabet = ["/", "\\", ":", ".", "C", "c", "g", "p", "x", "G", "P", "X", "gpx", ".gpx", " ",
                "\u3000", "\t", "1", "2", "9", "120", "24", ",", "、", "路", "號", "樓", "段", "a",
                "／", "＼", "．", "０", "５", "台", "線", "國道", "-", "去", "回", "Ｃ：＼"]
    passed = 0
    for i in range(5000):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 10)))
        if check_free_text(text):
            continue
        passed += 1
        assert not plan.has_coordinate_pair(text), text
        assert not plan.has_gpx_name(text), text
        assert not plan.starts_like_path(text), text
        if i % 10 == 0:
            assert plan.validate_plan_response(_with_free_text(text)) == [], text
    assert passed > 1000


# ================================================================ AC(4): has_high_precision_decimal

@pytest.mark.parametrize("text", ["24.12345", "120.123456", "-179.99999", "+0.00001", "180.00000",
                                  "180.000000000", "0.123456789", ".12345", "1.2.34567",
                                  "位置 23.98765 附近", "２４．１２３４５", "0024.12345",
                                  "−120.12345", "a24.12345b", "1000.1 24.12345"])
def test_ac4_high_precision_decimals(text):
    assert has_high_precision_decimal(text)


@pytest.mark.parametrize("text", ["24.1234", "120.5678", "180.00001", "180.000000001",
                                  "181.00000", "1000.12345", "200.12345", "12345.67890",
                                  "24.1234 5", "24,12345", "2412345", "", "台 9 線",
                                  "1" * 5000 + ".12345", "0" * 5000 + "1000.12345"])
def test_ac4_not_high_precision_decimals(text):
    assert not has_high_precision_decimal(text)


def test_ac4_huge_digit_strings_do_not_raise():
    assert has_high_precision_decimal("0" * 6000 + "24." + "1" * 6000)
    assert not has_high_precision_decimal("9" * 6000 + "." + "1" * 6000)


def test_ac4_has_high_precision_decimal_is_not_a_form_check():
    assert check_form(form(free_text="合成山莊 24.12345 公里")).ok


# ================================================================ AC(5): the stated limit (H-3)

def test_ac5_the_module_docstring_states_the_7_12_item_5_limit():
    doc = " ".join(G.__doc__.split())
    assert "SPEC-001 7.12 item 5" in doc
    assert "It blocks only the common ways of writing a street address, coordinates" in doc
    assert ("Neither this module nor the product claims that a trip description that passes "
            "contains no private address.") in doc
    assert "「我家巷口的超商」" in doc and "is not caught" in doc
    for module in (F, planner):
        flat = " ".join(module.__doc__.split())
        assert "7.12 item 5" in flat and "only the common ways" in flat


@pytest.mark.parametrize("filename", PLN1_FILES)
def test_ac5_e7_wording(filename):
    source = (PLANNER_DIR / filename).read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == [], filename
    lowered = source.lower()
    for phrase in ("percentile", "official warning", "google", "only on your", "only on the user",
                   "stays on", "stay on", "never leaves", "never leave", "not sent anywhere",
                   "只留在", "不會離開", "validated", "guarantee"):
        assert phrase not in lowered, (filename, phrase)


# ================================================================ AC(6): E-9 isolation

FORBIDDEN_STDLIB = {"logging", "os", "pathlib", "io", "shutil", "tempfile", "socket", "ssl",
                    "urllib", "http", "ftplib", "smtplib", "subprocess", "importlib", "builtins",
                    "pickle", "shelve", "sqlite3", "glob", "fileinput", "asyncio",
                    "multiprocessing", "sys", "ctypes", "threading"}
FORBIDDEN_NAMES = {"open", "print", "exec", "eval", "compile", "__import__", "breakpoint", "input",
                   "globals", "locals", "vars"}
FORBIDDEN_ATTRIBUTES = {"write", "write_text", "write_bytes", "writelines", "open", "mkdir",
                        "makedirs", "unlink", "remove", "rename", "touch", "import_module",
                        "basicConfig", "getLogger", "environ", "getenv", "putenv"}
PLN1_ALLOWED_PROJECT = ("moto_copilot.plan", "moto_copilot.planner.form", "moto_copilot.planner.guard")
LLM_OR_HTTP = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib",
               "socket", "ssl", "moto_copilot.planner.llm")
# At run time `urllib.parse` is loaded by the standard library and jsonschema, so only the request
# side of urllib is listed; the AST check above forbids any urllib import in the planner itself.
RUNTIME_FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http",
                     "urllib.request", "socket", "ssl", "moto_copilot.planner.llm",
                     "moto_copilot.validator", "moto_copilot.sources", "moto_copilot.routing",
                     "moto_copilot.routes", "moto_copilot.pace", "moto_copilot.ingest", "experiments")


def _imports(source: str, module: str) -> list[str]:
    """Imported module names (relative imports resolved; `from X import Y` gives X.Y)."""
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


def _violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "__future__":
            continue
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in PLN1_ALLOWED_PROJECT):
                bad.append(name)
        elif top in FORBIDDEN_STDLIB or top not in sys.stdlib_module_names:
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


def test_e9_the_import_checker_catches_what_it_must():
    source = """
from __future__ import annotations
import re, math, unicodedata
from ..plan import has_gpx_name, texts
from . import guard
from .form import check_form
from .llm import transport
from moto_copilot.planner.llm.steps import x
from moto_copilot import planner
from .. import validator, sources, routing, routes, pace, ingest, contracts
import anthropic, httpx, requests, jsonschema
import urllib.request, http.client, socket, os, logging, sys
x = open("f")
print(os.environ, os.getenv("K"))
"""
    names = _imports(source, "moto_copilot.planner.guard")
    assert sorted(_violations(names)) == sorted([
        "moto_copilot.planner.llm.transport", "moto_copilot.planner.llm.steps.x",
        "moto_copilot.planner", "moto_copilot.validator", "moto_copilot.sources",
        "moto_copilot.routing", "moto_copilot.routes", "moto_copilot.pace", "moto_copilot.ingest",
        "moto_copilot.contracts", "anthropic", "httpx", "requests", "jsonschema",
        "urllib.request", "http.client", "socket", "os", "logging", "sys"])
    assert "moto_copilot.plan.has_gpx_name" in names and "moto_copilot.planner.form.check_form" in names
    assert sorted(_io_violations(source)) == [".environ", ".getenv", "open", "print"]
    init_names = _imports("from . import form\nfrom .guard import x\n", "moto_copilot.planner.__init__")
    assert init_names == ["moto_copilot.planner.form", "moto_copilot.planner.guard.x"]


@pytest.mark.parametrize("filename", PLN1_FILES)
def test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan(filename):
    source = (PLANNER_DIR / filename).read_text(encoding="utf-8")
    module = f"moto_copilot.planner.{filename[:-3]}"
    names = _imports(source, module)
    assert names, filename
    assert _violations(names) == [], filename
    assert _io_violations(source) == [], filename
    assert not any(n == f or n.startswith(f + ".") for n in names for f in LLM_OR_HTTP), filename


def test_e9_ast_no_deterministic_planner_module_imports_the_llm_part():
    """DD-PLN-2 over every `planner/*.py` outside `planner/llm/` that exists now."""
    files = sorted(p for p in PLANNER_DIR.rglob("*.py") if "llm" not in p.relative_to(PLANNER_DIR).parts)
    assert {p.name for p in files} >= set(PLN1_FILES)
    for path in files:
        rel = path.relative_to(PLANNER_DIR).with_suffix("")
        module = "moto_copilot.planner." + ".".join(rel.parts)
        names = _imports(path.read_text(encoding="utf-8"), module)
        assert not any(n == f or n.startswith(f + ".") for n in names for f in LLM_OR_HTTP), path.name


def _fresh(code: str) -> dict:
    """`python -I`: no PYTHON* variables, no user site, neither the script directory nor the current
    directory on sys.path. The package is not installed, so the code puts `src` on sys.path itself."""
    full = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "before = set(sys.modules)\n" + code +
            "print(json.dumps({'isolated': sys.flags.isolated, "
            "'added': sorted(set(sys.modules) - before), 'all': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", full], capture_output=True, text=True,
                          check=True, cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    return report


def _forbidden_loaded(names: list[str]) -> list[str]:
    return [n for n in names if any(n == f or n.startswith(f + ".") for f in RUNTIME_FORBIDDEN)]


def test_e9_python_isolated_bare_import():
    """The E-9 command: `import moto_copilot.planner`, then no `anthropic` and no
    `moto_copilot.planner.llm` in sys.modules."""
    report = _fresh("import moto_copilot.planner\n")
    assert "moto_copilot.planner.guard" in report["added"]
    assert "anthropic" not in report["all"]
    assert not any(n.startswith("moto_copilot.planner.llm") for n in report["all"])
    assert _forbidden_loaded(report["all"]) == []


def test_e9_python_isolated_check_form_runs_and_loads_nothing_of_the_llm_part():
    report = _fresh(
        "from datetime import date, datetime, timedelta, timezone\n"
        "import moto_copilot.planner as p\n"
        "from moto_copilot.planner import *\n"
        "z = timezone(timedelta(hours=8))\n"
        "f = p.PlanForm(plan_date=date(2026, 11, 21), earliest_departure=datetime(2026, 11, 21, 8,"
        " tzinfo=z), latest_arrival=datetime(2026, 11, 21, 17, tzinfo=z), start_fuel_pct=None,"
        " trip_type=None, free_text='合成路 1 號 ride.gpx', target_gpx_ref=None,"
        " target_gpx_turnaround_km=None, data_mode='live')\n"
        "assert p.check_form(f).codes == ('start_fuel_missing', 'free_text_blocked',"
        " 'free_text_has_file_name')\n"
        "assert p.has_high_precision_decimal('24.12345')\n")
    assert {"moto_copilot.planner", "moto_copilot.planner.form", "moto_copilot.planner.guard",
            "moto_copilot.plan"} <= set(report["added"])
    assert _forbidden_loaded(report["all"]) == []


def test_package_exports():
    for name in planner.__all__:
        assert hasattr(planner, name), name
    assert planner.check_form is F.check_form and planner.check_free_text is G.check_free_text
    assert planner.has_high_precision_decimal is G.has_high_precision_decimal
    assert set(F.__all__) <= set(planner.__all__) and set(G.__all__) <= set(planner.__all__)


# ================================================================ robustness (self-verification)

@pytest.mark.parametrize("text", [
    "路" + "1" * 200_000,
    ("路" + "1" * 50 + " ") * 4000,
    "1" * 200_000,
    ("1 號 " * 50_000),
    "段" * 200_000 + "1",
    "." + "1" * 200_000,
    "/" * 200_000,
    "a" + " " * 200_000,
])
def test_long_adversarial_texts_finish_quickly(text):
    start = time.perf_counter()
    check_free_text(text)
    has_high_precision_decimal(text)
    check_form(form(free_text=text))
    assert time.perf_counter() - start < 10.0  # a loose bound; quadratic behaviour takes minutes


def test_the_check_does_not_change_its_input():
    f = form(free_text="中正路 123 號")
    before = copy.copy(f)
    check_form(f)
    assert f == before and f.free_text == "中正路 123 號"


def test_the_guard_patterns_are_the_documented_sets():
    # R-33 changed this assertion: CL-PLN-7 adds 〇零兩千 to the filler.
    assert G._STREET_FILLER == r"[\s0-9〇零一二兩三四五六七八九十百千段巷弄之\-]"
    assert re.fullmatch(r"\(\?:路\|街\|大道\|巷\|弄\|段\).*", G._STREET_NUMBER.pattern)
