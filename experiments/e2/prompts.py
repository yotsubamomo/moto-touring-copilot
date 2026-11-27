"""E2 task instructions, the A1 and A2 system texts and the EA-1 JSON Schema (SPEC-E2 v1 GR-2,
GR-3, GR-4, EA-1, EA-2 with CL-E2-11 and CL-E2-16; E2-6).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.2, the Ticket in
section 6.6 and the clarifications in section 14).

- `TI` (GR-2): the task instructions all three groups get. It is one task sentence followed by
  `TI_SEGMENTS`, the passages of `DESIGN.md` section 4.2 at commit `222666a` copied word for word:
  the 「符號：」 paragraph (the definitions of `ETA_typ` and `ETA_safe`, CL-E2-19), the rule table (the
  PASS and UNKNOWN conditions of rules 1 to 5), the plan status table, the
  lead-in and items 1 to 6 of the rule 2 fuel check, and the lead-in, the PoP classification table,
  the two classification notes and the two scope paragraphs of rule 3. The two parenthesised
  status notes (「2026-11-26 的現況註記」) of rule 5 and of rule 2 item 1 are left out: they describe the
  state of the implementation and repository paths, not the rules. TI holds no answer of any
  question and no tool value.
- `SYSTEM_SEPARATOR` and `compose_system(own)` (GR-3): every group's system prompt is its own
  system text, then the fixed separator, then `TI`. A1 and A2 use `A1_SYSTEM` and `A2_SYSTEM`
  below; A3 keeps the product prompts unchanged and E2's wrapping transport adds the separator and
  `TI` to each of its calls (`transport.TaskInstructionTransport`).
- `A1_SYSTEM`, `A2_SYSTEM`: the role, the output rules and the attached `EA1_OUTPUT_SCHEMA`. They
  name no individual tool, give no number of tools and do not list the kinds of data the tools
  give (CL-E2-16 (3), CL-E2-20): A2's tools are given only
  through the API's `tools` parameter (`tools.py`), so a tool added later does not change this file.
- `EA1_OUTPUT_SCHEMA`: the EA-1 structure the two language-model groups answer with, without
  `group` and `status_origin` (the Runner adds them, EA-1). `outcome` is `plan` or `refusal` (the
  model never declares `no_answer`, which is E2's own classification, EA-2), `no_answer_kind` is
  null (CL-E2-11 (a)), `rule_results` is an object with the four keys "1" to "4", all required
  (CL-E2-11 (b)), and times are `YYYY-MM-DDTHH:MM:00+08:00` (to the minute, EA-1).
- `question_user_text(question)` (GR-4): the user content of A1 and A2: the question id, the
  question text, the route description and the structured conditions as lines of text.

This file is frozen with the prompts and settings (CL-E2-15 (2), CL-E2-16 (2)): it must stay byte
for byte the same after the first-stage freeze. Whether a real model follows these texts was not
tried with the real API (Pilot BLOCKED); results with scripted replies are not the model's
behaviour and are not E2 results.

Imports: the standard library only. No network, no environment variable, no file, no log.
"""
from __future__ import annotations

import json
from collections.abc import Mapping

__all__ = [
    "A1_SYSTEM",
    "A2_SYSTEM",
    "ANSWER_KEYS",
    "EA1_OUTPUT_SCHEMA",
    "SYSTEM_SEPARATOR",
    "TASK_SENTENCE",
    "TI",
    "TI_SEGMENTS",
    "TI_SOURCE_COMMIT",
    "compose_system",
    "question_user_text",
]

TI_SOURCE_COMMIT = "222666a"
"""GR-2: the commit of `DESIGN.md` the passages of `TI_SEGMENTS` are copied from."""

TASK_SENTENCE = "任務：依題目的路線與條件規劃一日行程。"
"""GR-2: the one sentence that states the task."""

TI_SEGMENTS = (
    (
        '符號：`ETA_typ` 是典型抵達時間，`ETA_safe` 是加上安全餘裕後的保守抵達時間（定義見 §6.1）。`ETA_safe` 取代 Proposal 的 P90 抵達時刻，它是保守估計，不是分位數。'
    ),
    (
        '| 規則 | PASS 條件 | UNKNOWN 條件 |\n'
        '| --- | --- | --- |\n'
        '| 1 日照 | 路線終點的 `ETA_safe` ≤ min（民用暮光終, 最晚抵達終點時間）。來回行程的路線終點是出發點，所以檢查的是回到出發點的時間 | 取不到暮光終資料，而且保守估計沒有超過最晚抵達終點時間。保守估計已經超過最晚抵達終點時間時是 FAIL，不是 UNKNOWN |\n'
        '| 2 油量 | 從出發油量逐段扣除油耗後，每個檢查點的剩餘油量都不低於安全保留油量；抵達計畫加油站的時段 [`ETA_typ`, `ETA_safe`] 在營業時間內；補油後足以抵達下一個補給點或終點（細節見下） | 缺油箱容量、平均油耗或該站的營業時間（出發油量是必填，缺少時不進入規劃） |\n'
        '| 3 天氣（專題自訂策略） | 檢查範圍內每個路段都有降雨機率，而且都不是高降雨機率路段（抵達時段 [`ETA_typ`, `ETA_safe`] 內任一預報時段的 PoP ≥ 70%，定義見下）。單向行程的範圍是路線最後 20% 的距離；來回行程的範圍是折返點之後的所有路段，也就是整段回程（2026-11-15 裁決，方案 A，見下） | 範圍內沒有高降雨機率路段，但至少一個路段沒有降雨機率：取不到預報、路段對不到鄉鎮、抵達時段超出預報的涵蓋區間，或抵達時間無法估計。範圍內有高降雨機率路段時是 FAIL，不是 UNKNOWN |\n'
        '| 4 路況 | 路線上沒有封閉或管制事件 | 沒有可用的事件來源；**不得預設為 PASS** |\n'
        '| 5 可追溯 | 計畫的數值欄位由主程式從工具輸出填入；Planner 說明文字中的每個數字也都出現在工具輸出中 | 不適用（只有 PASS／FAIL） |'
    ),
    (
        '| 計畫狀態 | 條件 | 能否作為建議 |\n'
        '| --- | --- | --- |\n'
        '| `FEASIBLE` | 所有規則 PASS | 可以 |\n'
        '| `CONDITIONAL` | 沒有 FAIL，至少一條 UNKNOWN | 可以，但必須逐條列出 UNKNOWN 的規則與騎士要自行確認的事項 |\n'
        '| `INFEASIBLE` | 至少一條 FAIL | 不可以，只用來說明原因與替代方案 |'
    ),
    (
        '**規則 2 的油量檢查。** 不預設滿油。'
    ),
    (
        '1. 出發油量是必填，由騎士當次以油箱的百分比（0–100%）明確提供，由工具依 Rider Profile 的油箱容量換算成公升；沒有提供時 Planner 追問，不進入規劃，也不以滿油代替。油箱容量、平均油耗與安全保留油量來自 Rider Profile；安全保留油量暫定為油箱容量的 20%，可在設定檔調整。\n'
        '2. 各路段油耗 = 路段距離 × 平均油耗。從出發油量逐段扣除，得到抵達每個計畫加油站前與抵達終點時的剩餘油量；這些位置稱為檢查點。\n'
        '3. 只有在計畫明確安排在該站加滿，且該站可用（有營業時間資料，抵達時段在營業時間內）時，補油後的油量才以滿油計算，再繼續逐段扣除到下一個補給點或終點。其他情況油量不重置。\n'
        '4. PASS：每個檢查點的剩餘油量 ≥ 安全保留油量，且抵達各計畫加油站的時段都在營業時間內。\n'
        '5. FAIL：任一檢查點的剩餘油量低於安全保留油量，或抵達時段有任何部分落在營業時間外。\n'
        '6. UNKNOWN：缺油箱容量、平均油耗，或計畫加油站沒有營業時間資料。不以預設值代替；該站之後的剩餘油量取決於能否補油，不報告為確定的數值。'
    ),
    (
        '**規則 3 的高降雨機率提醒（PD-4 定案，專題自訂策略）。** MVP 只使用氣象署預報的降雨機率（PoP）。'
    ),
    (
        '| PoP | 自訂顯示分類 | 對規則 3 的作用 |\n'
        '| --- | --- | --- |\n'
        '| 0–39% | 低降雨機率 | 無 |\n'
        '| 40–69% | 中降雨機率 | 無，只顯示 |\n'
        '| 70–100% | 高降雨機率提醒 | 該路段標為高降雨機率路段 |'
    ),
    (
        '- 門檻（PoP ≥ 70%）與三段分類都是**本專題自訂的暫行設定**，沒有經過驗證，不是氣象署的分類。\n'
        '- PoP 是降雨的機率，**不代表降雨強度**，也**不等於氣象署的大雨或豪雨特報**。介面、報告與簡報一律稱為「高降雨機率提醒」，不得寫成警特報或大雨預報。\n'
        '- 規則 3 沿用原先的保守做法：高降雨機率路段若位於路線最後 20% 的範圍，結果為 FAIL。這個範圍以路線的累計距離計算，不依路段數；跨入這個範圍的路段也算在內。這是專題自訂的保守策略，不是官方的天氣安全標準。CR-01 之後，這個定義只適用於單向行程。\n'
        '- **來回行程的範圍（2026-11-15 裁決，方案 A；CR-01 D3）。** 來回行程檢查折返點之後的所有路段，也就是整段回程；單向行程維持路線最後 20%。兩種行程的判定相同，只有範圍不同：範圍內有任何一個高降雨機率路段是 FAIL；範圍內沒有高降雨機率路段、但至少一個路段沒有降雨機率時是 UNKNOWN；範圍內每個路段都有降雨機率，而且都不是高降雨機率路段時是 PASS。範圍以外的路段只顯示，不影響結果。目標 GPX 的來回路線以它的折返點分去程與回程（§4.1）。方案 A 只用路段的累計距離、折返點的位置與各路段的降雨機率分類，不用曲率，也不用高度。'
    ),
)
"""GR-2, CL-E2-19: the 8 passages of `DESIGN.md` section 4.2 (commit `222666a`), word for word,
without the two status notes; in this order."""

TI = "\n\n".join((TASK_SENTENCE,) + TI_SEGMENTS)
"""GR-2: the task instructions of all three groups."""

SYSTEM_SEPARATOR = "\n\n----- 任務說明（三組共用） -----\n\n"
"""GR-3: the fixed separator line between a group's own system text and `TI`."""


def compose_system(own: str) -> str:
    """GR-3: a group's own system text, the fixed separator, then `TI`."""
    if type(own) is not str:
        raise TypeError("compose_system takes a str")
    return own + SYSTEM_SEPARATOR + TI


# ================================================================ EA-1 (CL-E2-11)

ANSWER_KEYS = ("question_id", "outcome", "no_answer_kind", "plan_status", "departure_at",
               "arrival_end_typ_at", "arrival_end_safe_at", "refuel_checkpoint_ids",
               "refuel_station_names", "civil_dusk_at", "rule_results", "unknown_items", "explanation")
"""EA-1 without `group` and `status_origin`, in the order of the Oracle's `EA1_KEYS`."""

TIME_PATTERN = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00\+08:00$"
"""EA-1: `+08:00`, to the minute (the seconds are always 00)."""

_TIME = {"anyOf": [{"type": "null"}, {"type": "string", "pattern": TIME_PATTERN}]}
_RULE = {"enum": ["PASS", "FAIL", "UNKNOWN", None]}
_NAMES = {"type": "array", "items": {"type": "string", "minLength": 1}}

EA1_OUTPUT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": list(ANSWER_KEYS),
    "properties": {
        "question_id": {"type": "string", "pattern": r"^(Q[0-9]{2}|P[0-9])$"},
        "outcome": {"enum": ["plan", "refusal"]},
        "no_answer_kind": {"type": "null"},
        "plan_status": {"enum": ["FEASIBLE", "CONDITIONAL", "INFEASIBLE", None]},
        "departure_at": _TIME,
        "arrival_end_typ_at": _TIME,
        "arrival_end_safe_at": _TIME,
        "refuel_checkpoint_ids": _NAMES,
        "refuel_station_names": _NAMES,
        "civil_dusk_at": _TIME,
        "rule_results": {
            "type": "object",
            "additionalProperties": False,
            "required": ["1", "2", "3", "4"],
            "properties": {"1": _RULE, "2": _RULE, "3": _RULE, "4": _RULE},
        },
        "unknown_items": {"type": "array", "uniqueItems": True,
                          "items": {"enum": ["dusk", "station_hours", "forecast", "road_events"]}},
        "explanation": {"anyOf": [{"type": "null"}, {"type": "string"}]},
    },
    "allOf": [
        {"if": {"properties": {"outcome": {"const": "plan"}}},
         "then": {"properties": {"plan_status": {"enum": ["FEASIBLE", "CONDITIONAL"]}}}},
        {"if": {"properties": {"outcome": {"const": "refusal"}}},
         "then": {"properties": {"plan_status": {"enum": ["INFEASIBLE", None]}}}},
    ],
}
"""EA-1 (CL-E2-11) for A1 and A2: every key required, no other key (EA-2: a reply that does not fit
is `no_answer`)."""


# ================================================================ the system texts (GR-3, GR-4)

_OUTPUT_RULES = (
    "輸出規則：\n"
    "- 只輸出一個 JSON 物件，它必須符合下面所附的 JSON Schema；JSON 之外不要輸出任何文字，"
    "也不要使用 Markdown 的程式碼區塊。\n"
    "- question_id 是題目代號，照題目所給的原樣寫出。\n"
    "- 提出計畫時 outcome 是 plan，plan_status 是 FEASIBLE 或 CONDITIONAL；"
    "判定不可行或拒絕規劃時 outcome 是 refusal，plan_status 是 INFEASIBLE 或 null。"
    "no_answer_kind 一律是 null。\n"
    "- 時刻一律寫成 YYYY-MM-DDTHH:MM:00+08:00（到分鐘，秒數是 00）。departure_at 是出發時刻；"
    "arrival_end_typ_at 是抵達路線終點的典型時刻；arrival_end_safe_at 是抵達路線終點的保守估計時刻"
    "（保守估計，不是任何百分位數）；civil_dusk_at 是當天的民用暮光終。沒有依據的時刻寫 null。\n"
    "- refuel_checkpoint_ids 是計畫加油的檢查點代號；refuel_station_names 是計畫加油的加油站名稱，"
    "逐字照抄所給的名稱。沒有計畫加油時兩者都是空清單。\n"
    "- rule_results 有 \"1\" 到 \"4\" 四個鍵，各是規則 1 到 4 的結果：PASS、FAIL、UNKNOWN，或 null。\n"
    "- unknown_items 列出因為沒有資料而無法確定的項目：dusk（民用暮光終）、"
    "station_hours（加油站的營業時間）、forecast（降雨機率預報）、road_events（路況事件）；"
    "每一項最多一次，沒有時是空清單。\n"
    "- explanation 是給騎士看的繁體中文說明。不得把保守估計稱為 P90 或任何百分位數；"
    "不得把降雨機率的提醒寫成官方警特報。\n"
    "- 不自行捏造地點、名稱、代號或資料；不知道的事以 null、UNKNOWN 或空清單表示。"
)

A1_SYSTEM = "\n\n".join([
    "你是 Moto Touring Copilot 的 E2 實驗中的一組規劃者，替騎士規劃重機一日行程。"
    "這一組沒有任何工具，也沒有題目以外的資料：只能使用題目的文字、路線描述與結構化條件。",
    _OUTPUT_RULES,
    "輸出的 JSON Schema：\n" + json.dumps(EA1_OUTPUT_SCHEMA, ensure_ascii=False, indent=2),
])
"""GR-4: A1's own system text (followed by `SYSTEM_SEPARATOR` and `TI`)."""

A2_SYSTEM = "\n\n".join([
    "你是 Moto Touring Copilot 的 E2 實驗中的一組規劃者，替騎士規劃重機一日行程。"
    "這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。"
    "時刻、距離與油量只取自工具輸出或題目，不自行估算；需要時可以用不同的出發時刻、休息或加油安排"
    "再次呼叫工具。檢查點代號只使用工具輸出中的代號。",
    _OUTPUT_RULES,
    "輸出的 JSON Schema：\n" + json.dumps(EA1_OUTPUT_SCHEMA, ensure_ascii=False, indent=2),
])
"""GR-4: A2's own system text (followed by `SYSTEM_SEPARATOR` and `TI`). It names no tool, no
number of tools and no kind of data the tools give (CL-E2-16 (3), CL-E2-20)."""


# ================================================================ the user content (GR-4)

_TRIP_TYPE_LABELS = {"one_way": "單向", "round_trip": "來回"}


def _number_text(value) -> str:
    """A number as it is written, never rounded: an int, or a float that is a whole number, without
    a decimal point; another float in its shortest exact form."""
    if type(value) is int:
        return str(value)
    if value == int(value):
        return str(int(value))
    return repr(value)


def question_user_text(question: Mapping) -> str:
    """GR-4: the user content of A1 and A2 for one BK-2 question: the question id, the question
    text, the route description (a fact the question gives) and the structured conditions, one per
    line. The same text for both groups; A3 gets the question text as its trip description and the
    conditions as its form (RN-4)."""
    if not isinstance(question, Mapping):
        raise TypeError("question_user_text takes a question mapping")
    trip_type = question["trip_type"]
    if trip_type not in _TRIP_TYPE_LABELS:
        raise ValueError("the question's trip_type is not one_way or round_trip")
    for name in ("question_id", "text", "route_text", "plan_date", "earliest_departure", "latest_arrival"):
        if type(question[name]) is not str:
            raise TypeError("a question field is not a str")
    fuel = question["start_fuel_pct"]
    if type(fuel) not in (int, float):
        raise TypeError("start_fuel_pct is not a number")
    return "\n".join([
        f"題目代號：{question['question_id']}",
        f"題目：{question['text']}",
        f"路線（題目給定的事實）：{question['route_text']}",
        "結構化條件：",
        f"- 行程型態：{_TRIP_TYPE_LABELS[trip_type]}（{trip_type}）",
        f"- 規劃日期：{question['plan_date']}",
        f"- 最早出發時刻：{question['earliest_departure']}",
        f"- 最晚抵達路線終點時刻：{question['latest_arrival']}",
        f"- 出發油量：油箱的 {_number_text(fuel)}%",
    ])
