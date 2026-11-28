"""Fixed texts of Plan Schema v0.2 (SPEC-CON v1, section 4.4; SPEC-VAL v1, section 4.3).

Every text is a module constant. Texts with `{...}` are filled by `str.format` with named fields;
the field names are the ones the Spec writes. Which text is used, and with what values, belongs to
SPEC-VAL, SPEC-PLN and G-APP, not to this module. None of these texts is produced by an LLM.

(a) is copied word for word from SPEC-001 5.5 (a placeholder written there as {`x`} is {x} here).
(b) is the text that SPEC-CON 4.4(b) adds; TX-REASON-* is SPEC-VAL 4.3 for rules 1, 2, 4 and 5 and
SPEC-WX DD-WX-13 for rule 3, which also writes the `coverage` texts of `EV-AREA` and `EV-FORECAST`.
"""
from __future__ import annotations

from typing import NamedTuple

from .tables import CHECKPOINT_KIND_LABELS as _CHECKPOINT_KIND_LABELS
from .tables import FixedTable

# ================================================================== (a) SPEC-001 5.5

# ------------------------------------------------------------------ right of way
TX_RIGHT_OF_WAY_ROUTING = (
    "這條路線由路線引擎依開放圖資產生。系統用同一份開放圖資再檢查一次，沒有發現國道路段；"
    "這不是道路主管機關的驗證。其他道路的機車通行限制（例如部分快速公路與高架道路）系統無法保證，"
    "請出發前自行確認路權。"
)
"""`route_source = routing`."""

TX_RIGHT_OF_WAY_GPX_OR_TRIP = (
    "這條路線取自你提供的 GPX 或騎過的行程。系統沒有檢查國道與機車通行限制，請出發前自行確認路權。"
)
"""`route_source` is `target_gpx` or `trip`."""

# ------------------------------------------------------------------ leg length difference (U-14)
TX_LEG_LENGTH_DIFF = (
    "去程與回程分別計算，里程相差約 {leg_length_diff_pct}%。實際經過的道路可能不同，請核對道路名稱。"
)
"""`leg_length_diff_flag = true`."""

# ------------------------------------------------------------------ coverage share
TX_COVERAGE_POSITIVE = (
    "配速資料中的路線涵蓋比例：這條路線約有 {ridden_share_pct}% 的里程，幾何和你的配速資料接近（不分方向）。"
    "這個比例只比對用來建立個人配速表的行程；它不保證你實際走過同一條道路，也不代表你騎過的所有道路。"
    "抵達時間依你的個人配速表估計；配速資料沒有涵蓋的路段，估計的可信度較低。"
)
"""`ridden_share_pct` greater than 0."""

TX_COVERAGE_ZERO = (
    "配速資料中的路線涵蓋比例：0%。配速資料中沒有幾何和這條路線接近的行程；"
    "這不表示你沒有騎過這條路，這個比例也不代表你騎過的所有道路。"
    "抵達時間依你在同類彎道上的個人配速估計，可信度較低。"
)
"""`ridden_share_pct` equal to 0."""

TX_COVERAGE_NULL = "系統無法算出配速資料中的路線涵蓋比例。"
"""`ridden_share_pct` is null."""

# ------------------------------------------------------------------ other fixed notes
TX_ETA_NOTE = (
    "抵達時間已包含路上短暫停等（紅燈、車流）的估計，以及排入的休息與加油；不包含沒有安排的長時間停留。"
)
"""Shown with a typical or conservative arrival time."""

TX_DEFAULT_MARGIN = (
    "保守估計用的是預設的餘裕係數 0.20：可以用來估計餘裕的行程不到 8 趟，這個值不是由你的騎乘資料得出的。"
)
"""The pace table's `margin_basis` is `default`."""

TX_OUTBOUND_HIGH_RAIN = (
    "去程有路段是高降雨機率提醒。規則 3 在來回行程只檢查回程，所以規則 3 的 PASS 不代表去程不會下雨。"
)
"""Round trip with a `HIGH_ALERT` segment on the outbound leg (outside rule 3's range)."""

TX_EVALUATION_FAILED = (
    "候選的評估沒有完成，這次不提供建議的出發時間。請再按一次「規劃」；仍然失敗時，改用 Snapshot Mode 或稍後再試。"
)
"""`result_kind = evaluation_failed`."""

TX_REST_POLICY = FixedTable("TX_REST_POLICY", {
    "default": "未特別限制，依 Profile 安排預設休息。",
    "none": "不套用預設休息；另外指定的休息仍會安排。",
})
"""`rest_policy` in the adopted conditions (U-22)."""

TX_INPUT_GUARD = (
    "行程描述中有看起來像門牌地址或座標的內容，系統沒有送出這段文字。"
    "請改用公路或地標的名稱描述；起點在住家附近時，請用出發錨點。"
)
"""The trip description contains something that looks like a street address or coordinates."""

TX_GUARD_FILE = (
    "行程描述中有看起來像檔案名稱或檔案路徑的內容，系統沒有送出這段文字。"
    "請刪除這段內容後重新規劃；目標路線 GPX 請另外以檔案提供。"
)
"""The trip description contains something that looks like a file name or a file path (SPEC-PLN
GD-5). Added by decision-20261120-issue29-qda R-29-3 (CL-CON-2); not a SPEC-001 5.5 text."""

TX_FORECAST_PERIOD_NOTE = (
    "降雨機率是所列預報時段的數值，不是抵達那一刻的預報；各列採用的預報時段與時段長度見表中的欄位。"
)
"""天氣表有降雨機率時使用 (used when the weather table has a rain probability; SPEC-WX WX-3)."""

# ------------------------------------------------------------------ route errors (4.13)


class RouteErrorText(NamedTuple):
    """The fixed `message` and `actions` text of one route error (SPEC-001 5.5, one table row)."""

    message: str
    actions: str


ROUTE_ERROR_CODES = ("not_in_gazetteer", "routing_unavailable", "highway_in_route",
                     "snapshot_missing", "target_gpx_invalid", "target_gpx_not_round_trip")

# One text per code, except `target_gpx_not_round_trip` (two texts, below).
ROUTE_ERROR_TEXTS = FixedTable("ROUTE_ERROR_TEXTS", {
    "not_in_gazetteer": RouteErrorText(
        "行程描述中的「{unresolved}」不在目前支援的公路與地標清單內，系統沒有產生路線。",
        "改用清單內的公路或地標重新描述；或提供目標路線 GPX。",
    ),
    "routing_unavailable": RouteErrorText(
        "系統無法產生可採用的路線。",
        "請檢查起訖點與途經點，或改用已有的路線快照／目標 GPX。如果是路線服務暫時無法使用，請稍後再試。",
    ),
    "highway_in_route": RouteErrorText(
        "路線服務回傳的路線沒有通過國道檢查，系統不採用這條路線。",
        "增加途經點讓路線避開國道；或提供目標路線 GPX。",
    ),
    "snapshot_missing": RouteErrorText(
        "Snapshot Mode 只使用已保存的路線快照，這個行程沒有對應的快照。",
        "關閉 Snapshot Mode 後重新規劃；或改成有快照的行程。",
    ),
    "target_gpx_invalid": RouteErrorText(
        "目標路線 GPX 無法當成路線使用：讀不到軌跡點、路線太短，或點與點之間的距離太遠。",
        "確認檔案路徑與內容；改用記錄較密的 GPX；或改用行程描述。",
    ),
})

# `target_gpx_not_round_trip`: (1) the end does not return to the start; (2) it does, but the
# turnaround cannot be confirmed. The keys are the two cases named in SPEC-PLN AS-8.
ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP = FixedTable("ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP", {
    "end_not_at_start": RouteErrorText(
        "這個 GPX 不是來回的路線：終點沒有回到起點。",
        "請改選單向，或提供含回程的 GPX。",
    ),
    "turnaround_unconfirmed": RouteErrorText(
        "系統無法確認這個 GPX 的折返點：軌跡不是明確的去回同路，而且沒有指定折返位置，或指定的位置不在軌跡的範圍內。",
        "指定折返位置（距起點的公里數，大於 0、小於軌跡總長）；或改選單向。",
    ),
})

# ------------------------------------------------------------------ rider-requested breaks
TX_BREAK_PLACE_QUESTION = (
    "行程描述中的這段休息，系統沒有辦法對到這次行程的地點：「{source_text}」。"
    "請從下列選項選擇休息的地點，或選擇不安排這段休息。"
)
"""Question (topic `other`): the break's place is missing or cannot be matched."""

TX_BREAK_DIRECTION_QUESTION = (
    "行程描述中的這段休息，地點在去程與回程都會經過：「{source_text}」。"
    "請選擇要排在去程或回程，或選擇不安排這段休息。"
)
"""Question (topic `other`): known round trip, the place is a waypoint, `direction` is null."""

TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN = (
    "（選擇來回時才需要回答）行程描述中的這段休息，如果是來回行程，地點在去程與回程都會經過："
    "「{source_text}」。請選擇要排在去程或回程，或選擇不安排這段休息。"
)
"""Same as above while the trip type is asked in the same round."""

TX_BREAK_UNPLACEABLE = (
    "行程描述中的這段休息仍然沒有辦法排入：「{source_text}」。系統沒有產生計畫。"
    "請把休息的地點改成這次行程指定的途經點（來回行程也可以是折返點），或刪除這段休息後重新規劃。"
)
"""Form-level message: still not placeable after the answer. No plan is produced."""

# Fixed options. The place question offers the names of the requested waypoints, then
# TX_OPT_TURNAROUND (only when the trip is known to be a round trip), then TX_OPT_NO_BREAK. The
# direction questions offer TX_OPT_OUTBOUND, TX_OPT_RETURN and TX_OPT_NO_BREAK.
TX_OPT_TURNAROUND = "折返點"
TX_OPT_NO_BREAK = "不安排這段休息"
TX_OPT_OUTBOUND = "去程"
TX_OPT_RETURN = "回程"

# ================================================================== (b) SPEC-CON 4.4(b)

TX_Q_START = "行程描述沒有寫起點。請選擇這趟的起點。"
TX_Q_ENTRY = "要從「{road_name}」的哪一端進入？請選擇進入的位置。"
TX_Q_TRIP = "這趟是單向還是來回？"
TX_OPT_ONE = "單向"
TX_OPT_ROUND = "來回"
TX_Q_BDUR = "行程描述中的這段休息沒有寫要休息多久：「{source_text}」。請輸入休息的分鐘數。"
TX_Q_DDUR = "Rider Profile 沒有預設休息的長度。這次規劃的預設休息每次要休息幾分鐘？請輸入分鐘數。"
TX_Q_DINT = "Rider Profile 沒有預設休息的間隔。這次規劃中，連續騎乘多少分鐘要休息一次？請輸入分鐘數。"
TX_Q_DIR_PLACE = (
    "（選擇途經點而且是來回行程時才需要回答）行程描述中的這段休息，如果排在途經點，"
    "那個地點在去程與回程都會經過：「{source_text}」。請選擇要排在去程或回程，或選擇不安排這段休息。"
)
TX_BREAK_ENDPOINT = (
    "行程描述中的這段休息對到路線的起點或終點，系統沒有辦法在那裡安排休息：「{source_text}」。"
    "系統沒有產生計畫。請改在其他途經點休息，或刪除這段休息後重新規劃。"
)
TX_REFUEL_UNSUPPORTED = (
    "目前還不支援在行程描述中指定加油的地點：「{source_text}」。系統沒有產生計畫。"
    "請刪除這段描述後重新規劃；加油安排會依油量檢查的結果提出。"
)
TX_PLANNER_UNAVAILABLE = "系統目前無法處理這段行程描述，這次沒有產生計畫。請稍後再試。"

TX_CONFLICT = "行程描述中的「{free_text_value}」和表單的{field_label}不同，系統採用表單的值。"
# `{field_label}` of TX_CONFLICT, by ConflictNotice `field` (SPEC-001 4.1; not `target_gpx_ref`).
CONFLICT_FIELD_LABELS = FixedTable("CONFLICT_FIELD_LABELS", {
    "trip_type": "行程型態",
    "plan_date": "日期",
    "earliest_departure": "最早可出發時間",
    "latest_arrival": "期限",
    "start_fuel_pct": "出發油量",
})
TX_CONFLICT_GPX = (
    "行程描述中的「{free_text_value}」描述了路線；這次使用目標路線 GPX 的路線，不使用行程描述中的路線。"
)

TX_EVAL_FAIL = "評估在{step}失敗或中止。"
# The `{step}` values of TX_EVAL_FAIL.
TX_STEP_CATALOG = "路線目錄的準備"
TX_STEP_COVERAGE = "配速資料涵蓋比例的計算"
TX_STEP_ETA = "出發時間 {time} 的抵達時間估計"
TX_STEP_FUEL = "出發時間 {time} 的油量計算"
TX_STEP_RULES = "出發時間 {time} 的規則判定"

# `change_summary` pieces, by ArrangementChange `kind`; joined in `changes` order with nothing in
# between. `{name}` is the checkpoint label (TX-CPLABEL, `checkpoint_label`).
TX_CHG = FixedTable("TX_CHG", {
    "add_refuel": "在{name}加油。",
    "remove_refuel": "取消在{name}的加油。",
    "add_break": "在{name}休息 {to_min} 分鐘。",
    "remove_break": "取消在{name}的休息。",
    "change_break_duration": "{name}的休息由 {from_min} 分鐘改為 {to_min} 分鐘。",
})
TX_CHG_SEPARATOR = ""

# TX-CPLABEL: a `fuel_station` checkpoint without a name is the kind label plus this suffix.
TX_CPLABEL_FUEL_STATION_SUFFIX = "（{checkpoint_id}）"


def checkpoint_label(name: str | None, kind: str, checkpoint_id: str) -> str:
    """TX-CPLABEL: the checkpoint's `name` when it is not null; otherwise the TB-6 kind label, and
    for `fuel_station` the kind label followed by `（{checkpoint_id}）`."""
    if name is not None:
        if not isinstance(name, str):
            raise TypeError("checkpoint name must be a str or None")
        return name
    if not isinstance(kind, str) or kind not in _CHECKPOINT_KIND_LABELS:
        raise ValueError("checkpoint kind is not in TB-6")
    label = _CHECKPOINT_KIND_LABELS[kind]
    if kind == "fuel_station":
        if not isinstance(checkpoint_id, str):
            raise TypeError("checkpoint_id must be a str")
        label += TX_CPLABEL_FUEL_STATION_SUFFIX.format(checkpoint_id=checkpoint_id)
    return label


TX_INF_SUMMARY = "最後一輪評估的 {n} 個出發時間都不可行。"
TX_INF_RULE = "規則 {rule_id} 不通過的有 {count} 個。"

# `alternatives[].text`, one per FAIL rule of the representative failure, by rule number.
TX_ALT = FixedTable("TX_ALT", {
    1: "提早最早可出發時間，或延後期限後重新規劃。",
    2: "提高出發油量後重新規劃，或改走沿線有加油站的路線。",
    3: "改天出發，或改走回程沒有高降雨機率提醒的路線後重新規劃。",
    4: "改走沒有封閉或管制事件的路線後重新規劃。",
})

# Fixed-template explanation pieces (`explanation.text`), composed in order by SPEC-PLN AS-3.
TX_EXPL_S1 = "計畫狀態：{plan_status}。"
TX_EXPL_S2A = (
    "建議出發時間 {departure}，典型抵達 {eta_typ}，保守抵達 {eta_safe}；時間限制 {time_limit}，餘裕 {margin} 分鐘。"
)
TX_EXPL_S2B = "建議出發時間 {departure}；無法估計抵達時間。"
"""Used when the end ETA is null."""
TX_EXPL_S3 = "路線約 {distance_km} 公里。"
TX_EXPL_S3R = "路線約 {distance_km} 公里，主要道路：{roads}。"
"""Used when there are road names."""
TX_EXPL_S4 = "加油安排：在{names}加滿。"
TX_EXPL_S5 = "需要自行確認：{rules}。"
# `{rules}` of S5: TX_EXPL_RULE_ITEM per rule, joined by TX_EXPL_LIST_SEPARATOR.
TX_EXPL_RULE_ITEM = "規則 {n}"
TX_EXPL_LIST_SEPARATOR = "、"

# ================================================================== TX-REASON-* (SPEC-VAL 4.3)

# `reason` templates by reason code: rules 1, 2, 4 and 5 from SPEC-VAL 4.3, rule 3 from SPEC-WX
# DD-WX-13 (W-CON-WX; no value is filled into the rule 3 texts except the shared ETA one).
# R1_ETA_UNKNOWN, R2_ETA_UNKNOWN and R3_ETA_UNKNOWN share one template. The rule 3 high rain
# probability reminder is this project's own class, and its text says it is not an official warning
# of the Central Weather Administration.
TX_REASON = FixedTable("TX_REASON", {
    "R1_WITHIN_LIMIT": "保守抵達時間 {eta_safe_end} 不晚於時間限制 {time_limit}。",
    "R1_OVER_LATEST_ARRIVAL": "保守抵達時間 {eta_safe_end} 晚於{deadline_label} {latest_arrival}。",
    "R1_OVER_CIVIL_DUSK": "保守抵達時間 {eta_safe_end} 晚於民用暮光終 {civil_dusk}。",
    "R1_DUSK_UNAVAILABLE": (
        "取不到民用暮光終的資料；保守抵達時間 {eta_safe_end} 不晚於{deadline_label} {latest_arrival}。"
    ),
    "R1_ETA_UNKNOWN": "無法估計抵達時間：{eta_unknown_detail}。",
    "R2_ETA_UNKNOWN": "無法估計抵達時間：{eta_unknown_detail}。",
    "R2_FUEL_OK": (
        "每個檢查點的剩餘油量都不低於安全保留油量 {reserve_l} 公升，計畫加油站的抵達時段都在營業時間內。"
    ),
    "R2_BELOW_RESERVE": "抵達{cp}時的剩餘油量 {fuel_l} 公升，低於安全保留油量 {reserve_l} 公升。",
    "R2_STATION_CLOSED": "抵達{cp}的時段 {arrival_typ}–{arrival_safe} 有部分不在營業時間內。",
    "R2_STATION_HOURS_UNKNOWN": "{cp}沒有營業時間的資料。",
    "R2_PROFILE_INCOMPLETE": "Rider Profile 缺少{missing}。",
    "R3_NO_ALERT_IN_RANGE": "規則 3 的範圍內每個路段都有降雨機率，沒有高降雨機率提醒的路段。",
    "R3_ALERT_IN_RANGE": "規則 3 的範圍內有路段是高降雨機率提醒（本專題自訂的分類，不是氣象署的警特報）。",
    "R3_OUT_OF_COVERAGE": "規則 3 的範圍內有路段的抵達時段超出預報的涵蓋期間。",
    "R3_FORECAST_UNAVAILABLE": "規則 3 的範圍內有路段取不到降雨機率的預報。",
    "R3_AREA_UNMAPPED": "規則 3 的範圍內有路段對不到鄉鎮，或鄉鎮在預報中找不到對應的地點。",
    "R3_ETA_UNKNOWN": "無法估計抵達時間：{eta_unknown_detail}。",
    "R4_NO_EVENT": "事件來源中沒有這條路線在 {plan_date} 的封閉或管制事件。",
    "R4_ROAD_EVENT": "路線上有 {n} 筆封閉或管制事件。",
    "R4_NO_SOURCE": "沒有可用的路況事件來源。",
    "R5_TRACEABLE": "說明文字中的每個數值都能在結構化欄位中找到。",
    "R5_UNTRACEABLE": "說明文字中有 {k} 個數值或道路寫法找不到來源。",
})

# R2_FUEL_OK without planned stations: the clause「，計畫加油站…」is left out and the text ends
# with「。」.
TX_REASON_R2_FUEL_OK_NO_STATIONS = "每個檢查點的剩餘油量都不低於安全保留油量 {reserve_l} 公升。"

# `{missing}` of R2_PROFILE_INCOMPLETE.
TX_REASON_MISSING_TANK = "油箱容量"
TX_REASON_MISSING_CONSUMPTION = "平均油耗"
TX_REASON_MISSING_BOTH = "油箱容量與平均油耗"

# `{eta_unknown_detail}`: one part per category that lacks pace data, in C1, C2, C3 order, joined
# by TX_REASON_ETA_DETAIL_SEPARATOR. `{category_name}` is TB-6; k is computed by SPEC-PLN.
TX_REASON_ETA_DETAIL_PART = "{category_name}的路段配速資料還差 {k} 個路段"
TX_REASON_ETA_DETAIL_SEPARATOR = "；"

# ================================================================ Evidence coverage (SPEC-WX DD-WX-13)

TX_EV_AREA_COVERAGE = "路段對應鄉鎮用的界線檔（本機檔案，不是 API）。"
"""`coverage` of `EV-AREA` (the township boundary file; a local file, never an API)."""

TX_EV_FORECAST_COVERAGE = "預報涵蓋 {start}–{end}；預報時段 {h} 小時一筆。"
"""`coverage` of `EV-FORECAST`. With more than one period length, `{h}` lists them joined by
TX_EV_FORECAST_HOURS_SEPARATOR."""

TX_EV_FORECAST_HOURS_SEPARATOR = "、"
