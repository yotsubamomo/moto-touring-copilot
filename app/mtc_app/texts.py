"""The interface texts of the page (SPEC-APP v1 section 4.10; APP-2).

Four kinds of text (derivation-spec-app section 3.4 item 4):

- (S) texts of `moto_copilot.plan.texts` and `moto_copilot.plan.tables` are imported where they are
  used; none of them is copied here (E-7).
- (C) texts the acceptor confirmed, copied word for word; each constant names its source.
- (G3) texts of the G3 Frozen documents and the prototype, word for word.
- (DA) texts of derivation-spec-app section 4.10 ("DA, derivation-spec-app §4.10"), word for word;
  TX-APP-STATION follows CL-APP-4 (`NOT_APPLICABLE` is 「不適用」). The texts of the Profile update
  (TX-ING-*, ING-3) are those of derivation-spec-ing DD-ING-13 and §18 (CL-ING-8 to CL-ING-10),
  word for word. The TX-CONF-* texts are those of derivation-spec-conf DD-CONF-18, word for word.

The field labels at the end come from FI-1, FI-2 and the field column of UI_CR01_DELTA section 4;
those that are words of `plan.texts.CONFLICT_FIELD_LABELS` are imported from it.
Outcome and PlanResult texts are shown as they are and are not here.
"""
from __future__ import annotations

from types import MappingProxyType

from moto_copilot.plan.tables import MANUAL_CHECK_SUFFIX
from moto_copilot.plan.texts import CONFLICT_FIELD_LABELS
from moto_copilot.planner.form import FREE_TEXT_MAX_CHARS

from .backend import COMPONENTS

# ================================================================ (C) acceptor-confirmed texts

# U-3: UI_CR01_DELTA §4, the note under the trip description field (ui0_decision_table U-3).
TX_U3 = ("這段文字會送給語言模型。請用公路或地標描述，不要寫住家地址或座標。"
         "系統會擋下常見的門牌與座標寫法，但無法保證擋下所有私人位置。")

# U-6: UI_CR01_DELTA §3.3, the three plain explanations of the coverage summary.
TX_U6_NO_GPX = ("還沒有歷史 GPX。沒有個人配速表時，系統無法估計抵達時間，和時間有關的規則會顯示 UNKNOWN。"
                "上傳一個檔案就可以開始。")
TX_U6_CATEGORY_SHORT = ("〈類別〉的路段還不夠（目前 N 段，需要 30 段）。路線含有這類路段時，"
                        "系統無法估計抵達時間，會如實顯示 UNKNOWN。再上傳含有這類路段的行程就可以補上。")
TX_U6_ALL_ENOUGH = "三個類別的資料都足夠估計。新的 GPX 可以隨時再加入。"

# U-7: UI_CR01_DELTA §3.4 (the ruled text of ui0_decision_table U-7).
TX_U7 = "歷史 GPX 僅供本服務建立個人配速資料，不會傳送給外部語言模型或路線服務。畫面只顯示彙總資訊。"

# U-9: UI_CR01_DELTA §4, under the deadline field when the origin is the start anchor.
TX_U9 = "出發點不是住家；回到家的時間請自行加上。"

# UI_CR01_DELTA §4: the deadline field before a trip type is chosen (「期限」, the same words as the
# (S) CONFLICT_FIELD_LABELS of plan.texts, so imported), and its note.
TX_DEADLINE_UNSET_LABEL = CONFLICT_FIELD_LABELS["latest_arrival"]
TX_DEADLINE_UNSET_NOTE = "來回：最晚回到出發點的時間；單向：最晚抵達終點的時間"

# UI_CR01_DELTA §5: the reply button of the clarification.
TX_CLARIFY_BUTTON = "回覆並繼續規劃"

# UI_CR01_DELTA §9.
TX_PLANNER_SUPPLEMENT = "Planner 的補充說明"
TX_NOT_VALID = "這不是有效的建議"

# UI_CR01_DELTA §6: the route source labels and the snapshot label.
ROUTE_SOURCE_LABELS = MappingProxyType({
    "routing": "路線引擎",
    "target_gpx": "目標路線 GPX",
    "trip": "示範路線",
})
TX_SNAPSHOT_LABEL = "資料快照"

# UI_CR01_DELTA §7.1 (TX-APP-NO-ROUTE of RS-8) and the heading of the actions list.
TX_NO_ROUTE = "沒有可用的路線，尚未規劃"
TX_WHAT_TO_DO = "可以怎麼做"

# ================================================================ (G3) texts of the G3 Frozen Baseline

# UI_DESIGN §4: the status labels (text, Streamlit colour) of RS-2.
STATUS_LABELS = MappingProxyType({
    "FEASIBLE": ("FEASIBLE 可行", "green"),
    "CONDITIONAL": ("CONDITIONAL 有條件可行", "yellow"),
    "INFEASIBLE": ("INFEASIBLE 不可行", "red"),
    "PASS": ("PASS 通過", "green"),
    "FAIL": ("FAIL 未通過", "red"),
    "UNKNOWN": ("UNKNOWN 無法判定", "gray"),
})

# UI_DESIGN §4: the data labels (text, Streamlit colour).
LABEL_SIMULATED = ("模擬", "violet")
LABEL_SNAPSHOT = ("資料快照", "blue")
LABEL_LIVE = ("真實 API", "gray")

# UI_DESIGN §5: the two tabs, Trip Result first.
TAB_NAMES = ("Trip Result", "Validation & Replanning")

# prototype/index.html (the result area without a result; the infeasible pointer).
TX_APP_IDLE = "尚未規劃。填好 Trip Planner 的條件後按「規劃」。"            # SPEC-APP v1.1 §14.6 (Wide)
TX_APP_INF_POINTER = "原因、代表候選與替代方案在「Validation & Replanning」分頁。"

# UI_CR01_DELTA §3.1 and §4: the Profile block and the vocabulary block.
TX_PROFILE_TITLE = "騎士 Profile 與歷史 GPX"
TX_VOCABULARY_TITLE = "可用的公路與地標"

# ================================================================ (DA) derivation-spec-app §4.10

# PG-1 (DA, derivation-spec-app §4.4): the page title.
TX_APP_TITLE = "Moto Touring Copilot 重機旅遊規劃顧問"

# DA, derivation-spec-app §4.10.
TX_APP_NOT_READY = "這個環境還沒有完成規劃所需的設定，這次沒有產生計畫。尚未提供：{items}。"
TX_APP_MISSING = MappingProxyType(dict(COMPONENTS))   # BE-3's seven names, in order (backend.py)
TX_APP_MISSING_SEPARATOR = "、"
TX_APP_PROFILE_NOT_SET = "尚未設定個人配速表，這裡沒有涵蓋度摘要。"
TX_APP_PROFILE_UPLOAD_PENDING = "歷史 GPX 的上傳與 Profile 的更新尚未提供；這裡的摘要來自目前的個人配速表。"
# TX-APP-PROFILE-UPLOAD-PENDING is no longer used by the page: DD-ING-12 (3) replaces it with
# TX-ING-NO-STORE and TX-ING-DEMO-NO-UPLOAD (below). It stays defined as the record's text (SPEC-APP).
TX_APP_VOCAB_NOT_SET = "公路與地標詞彙表尚未設定。"
TX_APP_INTERNAL = "系統發生內部錯誤，這次沒有產生計畫。請再按一次「規劃」；仍然失敗時，請回報這個問題。"
TX_APP_NO_PLAN = "這次沒有產生計畫，原因見 Trip Planner 的訊息。"               # SPEC-APP v1.1 §14.6 (Wide)
TX_APP_OUTPUT_ERROR = ("由固定模板組成的說明沒有通過規則 5（可追溯檢查），這次不顯示計畫狀態與建議的出發時間。"
                       "請回報這個問題；你可以再按一次「規劃」。")
TX_APP_FIELD_SUMMARY = "請修正下列欄位後再按「規劃」："
TX_APP_FE_DATE = "請選擇日期。"
TX_APP_FE_DEPARTURE = "請填寫最早可出發時間。"
TX_APP_FE_DEADLINE = "請填寫{deadline_label}。"
TX_APP_FE_FUEL_PRECISION = "出發油量請輸入整數或一位小數（0–100%）。"

# TX-APP-FE (DA, derivation-spec-app §4.10): the FM-2 codes without a FormError.message.
# `free_text_blocked` and `free_text_has_file_name` use FormError.message (FI-5).
TX_APP_FE = MappingProxyType({
    "start_fuel_missing": "出發油量是必填的（0–100%）。",
    "start_fuel_out_of_range": "出發油量要在 0 到 100% 之間。",
    "no_route_input": "請填寫行程描述，或提供目標路線 GPX 的檔案路徑。",
    "free_text_too_long": "行程描述最多 {n} 個字元。",
    "target_gpx_ref_invalid": "目標路線 GPX 無法使用，請確認檔案。",
    "turnaround_without_gpx": "折返位置的設定不正確。",
    "turnaround_invalid": "折返位置的設定不正確。",
    "departure_not_on_plan_date": "最早可出發時間要在所選的日期當天。",
    "deadline_not_after_departure": "{deadline_label}要晚於最早可出發時間。",
    "window_over_24h": "最早可出發時間到期限不能超過 24 小時。",
    "naive_datetime": "時間的設定不正確，請重新選擇。",
})
FREE_TEXT_LIMIT = FREE_TEXT_MAX_CHARS   # the {n} of `free_text_too_long`

TX_APP_CLARIFY_INTRO = "規劃前還需要你補充下列項目。只有這一輪；回答完後按一次「回覆並繼續規劃」。"
TX_APP_CLARIFY_INCOMPLETE = "還有必須回答的題目沒有回答。"
TX_APP_CLARIFY_CANCELLED = "表單已修改，先前的追問已取消；請再按一次「規劃」。"
TX_APP_STALE = "結果已過期。{reason}下方仍是上次規劃的結果；請按「規劃」重新計算。"
TX_APP_STALE_FIELDS = "已修改的欄位：{fields}。"
TX_APP_STALE_SEPARATOR = "、"
TX_APP_STEPS_RUNNING = "規劃中…"
TX_APP_STEPS = "這次規劃依序：理解行程描述、取得路線、估計抵達時間、驗證計畫與重新規劃、組成結果。"
TX_APP_STEPS_DONE = "規劃結束"
TX_APP_CARD_DEPART = "最晚的可行出發時間"
TX_APP_ROUND_ARRIVAL = "回到出發點的時間"
TX_APP_SELF_CHECK = MANUAL_CHECK_SUFFIX   # the same words as plan.tables (S); imported, not copied
TX_APP_NO_SOURCE = "沒有可用的來源"
TX_APP_SNAPSHOT_AT = "快照時間：{time}"
TX_APP_REP_METHOD = "選法：FAIL 的規則數最少；平手時取出發時間最晚的。"
TX_APP_ALT_NOTE = "替代方案未經驗證，不會自動執行。"
TX_APP_STATION = MappingProxyType({          # CL-APP-4: NOT_APPLICABLE is 「不適用」
    "OPEN": "營業中",
    "CLOSED": "未營業",
    "UNKNOWN": "無法確認",
    "NOT_APPLICABLE": "不適用",
})
TX_APP_STOP = MappingProxyType({
    "found": "找到可用的出發時間，停止重新規劃。",
    "max_replans": "已重新規劃 2 次，不再重新規劃。",
    "no_valid_change": "沒有提出合法的調整，提前停止。",
    "not_materially_different": "提出的調整和前一輪沒有實質差異，提前停止。",
})
TX_APP_WEATHER_NONE = "這次的結果沒有逐段的天氣資料，這裡不顯示降雨機率。"
TX_APP_DEMO_BANNER = ("示範模式：畫面上的資料全部是合成的，Planner 的回覆是預先寫好的腳本，不是語言模型的輸出。"
                      "結果只用來展示介面與程式的流程，不是真實行程的建議，也不是實驗結果。")
TX_APP_DEMO_CASE = "示範情境（模擬）"
TX_APP_DEMO_LOAD = "載入情境"
TX_APP_DEMO_SCRIPT = ("示範模式的 Planner 依情境的腳本回覆，不會理解修改後的文字；"
                      "修改行程描述之後，結果可能是「系統目前無法處理這段行程描述」。")
TX_APP_DEMO_SNAPSHOT = "示範模式只使用合成的路線快照，不呼叫路線服務。"
TX_APP_DEMO_GPX = "示範模式不讀取檔案；目標路線 GPX 由示範情境提供（合成）。"
# DA, decision-20261121-issue40-qda §2.4 (CL-APP-9): under the fixed date field of the demo entry.
TX_APP_DEMO_DATE = "示範模式的合成資料只對應這一天，日期固定。"

# ================================================================ field labels (FI-1, FI-2; DELTA §4)

LABEL_PLANNER = "Trip Planner"                      # UI_DESIGN §5
LABEL_TEXT = "行程描述"
LABEL_DATE = CONFLICT_FIELD_LABELS["plan_date"]                      # (S) 「日期」
LABEL_EARLIEST = CONFLICT_FIELD_LABELS["earliest_departure"]         # (S) 「最早可出發時間」
LABEL_FUEL = "出發油量（%）"                          # FI-2
LABEL_TRIP_TYPE = CONFLICT_FIELD_LABELS["trip_type"]                # (S) 「行程型態」
LABEL_GPX = "目標路線 GPX 的檔案路徑"                  # FI-1
LABEL_SNAPSHOT_FIELD = "Snapshot Mode"
LABEL_PLAN_BUTTON = "規劃"
LABEL_VOCAB_COLUMN = "名稱"                          # PF-6

# PF-2 (DELTA §3.2): the three metrics and the four columns of the category table.
LABEL_METRIC_TRIPS = "可用的行程數"
LABEL_METRIC_SEGMENTS = "可用的路段數"
LABEL_METRIC_KM = "累計公里"
LABEL_COL_CATEGORY = "類別"
LABEL_COL_SEGMENTS = "路段數"
LABEL_COL_TRIPS = "來自幾趟"
LABEL_COL_ENOUGH = "資料夠不夠"
LABEL_ENOUGH = "足夠"
LABEL_NOT_ENOUGH = "不足"
LABEL_NONE = "—"

# SS-5: the field names in TX-APP-STALE-FIELDS (the field column of UI_CR01_DELTA §4; the deadline
# uses its current name, FI-3).
STALE_FIELD_NAMES = MappingProxyType({
    "free_text": "行程描述",
    "plan_date": CONFLICT_FIELD_LABELS["plan_date"],
    "earliest": CONFLICT_FIELD_LABELS["earliest_departure"],
    "fuel": CONFLICT_FIELD_LABELS["start_fuel_pct"],
    "trip_type": CONFLICT_FIELD_LABELS["trip_type"],
    "gpx": "目標路線 GPX",
    "snapshot": "Snapshot Mode",
})


# ================================================================ (DA) derivation-spec-ing DD-ING-13 (ING-3)
#
# The Profile update of DD-ING-12, word for word DD-ING-13. The button label is DELTA §3.2 and
# TX-ING-NONE-SELECTED and TX-ING-STALE-PROFILE are the UI-0 Skeleton's words (DD-ING-13 names them).

TX_ING_UPLOAD_LABEL = "選取歷史 GPX（可多選）"
TX_ING_UPDATE_BUTTON = "更新 Profile"
TX_ING_NONE_SELECTED = "還沒有選取任何 .gpx 檔。"
TX_ING_STEPS = ("讀取選取的檔案", "略過內容重複的檔案", "切分路段並分類", "重建個人配速表", "更新涵蓋度摘要")
TX_ING_STATUS_RUNNING = "正在更新 Profile"
TX_ING_STATUS_DONE = "Profile 更新完成"
TX_ING_STATUS_UNCHANGED = "Profile 沒有更新"
TX_ING_RESULT_HEAD = "處理結果："
TX_ING_RESULT_ADDED = "新增 {added} 個"
TX_ING_RESULT_SKIPPED = "略過 {skipped} 個內容重複的"
TX_ING_RESULT_UNREADABLE = "{n} 個無法讀取（原因：{reason}）"
TX_ING_RESULT_SEPARATOR = "；"
TX_ING_RESULT_END = "。"
TX_ING_RESULT_UNCHANGED = "個人配速表沒有變更。"
TX_ING_REASONS = MappingProxyType({          # the reason codes of `history.reading.REASONS`, in order
    "too_large": "檔案超過 50 MB",
    "not_gpx": "不是可讀取的 GPX 檔",
    "no_timed_points": "檔案中沒有帶時間的軌跡點",
    "too_short": "裁掉起點與終點附近的路段之後太短，沒有可用的路段",
})
TX_ING_NO_TIMED = "這次的檔案沒有可以用來估計配速的路段，Profile 沒有變更。"
TX_ING_FULL = "行程代號已經用完，Profile 沒有變更。"
TX_ING_BUSY = "Profile 正在更新，請稍後再試。"
TX_ING_INCONSISTENT = "Profile 的保存資料不一致，無法顯示涵蓋度摘要，也不會用於規劃。請依 README 的說明處理。"
TX_ING_NO_STORE = "尚未設定歷史 GPX 與個人配速表的保存位置，目前不能上傳。"
TX_ING_DEMO_NO_UPLOAD = "示範模式不提供歷史 GPX 的上傳；這裡的摘要是示範用的模擬資料。"
TX_ING_STALE_PROFILE = "Profile 已更新。"

# derivation-spec-ing §18 CL-ING-8 to CL-ING-10 (decision-20261203-issue81-qda), word for word.
TX_ING_INVALID_ROWS = "這次的檔案無法建立個人配速表，Profile 沒有變更。"
TX_ING_CLARIFY_CANCELLED = "Profile 已更新或目前無法讀取，先前的追問已取消；請再按一次「規劃」。"
TX_ING_STALE_UNREADABLE = "目前無法讀取 Profile，無法確認這個結果所用的配速表是否仍是目前的版本。"


def ing_result(added: int, skipped: int, unreadable) -> str:
    """TX-ING-RESULT: 「處理結果：」, then 「新增 {added} 個」, 「略過 {skipped} 個內容重複的」 and one
    「{n} 個無法讀取（原因：{原因}）」 for each (reason, n) of `unreadable` (the reasons that occurred,
    in the order of `REASONS`), joined by 「；」, then 「。」; with `added == 0`, 「個人配速表沒有變更。」
    after it."""
    parts = [TX_ING_RESULT_ADDED.format(added=added), TX_ING_RESULT_SKIPPED.format(skipped=skipped)]
    parts += [TX_ING_RESULT_UNREADABLE.format(n=n, reason=TX_ING_REASONS[reason]) for reason, n in unreadable]
    text = TX_ING_RESULT_HEAD + TX_ING_RESULT_SEPARATOR.join(parts) + TX_ING_RESULT_END
    return text + TX_ING_RESULT_UNCHANGED if added == 0 else text


def u6_category_short(category_name: str, n_segments: int, min_segments: int) -> str:
    """PF-2: U-6's second text with 〈類別〉, N and 30 replaced (only those three places; the word
    UNKNOWN in the same text is not touched)."""
    text = TX_U6_CATEGORY_SHORT.replace("〈類別〉", category_name, 1)
    text = text.replace("目前 N 段", f"目前 {n_segments} 段", 1)
    return text.replace("需要 30 段", f"需要 {min_segments} 段", 1)


# ================================================================ APP-3 (RS-1 to RS-19): constants added only
#
# CL-APP-7 (decision-20261121-issue40-qda §2.2) and R-40-APP3-1: APP-3 only adds constants here.
# (G3) is word for word prototype/index.html, UI_DESIGN or UI_FLOW; (C) is UI_CR01_DELTA; (DA) is
# derivation-spec-app §4.8 to §4.10 or decision-20261121-issue40-qda §2.2; (S) words are imported.

# RS-15, RS-18 (G3: the prototype's RULE_NAME, CL-APP-7 replaces 「規則 {n}」).
RULE_NAMES = MappingProxyType({
    1: "規則 1 日照與期限",
    2: "規則 2 油量",
    3: "規則 3 天氣",
    4: "規則 4 路況",
    5: "規則 5 可追溯",
})

# RS-4 (G3, CL-APP-7): the title of the items to check, and the three other cards (DELTA §9;
# UI_DESIGN §6). The first card is TX_APP_CARD_DEPART above.
TX_CHECK_TITLE = "出發前要確認的事項（{n} 項）"
LABEL_CARD_TYP = "典型抵達"
LABEL_CARD_SAFE = "保守抵達"
LABEL_CARD_MARGIN = "時間餘裕"

# RS-3 (C, DELTA §6): the distance metric and the road name list.
LABEL_DISTANCE = "里程"
LABEL_ROAD_NAMES = "主要道路名稱"
TX_ROUTE_ARROW = " → "                          # RS-3: the names of the origin, via and destination
TX_ROUTE_SUMMARY_SEPARATOR = "，"               # RS-4: the route summary line (G3: 「單向，N 公里」)
TX_ROUTE_SUMMARY_KM = "{km} 公里"               # G3 prototype (the conditions table)
TX_ROUTE_SUMMARY_ROADS = 3                      # RS-4: the first three road names without repeats
TX_LIST_SEPARATOR = "、"

# The block titles (G3 prototype; UI_FLOW §6; CL-APP-7).
TITLE_EXPLANATION = "說明"
TITLE_CONDITIONS = "採用的條件"
TITLE_FUEL = "加油安排"
TITLE_WEATHER = "天氣"
TITLE_SOURCES = "來源證據"
TITLE_CANDIDATES = "全部候選"
TITLE_REPLAN = "重新規劃紀錄"
TITLE_FINAL = "最終輸出的驗證"

# RS-6 (DA, CL-APP-7): the title of the citations list.
LABEL_CITATIONS = "出處"

# RS-15 (G3, UI_FLOW §7): the four items of an UNKNOWN rule.
LABEL_MISSING_ITEM = "缺失的項目"
LABEL_REASON = "原因"
LABEL_SOURCE_AND_TIME = "來源與時間"
LABEL_GUIDANCE = "人工確認指引"
TX_ITEM = "{label}：{value}"                    # G3: 「<strong>label：</strong>value」
TX_SOURCE_AND_TIME_ITEM = "{source}（{time}）"

# RS-7, RS-15 (G3 prototype): the headings of the Validation & Replanning tab.
TX_RULES_HEADING = "逐條規則結果：{which}（{time} 出發）"
TX_RECOMMENDED_CANDIDATE = "推薦的候選"
TX_REPRESENTATIVE = "代表性失敗候選"            # (C) DELTA §9
TX_REPRESENTATIVE_HEADING = "{label}：{time} 出發"
TX_INF_SUMMARY_LABEL = "原因摘要："
TITLE_ALTERNATIVES = "替代方案"

# RS-11 (G3 prototype; 「版本」 is DA): the columns of the evidence table, the source type labels
# (RS-11, text and Streamlit colour) and the caption of the demo entry (DA, CL-APP-7).
LABEL_EV_ID = "代號"
LABEL_EV_SOURCE = "資料來源"
LABEL_EV_TYPE = "來源類型"
LABEL_EV_TIME = "時間"
LABEL_EV_VERSION = "版本"
LABEL_EV_COVERAGE = "涵蓋範圍"
SOURCE_TYPE_LABELS = MappingProxyType({
    "live_api": ("真實 API", "gray"),
    "snapshot": ("資料快照", "blue"),
    "simulated": ("模擬", "violet"),
    "local_derived": ("本地衍生資料", "gray"),
    "local_config": ("本地設定檔", "gray"),
})
TX_SOURCES_DEMO_CAPTION = "來源證據。示範模式的每一列都是合成的資料；「模擬」旁的文字是結果中標示的類型。"

# RS-12 (G3 prototype and DELTA §8, CL-APP-7): the rows of the adopted conditions and their values.
# 「日期」「最早可出發時間」「出發油量」「行程型態」「起點」「途經點」 are (S) words and imported.
LABEL_ROW_DESTINATION = "目的地或公路"
LABEL_ROW_ROUTE_SOURCE = "路線來源"
LABEL_ROW_REST_POLICY = "休息策略"
LABEL_ROW_BREAKS = "休息安排"
LABEL_ROW_REFUELS = "補給安排"
LABEL_ROW_DATA_MODE = "資料模式"
TX_BREAK_REST = "{label}：{minutes} 分鐘（休息）"            # CL-APP-16: 「分鐘」 from the G3 prototype
TX_BREAK_REFUEL = "{label}：{minutes} 分鐘（加油停留）"
TX_NO_BREAK = "沒有休息"
TX_NO_REFUEL = "不加油"
DATA_MODE_VALUES = MappingProxyType({
    "snapshot": "Snapshot Mode（固定的資料快照）",
    "live": "一般模式",
})
TX_PCT = "{pct}%"
TX_ENTRY = "{name}（{entry}）"                   # RS-3, RS-12: a road with its entry (see the worklog)

# RS-13 (G3 prototype, CL-APP-4): the fuel table.
TX_FUEL_CAPTION = "加油安排。安全保留油量 {reserve_pct}%，來自 Rider Profile。"
LABEL_FUEL_CHECKPOINT = "檢查點"
LABEL_FUEL_LEG = "去程／回程"
LABEL_FUEL_WINDOW = "抵達時段"
LABEL_FUEL_LEFT = "抵達時剩餘油量"
LABEL_FUEL_REFUEL = "補油安排"
LABEL_FUEL_STATUS = "站點營業狀態"
TX_FUEL_WINDOW = "{typ}–{safe}"
TX_FUEL_LITERS = "（{liters} 公升）"
TX_REFUEL_YES = "加油"
TX_REFUEL_NO = "不加油"

# RS-16 (G3 prototype plus the 「標籤」 column, CL-APP-7; the caption is DA).
LABEL_CAND_DEPART = "出發時間"
LABEL_CAND_STATUS = "計畫狀態"
LABEL_CAND_ISSUES = "FAIL 或 UNKNOWN 的規則"
LABEL_CAND_TAG = "標籤"
TX_CAND_ISSUE = "{rule_id}（{result}）"
TX_TAG_RECOMMENDED = "推薦"
TX_CANDIDATES_CAPTION = "最後一輪評估過的候選（唯讀），依出發時間排列。"

# RS-7 (G3 prototype): the FAIL counts.
LABEL_FAIL_RULE = "規則"
LABEL_FAIL_COUNT = "FAIL 的候選數"
TX_FAIL_COUNTS_CAPTION = "各規則的 FAIL 統計（共 {n} 個候選）"

# RS-17 (G3 prototype, CL-APP-7).
LABEL_ROUND = "輪次"
LABEL_ROUND_CHANGES = "結構化的變更"
LABEL_ROUND_EVALUATED = "評估的候選數"
LABEL_ROUND_BEST = "最佳狀態"
TX_REPLAN_CAPTION = "初次評估加上最多 2 次重新規劃。只會調整休息與加油安排。"
TX_NO_CANDIDATES = "沒有候選"

# CL-APP-15 (DA, decision-20261121-issue41-qda §2.2): a break's checkpoint whose kind the result does
# not state.
TX_APP_CP_UNKNOWN = "檢查點（{checkpoint_id}）"

# CL-APP-16 (DA, decision-20261121-issue41-qda §2.3; 「分」 from the G3 prototype): the time margin of
# RS-4 and RS-16. A negative margin is the overrun in minutes rounded up.
TX_MARGIN = "{minutes} 分"
TX_MARGIN_NEGATIVE = "-{minutes} 分"


# ================================================================ (DA) derivation-spec-conf DD-CONF-12, DD-CONF-13 (2) (CONF-4)
#
# The segment weather table of DD-CONF-12 (replaces RS-14; rows by Q-CONF-3 = (A), D-42) and the
# OpenStreetMap attribution of the route block (DD-CONF-13 (2)), word for word DD-CONF-12 and DD-CONF-18.
# The group, column and class names are the UI-0 Skeleton's reviewed words (DD-CONF-18); the outbound
# group 「去程」 is the (S) word `plan.texts.TX_OPT_OUTBOUND`, imported where it is used.

TX_WX_GROUP_RETURN = "回程（規則 3 的範圍：折返點之後的全部回程）"     # round trip, `in_rule3_range` true
TX_WX_GROUP_OUTSIDE = "規則 3 的範圍以外"                             # one way, `in_rule3_range` false
TX_WX_GROUP_LAST = "最後 20%（規則 3 的範圍）"                        # one way, `in_rule3_range` true
LABEL_WX_SEGMENT = "區段"
LABEL_WX_ARRIVAL = LABEL_FUEL_WINDOW                                 # 「抵達時段」
LABEL_WX_PERIOD = "採用的預報時段"
LABEL_WX_LENGTH = "時段長度"
LABEL_WX_POP = "降雨機率"
LABEL_WX_CLASS = "分類"
TX_WX_SEGMENT_ONE = "第 {a} 段"                                       # `seg_index + 1`
TX_WX_SEGMENT_RANGE = "第 {a}–{b} 段"
TX_WX_RANGE = "{start}–{end}"                                        # HH:MM–HH:MM
TX_WX_HOURS = "{h} 小時"
TX_WX_UNKNOWN = "UNKNOWN"                                            # a null value: never 「低降雨機率」
TX_WX_CLASSES = MappingProxyType({
    "LOW": "低降雨機率",
    "MEDIUM": "中降雨機率",
    "HIGH_ALERT": "高降雨機率提醒",
})
TX_WX_HIGH_LABEL = TX_WX_CLASSES["HIGH_ALERT"]                        # the yellow badge
TX_WX_HIGH_CAPTION = "「高降雨機率提醒」是降雨機率 70% 以上的路段。"
# DD-CONF-12 (3), CL-CONF-8: the second sentence of the caption, word for word the UI-0 Skeleton's
# HIGH_RAIN_CLASSIFICATION_NOTE (`app/ui0_texts.py`; not imported here, E-9).
TX_WX_HIGH_NOTE = "它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。"

# DD-CONF-18: TX-CONF-HORIZON (TI-SRC-HORIZON, under every weather table) and TX-CONF-OSM (the route
# block of a `routing` route).
TX_CONF_HORIZON = ("規則 3 只在預報涵蓋的時段內判定；抵達時間超出預報涵蓋時段的路段是 UNKNOWN，不表示不會下雨。"
                   "這裡使用的是預報快照取得當時的內容，涵蓋的時段見來源證據的 EV-FORECAST。")
TX_CONF_OSM = ("地圖資料 © OpenStreetMap 貢獻者（© OpenStreetMap contributors），以 Open Database License（ODbL）"
               "提供：https://www.openstreetmap.org/copyright 。路線由 FOSSGIS e.V. 營運的公開 Valhalla 路線服務計算；"
               "地圖資料的錯誤可在 https://www.openstreetmap.org/fixthemap 回報。")

# DD-CONF-18 (CONF-5): the formal entry's Snapshot Mode (DD-CONF-9), its target route GPX by path
# (DD-CONF-8, FI-6), the BE-3 name of `knowledge` (DD-CONF-4) and a road's entry (#41 C-3,
# DD-CONF-15 (7)).
TX_CONF_SNAPSHOT_ONLY = ("正式入口目前只使用已保存的路線快照（Snapshot Mode），不向路線服務取得新的路線；"
                         "沒有快照的行程會顯示路線錯誤。")
TX_CONF_GPX_UNREADABLE = "讀不到這個路徑的目標路線 GPX：請確認路徑正確、檔案不超過 50 MB。"
TX_CONF_GPX_LABEL = "已讀取指定的目標路線 GPX"
TX_CONF_MISSING = MappingProxyType({"knowledge": "說明用的知識庫"})   # after BE-3's seven (rule3 last)
TX_CONF_ENTRY = "{name}（進入端：{entry}）"          # the entry's name from the vocabulary

# ================================================================ (DA) derivation-spec-app §14.6 (SPEC-APP v1.1)
# The texts of the Presentation Module `visual.py` (CR-02 MVP+ §4.6; the labels inside the drawings
# and the alt texts are the accepted PoC's, `docs/cr/CR-02-art-direction/poc-streamlit/ridgeline.py`).
# TX-VIS-LIMIT and TX-VIS-PRECISION are word for word §14.6 (CL-MVP-6).

# TX-VIS-CLOCK: the Departure Clock's title and caption; a count is 「{status} {k} 個」, joined by 「、」.
TX_VIS_CLOCK = "DEPARTURE CLOCK"
TX_VIS_CLOCK_CAPTION = "候選 {first}–{last}・每 {step} 分鐘・共 {n} 個（{counts}）"
TX_VIS_COUNT = "{status} {k} 個"
TX_VIS_CLOCK_LIMIT = "限制 {t}"

# TX-VIS-DAY, TX-VIS-LIMIT (D9: earlier than the latest arrival / equal / later or missing) and
# TX-VIS-PRECISION; the labels of the zoom.
TX_VIS_DAY = "DAYLIGHT WINDOW・放大 {from}–{to}"
TX_VIS_LIMIT = MappingProxyType({
    "equal": "時間限制 {t}（等於最晚抵達時間）",
    "dusk": "時間限制 {t}（早於最晚抵達時間：民用暮光終，EV-DUSK）",
    "plain": "時間限制 {t}",
})
TX_VIS_PRECISION = ("時間顯示到分鐘，秒數捨去；時間餘裕以秒計算後取整分鐘，所以可能和兩個顯示的時間相減差 1 分鐘。"
                    "時間限制取最晚抵達時間與民用暮光終之中較早的一個。")
TX_VIS_DAY_DEPART = "出發 {t}"
TX_VIS_DAY_ARRIVALS = "典型 {typ}・保守 {safe}"
TX_VIS_DAY_MARGIN = "餘裕 {margin}"
TX_VIS_DAY_REPRESENTATIVE = "{who} {dep}（不是建議）・保守 {safe}"
TX_VIS_DAY_FAIL = "{dep} 出發・保守 {safe}・{rule} FAIL"

# TX-VIS-MISSION ({who} is TX_RECOMMENDED_CANDIDATE or TX_REPRESENTATIVE) and a light's rule number.
TX_VIS_MISSION = "MISSION VALIDATION・{who}（{t} 出發）"

# TX-VIS-MATRIX: the title (before TX_FAIL_COUNTS_CAPTION), the legend and a row's counts.
TX_VIS_MATRIX = "VALIDATION MATRIX・"
TX_VIS_LEGEND = ("PASS（短格）", "FAIL（整格）", "UNKNOWN（斜線）")
TX_VIS_FAIL_COUNT = "FAIL {k}"
TX_VIS_UNKNOWN_COUNT = "・UNKNOWN {k}"

# TX-VIS-ALT-*: the alt texts of the two data drawings, built from the same values.
TX_VIS_ALT_CLOCK = "出發時鐘：候選出發時間 {first} 到 {last}，每 {step} 分鐘，共 {n} 個；{counts}"
TX_VIS_ALT_WHO = "；{who} {t}"
TX_VIS_ALT_LIMIT = "；時間限制 {t}"
TX_VIS_ALT_DAY = "日照窗：{limit}；出發 {dep}，典型抵達 {typ}，保守抵達 {safe}，餘裕 {margin}"
TX_VIS_ALT_DAY_REPRESENTATIVE = "日照窗：{limit}；{who} {dep}，保守抵達 {safe}"
TX_VIS_ALT_DAY_FAIL = "；{dep} 出發保守抵達 {safe}，{rule} FAIL"
TX_VIS_ALT_END = "。"
