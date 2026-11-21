"""The three system prompts and the JSON Schemas of the Planner's steps (SPEC-PLN v1 LM-9, LM-10;
R-32-PLN5-1, R-32-PLN5-2, R-34-PLN5-1, R-36-PLN5-1; CL-PLN-4, CL-PLN-12, CL-PLN-13, CL-PLN-17,
CL-PLN-18).

- `UNDERSTAND_SYSTEM`, `REPLAN_SYSTEM`, `EXPLAIN_SYSTEM`: constants in Traditional Chinese. Each
  has the role (the one Planner; every number is computed by the tools and the main program), the
  rule to use only the codes, names and values of the input and never to make up a place, a
  coordinate or a number, the rule that a quote copies the trip description word for word, whole
  minutes for break lengths, no guessing (`null` for what is not written), and the rule to output
  exactly one JSON object that fits the attached JSON Schema, with the Schema's full text.
  UNDERSTAND also has R-34-PLN5-1, REPLAN has R-36-PLN5-1, EXPLAIN has the wording rules of LM-10
  and the rules of R-32-PLN5-1 and R-32-PLN5-2.
- `*_OUTPUT_SCHEMA`: what `planner.llm.steps` checks the reply against (LM-2; every object has
  `additionalProperties: false`). `*_INPUT_SCHEMA`: the LM-9 input fields, the whitelist of LM-6
  that the built input is checked against before anything is sent.

The field names are the ones of `planner.types` (R-34-PLN45-1). Whether a real model follows
these prompts was not tested with the real API (W-PLN-LIVE); mock and scripted results in the
tests are not the model's behaviour. A later change to a prompt is to be recorded in the worklog
(E2 uses the same prompts; freezing them belongs to G-E2).
"""
from __future__ import annotations

import json

from ...plan.schema import (
    BREAK_PURPOSES,
    CHANGE_KINDS,
    CHECKPOINT_KINDS,
    PLAN_STATUSES,
    REFUEL_ORIGINS,
    REST_POLICIES,
)
from ...plan.tables import REASON_CODES
from ..types import BREAK_DIRECTIONS, CONFLICT_FIELDS_FROM_PLANNER, EXPLAIN_TEXT_MAX, TRIP_TYPES

__all__ = [
    "EXPLAIN_INPUT_SCHEMA",
    "EXPLAIN_OUTPUT_SCHEMA",
    "EXPLAIN_SYSTEM",
    "REPLAN_INPUT_SCHEMA",
    "REPLAN_OUTPUT_SCHEMA",
    "REPLAN_SYSTEM",
    "UNDERSTAND_INPUT_SCHEMA",
    "UNDERSTAND_OUTPUT_SCHEMA",
    "UNDERSTAND_SYSTEM",
]

_DURATION_KINDS = ("add_break", "change_break_duration")
_BREAK_ORIGINS = ("free_text", "rider_profile", "clarification", "replan")


def _object(properties: dict) -> dict:
    """A closed object: every listed field is required and no other field is allowed."""
    return {"type": "object", "additionalProperties": False, "required": list(properties),
            "properties": properties}


def _nullable(schema: dict) -> dict:
    return {"anyOf": [{"type": "null"}, schema]}


_TEXT = {"type": "string", "minLength": 1}
_STRING = {"type": "string"}
_MINUTES = {"type": "integer", "minimum": 1, "maximum": 600}
_RULE_CODE = _object({"rule_id": {"type": "integer", "minimum": 1, "maximum": 5},
                      "reason_code": {"enum": list(REASON_CODES)}})


# ================================================================ LM-9: the input JSON (LM-6 whitelist)

UNDERSTAND_INPUT_SCHEMA = _object({
    "free_text": _STRING,
    "form": _object({
        "trip_type": {"enum": list(TRIP_TYPES) + [None]},
        "plan_date": _TEXT,
        "earliest_departure": _TEXT,
        "latest_arrival": _TEXT,
        "start_fuel_pct": {"type": "number"},
        "has_target_gpx": {"type": "boolean"},
    }),
    "vocabulary": {"type": "array", "items": _object({
        "ref_id": _TEXT,
        "kind": {"enum": ["landmark", "road"]},
        "name": _TEXT,
        "aliases": {"type": "array", "items": _TEXT},
        "entries": {"type": "array", "items": _object({"ref_id": _TEXT, "name": _TEXT})},
    })},
    "start_anchor": _nullable(_object({"ref_id": _TEXT, "name": _TEXT})),
})
"""LM-9 UNDERSTAND input: `free_text`, `form`, `vocabulary`, `start_anchor`."""

REPLAN_INPUT_SCHEMA = _object({
    "round_index": {"type": "integer", "minimum": 0},
    "trip_type": {"enum": list(TRIP_TYPES)},
    "deadline_label": _TEXT,
    "candidates": {"type": "array", "items": _object({
        "departure": _TEXT,
        "plan_status": {"enum": list(PLAN_STATUSES)},
        "fail_rules": {"type": "array", "items": _RULE_CODE},
        "unknown_rules": {"type": "array", "items": _RULE_CODE},
        "eta_safe_end": _nullable(_TEXT),
    })},
    "checkpoints": {"type": "array", "items": _object({
        "checkpoint_id": _TEXT,
        "kind": {"enum": list(CHECKPOINT_KINDS)},
        "label": _TEXT,
        "leg": {"enum": list(BREAK_DIRECTIONS)},
        "distance_km": _TEXT,
    })},
    "breaks": {"type": "array", "items": _object({
        "checkpoint_id": _TEXT,
        "duration_min": {"type": "integer", "minimum": 1},
        "purpose": {"enum": list(BREAK_PURPOSES)},
        "origin": {"enum": list(_BREAK_ORIGINS)},
        "changeable": {"type": "boolean"},
    })},
    "refuel_stops": {"type": "array", "items": _object({
        "checkpoint_id": _TEXT,
        "origin": {"enum": list(REFUEL_ORIGINS)},
        "changeable": {"type": "boolean"},
    })},
    "refuel_duration_min": {"type": "integer", "minimum": 1},
})
"""LM-9 REPLAN input: RP-7 (the fields of `planner.types.ReplanInput`)."""

EXPLAIN_INPUT_SCHEMA = _object({
    "plan_status": {"enum": list(PLAN_STATUSES)},
    "departure": _nullable(_STRING),
    "eta_typ": _nullable(_STRING),
    "eta_safe": _nullable(_STRING),
    "time_limit": _nullable(_STRING),
    "margin_min": _nullable(_STRING),
    "distance_km": _nullable(_STRING),
    "road_names": {"type": "array", "items": _STRING},
    "refuel_names": {"type": "array", "items": _STRING},
    "unknown_rules": {"type": "array", "items": _RULE_CODE},
    "deadline_label": _TEXT,
    "trip_type_label": _TEXT,
})
"""LM-9 EXPLAIN input (the fields of `planner.types.ExplainInput`; `road_names` and
`refuel_names` are the lists of CL-PLN-4 point 4)."""


# ================================================================ LM-9: the output JSON (LM-2)

UNDERSTAND_OUTPUT_SCHEMA = _object({
    "trip_type": {"enum": list(TRIP_TYPES) + [None]},
    "origin": _nullable(_object({"ref_id": _TEXT})),
    "destination": _nullable(_object({"ref_id": _TEXT, "entry_ref_id": _nullable(_TEXT)})),
    "via": {"type": "array", "items": _object({"ref_id": _TEXT})},
    "route_text": _nullable(_TEXT),
    "unresolved_names": {"type": "array", "items": _TEXT},
    "break_requests": {"type": "array", "items": _object({
        "place": _nullable(_TEXT),
        "direction": {"enum": list(BREAK_DIRECTIONS) + [None]},
        "duration_min": _nullable(_MINUTES),
        "source_text": _TEXT,
    })},
    "rest_policy": {"enum": list(REST_POLICIES)},
    "conflicts": {"type": "array", "items": _object({
        "field": {"enum": list(CONFLICT_FIELDS_FROM_PLANNER)},
        "free_text_value": _TEXT,
    })},
    "refuel_requests": {"type": "array", "items": _TEXT},
})
"""LM-9 UNDERSTAND output."""

_CHANGE = _object({
    "kind": {"enum": list(CHANGE_KINDS)},
    "checkpoint_id": _TEXT,
    "to_duration_min": _nullable(_MINUTES),
})
_CHANGE["allOf"] = [{
    "if": {"properties": {"kind": {"enum": list(_DURATION_KINDS)}}},
    "then": {"properties": {"to_duration_min": _MINUTES}},
    "else": {"properties": {"to_duration_min": {"type": "null"}}},
}]

REPLAN_OUTPUT_SCHEMA = _object({"changes": {"type": "array", "items": _CHANGE}})
"""LM-9 REPLAN output: RP-2. An empty `changes` is allowed (PLN-4: not materially different)."""

EXPLAIN_OUTPUT_SCHEMA = _object({"text": {"type": "string", "minLength": 1,
                                          "maxLength": EXPLAIN_TEXT_MAX}})
"""LM-9 EXPLAIN output: `{text}`, 1 to 600 characters."""


# ================================================================ LM-10: the system prompts

def _schema_text(schema: dict) -> str:
    return json.dumps(schema, ensure_ascii=False, indent=2)


_ROLE = (
    "你是 Moto Touring Copilot 的單一 Planner，替騎士規劃重機一日行程。"
    "所有數字（時間、距離、油量、休息與加油的安排是否可行、規則結果與計畫狀態）都由工具與主程式計算；"
    "你不計算這些數字，也不改寫主程式的結果。"
)

_COMMON_RULES = (
    "共通規則：\n"
    "- 只使用輸入中給的代號、名稱與數值；不自行產生地點、座標或數字。\n"
    "- 需要引用行程描述時，引文必須逐字複製行程描述的原文片段，不改寫、不翻譯、不補字。\n"
    "- 休息長度一律以整數分鐘表示。\n"
    "- 不猜測輸入沒有寫的資訊；沒有寫明的欄位以 null 表示（或依 Schema 給空清單）。\n"
    "- 只輸出一個 JSON 物件，它必須符合下面所附的 JSON Schema；JSON 之外不要輸出任何文字，"
    "也不要使用 Markdown 的程式碼區塊。"
)

UNDERSTAND_SYSTEM = "\n\n".join([
    _ROLE,
    _COMMON_RULES,
    "這一步是 UNDERSTAND：讀騎士的行程描述（free_text）與表單（form），"
    "以詞彙表（vocabulary）與出發錨點（start_anchor）的代號表示行程。規則：\n"
    "- 地點一律以 vocabulary 或 start_anchor 的 ref_id 表示，不寫地名，也不寫詞彙表以外的代號。\n"
    "- origin 是 start_anchor 或 kind 為 landmark 的代號；destination 是 kind 為 landmark 或 road 的代號；"
    "destination 是 road 時，entry_ref_id 是該 road 的 entries 中的 ref_id，行程描述沒有寫明進入端時是 null。\n"
    "- via 只放 kind 為 landmark 的代號，依行經的順序；同一個途經點不重複列出。\n"
    "- turnaround 只表示折返點（來回行程折返的地方），不是任何地點的代號。"
    "break_requests 的 place 是途經點的代號、turnaround，或 null（行程描述沒有寫明地點）。\n"
    "- 行程描述中的地名不在詞彙表時，把該地名的原文逐字放進 unresolved_names，不以相近的地點代替。\n"
    "- trip_type：行程描述寫明單向時是 one_way，寫明來回時是 round_trip，沒有寫明時是 null。\n"
    "- conflicts：表單的 trip_type、plan_date、earliest_departure、latest_arrival 或 start_fuel_pct 有值，"
    "而行程描述寫的不同時，列出 field 與行程描述中的原文（free_text_value）。\n"
    "- break_requests：騎士要求的每一筆休息各一項：place、direction（outbound 是去程，return 是回程，"
    "沒有寫明時是 null）、duration_min（1 到 600 的整數分鐘，沒有寫明時是 null）、"
    "source_text（行程描述中這筆休息的原文）。\n"
    "- rest_policy：騎士明確表示不要安排休息時是 none，否則是 default。\n"
    "- refuel_requests：騎士指定在哪裡加油時，逐字列出那段原文；沒有時是空清單。\n"
    "- route_text：行程描述中描述路線（起點、目的地、途經點）的原文片段，沒有時是 null。\n"
    "- form 的 has_target_gpx 是 true 時，路線由目標路線 GPX 決定：origin 與 destination 是 null，"
    "via 是空清單；行程描述若也描述了路線，把那段原文放進 route_text。",
    "輸出的 JSON Schema：\n" + _schema_text(UNDERSTAND_OUTPUT_SCHEMA),
])

REPLAN_SYSTEM = "\n\n".join([
    _ROLE,
    _COMMON_RULES,
    "這一步是 REPLAN：這一輪沒有可用的候選出發時間。依輸入中各候選的結果（fail_rules 與 unknown_rules "
    "的規則與原因代碼），提出對休息與加油停留的變更；主程式會檢查變更是否合法，並重新計算每一個候選。規則：\n"
    "- checkpoints 的 leg：來回行程中，outbound 包含折返點本身（kind 為 turnaround 的檢查點）"
    "與它之前的檢查點，return 從折返點之後開始；單向行程全部是 outbound。\n"
    "- 休息長度以整數分鐘表示（輸入的 duration_min 與 refuel_duration_min 都是分鐘）。"
    "to_duration_min 是 1 到 600 的整數，只用在 add_break 與 change_break_duration；其他種類是 null。\n"
    "- 只改動 changeable 為 true 的休息與加油停留；騎士的休息與加油停留不可改動。\n"
    "- checkpoint_id 只使用 checkpoints 中的代號；同一個檢查點最多一筆變更。\n"
    "- add_refuel 在 kind 為 fuel_station、還沒有休息也沒有加油停留的檢查點加入加油停留；"
    "remove_refuel 取消加油停留；add_break 在還沒有休息的檢查點加入休息；"
    "remove_break 取消休息；change_break_duration 改變休息的長度。\n"
    "- 沒有合理的變更時，changes 是空清單。",
    "輸出的 JSON Schema：\n" + _schema_text(REPLAN_OUTPUT_SCHEMA),
])

EXPLAIN_SYSTEM = "\n\n".join([
    _ROLE,
    _COMMON_RULES,
    "這一步是 EXPLAIN：為主程式已決定的計畫寫一段給騎士看的繁體中文說明（text，1 到 600 個字元）。規則：\n"
    "- 只說明輸入的 plan_status，不寫狀態以外的結論，也不改變或質疑主程式的狀態與規則結果。\n"
    "- eta_safe 是保守估計，不得把保守估計稱為 P90 或任何百分位數。\n"
    "- 不得把降雨機率的提醒寫成官方警特報。\n"
    "- 不得與 Google Maps 或一般導航比較準確度。\n"
    "- 所有數字以輸入中給的字串原樣寫出：時間 HH:MM、分鐘、公里、百分比都照輸入的格式；"
    "使用 ASCII 數字；不加正負號，不加千分位。\n"
    "- 不寫輸入沒有的數字，包括序號與次數。\n"
    "- 道路名稱只從 road_names 原樣複製；加油站只從 refuel_names 原樣複製（含「加油站（…）」的括號）；"
    "不單獨寫識別碼。road_names 是空清單時不寫道路名稱。\n"
    "- 以數字開頭或結尾的名稱，前後要有「、」「，」「；」「：」「。」或「」（）。\n"
    "- 只有數字與標點的道路名稱，只能寫在「：」或「、」之後，「、」或「。」之前。\n"
    "- 清單以「、」分隔。\n"
    "- 名稱後面不接單位或量詞。\n"
    "- 不使用零寬字元，也不使用其他文字系統的數字。",
    "輸出的 JSON Schema：\n" + _schema_text(EXPLAIN_OUTPUT_SCHEMA),
])
