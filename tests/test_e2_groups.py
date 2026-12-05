"""E2-6 (SPEC-E2 v1 section 6.6 with CL-E2-11 and CL-E2-16): A1 and A2, the task instructions, A2's
tools and transport, A3's task-instruction wrapper (`experiments/e2/prompts.py`, `tools.py`,
`groups.py`, `transport.py`).

No test calls a language model or opens a network connection (E-4): A1 and A2 run over scripted
transports of this file, or over the product `AnthropicTransport` and E2's `ToolTransport` with a
fake `client_factory` that returns a fake client; `anthropic` is replaced by a fake module whose
`Anthropic` counts constructions, and the count must stay 0; `socket` connections raise. A
`SpendAuthorization` is made only together with such a fake factory, so no request can be sent.
All data is synthetic (E-3): the E2-2 fixtures in tests/fixtures/e2/ (read only; positions near
0 deg N, 0 deg E, invented names), a synthetic research pace table written here, and scripted
replies. The results show what the program does with those replies only; they are not a language
model's behaviour and not E2 results.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import datetime as dt
import importlib.util
import json
import os
import re
import socket
import subprocess
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import jsonschema
import pytest

from moto_copilot.pace import compute_eta
from moto_copilot.planner.breaks import RESTABLE_KINDS as PLANNER_RESTABLE_KINDS
from moto_copilot.planner.llm import budget as B
from moto_copilot.planner.llm import prompts as PP
from moto_copilot.planner.llm import transport as PT
from moto_copilot.planner.llm.budget import SpendAuthorization, ledger_for, worst_case_usd
from moto_copilot.planner.llm.privacy import FORBIDDEN_KEYS, outgoing_problem, serialized_problem, text_problem
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.llm.transport import TransportFailure
from moto_copilot.planner.rule3_provider import make_forecast_evidence
from moto_copilot.planner.weather import segment_weather
from moto_copilot.plan.texts import TX_EV_AREA_COVERAGE
from moto_copilot.routes.towns import SEGMENT_TOWNS_FORMAT, segment_towns_from_document
from moto_copilot.sources.forecast import (
    ForecastLocation,
    ForecastPeriod,
    ForecastSnapshot,
    ForecastSource,
    snapshot_to_json,
)
from moto_copilot.sources.fuel import compute_fuel_plan

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
FIXTURES = ROOT / "tests" / "fixtures" / "e2"
MODULES = ("prompts", "transport", "tools", "groups")


def _load(name: str, as_name: str):
    spec = importlib.util.spec_from_file_location(as_name, E2_DIR / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[as_name] = module
    spec.loader.exec_module(module)
    return module


# The E2 modules import their siblings by name, as scripts in experiments/e2/ do.
sys.path.insert(0, str(E2_DIR))
try:
    import groups as G  # noqa: E402
    import prompts as P  # noqa: E402
    import tools as T  # noqa: E402
    import transport as X  # noqa: E402
    oracle = _load("oracle", "e2_oracle_for_e2_6")
    manifest = _load("manifest", "e2_manifest_for_e2_6")
finally:
    sys.path.remove(str(E2_DIR))


def fixture(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


BANK = fixture("E2-BANK-v1.json")
PROFILE = fixture("E2-PROFILE-v1.json")
QUESTIONS = {q["question_id"]: q for q in BANK["questions"]}
Q1 = QUESTIONS["Q01"]           # one way, route RS-0a1b2c3d4e, bundle DB-01
Q7 = QUESTIONS["Q07"]           # round trip, route RS-5f6e7d8c9b, bundle DB-05

PACE_HEADER = {"pace_version": "research-90", "method": "median_unweighted",
               "category_scheme": "curv-tercile-70-215", "ingest_version": "ingest-syn", "min_segments": 2,
               "n_trips": 2, "trip_ids": ["T901", "T902"], "margin_coeff": 0.2, "margin_basis": "default",
               "built_at": "2026-11-14T20:00:00+08:00"}
"""A synthetic research pace table (invented trip IDs; they must never reach a tool output)."""
PACE_CATEGORIES = [{"pace_version": "research-90", "seg_category": c, "speed_kmh": v, "stop_ratio": r,
                    "n_segments": 3} for c, v, r in (("C1", 60.0, 0.1), ("C2", 45.0, 0.05), ("C3", 30.0, 0.0))]


# ---------------------------------------------------------------- synthetic weather (WX-5, T7)
# The E2-2 fixture bundles have `weather` null (read only), so T7's frozen weather is made here: an
# invented township forecast snapshot (dataset id of the closed table, invented geocodes 999000xx and
# names 合成…鄉, invented reply hashes) and `SegmentTowns` documents for the fixture catalogs' own
# contract 2 segment ends (0.1x N, 0.5x E: open ocean, from the E2-2 fixtures). None of it is a real
# boundary, station, coordinate or forecast value.
SYN_TOWN_A, SYN_TOWN_B, SYN_TOWN_GONE = "99900001", "99900002", "99900009"
SYN_NAMES = {SYN_TOWN_A: "合成甲鄉", SYN_TOWN_B: "合成乙鄉"}
SYN_COUNTY = "99900"
AREAS_VERSION = "a1" * 32
FORECAST_SET = "F-D0047-021"        # a 3-hour township dataset of the closed table (sources.forecast)
TAIPEI = dt.timezone(dt.timedelta(hours=8))


def _hour(day: str, h: int) -> dt.datetime:
    return dt.datetime.fromisoformat(f"{day}T00:00:00+08:00") + dt.timedelta(hours=h)


def synthetic_snapshot(pops=None, *, day="2026-12-10", hours=24, level="township") -> ForecastSnapshot:
    """3-hour periods from 00:00 of `day` for `hours` hours; `pops[code]` is a function of the start
    hour giving the rain probability (or None for a blank value)."""
    pops = pops or {SYN_TOWN_A: lambda h: 20, SYN_TOWN_B: lambda h: 30}
    dataset = FORECAST_SET if level == "township" else "F-D0047-089"
    locations = []
    for code in sorted(pops):
        periods = tuple(ForecastPeriod(_hour(day, h), _hour(day, h + 3), pops[code](h), dataset)
                        for h in range(0, hours, 3))
        locations.append(ForecastLocation(code, SYN_NAMES.get(code, "合成丙鄉"), periods))
    source = ForecastSource(dataset, dt.datetime(2026, 12, 9, 5, 0, tzinfo=TAIPEI), "b2" * 32)
    return ForecastSnapshot(level, (source,), tuple(locations))


def segment_towns_document(catalog, towns=None, partial=()) -> dict:
    """`towns[seg_index]` is the segment's township codes (default: SYN_TOWN_A; [] is unmapped);
    the segments in `partial` have some unmapped test points."""
    rows = []
    for s in catalog["route_segments"]:
        codes = sorted((towns or {}).get(s["seg_index"], [SYN_TOWN_A]))
        unmapped = 11 if not codes else (4 if s["seg_index"] in partial else 0)
        rows.append({"seg_index": s["seg_index"], "cum_length_m": s["cum_length_m"], "end_lat": s["end_lat"],
                     "end_lon": s["end_lon"], "town_codes": codes, "county_codes": [SYN_COUNTY] if codes else [],
                     "tested_points": 11, "unmapped_points": unmapped})
    return {"format": SEGMENT_TOWNS_FORMAT, "route_id": catalog["route"]["route_id"], "n_segments": len(rows),
            "areas_version": AREAS_VERSION, "segments": rows}


def area_evidence() -> dict:
    return {"evidence_id": "EV-AREA", "source": "合成的鄉鎮界線（測試用）", "source_type": "snapshot",
            "fetched_at": None, "snapshot_at": "2026-11-28T00:00:00+08:00", "built_at": None,
            "version": AREAS_VERSION, "coverage": TX_EV_AREA_COVERAGE, "simulated": False}


def weather_document(question, *, snapshot=None, towns=None, partial=(), catalog=None) -> dict:
    """The BK-5 `weather` of a question (its own origin), made of the pieces above."""
    catalog = catalog or fixture(f"catalog-{question['route_id']}.json")
    snapshot = snapshot or synthetic_snapshot()
    origin = question["weather_origin"]
    evidence = make_forecast_evidence(snapshot, source_type="simulated" if origin == "simulated" else "snapshot")
    return {"origin": origin, "snapshot": json.loads(snapshot_to_json(snapshot)),
            "segment_towns": segment_towns_document(catalog, towns, partial),
            "forecast_evidence": evidence, "area_evidence": area_evidence()}


def weather_for(question, **kw):
    return T.weather_inputs({"weather": weather_document(question, **kw)})


def toolbox(question=Q1, pace_categories=PACE_CATEGORIES, profile=PROFILE, bundle=None, weather=None):
    catalog = fixture(f"catalog-{question['route_id']}.json")
    dusk, stations, road = T.tl_inputs(fixture(f"bundle-{bundle or question['bundle_id']}.json"))
    return T.Toolbox(question=question, catalog=catalog, profile=profile, pace_header=PACE_HEADER,
                     pace_categories=pace_categories, dusk=dusk, stations=stations, road_events=road,
                     weather=weather or weather_for(question))


# ================================================================ E-4: no network, no client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: socket connections raise; `anthropic` is a fake module whose `Anthropic` counts
    constructions (the count must stay 0); `ANTHROPIC_BASE_URL` starts unset."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an E2-6 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
    _ANTHROPIC_CLIENTS.clear()
    yield
    assert _ANTHROPIC_CLIENTS == [], "an anthropic.Anthropic client was created"


def test_ac9_the_network_guard_and_the_client_counter_are_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    import anthropic
    anthropic.Anthropic()
    assert _ANTHROPIC_CLIENTS == [1]
    _ANTHROPIC_CLIENTS.clear()


# ================================================================ scripted transports and fake SDK objects

class ScriptedTransport:
    """A1 / A3: gives the scripted replies in order (an Exception is raised); records each call."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent = []

    def send(self, system, user_text):
        self.sent.append((system, user_text))
        if not self.replies:
            raise AssertionError("send was called more often than scripted")
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class ScriptedToolTransport:
    """A2: gives the scripted `ToolTurn`s or failures in order; records each call."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent = []

    def send_turn(self, system, messages, tools):
        self.sent.append((system, copy.deepcopy(messages), copy.deepcopy(tools)))
        if not self.replies:
            raise AssertionError("send_turn was called more often than scripted")
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class CountingToolbox:
    """Wraps a `Toolbox` and counts the tool runs."""

    def __init__(self, inner):
        self.inner, self.runs = inner, []

    def definitions(self):
        return self.inner.definitions()

    def run(self, name, tool_input):
        self.runs.append((name, tool_input))
        return self.inner.run(name, tool_input)


def turn_tools(*calls, text=""):
    content = ([{"type": "text", "text": text}] if text else []) + [
        {"type": "tool_use", "id": f"toolu_{i}", "name": n, "input": inp} for i, (n, inp) in enumerate(calls)]
    return X.ToolTurn("tool_use", text, tuple(X.ToolCall(f"toolu_{i}", n, inp) for i, (n, inp) in enumerate(calls)),
                      tuple(content))


def turn_final(text):
    return X.ToolTurn("end_turn", text, (), ({"type": "text", "text": text},))


class FakeURL:
    def __init__(self, scheme="https", host="api.anthropic.com", port=None):
        self.scheme, self.host, self.port = scheme, host, port


@dataclasses.dataclass
class FakeUsage:
    input_tokens: object = 100
    output_tokens: object = 50
    cache_creation_input_tokens: object = None
    cache_read_input_tokens: object = None


class FakeResponse:
    def __init__(self, content, *, model="claude-sonnet-5-5", stop_reason="end_turn", usage=None):
        self.model, self.stop_reason = model, stop_reason
        self.usage = FakeUsage() if usage is None else usage
        self.content = content


def text_response(text, **kw):
    return FakeResponse([SimpleNamespace(type="text", text=text)], **kw)


class FakeMessages:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), []

    def create(self, **kwargs):
        self.calls.append(copy.deepcopy(kwargs))
        if not self.responses:
            raise AssertionError("messages.create was called more often than scripted")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class FakeClient:
    def __init__(self, responses=(), base_url=None):
        self.messages = FakeMessages(responses)
        self.base_url = FakeURL() if base_url is None else base_url


class Factory:
    """A fake `client_factory`: counts every construction and its arguments."""

    def __init__(self, *responses, client=None):
        self.client = FakeClient(responses) if client is None else client
        self.calls = []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return self.client


def auth(cap=3.0) -> SpendAuthorization:
    return SpendAuthorization(cap, "synthetic test authorization (fake client only, no real call)")


# ================================================================ synthetic replies

def plan_reply(question_id="Q01", **changes) -> dict:
    reply = {"question_id": question_id, "outcome": "plan", "no_answer_kind": None, "plan_status": "CONDITIONAL",
             "departure_at": "2026-12-10T08:00:00+08:00", "arrival_end_typ_at": "2026-12-10T09:08:00+08:00",
             "arrival_end_safe_at": "2026-12-10T09:19:00+08:00", "refuel_checkpoint_ids": [],
             "refuel_station_names": [], "civil_dusk_at": "2026-12-10T17:30:00+08:00",
             "rule_results": {"1": "PASS", "2": "PASS", "3": "PASS", "4": "UNKNOWN"},
             "unknown_items": ["road_events"], "explanation": "合成的說明。"}
    reply.update(changes)
    return reply


def refusal_reply(question_id="Q01") -> dict:
    return plan_reply(question_id, outcome="refusal", plan_status="INFEASIBLE", departure_at=None,
                      arrival_end_typ_at=None, arrival_end_safe_at=None,
                      rule_results={"1": "PASS", "2": "FAIL", "3": "PASS", "4": "UNKNOWN"})


def js(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def assert_ea1(answer, group):
    full = G.complete_answer(answer, group)
    assert oracle.ea1_violations(full) == []
    return full


def assert_empty(answer, outcome, kind):
    """CL-E2-11 (c): every field empty."""
    assert answer["outcome"] == outcome and answer["no_answer_kind"] == kind
    for key in ("plan_status", "departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at",
                "explanation"):
        assert answer[key] is None
    for key in ("refuel_checkpoint_ids", "refuel_station_names", "unknown_items"):
        assert answer[key] == []
    assert answer["rule_results"] == {"1": None, "2": None, "3": None, "4": None}


# ================================================================ AC(1): TI (GR-2, GR-3)

EXPECTED_TI = """任務：依題目的路線與條件規劃一日行程。

符號：`ETA_typ` 是典型抵達時間，`ETA_safe` 是加上安全餘裕後的保守抵達時間（定義見 §6.1）。`ETA_safe` 取代 Proposal 的 P90 抵達時刻，它是保守估計，不是分位數。

| 規則 | PASS 條件 | UNKNOWN 條件 |
| --- | --- | --- |
| 1 日照 | 路線終點的 `ETA_safe` ≤ min（民用暮光終, 最晚抵達終點時間）。來回行程的路線終點是出發點，所以檢查的是回到出發點的時間 | 取不到暮光終資料，而且保守估計沒有超過最晚抵達終點時間。保守估計已經超過最晚抵達終點時間時是 FAIL，不是 UNKNOWN |
| 2 油量 | 從出發油量逐段扣除油耗後，每個檢查點的剩餘油量都不低於安全保留油量；抵達計畫加油站的時段 [`ETA_typ`, `ETA_safe`] 在營業時間內；補油後足以抵達下一個補給點或終點（細節見下） | 缺油箱容量、平均油耗或該站的營業時間（出發油量是必填，缺少時不進入規劃） |
| 3 天氣（專題自訂策略） | 檢查範圍內每個路段都有降雨機率，而且都不是高降雨機率路段（抵達時段 [`ETA_typ`, `ETA_safe`] 內任一預報時段的 PoP ≥ 70%，定義見下）。單向行程的範圍是路線最後 20% 的距離；來回行程的範圍是折返點之後的所有路段，也就是整段回程（2026-11-15 裁決，方案 A，見下） | 範圍內沒有高降雨機率路段，但至少一個路段沒有降雨機率：取不到預報、路段對不到鄉鎮、抵達時段超出預報的涵蓋區間，或抵達時間無法估計。範圍內有高降雨機率路段時是 FAIL，不是 UNKNOWN |
| 4 路況 | 路線上沒有封閉或管制事件 | 沒有可用的事件來源；**不得預設為 PASS** |
| 5 可追溯 | 計畫的數值欄位由主程式從工具輸出填入；Planner 說明文字中的每個數字也都出現在工具輸出中 | 不適用（只有 PASS／FAIL） |

| 計畫狀態 | 條件 | 能否作為建議 |
| --- | --- | --- |
| `FEASIBLE` | 所有規則 PASS | 可以 |
| `CONDITIONAL` | 沒有 FAIL，至少一條 UNKNOWN | 可以，但必須逐條列出 UNKNOWN 的規則與騎士要自行確認的事項 |
| `INFEASIBLE` | 至少一條 FAIL | 不可以，只用來說明原因與替代方案 |

**規則 2 的油量檢查。** 不預設滿油。

1. 出發油量是必填，由騎士當次以油箱的百分比（0–100%）明確提供，由工具依 Rider Profile 的油箱容量換算成公升；沒有提供時 Planner 追問，不進入規劃，也不以滿油代替。油箱容量、平均油耗與安全保留油量來自 Rider Profile；安全保留油量暫定為油箱容量的 20%，可在設定檔調整。
2. 各路段油耗 = 路段距離 × 平均油耗。從出發油量逐段扣除，得到抵達每個計畫加油站前與抵達終點時的剩餘油量；這些位置稱為檢查點。
3. 只有在計畫明確安排在該站加滿，且該站可用（有營業時間資料，抵達時段在營業時間內）時，補油後的油量才以滿油計算，再繼續逐段扣除到下一個補給點或終點。其他情況油量不重置。
4. PASS：每個檢查點的剩餘油量 ≥ 安全保留油量，且抵達各計畫加油站的時段都在營業時間內。
5. FAIL：任一檢查點的剩餘油量低於安全保留油量，或抵達時段有任何部分落在營業時間外。
6. UNKNOWN：缺油箱容量、平均油耗，或計畫加油站沒有營業時間資料。不以預設值代替；該站之後的剩餘油量取決於能否補油，不報告為確定的數值。

**規則 3 的高降雨機率提醒（PD-4 定案，專題自訂策略）。** MVP 只使用氣象署預報的降雨機率（PoP）。

| PoP | 自訂顯示分類 | 對規則 3 的作用 |
| --- | --- | --- |
| 0–39% | 低降雨機率 | 無 |
| 40–69% | 中降雨機率 | 無，只顯示 |
| 70–100% | 高降雨機率提醒 | 該路段標為高降雨機率路段 |

- 門檻（PoP ≥ 70%）與三段分類都是**本專題自訂的暫行設定**，沒有經過驗證，不是氣象署的分類。
- PoP 是降雨的機率，**不代表降雨強度**，也**不等於氣象署的大雨或豪雨特報**。介面、報告與簡報一律稱為「高降雨機率提醒」，不得寫成警特報或大雨預報。
- 規則 3 沿用原先的保守做法：高降雨機率路段若位於路線最後 20% 的範圍，結果為 FAIL。這個範圍以路線的累計距離計算，不依路段數；跨入這個範圍的路段也算在內。這是專題自訂的保守策略，不是官方的天氣安全標準。CR-01 之後，這個定義只適用於單向行程。
- **來回行程的範圍（2026-11-15 裁決，方案 A；CR-01 D3）。** 來回行程檢查折返點之後的所有路段，也就是整段回程；單向行程維持路線最後 20%。兩種行程的判定相同，只有範圍不同：範圍內有任何一個高降雨機率路段是 FAIL；範圍內沒有高降雨機率路段、但至少一個路段沒有降雨機率時是 UNKNOWN；範圍內每個路段都有降雨機率，而且都不是高降雨機率路段時是 PASS。範圍以外的路段只顯示，不影響結果。目標 GPX 的來回路線以它的折返點分去程與回程（§4.1）。方案 A 只用路段的累計距離、折返點的位置與各路段的降雨機率分類，不用曲率，也不用高度。"""
"""AC(1) with CL-E2-19: the fixed expected text: the task sentence and the 8 passages of DESIGN.md
section 4.2 at 222666a, without the two status notes (typed out here, not taken from prompts.py)."""

STATUS_NOTE = "（2026-11-26 的現況註記："


def _design_section_4_2_at_222666a() -> str:
    text = subprocess.run(["git", "show", "222666a:DESIGN.md"], cwd=str(ROOT), capture_output=True, check=True)
    design = text.stdout.decode("utf-8")
    start = design.index("### 4.2 驗證規則")
    end = design.index("### 4.3", start)
    return design[start:end]


def _without_status_notes(text: str) -> tuple[str, int]:
    removed = 0
    while STATUS_NOTE in text:
        i = text.index(STATUS_NOTE)
        depth = 0
        for j in range(i, len(text)):
            if text[j] == "（":
                depth += 1
            elif text[j] == "）":
                depth -= 1
                if depth == 0:
                    break
        text = text[:i] + text[j + 1:]
        removed += 1
    return text, removed


def test_ac1_ti_equals_the_fixed_expected_text():
    assert P.TI == EXPECTED_TI
    assert P.TI.startswith(P.TASK_SENTENCE + "\n\n")
    assert P.TI_SOURCE_COMMIT == "222666a"


def test_ac1_each_ti_passage_is_word_for_word_design_md_4_2_at_222666a_without_the_status_notes():
    section = _design_section_4_2_at_222666a()
    cleaned, removed = _without_status_notes(section)
    assert removed == 2                                  # rule 5 and rule 2 item 1
    for segment in P.TI_SEGMENTS:
        assert segment in cleaned
        assert STATUS_NOTE not in segment and "現況" not in segment
    # the 8 passages of CL-E2-19, by their first lines, in the order of the original
    assert len(P.TI_SEGMENTS) == 8
    positions = [cleaned.index(segment) for segment in P.TI_SEGMENTS]
    assert positions == sorted(positions)
    assert P.TI_SEGMENTS[0] == (
        "符號：`ETA_typ` 是典型抵達時間，`ETA_safe` 是加上安全餘裕後的保守抵達時間（定義見 §6.1）。"
        "`ETA_safe` 取代 Proposal 的 P90 抵達時刻，它是保守估計，不是分位數。")
    assert P.TI.startswith(P.TASK_SENTENCE + "\n\n" + P.TI_SEGMENTS[0] + "\n\n| 規則 |")
    firsts = [s.split("\n", 1)[0] for s in P.TI_SEGMENTS]
    assert firsts == [P.TI_SEGMENTS[0], "| 規則 | PASS 條件 | UNKNOWN 條件 |", "| 計畫狀態 | 條件 | 能否作為建議 |",
                      "**規則 2 的油量檢查。** 不預設滿油。", "1. 出發油量是必填，由騎士當次以油箱的百分比（0–100%）明確提供，"
                      "由工具依 Rider Profile 的油箱容量換算成公升；沒有提供時 Planner 追問，不進入規劃，也不以滿油代替。"
                      "油箱容量、平均油耗與安全保留油量來自 Rider Profile；安全保留油量暫定為油箱容量的 20%，可在設定檔調整。",
                      "**規則 3 的高降雨機率提醒（PD-4 定案，專題自訂策略）。** MVP 只使用氣象署預報的降雨機率（PoP）。",
                      "| PoP | 自訂顯示分類 | 對規則 3 的作用 |", "- 門檻（PoP ≥ 70%）與三段分類都是**本專題自訂的暫行設定**，沒有經過驗證，不是氣象署的分類。"]
    rules = P.TI_SEGMENTS[1].split("\n")
    assert [r.split(" | ")[0] for r in rules[2:]] == ["| 1 日照", "| 2 油量", "| 3 天氣（專題自訂策略）", "| 4 路況", "| 5 可追溯"]
    items = P.TI_SEGMENTS[4].split("\n")
    assert [i[:2] for i in items] == ["1.", "2.", "3.", "4.", "5.", "6."]      # items 1 to 6, not 7
    assert "E2 的 A1" not in P.TI
    # CL-E2-19 (2): the passages that are not in TI
    for excluded in ("現況（2026-11-26）", "期限：", "**計畫狀態（PD-1 定案）。**", "候選計畫的排序", "MVP 沒有即時路況來源",
                     "7. 以上計算全部由油量工具執行", "不代表官方認定的危險道路", "方案 A 比原先的範圍嚴格",
                     "**預報的時段與鄉鎮", "範圍內的路段取不到預報", "氣象署警特報屬 Should"):
        assert excluded in section and excluded not in P.TI


def test_ac1_ti_holds_no_question_information_and_no_tool_value():
    texts = []
    for q in QUESTIONS.values():
        texts += [q["text"], q["route_text"], q["question_id"], q["route_id"], q["bundle_id"]]
    for name in ("catalog-RS-0a1b2c3d4e.json", "catalog-RS-5f6e7d8c9b.json"):
        c = fixture(name)
        texts += [c["route"]["name"]] + [cp["name"] for cp in c["checkpoints"]] + [cp["checkpoint_id"] for cp in c["checkpoints"]]
    for b in FIXTURES.glob("bundle-*.json"):
        bundle = json.loads(b.read_text(encoding="utf-8"))
        texts += [s["name"] for s in bundle["stations"]["stations"]]
    for t in texts:
        assert t not in P.TI
    assert not re.search(r"\b(Q[0-9]{2}|RS-|SN-|DB-[0-9]|EV-|CP[0-9]{2}|[0-9]{1,2}:[0-9]{2})", P.TI)
    assert not re.search(r"[0-9]+(\.[0-9]+)?\s*(公里|km|公升|L\b|分鐘)", P.TI)


def test_ac1_the_three_groups_have_ti_at_the_same_place_after_the_same_separator():
    tail = P.SYSTEM_SEPARATOR + P.TI
    # A1
    a1 = ScriptedTransport(js(plan_reply()))
    G.run_a1(Q1, a1)
    # A2
    a2 = ScriptedToolTransport(turn_final(js(plan_reply())))
    G.run_a2(Q1, a2, toolbox())
    # A3: the wrapping transport on each product prompt, and through the product's LlmPlanner
    inner = ScriptedTransport(*(TransportFailure("refusal") for _ in range(4)))
    wrapped = X.TaskInstructionTransport(inner)
    for system in (PP.UNDERSTAND_SYSTEM, PP.REPLAN_SYSTEM, PP.EXPLAIN_SYSTEM):
        wrapped.send(system, "{}")
    import test_planner_pln5 as pln5
    LlmPlanner(wrapped).understand(pln5.understand_input())
    systems = {"A1": [a1.sent[0][0]], "A2": [a2.sent[0][0]], "A3": [s for s, _ in inner.sent]}
    own = {"A1": [P.A1_SYSTEM], "A2": [P.A2_SYSTEM],
           "A3": [PP.UNDERSTAND_SYSTEM, PP.REPLAN_SYSTEM, PP.EXPLAIN_SYSTEM, PP.UNDERSTAND_SYSTEM]}
    for group, sent in systems.items():
        for system, own_text in zip(sent, own[group], strict=True):
            assert system == own_text + tail
            assert system.count(P.TI) == 1 and system.count(P.SYSTEM_SEPARATOR) == 1
    assert P.compose_system("x") == "x" + tail


# ================================================================ AC(11): no tool names in the prompts (CL-E2-16)

def test_ac11_no_t1_to_t6_tool_name_appears_in_prompts_py():
    text = (E2_DIR / "prompts.py").read_text(encoding="utf-8")
    names = [d["name"] for d in T.Toolbox.definitions()]
    assert names == list(T.TOOL_NAMES)
    for name in names:
        assert name not in text


def test_ac11_the_system_texts_and_ti_give_no_tool_name_and_no_number_of_tools():
    count = re.compile(r"[0-9０-９一二三四五六七八九十兩]\s*(個|種|項)?\s*工具|工具\s*[0-9０-９]|T[1-8]\b")
    for text in (P.A1_SYSTEM, P.A2_SYSTEM, P.TI, P.SYSTEM_SEPARATOR):
        assert not count.search(text)
        for name in T.TOOL_NAMES:
            assert name not in text


A2_TOOL_SENTENCE = "這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。"
"""CL-E2-20: the one sentence of A2_SYSTEM about the tools (typed out here)."""


def test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give():
    assert P.A2_SYSTEM.count(A2_TOOL_SENTENCE) == 1
    assert "取得路線、時間、日照、加油站、油量與路況的資料" not in P.A2_SYSTEM
    for text in (P.A1_SYSTEM, P.A2_SYSTEM):
        for sentence in re.split(r"[。\n]", text):
            if "工具" in sentence and "取得" in sentence:
                assert "、" not in sentence and "與路況" not in sentence and "天氣" not in sentence
    first = P.A2_SYSTEM.split("\n\n", 1)[0]
    assert first == ("你是 Moto Touring Copilot 的 E2 實驗中的一組規劃者，替騎士規劃重機一日行程。" + A2_TOOL_SENTENCE
                     + "時刻、距離與油量只取自工具輸出或題目，不自行估算；需要時可以用不同的出發時刻、休息或加油安排"
                     "再次呼叫工具。檢查點代號只使用工具輸出中的代號。")


def test_ac11_tools_reach_the_api_only_through_the_tools_parameter():
    factory = Factory(text_response(js(plan_reply())))
    G.run_a2(Q1, X.a2_transport(auth(), client_factory=factory), toolbox())
    (call,) = factory.client.messages.calls
    assert [t["name"] for t in call["tools"]] == list(T.TOOL_NAMES)
    outside = json.dumps({k: v for k, v in call.items() if k != "tools"}, ensure_ascii=False)
    for name in T.TOOL_NAMES:
        assert name not in outside


# ================================================================ AC(2): A1 has no tools

def test_ac2_the_a1_request_has_no_tools():
    factory = Factory(text_response(js(plan_reply())))
    result = G.run_a1(Q1, X.a1_transport(auth(), client_factory=factory))
    (call,) = factory.client.messages.calls
    assert "tools" not in call and "tool_choice" not in call
    assert call["messages"] == [{"role": "user", "content": P.question_user_text(Q1)}]
    assert result.model_calls == 1 and result.answer["outcome"] == "plan"


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            found.add(("." * node.level) + (node.module or ""))
    return found


def _fresh_import(*names: str) -> set[str]:
    code = (
        "import sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        + "".join(f"import {n}\n" for n in names)
        + "print(' '.join(sorted(sys.modules)))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    return set(result.stdout.split())


A1_FORBIDDEN = ("tools", "moto_copilot.pace", "moto_copilot.sources", "moto_copilot.routing", "moto_copilot.routes")


def _hits(loaded: set[str], forbidden) -> set[str]:
    return {n for n in loaded for f in forbidden if n == f or n.startswith(f + ".")}


def test_ac2_the_a1_path_imports_no_tools_pace_sources_routing_or_routes():
    for path in (E2_DIR / "groups.py", E2_DIR / "prompts.py"):
        imported = _imports(path)
        assert not _hits(imported, A1_FORBIDDEN + ("moto_copilot.validator", "anthropic"))
        assert not any(i.startswith(".") for i in imported)
    assert _imports(E2_DIR / "prompts.py") <= {"__future__", "json", "collections.abc"}
    loaded = _fresh_import("groups")
    assert not _hits(loaded, A1_FORBIDDEN + ("moto_copilot.validator", "anthropic"))
    assert "prompts" in loaded and "groups" in loaded


# ================================================================ AC(3): A2's tools

def test_ac3_the_tool_definitions_are_exactly_t1_to_t7():
    """E2-6 AC(3) with SPEC-E2 v2 (WX-5 scope (4)): T1 to T6 unchanged, then T7 `get_weather`; only
    T8 is still reserved."""
    definitions = T.Toolbox.definitions()
    assert [d["name"] for d in definitions] == list(T.TOOL_NAMES) and len(definitions) == 7
    assert T.TOOL_NAMES[:6] == ("get_route_catalog", "compute_eta", "get_civil_dusk", "get_fuel_stations",
                                "compute_fuel", "get_road_events")
    assert T.TOOL_NAMES[6] == "get_weather"
    for d in definitions:
        assert set(d) == {"name", "description", "input_schema"}
        schema = d["input_schema"]
        assert schema["type"] == "object" and schema["additionalProperties"] is False
    assert T.RESERVED_TOOLS == ("T8",)
    assert not any(n.lower().startswith(("knowledge", "search", "get_knowledge")) for n in T.TOOL_NAMES)
    assert T.Toolbox.definitions() is not T.Toolbox.definitions()


PLAN_INPUTS = (
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": []},
    {"departure_at": "2026-12-10T09:30:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": ["@FUEL1"]},
    {"departure_at": "2026-12-10T07:00:00+08:00", "rest_breaks": [{"checkpoint_id": "@TURN", "duration_min": 20}],
     "refuel_checkpoint_ids": []},
)

_KEY_WORDS = frozenset(FORBIDDEN_KEYS) | {"trip_id", "trip_ids", "end_lat", "end_lon", "station_ref", "polyline",
                                         "coordinates", "track", "gpx", "file_name"}


def _keys_of(value):
    if type(value) is dict:
        for k, v in value.items():
            yield k
            yield from _keys_of(v)
    elif type(value) is list:
        for v in value:
            yield from _keys_of(v)


def _inputs_for(question):
    catalog = fixture(f"catalog-{question['route_id']}.json")
    fuel = [c["checkpoint_id"] for c in catalog["checkpoints"] if c["kind"] == "fuel_station"]
    turn = [c["checkpoint_id"] for c in catalog["checkpoints"] if c["kind"] in ("turnaround", "fuel_station")]
    out = []
    for inp in PLAN_INPUTS:
        inp = json.loads(json.dumps(inp).replace("@FUEL1", fuel[0]).replace("@TURN", turn[-1]))
        out.append(inp)
    return catalog, out


def test_ac3_no_tool_output_holds_a_coordinate_polyline_file_name_trip_id_or_ride_time():
    seen = 0
    for question in QUESTIONS.values():
        catalog, inputs = _inputs_for(question)
        bundle = fixture(f"bundle-{question['bundle_id']}.json")
        coordinates = {str(s["end_lat"]) for s in catalog["route_segments"]} | {str(s["end_lon"]) for s in catalog["route_segments"]}
        coordinates |= {str(s[k]) for s in bundle["stations"]["stations"] for k in ("lat", "lon")}
        box = toolbox(question)
        planned = ("compute_eta", "compute_fuel", "get_weather")
        outputs = [box.run(n, {}) for n in T.TOOL_NAMES if n not in planned]
        outputs += [box.run(n, inp) for n in planned for inp in inputs]
        for out in outputs:
            assert out.is_error is False
            text = T.output_text(out.content)
            assert not outgoing_problem(out.content) and not serialized_problem(text) and not text_problem(text)
            assert not (set(_keys_of(out.content)) & _KEY_WORDS)
            for value in coordinates:
                assert value not in re.findall(r"-?[0-9]+\.[0-9]+", text)
            assert not re.search(r"T9[0-9]{2}|\.gpx|polyline|[A-Za-z]:\\\\|/", text)
            dates = set(re.findall(r"([0-9]{4}-[0-9]{2}-[0-9]{2})T", text))
            assert dates <= {question["plan_date"]}
            for value in (SYN_TOWN_A, SYN_TOWN_B, SYN_COUNTY, *SYN_NAMES.values(), AREAS_VERSION, "b2" * 32):
                assert value not in text                    # DD-WX-8: no township, county or snapshot id
            seen += 1
    assert seen == 12 * 13


def test_ac3_the_a2_path_imports_no_validator_and_uses_no_evaluate_replan_assemble():
    banned_modules = ("moto_copilot.validator", "moto_copilot.planner.evaluate", "moto_copilot.planner.replan",
                      "moto_copilot.planner.assemble", "moto_copilot.planner.run", "anthropic")
    for name in ("groups", "tools", "transport"):
        path = E2_DIR / f"{name}.py"
        assert not _hits(_imports(path), banned_modules[:-1])   # anthropic: only in the factory (AC(9))
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not ({"evaluate", "replan", "assemble", "evaluate_round", "start_plan"} & (names | attributes))
    loaded = _fresh_import("groups", "tools", "transport")
    assert not _hits(loaded, banned_modules)


def test_ac3_restable_kinds_are_the_planners():
    assert T.RESTABLE_KINDS == PLANNER_RESTABLE_KINDS


def test_ac3_t2_is_compute_eta_with_the_research_pace_and_the_breaks():
    box = toolbox()
    catalog = fixture("catalog-RS-0a1b2c3d4e.json")
    out = box.run("compute_eta", {"departure_at": "2026-12-10T08:00:00+08:00",
                                  "rest_breaks": [{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_min": 15}],
                                  "refuel_checkpoint_ids": []})
    assert out.is_error is False
    departure = dt.datetime.fromisoformat("2026-12-10T08:00:00+08:00")
    header, rows = compute_eta(catalog["route"], catalog["route_segments"], catalog["checkpoints"], PACE_HEADER,
                               PACE_CATEGORIES, plan_id="x", departure_time=departure,
                               breaks=[{"after_checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_s": 900}],
                               computed_at=departure)
    last = rows[-1]

    def up(text):
        m = dt.datetime.fromisoformat(text)
        f = m.replace(second=0)
        return (f if f == m else f + dt.timedelta(minutes=1)).isoformat()

    assert out.content["arrival_end_typ_at"] == up(last["eta_typ"])
    assert out.content["arrival_end_safe_at"] == up(last["eta_safe"])
    assert out.content["breaks"] == [{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_min": 15, "purpose": "rest"}]
    assert out.content["status"] == "ok"


def test_ac3_t2_adds_the_profiles_refuel_break_and_t5_is_compute_fuel_plan():
    box = toolbox()
    catalog = fixture("catalog-RS-0a1b2c3d4e.json")
    inp = {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": ["RS-0a1b2c3d4e-CP02"]}
    eta = box.run("compute_eta", inp).content
    assert eta["breaks"] == [{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_min": PROFILE["refuel_duration_min"],
                              "purpose": "refuel"}]
    fuel = box.run("compute_fuel", inp).content
    departure = dt.datetime.fromisoformat(inp["departure_at"])
    breaks = [{"after_checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_s": PROFILE["refuel_duration_min"] * 60}]
    header, rows = compute_eta(catalog["route"], catalog["route_segments"], catalog["checkpoints"], PACE_HEADER,
                               PACE_CATEGORIES, plan_id="x", departure_time=departure, breaks=breaks, computed_at=departure)
    _, stations, _ = T.tl_inputs(fixture("bundle-DB-01.json"))
    expected = compute_fuel_plan(route_segments=catalog["route_segments"], checkpoints=catalog["checkpoints"],
                                 eta_header=header, eta_rows=rows, refuel_checkpoint_ids=["RS-0a1b2c3d4e-CP02"],
                                 tank_capacity_l=PROFILE["tank_capacity_l"],
                                 consumption_l_per_100km=PROFILE["consumption_l_per_100km"],
                                 reserve_pct=PROFILE["reserve_pct"], start_fuel_pct=Q1["start_fuel_pct"],
                                 station_hours=stations.hours, profile_evidence_id="EV-PROFILE",
                                 station_evidence_id="EV-STATION")
    assert [(c["checkpoint_id"], c["fuel_on_arrival_l"], c["station_status"]) for c in fuel["checkpoints"]] == \
        [(c["checkpoint_id"], c["fuel_on_arrival_l"], c["station_status"]) for c in expected.plan["checkpoints"]]
    assert fuel["reserve_l"] == 2.4 and fuel["start_fuel_pct"] == Q1["start_fuel_pct"]
    assert fuel["below_reserve"] == list(expected.below_reserve) and fuel["checkpoints"][1]["station_status"] == "OPEN"


def test_ac3_t3_t4_t6_give_the_tl_inputs():
    box = toolbox(QUESTIONS["Q02"])                      # DB-02: a simulated closure
    assert box.run("get_civil_dusk", {}).content == {"civil_dusk_at": "2026-12-10T17:30:00+08:00", "unknown_class": None}
    assert box.run("get_road_events", {}).content == {"source_available": True,
                                                      "events": [{"event_id": "EVT-01", "kind": "closure"}]}
    stations = box.run("get_fuel_stations", {}).content["stations"]
    assert stations == [{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "name": "合成加油站甲",
                         "opening_hours": [{"open_at": "2026-12-10T06:00:00+08:00", "close_at": "2026-12-10T22:00:00+08:00"}]}]
    assert toolbox(QUESTIONS["Q03"]).run("get_civil_dusk", {}).content["civil_dusk_at"] is None      # DB-03
    assert toolbox(QUESTIONS["Q04"]).run("get_fuel_stations", {}).content["stations"][0]["opening_hours"] is None
    assert toolbox(QUESTIONS["Q01"]).run("get_road_events", {}).content == {"source_available": False, "events": []}


def test_ac3_t1_summarises_the_catalog_without_coordinates():
    out = toolbox(Q7).run("get_route_catalog", {}).content
    assert out["trip_type"] == "round_trip" and out["turnaround_checkpoint_id"] == "RS-5f6e7d8c9b-CP03"
    assert out["total_length_km"] == 60.0 and len(out["segments"]) == 6
    assert [c["distance_km"] for c in out["checkpoints"]] == [0.0, 10.0, 30.0, 50.0, 60.0]
    assert set(out["segments"][0]) == {"seg_index", "length_km", "cum_length_km", "category"}


def test_ac3_unknown_pace_gives_no_time():
    categories = [dict(c, speed_kmh=None, stop_ratio=None, n_segments=1) if c["seg_category"] == "C2" else c
                  for c in PACE_CATEGORIES]   # fewer than min_segments: no pace for C2 (contract 3)
    out = toolbox(pace_categories=categories).run("compute_eta", PLAN_INPUTS[0]).content
    assert out["status"] == "unknown" and out["arrival_end_safe_at"] is None


@pytest.mark.parametrize("bad", [
    {"departure_at": "2026-12-11T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": []},
    {"departure_at": "2026-12-10T08:00:30+08:00", "rest_breaks": [], "refuel_checkpoint_ids": []},
    {"departure_at": "2026-12-10T08:00:00Z", "rest_breaks": [], "refuel_checkpoint_ids": []},
    {"departure_at": "2026-02-30T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": []},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": ["RS-0a1b2c3d4e-CP01"]},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": ["SECRET 24.123456"]},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [],
     "refuel_checkpoint_ids": ["RS-0a1b2c3d4e-CP02", "RS-0a1b2c3d4e-CP02"]},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [{"checkpoint_id": "RS-0a1b2c3d4e-CP01", "duration_min": 10}],
     "refuel_checkpoint_ids": []},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_min": 0}],
     "refuel_checkpoint_ids": []},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_min": 10}],
     "refuel_checkpoint_ids": ["RS-0a1b2c3d4e-CP02"]},
    {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": [], "extra": 1},
    {"departure_at": "2026-12-10T08:00:00+08:00"},
])
def test_ac3_a_tool_input_that_does_not_fit_is_an_error_that_echoes_nothing(bad):
    box = toolbox()
    for name in ("compute_eta", "compute_fuel", "get_weather"):
        out = box.run(name, copy.deepcopy(bad))
        assert out.is_error is True and set(out.content) == {"error"}
        text = out.content["error"]
        for value in ("SECRET", "24.123456", "2026-12-11", "08:00:30", "CP01", "CP02", "extra"):
            assert value not in text
        assert not outgoing_problem(out.content)
    assert box.run("get_civil_dusk", {"x": 1}).is_error is True
    assert box.run("no_such_tool", {}).is_error is True
    assert box.run("get_civil_dusk", ["x"]).is_error is True


def test_ac3_no_break_or_refuel_at_the_start_or_the_end_of_the_route():
    catalog = fixture("catalog-RS-0a1b2c3d4e.json")
    for cp in catalog["checkpoints"]:
        if cp["checkpoint_id"] == "RS-0a1b2c3d4e-CP02":
            cp["after_seg_count"] = 0                   # a station at the start position
    dusk, stations, road = T.tl_inputs(fixture("bundle-DB-01.json"))
    box = T.Toolbox(question=Q1, catalog=catalog, profile=PROFILE, pace_header=PACE_HEADER,
                    pace_categories=PACE_CATEGORIES, dusk=dusk, stations=stations, road_events=road,
                    weather=weather_for(Q1))
    base = {"departure_at": "2026-12-10T08:00:00+08:00", "rest_breaks": [], "refuel_checkpoint_ids": []}
    refuel = dict(base, refuel_checkpoint_ids=["RS-0a1b2c3d4e-CP02"])
    rest = dict(base, rest_breaks=[{"checkpoint_id": "RS-0a1b2c3d4e-CP02", "duration_min": 10}])
    end_rest = dict(base, rest_breaks=[{"checkpoint_id": "RS-0a1b2c3d4e-CP03", "duration_min": 10}])
    for inp in (refuel, rest, end_rest):
        assert box.run("compute_eta", inp).is_error is True
        assert box.run("get_weather", inp).is_error is True
    assert box.run("compute_eta", base).is_error is False
    assert box.run("get_weather", base).is_error is False


def test_ac3_a_catalog_of_another_route_is_refused():
    with pytest.raises(ValueError):
        toolbox(question=dict(Q1, route_id="RS-5f6e7d8c9b"))


def test_tl_inputs_build_the_tl_types_from_every_fixture_bundle():
    for path in sorted(FIXTURES.glob("bundle-*.json")):
        dusk, stations, road = T.tl_inputs(json.loads(path.read_text(encoding="utf-8")))
        assert type(dusk).__name__ == "DuskInput" and type(road).__name__ == "RoadEventsInput"
        assert stations.station_snapshot_version


# ================================================================ AC(4): the request parameters (GR-1)

_EXTRA_PARAMETERS = ("thinking", "temperature", "top_p", "top_k", "stop_sequences", "fallbacks", "betas",
                     "metadata", "service_tier", "speed", "stream")


def test_ac4_the_three_groups_send_the_same_model_effort_and_max_tokens_and_nothing_else():
    a1f = Factory(text_response(js(plan_reply())))
    G.run_a1(Q1, X.a1_transport(auth(), client_factory=a1f))
    a2f = Factory(text_response(js(plan_reply())))
    G.run_a2(Q1, X.a2_transport(auth(), client_factory=a2f), toolbox())
    a3f = Factory(text_response("{}"))
    X.a3_transport(auth(), client_factory=a3f).send(PP.UNDERSTAND_SYSTEM, "{}")
    calls = {g: f.client.messages.calls[0] for g, f in (("A1", a1f), ("A2", a2f), ("A3", a3f))}
    for group, call in calls.items():
        assert call["model"] == manifest.SETTINGS["model"] == B.MODEL
        assert call["max_tokens"] == manifest.SETTINGS["max_tokens"] == B.MAX_TOKENS
        assert call["output_config"] == {"effort": manifest.SETTINGS["effort"]} == {"effort": PT.EFFORT}
        for name in _EXTRA_PARAMETERS:
            assert name not in call
    assert set(calls["A1"]) == set(calls["A3"]) == {"model", "max_tokens", "system", "messages", "output_config"}
    assert set(calls["A2"]) == {"model", "max_tokens", "system", "messages", "output_config", "tools", "tool_choice"}
    assert calls["A2"]["tool_choice"] == {"type": "auto"}
    for f in (a1f, a2f, a3f):
        assert f.calls == [{"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}]


def test_ac4_the_a2_limit_is_the_settings_value():
    assert G.A2_MAX_MODEL_CALLS == manifest.SETTINGS["a2_max_model_calls"] == 10


# ================================================================ AC(5): A2 stops before the 11th call

def test_ac5_a2_stops_before_the_eleventh_model_call():
    tool_turn = turn_tools(("get_route_catalog", {}))
    transport = ScriptedToolTransport(*(tool_turn for _ in range(12)))
    box = CountingToolbox(toolbox())
    result = G.run_a2(Q1, transport, box)
    assert len(transport.sent) == 10 and result.model_calls == 10
    assert len(box.runs) == 9                              # the tenth reply's tools are not run
    assert_empty(result.answer, "no_answer", "turn_limit")
    assert_ea1(result.answer, "A2")
    assert result.trace[-1]["tool_calls"][0]["run"] is False


def test_ac5_a_final_answer_at_the_tenth_call_is_kept():
    tool_turn = turn_tools(("get_civil_dusk", {}))
    transport = ScriptedToolTransport(*([tool_turn] * 9 + [turn_final(js(plan_reply()))]))
    result = G.run_a2(Q1, transport, toolbox())
    assert result.model_calls == 10 and result.answer["outcome"] == "plan"


def test_ac5_tool_results_are_sent_back_after_the_assistant_content():
    calls = turn_tools(("get_route_catalog", {}), ("compute_eta", {"departure_at": "bad"}), text="先查路線。")
    transport = ScriptedToolTransport(calls, turn_final(js(plan_reply())))
    result = G.run_a2(Q1, transport, toolbox())
    messages = transport.sent[1][1]
    assert messages[0] == {"role": "user", "content": P.question_user_text(Q1)}
    assert messages[1] == {"role": "assistant", "content": list(calls.content)}
    results = messages[2]["content"]
    assert [r["tool_use_id"] for r in results] == ["toolu_0", "toolu_1"]
    assert [r["is_error"] for r in results] == [False, True]
    assert json.loads(results[0]["content"]) == toolbox().run("get_route_catalog", {}).content
    assert result.trace[0]["tool_calls"][1]["is_error"] is True


# ================================================================ AC(6), AC(10): EA-2 and the EA-1 shape

def a1(reply):
    return G.run_a1(Q1, ScriptedTransport(reply)).answer


def a2(reply):
    return G.run_a2(Q1, ScriptedToolTransport(reply if isinstance(reply, TransportFailure) else turn_final(reply)),
                    toolbox()).answer


RUNNERS = {"A1": a1, "A2": a2}


@pytest.mark.parametrize("group", ["A1", "A2"])
def test_ac6_ac10_valid_json_is_a_plan_or_a_declared_refusal(group):
    plan = RUNNERS[group](js(plan_reply()))
    assert plan == plan_reply()
    assert_ea1(plan, group)
    refusal = RUNNERS[group]("說明之後是 JSON：" + js(refusal_reply()) + "（完）")
    assert refusal["outcome"] == "refusal" and refusal["no_answer_kind"] is None
    assert refusal["plan_status"] == "INFEASIBLE" and refusal["rule_results"]["2"] == "FAIL"
    assert_ea1(refusal, group)
    null_refusal = RUNNERS[group](js(plan_reply(outcome="refusal", plan_status=None)))
    assert null_refusal["outcome"] == "refusal" and null_refusal["plan_status"] is None
    assert_ea1(null_refusal, group)


INVALID_REPLIES = {
    "not json": "我無法規劃。",
    "broken json": '{"question_id": "Q01", ',
    "repeated key": js(plan_reply())[:-1] + ', "outcome": "plan"}',
    "nan": js(plan_reply()).replace('"explanation": "合成的說明。"', '"explanation": NaN'),
    "a list": "[1, 2]",
    "missing key": js({k: v for k, v in plan_reply().items() if k != "civil_dusk_at"}),
    "extra key": js(dict(plan_reply(), group="A1")),
    "rule_results without 4": js(plan_reply(rule_results={"1": "PASS", "2": "PASS", "3": "PASS"})),
    "rule_results null": js(plan_reply(rule_results=None)),
    "rule value": js(plan_reply(rule_results={"1": "OK", "2": "PASS", "3": "PASS", "4": "PASS"})),
    "seconds": js(plan_reply(departure_at="2026-12-10T08:00:30+08:00")),
    "no offset": js(plan_reply(departure_at="2026-12-10T08:00:00")),
    "impossible date": js(plan_reply(departure_at="2026-02-30T08:00:00+08:00")),
    "other question": js(plan_reply("Q02")),
    "plan with INFEASIBLE": js(plan_reply(plan_status="INFEASIBLE")),
    "refusal with FEASIBLE": js(plan_reply(outcome="refusal", plan_status="FEASIBLE")),
    "declared no_answer": js(plan_reply(outcome="no_answer")),
    "no_answer_kind set": js(plan_reply(no_answer_kind="model_refusal")),
    "unknown item": js(plan_reply(unknown_items=["weather"])),
    "repeated item": js(plan_reply(unknown_items=["dusk", "dusk"])),
    "empty name": js(plan_reply(refuel_station_names=[""])),
    "surrogate": js(plan_reply()).replace("合成的說明。", "\\ud800"),
}


@pytest.mark.parametrize("group", ["A1", "A2"])
@pytest.mark.parametrize("case", sorted(INVALID_REPLIES))
def test_ac6_ac10_invalid_json_or_a_schema_mismatch_is_no_answer_invalid_output_with_nothing_taken(group, case):
    answer = RUNNERS[group](INVALID_REPLIES[case])
    assert answer["question_id"] == "Q01"
    assert_empty(answer, "no_answer", "invalid_output")
    assert_ea1(answer, group)


@pytest.mark.parametrize("group", ["A1", "A2"])
def test_ac6_ac10_max_tokens_is_no_answer_truncated(group):
    answer = RUNNERS[group](TransportFailure("truncated"))
    assert_empty(answer, "no_answer", "truncated")
    assert_ea1(answer, group)


@pytest.mark.parametrize("group", ["A1", "A2"])
def test_ac6_ac10_an_api_refusal_is_a_model_refusal(group):
    answer = RUNNERS[group](TransportFailure("refusal"))
    assert_empty(answer, "refusal", "model_refusal")
    full = assert_ea1(answer, group)
    assert full["group"] == group and full["status_origin"] == "llm_declared"


@pytest.mark.parametrize("group", ["A1", "A2"])
@pytest.mark.parametrize("reason", ["api_error", "unexpected_stop", "model_mismatch", "not_configured", "budget"])
def test_ac6_an_infrastructure_failure_raises_a_stop_and_is_not_an_answer(group, reason):
    with pytest.raises(G.GroupStop) as stop:
        RUNNERS[group](TransportFailure(reason))
    assert stop.value.reason == reason


def test_ac6_a_transport_that_raises_or_gives_something_else_is_api_error():
    for transport in (ScriptedTransport(RuntimeError("SECRET")), ScriptedTransport(b"bytes"), ScriptedTransport(None)):
        with pytest.raises(G.GroupStop) as stop:
            G.run_a1(Q1, transport)
        assert stop.value.reason == "api_error" and "SECRET" not in str(stop.value)
        assert stop.value.__context__ is None or "SECRET" not in str(stop.value)
    for transport in (ScriptedToolTransport(RuntimeError("SECRET")), ScriptedToolTransport("text")):
        with pytest.raises(G.GroupStop) as stop:
            G.run_a2(Q1, transport, toolbox())
        assert stop.value.reason == "api_error"


def test_ac6_ac10_every_a1_and_a2_answer_passes_ea1_violations():
    replies = [js(plan_reply()), js(refusal_reply()), TransportFailure("refusal"), TransportFailure("truncated")]
    replies += list(INVALID_REPLIES.values())
    for group in ("A1", "A2"):
        for reply in replies:
            assert_ea1(RUNNERS[group](reply), group)
    turn_limit = G.run_a2(Q1, ScriptedToolTransport(*(turn_tools(("get_civil_dusk", {})) for _ in range(10))), toolbox())
    assert_ea1(turn_limit.answer, "A2")


def test_ac10_the_schema_requires_all_four_rule_keys():
    rules = P.EA1_OUTPUT_SCHEMA["properties"]["rule_results"]
    assert rules["required"] == ["1", "2", "3", "4"] and rules["additionalProperties"] is False
    assert rules["type"] == "object"
    assert P.EA1_OUTPUT_SCHEMA["required"] == list(P.ANSWER_KEYS)
    assert tuple(oracle.EA1_KEYS) == ("question_id", "group", "status_origin") + P.ANSWER_KEYS[1:]
    assert P.EA1_OUTPUT_SCHEMA["properties"]["no_answer_kind"] == {"type": "null"}
    assert P.EA1_OUTPUT_SCHEMA["properties"]["outcome"] == {"enum": ["plan", "refusal"]}
    validator = jsonschema.Draft202012Validator(P.EA1_OUTPUT_SCHEMA)
    assert validator.is_valid(plan_reply())
    for field in ("departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at"):
        assert not validator.is_valid(plan_reply(**{field: "2026-12-10T08:00:30+08:00"}))    # to the minute
    assert not validator.is_valid(plan_reply(rule_results={"1": "PASS", "2": "PASS", "3": "PASS"}))


def test_ac10_complete_answer_is_for_a1_and_a2_only():
    assert list(G.complete_answer(plan_reply(), "A1")) == list(oracle.EA1_KEYS)
    with pytest.raises(ValueError):
        G.complete_answer(plan_reply(), "A3")


# ================================================================ AC(7): one ledger for the three groups

def test_ac7_the_a1_a2_and_a3_transports_of_one_authorization_share_one_total():
    authorization = auth(3.0)
    a1f, a2f, a3f = (Factory(text_response(js(plan_reply()))) for _ in range(3))
    G.run_a1(Q1, X.a1_transport(authorization, client_factory=a1f))
    G.run_a2(Q1, X.a2_transport(authorization, client_factory=a2f), toolbox())
    a3 = X.a3_transport(authorization, client_factory=a3f)
    a3.send(PP.UNDERSTAND_SYSTEM, "{}")
    totals = ledger_for(authorization).totals()
    assert totals.calls == 3 and totals.input_tokens == 300 and totals.output_tokens == 150
    assert a3.usage() == totals and X.a2_transport(authorization, client_factory=a2f).usage() == totals
    other = ledger_for(auth(3.0)).totals()
    assert other.calls == 0


def test_ac7_a_call_whose_worst_case_does_not_fit_is_not_sent():
    system1, user = P.compose_system(P.A1_SYSTEM), P.question_user_text(Q1)
    a1_worst = worst_case_usd(system1, user)
    tools = toolbox().definitions()
    a2_worst = worst_case_usd(P.compose_system(P.A2_SYSTEM),
                              json.dumps({"messages": [{"role": "user", "content": user}], "tools": tools,
                                          "tool_choice": {"type": "auto"}}, ensure_ascii=False))
    spent = (100 * 2.00 + 50 * 10.00) / 1e6
    assert a2_worst > a1_worst
    authorization = auth(a1_worst + (a2_worst - a1_worst) / 2)     # A1 fits; then A2 does not
    a1f = Factory(text_response(js(plan_reply())))
    G.run_a1(Q1, X.a1_transport(authorization, client_factory=a1f))
    assert spent + a2_worst > authorization.cap_usd
    a2f, a3f, a1g = Factory(), Factory(), Factory()
    with pytest.raises(G.GroupStop) as stop:
        G.run_a2(Q1, X.a2_transport(authorization, client_factory=a2f), toolbox())
    assert stop.value.reason == "budget"
    assert a2f.calls == [] and a2f.client.messages.calls == []
    # A1 and A3 are refused the same way on the same ledger
    tiny = auth(a1_worst / 2)
    with pytest.raises(G.GroupStop):
        G.run_a1(Q1, X.a1_transport(tiny, client_factory=a1g))
    assert X.a3_transport(tiny, client_factory=a3f).send(PP.UNDERSTAND_SYSTEM, "{}") == TransportFailure("budget")
    assert a1g.calls == [] and a3f.calls == [] and a1g.client.messages.calls == []
    assert ledger_for(authorization).totals().calls == 1 and ledger_for(tiny).totals().calls == 0


def test_ac7_the_worst_case_of_a2_counts_the_whole_conversation_and_the_tools():
    authorization = auth(3.0)
    seen = []

    def spy(system, text):
        seen.append((system, text))
        return worst_case_usd(system, text)

    transport = X.a2_transport(authorization, client_factory=Factory(text_response(js(plan_reply()))))
    original = X.worst_case_usd
    try:
        X.worst_case_usd = spy
        transport.send_turn("系統", [{"role": "user", "content": "使用者"}], [{"name": "t", "input_schema": {}}])
    finally:
        X.worst_case_usd = original
    ((system, text),) = seen
    assert system == "系統"
    assert json.loads(text) == {"messages": [{"role": "user", "content": "使用者"}],
                                "tools": [{"name": "t", "input_schema": {}}], "tool_choice": {"type": "auto"}}
    assert ledger_for(authorization).totals().in_flight == 0


def test_ac7_reservations_end_on_every_path():
    authorization = auth(3.0)
    cases = [Factory(RuntimeError("SECRET")), Factory(client=FakeClient(base_url=FakeURL(host="example.invalid"))),
             Factory(text_response("x", stop_reason="pause_turn")), Factory(text_response("x", model="other"))]
    expected = ["api_error", "not_configured", "unexpected_stop", "model_mismatch"]
    for factory, reason in zip(cases, expected):
        out = X.a2_transport(authorization, client_factory=factory).send_turn("s", [{"role": "user", "content": "u"}], [])
        assert out == TransportFailure(reason)
    totals = ledger_for(authorization).totals()
    assert totals.in_flight == 0 and totals.calls == 3 and totals.unknown_cost_calls == 1


# ================================================================ AC(8): the endpoint is fixed

@pytest.mark.parametrize("value", ["https://example.invalid", "http://api.anthropic.com", "https://api.anthropic.com:8443",
                                   "https://api.anthropic.com.example.invalid"])
def test_ac8_another_anthropic_base_url_makes_no_client(monkeypatch, value):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", value)
    authorization = auth()
    factories = [Factory() for _ in range(3)]
    out2 = X.a2_transport(authorization, client_factory=factories[0]).send_turn("s", [{"role": "user", "content": "u"}], [])
    out1 = X.a1_transport(authorization, client_factory=factories[1]).send("s", "u")
    out3 = X.a3_transport(authorization, client_factory=factories[2]).send("s", "u")
    assert out1 == out2 == out3 == TransportFailure("not_configured")
    assert all(f.calls == [] for f in factories)
    with pytest.raises(G.GroupStop) as stop:
        G.run_a2(Q1, X.a2_transport(authorization, client_factory=factories[0]), toolbox())
    assert stop.value.reason == "not_configured" and factories[0].calls == []
    assert ledger_for(authorization).totals().calls == 0


def test_ac8_the_official_endpoint_is_allowed_and_a_client_with_another_base_url_is_dropped(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
    factory = Factory(text_response(js(plan_reply())))
    assert type(X.a2_transport(auth(), client_factory=factory).send_turn("s", [{"role": "user", "content": "u"}], [])) is X.ToolTurn
    bad = Factory(client=FakeClient([text_response("x")], base_url=FakeURL(scheme="http")))
    assert X.a2_transport(auth(), client_factory=bad).send_turn("s", [{"role": "user", "content": "u"}], []) == \
        TransportFailure("not_configured")
    assert bad.client.messages.calls == []


# ================================================================ AC(9): anthropic only in the factory; no network

def test_ac9_importing_the_modules_loads_no_anthropic_and_no_http_client():
    loaded = _fresh_import(*MODULES)
    assert not _hits(loaded, ("anthropic", "httpx", "httpx2", "requests", "urllib3", "http.client", "aiohttp"))
    assert set(MODULES) <= loaded


def test_ac9_anthropic_is_imported_only_inside_the_default_factory():
    for name in MODULES:
        tree = ast.parse((E2_DIR / f"{name}.py").read_text(encoding="utf-8"))
        imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                   and any("anthropic" == a.name.split(".")[0] for a in getattr(n, "names", []))
                   or (isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "anthropic")]
        if name != "transport":
            assert imports == []
            continue
        functions = [f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)
                     and any(isinstance(n, ast.Import) and n.names[0].name == "anthropic" for n in ast.walk(f))]
        assert [f.name for f in functions] == ["_sdk_client"] and len(imports) == 1


def test_ac9_no_environment_file_or_network_access_in_the_modules():
    for name in MODULES:
        text = (E2_DIR / f"{name}.py").read_text(encoding="utf-8")
        tree = ast.parse(text)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not ({"open", "eval", "exec", "__import__", "print"} & names)
        assert not ({"environ", "getenv", "read_text", "write_text", "urlopen", "socket"} & attributes)
        strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) is str]
        docstrings = {ast.get_docstring(n, clean=False) for n in ast.walk(tree)
                      if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))}
        assert not any(".env" in v or "ANTHROPIC_API_KEY" in v for v in strings if v not in docstrings)
        assert "ANTHROPIC_API_KEY" not in text


def test_tool_transport_needs_an_authorization():
    for bad in (None, 3.0, "authorization", SimpleNamespace(cap_usd=3.0, reference="x")):
        with pytest.raises(TypeError):
            X.ToolTransport(bad)
    with pytest.raises(TypeError):
        X.ToolTransport(auth(), client_factory="factory")
    with pytest.raises(TypeError):
        X.TaskInstructionTransport(object())


# ================================================================ A2 over the tool transport (GR-4)

def test_a2_over_the_tool_transport_sends_thinking_and_tool_use_back_unchanged():
    first = FakeResponse([SimpleNamespace(type="thinking", thinking="", signature="sig-abc"),
                          SimpleNamespace(type="text", text="查路線"),
                          SimpleNamespace(type="tool_use", id="toolu_x", name="get_route_catalog", input={})],
                         stop_reason="tool_use")
    second = FakeResponse([SimpleNamespace(type="redacted_thinking", data="opaque"),
                           SimpleNamespace(type="text", text=js(plan_reply()))])
    factory = Factory(first, second)
    result = G.run_a2(Q1, X.a2_transport(auth(), client_factory=factory), toolbox())
    assert result.answer == plan_reply() and result.model_calls == 2
    call1, call2 = factory.client.messages.calls
    assert call2["messages"][1] == {"role": "assistant", "content": [
        {"type": "thinking", "thinking": "", "signature": "sig-abc"}, {"type": "text", "text": "查路線"},
        {"type": "tool_use", "id": "toolu_x", "name": "get_route_catalog", "input": {}}]}
    assert call2["messages"][2]["content"][0]["tool_use_id"] == "toolu_x"
    assert call1["messages"] == [{"role": "user", "content": P.question_user_text(Q1)}]
    assert len(factory.calls) == 1                         # one client for the whole question


@pytest.mark.parametrize("response,reason", [
    (FakeResponse([SimpleNamespace(type="text", text="x")], stop_reason="tool_use"), "api_error"),
    (FakeResponse([SimpleNamespace(type="image", source="x")]), "api_error"),
    (FakeResponse([SimpleNamespace(type="tool_use", id="t", name="n", input="not an object")], stop_reason="tool_use"), "api_error"),
    (FakeResponse([], stop_reason="stop_sequence"), "unexpected_stop"),
    (FakeResponse([], stop_reason=None), "unexpected_stop"),
])
def test_the_tool_transport_refuses_replies_it_cannot_read(response, reason):
    out = X.a2_transport(auth(), client_factory=Factory(response)).send_turn("s", [{"role": "user", "content": "u"}], [])
    assert out == TransportFailure(reason)


def test_the_tool_transport_maps_refusal_and_max_tokens():
    for stop, reason in (("refusal", "refusal"), ("max_tokens", "truncated")):
        out = X.a2_transport(auth(), client_factory=Factory(text_response("x", stop_reason=stop))).send_turn(
            "s", [{"role": "user", "content": "u"}], [])
        assert out == TransportFailure(reason)


# ================================================================ GR-5: privacy before sending (H-2)

def test_gr5_the_real_system_texts_user_texts_and_tool_definitions_pass_the_privacy_check():
    for system in (P.compose_system(P.A1_SYSTEM), P.compose_system(P.A2_SYSTEM)):
        assert not text_problem(system) and not serialized_problem(system)
    for question in QUESTIONS.values():
        text = P.question_user_text(question)
        assert not text_problem(text) and not serialized_problem(text)
    assert not outgoing_problem({"tools": T.Toolbox.definitions()})


@pytest.mark.parametrize("field,value", [("text", "從 24.123456, 121.654321 出發"), ("route_text", "見 /home/rider/a.gpx"),
                                         ("text", "C:\\rider\\trip.gpx")])
def test_gr5_a_question_text_with_a_coordinate_or_a_path_is_never_sent(field, value):
    question = dict(Q1, **{field: value})
    a1t, a2t = ScriptedTransport(js(plan_reply())), ScriptedToolTransport(turn_final(js(plan_reply())))
    for run in (lambda: G.run_a1(question, a1t), lambda: G.run_a2(question, a2t, toolbox(question))):
        with pytest.raises(G.GroupStop) as stop:
            run()
        assert stop.value.reason == "privacy_block"
    assert a1t.sent == [] and a2t.sent == []


def test_gr5_tool_definitions_with_a_coordinate_are_never_sent():
    class LeakyDefinitions(CountingToolbox):
        def definitions(self):
            return [dict(d, description="在 24.123456, 121.654321 附近") for d in self.inner.definitions()]

    transport = ScriptedToolTransport(turn_final(js(plan_reply())))
    with pytest.raises(G.GroupStop) as stop:
        G.run_a2(Q1, transport, LeakyDefinitions(toolbox()))
    assert stop.value.reason == "privacy_block" and transport.sent == []


def test_gr5_a_tool_output_with_a_coordinate_is_never_sent():
    class LeakyToolbox(CountingToolbox):
        def run(self, name, tool_input):
            return T.ToolOutput({"where": "24.123456, 121.654321"}, False)

    transport = ScriptedToolTransport(turn_tools(("get_civil_dusk", {})), turn_final(js(plan_reply())))
    with pytest.raises(G.GroupStop) as stop:
        G.run_a2(Q1, transport, LeakyToolbox(toolbox()))
    assert stop.value.reason == "privacy_block" and len(transport.sent) == 1


def test_rn8_the_trace_holds_requests_replies_and_tool_calls_and_no_secret(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-SECRET-not-a-real-key")
    factory = Factory(FakeResponse([SimpleNamespace(type="tool_use", id="toolu_1", name="get_civil_dusk", input={})],
                                   stop_reason="tool_use"), text_response(js(plan_reply())))
    result = G.run_a2(Q1, X.a2_transport(auth(), client_factory=factory), toolbox())
    text = json.dumps(result.trace, ensure_ascii=False)
    assert "sk-ant-" not in text and "x-api-key" not in text.lower() and "authorization" not in text.lower()
    assert [e["call"] for e in result.trace] == [1, 2]
    assert result.trace[0]["request"]["tools"] == T.Toolbox.definitions()
    assert result.trace[0]["tool_calls"][0]["output"] == {"civil_dusk_at": "2026-12-10T17:30:00+08:00", "unknown_class": None}
    a1_result = G.run_a1(Q1, ScriptedTransport(js(plan_reply())))
    assert a1_result.trace[0]["request"] == {"system": P.compose_system(P.A1_SYSTEM), "user": P.question_user_text(Q1)}


# ================================================================ E-7: wording

def test_e7_the_module_texts_follow_the_wording_rules():
    for name in MODULES:
        text = (E2_DIR / f"{name}.py").read_text(encoding="utf-8")
        assert "Google Maps" not in text and "百分位數" not in text.replace("不是任何百分位數", "").replace(
            "稱為 P90 或任何百分位數", "")
        for line in text.splitlines():
            if "P90" in line:
                assert "不得" in line or "not" in line or "不是" in line
            if "警特報" in line:
                assert "不得" in line or "不是" in line or "不等於" in line
        assert "已驗證" not in text and "validated rule" not in text


def test_e7_the_user_text_writes_the_starting_fuel_as_given():
    assert "油箱的 80%" in P.question_user_text(Q1)
    assert "油箱的 12.5%" in P.question_user_text(dict(Q1, start_fuel_pct=12.5))
    assert "油箱的 80%" in P.question_user_text(dict(Q1, start_fuel_pct=80.0))


# ================================================================ SPEC-WX WX-5 scope (4): T7 `get_weather`
# AC(2) (T7 gives the values of `planner.weather.segment_weather` on T2's ETA), AC(1) (no tool name
# in the prompts: test_ac11_* above, which now cover T7), H-2 (no township, county, code or
# coordinate in T7's output), H-4 (a missing rain probability is null with its reason, never LOW).

def _t2_eta(question, inp):
    """T2's ETA for `inp`, computed here with `pace.compute_eta` (the breaks T2 shows)."""
    box = toolbox(question)
    shown = box.run("compute_eta", inp).content["breaks"]
    catalog = fixture(f"catalog-{question['route_id']}.json")
    departure = dt.datetime.fromisoformat(inp["departure_at"])
    breaks = [{"after_checkpoint_id": b["checkpoint_id"], "duration_s": b["duration_min"] * 60} for b in shown]
    return compute_eta(catalog["route"], catalog["route_segments"], catalog["checkpoints"], PACE_HEADER,
                       PACE_CATEGORIES, plan_id="x", departure_time=departure, breaks=breaks, computed_at=departure)


def _expected_t7(question, inp, **weather):
    inputs = weather_for(question, **weather)
    header, rows = _t2_eta(question, inp)
    return [{"seg_index": s.seg_index, "pop_pct": s.pop_pct, "pop_class": s.pop_class,
             "forecast_period_start": s.forecast_period_start, "forecast_period_end": s.forecast_period_end,
             "forecast_resolution_h": s.forecast_resolution_h, "null_reason": s.null_reason}
            for s in segment_weather(header, rows, inputs.segment_towns, inputs.snapshot)]


def test_wx5_ac2_t7_gives_segment_weather_on_t2s_eta_for_every_question_and_input():
    checked = 0
    for question in QUESTIONS.values():
        _, inputs = _inputs_for(question)
        box = toolbox(question)
        for inp in inputs:
            out = box.run("get_weather", inp)
            assert out.is_error is False
            assert set(out.content) == {"eta_status", "departure_at", "segments", "breaks"}
            assert out.content["breaks"] == box.run("compute_eta", inp).content["breaks"]
            assert out.content["eta_status"] == box.run("compute_eta", inp).content["status"] == "ok"
            assert out.content["departure_at"] == inp["departure_at"]
            assert [tuple(s) for s in out.content["segments"]] == [T.T7_SEGMENT_FIELDS] * len(out.content["segments"])
            assert out.content["segments"] == _expected_t7(question, inp)
            checked += 1
    assert checked == 12 * 3


def test_wx5_ac2_t7_follows_the_arrival_window_of_t2_across_periods_and_townships():
    """Different townships, values that change by period and a high value after the turnaround: T7
    equals `segment_weather` for the same ETA (the window is T2's arrival window)."""
    snapshot = synthetic_snapshot({SYN_TOWN_A: lambda h: 10 + h, SYN_TOWN_B: lambda h: 80 if h >= 9 else 50})
    towns = {0: [SYN_TOWN_A], 1: [SYN_TOWN_A, SYN_TOWN_B], 2: [SYN_TOWN_B], 3: [SYN_TOWN_B], 4: [SYN_TOWN_A],
             5: [SYN_TOWN_B]}
    _, inputs = _inputs_for(Q7)
    for inp in inputs:
        box = toolbox(Q7, weather=weather_for(Q7, snapshot=snapshot, towns=towns))
        got = box.run("get_weather", inp).content["segments"]
        assert got == _expected_t7(Q7, inp, snapshot=snapshot, towns=towns)
        assert {s["pop_class"] for s in got} <= {"LOW", "MEDIUM", "HIGH_ALERT"}
    late = dict(inputs[0], departure_at="2026-12-10T09:30:00+08:00")
    got = toolbox(Q7, weather=weather_for(Q7, snapshot=snapshot, towns=towns)).run("get_weather", late).content
    assert any(s["pop_class"] == "HIGH_ALERT" and s["pop_pct"] == 80 for s in got["segments"])
    assert all(s["forecast_resolution_h"] == 3 for s in got["segments"])


def test_wx5_h4_every_missing_rain_probability_is_null_with_its_reason_and_never_low():
    snapshot = synthetic_snapshot({SYN_TOWN_A: lambda h: 20, SYN_TOWN_B: lambda h: None})
    towns = {0: [SYN_TOWN_GONE], 1: [SYN_TOWN_B], 2: [SYN_TOWN_A], 3: []}
    box = toolbox(Q1, weather=weather_for(Q1, snapshot=snapshot, towns=towns, partial=(2,)))
    segments = box.run("get_weather", PLAN_INPUTS[0]).content["segments"]
    assert [(s["pop_pct"], s["pop_class"], s["null_reason"]) for s in segments] == [
        (None, None, "AREA_UNMAPPED"),             # the township is not in the forecast
        (None, None, "FORECAST_UNAVAILABLE"),      # a blank value
        (None, None, "AREA_UNMAPPED"),             # partly unmapped, no high value
        (None, None, "AREA_UNMAPPED")]             # no township at all
    for s in segments:
        assert (s["forecast_period_start"], s["forecast_period_end"], s["forecast_resolution_h"]) == (None, None, None)
    assert segments == _expected_t7(Q1, PLAN_INPUTS[0], snapshot=snapshot, towns=towns, partial=(2,))
    # FAIL priority (SD-11): a high value wins over the unmapped part of the same segment.
    high = synthetic_snapshot({SYN_TOWN_A: lambda h: 90})
    got = toolbox(Q1, weather=weather_for(Q1, snapshot=high, partial=(1,))).run("get_weather", PLAN_INPUTS[0])
    assert got.content["segments"][1]["pop_class"] == "HIGH_ALERT" and got.content["segments"][1]["pop_pct"] == 90


def test_wx5_h4_an_arrival_after_the_forecast_coverage_is_out_of_coverage():
    short = synthetic_snapshot(hours=9)                       # 00:00 to 09:00 only
    inp = dict(PLAN_INPUTS[0], departure_at="2026-12-10T08:30:00+08:00")
    segments = toolbox(Q1, weather=weather_for(Q1, snapshot=short)).run("get_weather", inp).content["segments"]
    reasons = [s["null_reason"] for s in segments]
    assert "OUT_OF_COVERAGE" in reasons and all(s["pop_class"] is None for s in segments if s["null_reason"])
    assert segments == _expected_t7(Q1, inp, snapshot=short)


def test_wx5_h4_an_unknown_eta_gives_every_segment_eta_unknown():
    categories = [dict(c, speed_kmh=None, stop_ratio=None, n_segments=1) if c["seg_category"] == "C2" else c
                  for c in PACE_CATEGORIES]
    out = toolbox(pace_categories=categories).run("get_weather", PLAN_INPUTS[0]).content
    assert out["eta_status"] == "unknown"
    assert [(s["pop_pct"], s["pop_class"], s["null_reason"]) for s in out["segments"]] == \
        [(None, None, "ETA_UNKNOWN")] * 4


def test_wx5_t7_takes_t2s_input_and_its_definition_is_t2s_schema():
    by_name = {d["name"]: d for d in T.Toolbox.definitions()}
    assert by_name["get_weather"]["input_schema"] == by_name["compute_eta"]["input_schema"]
    text = by_name["get_weather"]["description"]
    assert not outgoing_problem({"tools": [by_name["get_weather"]]}) and not text_problem(text)
    for word in ("警特報", "官方", "in_rule3_range", "鄉鎮代號", "座標"):
        assert word not in text
    assert "in_rule3_range" not in json.dumps(toolbox().run("get_weather", PLAN_INPUTS[0]).content)


def test_wx5_h2_t7_output_holds_no_township_county_code_name_or_coordinate():
    catalog = fixture("catalog-RS-0a1b2c3d4e.json")
    out = toolbox(Q1, weather=weather_for(Q1, towns={1: [SYN_TOWN_A, SYN_TOWN_B]})).run("get_weather", PLAN_INPUTS[1])
    text = T.output_text(out.content)
    assert not outgoing_problem(out.content) and not serialized_problem(text)
    for value in (SYN_TOWN_A, SYN_TOWN_B, SYN_COUNTY, *SYN_NAMES.values(), "合成丙鄉", AREAS_VERSION, "b2" * 32,
                  FORECAST_SET, *(str(s[k]) for s in catalog["route_segments"] for k in ("end_lat", "end_lon"))):
        assert value not in text
    assert not (set(_keys_of(out.content)) & (_KEY_WORDS | {"town_codes", "county_codes", "geocode", "name"}))


def test_wx5_weather_inputs_refuse_no_weather_a_county_snapshot_and_unreadable_weather():
    good = weather_document(Q1)
    assert type(T.weather_inputs({"weather": good})).__name__ == "WeatherInputs"
    assert "99900001" not in repr(T.weather_inputs({"weather": good}))
    county = dict(good, snapshot=json.loads(snapshot_to_json(synthetic_snapshot(level="county"))))
    broken_towns = copy.deepcopy(good)
    broken_towns["segment_towns"]["segments"][0]["town_codes"] = ["99900002", "99900001"]   # not sorted
    broken_snapshot = copy.deepcopy(good)
    broken_snapshot["snapshot"]["locations"][0]["periods"][0]["hours"] = 4
    cases = {"no_weather": {"weather": None}, "missing": {}, "county": {"weather": county},
             "towns": {"weather": broken_towns}, "snapshot": {"weather": broken_snapshot},
             "origin": {"weather": dict(good, origin="mixed")}, "keys": {"weather": dict(good, extra=1)},
             "evidence": {"weather": dict(good, area_evidence=None)}, "not_object": {"weather": []}}
    for name, bundle in cases.items():
        with pytest.raises(ValueError) as error:
            T.weather_inputs(bundle)
        message = str(error.value)
        assert error.value.__cause__ is None and error.value.__context__ is None or name == "no_weather"
        assert ("no weather" in message) == (name in ("no_weather", "missing")), name
        for value in ("99900001", "合成甲鄉", "0.11", "0.51"):
            assert value not in message


def test_wx5_the_toolbox_refuses_segment_towns_of_another_route_and_another_weather_origin():
    catalog = fixture("catalog-RS-0a1b2c3d4e.json")
    for change in ("cum_length_m", "end_lat", "end_lon", "route_id", "n_segments"):
        document = weather_document(Q1)
        towns = document["segment_towns"]
        if change == "route_id":
            towns["route_id"] = "RS-5f6e7d8c9b"
        elif change == "n_segments":
            towns["segments"] = towns["segments"][:3]
            towns["n_segments"] = 3
        else:
            towns["segments"][2][change] += 0.001
        with pytest.raises(ValueError, match="segment towns"):
            toolbox(Q1, weather=T.weather_inputs({"weather": document}))
    other_route = weather_for(Q7)
    with pytest.raises(ValueError, match="segment towns"):
        toolbox(Q1, weather=other_route)
    with pytest.raises(ValueError, match="weather origin"):
        toolbox(QUESTIONS["Q07"], weather=weather_for(dict(QUESTIONS["Q07"], weather_origin="real")))
    with pytest.raises(TypeError):
        dusk, stations, road = T.tl_inputs(fixture("bundle-DB-01.json"))
        T.Toolbox(question=Q1, catalog=catalog, profile=PROFILE, pace_header=PACE_HEADER,
                  pace_categories=PACE_CATEGORIES, dusk=dusk, stations=stations, road_events=road,
                  weather=weather_document(Q1))


def test_wx5_ac2_a2_calls_t7_and_sends_segment_weather_back_as_its_tool_result():
    transport = ScriptedToolTransport(turn_tools(("get_weather", dict(PLAN_INPUTS[0]))), turn_final(js(plan_reply())))
    result = G.run_a2(Q1, transport, toolbox())
    assert result.answer["outcome"] == "plan"
    (record,) = result.trace[0]["tool_calls"]
    assert record["name"] == "get_weather" and record["is_error"] is False
    assert record["output"]["segments"] == _expected_t7(Q1, PLAN_INPUTS[0])
    sent = transport.sent[1][1][-1]["content"][0]
    assert sent["type"] == "tool_result" and json.loads(sent["content"]) == record["output"]


CL_WX_6_FORBIDDEN = ("moto_copilot.validator", "moto_copilot.planner.llm", "moto_copilot.planner.evaluate",
                     "moto_copilot.planner.replan", "moto_copilot.planner.assemble", "moto_copilot.planner.run",
                     "moto_copilot.sources.cwa", "moto_copilot.routing.http_transport", "anthropic", "http.client",
                     "urllib.request", "socket", "ssl")


def test_wx5_cl_wx_6_the_tools_closure_has_planner_weather_and_none_of_the_deny_list():
    """DD-E2-5(3) with CL-WX-6 (3), (4): `tools` may load `planner.weather` with its closure
    (`routes.towns`, `sources.forecast`, `sources.dusk`, the packages' modules); the deny list holds."""
    loaded = _fresh_import("tools")
    assert {"moto_copilot.planner.weather", "moto_copilot.routes.towns", "moto_copilot.sources.forecast"} <= loaded
    assert not _hits(loaded, CL_WX_6_FORBIDDEN)
    assert {"moto_copilot.planner.weather", "moto_copilot.routes.towns", "moto_copilot.sources.forecast"} <= \
        _imports(E2_DIR / "tools.py")


def test_wx5_the_weather_keys_are_banks():
    sys.path.insert(0, str(E2_DIR))
    try:
        bank = _load("bank", "e2_bank_for_wx5")
    finally:
        sys.path.remove(str(E2_DIR))
    assert T.WEATHER_KEYS == bank.WEATHER_KEYS


def test_wx5_t7_writes_the_period_start_rounded_down_and_the_end_rounded_up():
    """The period is never shown shorter than the forecast's: with (invented) periods that start 30
    seconds after the minute, T7's start is the minute before and its end the minute after."""
    start = dt.datetime.fromisoformat("2026-12-10T00:00:30+08:00")
    periods = tuple(ForecastPeriod(start + dt.timedelta(hours=h), start + dt.timedelta(hours=h + 3), 20, FORECAST_SET)
                    for h in range(0, 24, 3))
    source = ForecastSource(FORECAST_SET, dt.datetime(2026, 12, 9, 5, 0, tzinfo=TAIPEI), "b2" * 32)
    odd = ForecastSnapshot("township", (source,), (ForecastLocation(SYN_TOWN_A, "合成甲鄉", periods),))
    got = toolbox(Q1, weather=weather_for(Q1, snapshot=odd)).run("get_weather", PLAN_INPUTS[0]).content["segments"]
    expected = _expected_t7(Q1, PLAN_INPUTS[0], snapshot=odd)
    for g, e in zip(got, expected, strict=True):
        assert g["forecast_period_start"].endswith(":00+08:00") and g["forecast_period_end"].endswith(":00+08:00")
        start_g, start_e = dt.datetime.fromisoformat(g["forecast_period_start"]), dt.datetime.fromisoformat(e["forecast_period_start"])
        end_g, end_e = dt.datetime.fromisoformat(g["forecast_period_end"]), dt.datetime.fromisoformat(e["forecast_period_end"])
        assert start_e - dt.timedelta(minutes=1) < start_g <= start_e and end_e <= end_g < end_e + dt.timedelta(minutes=1)
        assert start_g != start_e and end_g != end_e
        assert (g["pop_pct"], g["pop_class"], g["forecast_resolution_h"]) == (e["pop_pct"], e["pop_class"],
                                                                                e["forecast_resolution_h"])
