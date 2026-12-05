"""E2-1 (Issue #47): the E2 analysis plan `E2-AP-v1` is a transcription of SPEC-E2 v1.

The plan (`experiments/e2/ANALYSIS_PLAN.md`) must carry SPEC-E2 AP2-1 to AP2-10,
DD-E2-1 to DD-E2-3, EA-2, OR-2, OR-3, OR-5, OR-6, OR-9 and the section 4.4 freeze
conditions, as clarified by CL-E2-2 to CL-E2-5 (SPEC-E2 section 14). These tests
compare the plan with the tracked SPEC-E2 record and the two tracked decision
records that hold the full clarification text.

The tests read only those four tracked documents (and, for the mutation tests,
copies of the plan written under pytest's tmp_path). They read no data, no GPX,
no `.env` and no network; no number here is an E2 result.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "experiments" / "e2" / "ANALYSIS_PLAN.md"
DECISIONS = ROOT / "docs" / "governance" / "records" / "decisions"
SPEC_PATH = DECISIONS / "derivation-spec-e2.md"
NC_PATH = DECISIONS / "decision-20261127-e2-number-consistency-qda.md"
OBS_PATH = DECISIONS / "decision-20261127-e2-obs-nc-qda.md"

WRITTEN_DATE = "2026-11-27"


def _read(path: Path) -> str:
    # The working tree may be checked out with CRLF (core.autocrlf); compare text.
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


PLAN = _read(PLAN_PATH)
SPEC = _read(SPEC_PATH)
NC = _read(NC_PATH)
OBS = _read(OBS_PATH)

# SPEC-E2 refers to DESIGN.md sections as bare "§6.3"; the plan writes
# "`DESIGN.md` §6.3" (plan section 0, item 1; worklog issue-47 D-47-4).
DESIGN_PREFIX = ("（§6.3", "（`DESIGN.md` §6.3")

# Closed list of edits between SPEC-E2 section 4.4 status cells and plan section 7
# (after removing bold markers). G2-12 is the private-path substitution of plan
# section 0 item 3 (AC(5); D-47-3). G2-2, G2-5 and G2-6 are edits that plan
# section 0 does not list; they are reported in worklog issue-47 (finding F-47-1)
# and are kept here so that any further drift fails.
G2_STATUS_SUBSTITUTIONS = {
    "G2-2": ("—", "本檔"),
    "G2-5": ("A-4 的詞彙表內容", "詞彙表內容"),
    "G2-6": ("真實路線請求（SPEC-R1 NV-1）需要", "真實路線請求需要"),
    # The SPEC-E2 cell names two private paths; matched by pattern so that this
    # tracked test does not repeat them.
    "G2-12": (
        re.compile(r"RB-7\(1\) 的路徑授權（[^）]*）"),
        "需要 RB-7(1) 對研究用配速表與衍生路段表（版控外的私有檔案）的路徑授權",
    ),
}


# ---------------------------------------------------------------------------
# Helpers that read the sources
# ---------------------------------------------------------------------------

def _section(text: str, heading: str) -> str:
    """The `##`/`###` section whose heading starts with `heading`, up to the next heading."""
    match = re.search(r"^#{2,3} " + re.escape(heading) + r".*$", text, re.M)
    assert match, heading
    rest = text[match.end():]
    nxt = re.search(r"^#{2,3} ", rest, re.M)
    return text[match.start(): match.end() + (nxt.start() if nxt else len(rest))]


def _table_rows(text: str, prefix: str) -> dict[str, str]:
    """Two-column table rows `| <prefix>n title | cell |` -> {key: cell}."""
    rows = {}
    for match in re.finditer(r"^\| (" + prefix + r"[0-9] [^|]*?) \| (.*) \|$", text, re.M):
        rows[match.group(1)] = match.group(2)
    return rows


def _spec_cell(row_id: str) -> str:
    match = re.search(r"^\| " + re.escape(row_id) + r" \| (.*) \|$", SPEC, re.M)
    assert match, row_id
    return match.group(1)


def _g2_rows(text: str) -> dict[str, list[str]]:
    rows = {}
    for line in text.split("\n"):
        match = re.match(r"^\| (G2-[0-9]+) \| (.*) \|$", line)
        if match:
            assert match.group(1) not in rows
            rows[match.group(1)] = match.group(2).split(" | ")
    return rows


NC_SOURCE = {k: v for k, v in _table_rows(NC, "NC-").items() if not k.startswith("NC-D")}
NCD_SOURCE = _table_rows(NC, "NC-D")
D_A3_1_SOURCE = re.search(r"\*\*D-A3-1 的內容\*\*：(「.*?」)", OBS).group(1)
VP_D1_SOURCE = re.search(r"揭露 \*\*VP-D1\*\*：(「.*?」)", OBS).group(1)


# ---------------------------------------------------------------------------
# Checks: each takes the plan text and returns a list of violations. The tests
# below apply them to the tracked plan; the mutation tests apply them to copies.
# ---------------------------------------------------------------------------

def check_plan_id_declaration(plan: str) -> list[str]:
    """EM-4 with the CL-E1-12 / CL-E1-14 rule: `plan_id:` exactly once, valid declaration."""
    count = plan.count("plan_id:")
    if count != 1:
        return [f"plan_id: occurs {count} times"]
    i = plan.index("plan_id:")
    if i > 0 and re.match(r"[A-Za-z0-9_-]", plan[i - 1]):
        return ["plan_id: is inside another word"]
    if not re.match(r"plan_id: E2-AP-v1(?![A-Za-z0-9_-])", plan[i:]):
        return ["plan_id: is not followed by E2-AP-v1"]
    return []


def check_no_undefined_number_consistency(plan: str) -> list[str]:
    """R-NC-1-2: the plan never says the number consistency rate is undefined."""
    return [w for w in ("數字一致率未定義", "未定義（Q-E2-NC）", "未定義") if w in plan]


TRIP_ID = re.compile(r"(?<![A-Za-z0-9])[Tt][0-9]{3}(?![0-9])")
COORDINATE = re.compile(r"[0-9]+\.[0-9]{4,}")
PRIVATE_MARKERS = ("data/", "data\\", "research-0", "derived-public", ".gpx", ".fit", "c:/",
                   "users", "appdata", "sk-ant-", ".env", "e1_freeze", "private")
DATE = re.compile(r"[0-9]{4}[-/.][0-9]{1,2}[-/.][0-9]{1,2}")
CLOCK = re.compile(r"(?<![0-9])[0-9]{1,2}:[0-9]{2}(?![0-9])")


def check_no_trip_id(plan: str) -> list[str]:
    return TRIP_ID.findall(plan)


def check_no_coordinates(plan: str) -> list[str]:
    found = COORDINATE.findall(plan)
    if "\N{DEGREE SIGN}" in plan:
        found.append("degree sign")
    return found


def check_no_private_names_or_paths(plan: str) -> list[str]:
    lowered = plan.lower()
    return [m for m in PRIVATE_MARKERS if m in lowered]


def check_only_written_date_and_no_times(plan: str) -> list[str]:
    found = [d for d in DATE.findall(plan) if d != WRITTEN_DATE]
    if DATE.findall(plan).count(WRITTEN_DATE) != 1:
        found.append("written date count")
    return found + CLOCK.findall(plan)


# Restricted terms (root CLAUDE.md wording rules; SPEC-E2 section 6.0 E-7) may
# appear only on lines that state the negation.
NEGATIONS = {
    "P90": ("不稱為",),
    "百分位": ("不稱為",),
    "警特報": ("不是官方警特報",),
    "Google": ("不宣稱", "不和"),
}


def check_restricted_terms_only_negated(plan: str) -> list[str]:
    bad = []
    for line in plan.split("\n"):
        for term, negations in NEGATIONS.items():
            if term in line and not any(n in line for n in negations):
                bad.append(f"{term}: {line[:40]}")
    return bad


def check_no_validated_or_local_only_claims(plan: str) -> list[str]:
    text = plan.replace("不宣稱已驗證", "")
    return [w for w in ("已驗證", "驗證過", "只留在", "不離開本機") if w in text]


# ---------------------------------------------------------------------------
# Scope: header and status of the open questions (SPEC-E2 section 6.1 scope)
# ---------------------------------------------------------------------------

def test_plan_is_strict_utf8_without_bom_and_ends_with_newline():
    raw = PLAN_PATH.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    raw.decode("utf-8")  # strict
    assert PLAN.endswith("\n")
    assert "\r" not in PLAN


def test_header_has_exactly_one_valid_plan_id_declaration():
    assert check_plan_id_declaration(PLAN) == []


def test_header_has_date_invariance_spec_outcome_contract_and_ticket():
    header = PLAN.split("## 0.")[0]
    assert f"寫定日期：{WRITTEN_DATE}" in header
    assert "正式執行開始之後不改" in header
    assert "SPEC-E2 v1" in header and "derivation-spec-e2.md" in header and "`a6af290`" in header
    assert "OC-1" in header and "outcome-contract.md" in header
    assert "Issue #47" in header
    for cl in ("CL-E2-2", "CL-E2-3", "CL-E2-5"):
        assert cl in header


@pytest.mark.parametrize("item", ["Q-E2-NC", "AQ-E2-1", "AQ-E2-2", "AQ-E2-3"])
def test_open_questions_have_a_status_row(item):
    section0 = _section(PLAN, "0.")
    row = re.search(r"^\| " + re.escape(item) + r" \| (.*) \|$", section0, re.M)
    assert row, item
    if item.startswith("AQ"):
        assert "待 acceptor" in row.group(1)


def test_q_e2_nc_is_ruled_by_cl_e2_2_with_record_path():
    """R-NC-1-2."""
    row = re.search(r"^\| Q-E2-NC \| (.*) \|$", PLAN, re.M).group(1)
    assert "已由 CL-E2-2 裁決" in row
    assert "decision-20261127-e2-number-consistency-qda.md" in row


def test_no_undefined_number_consistency_wording():
    """R-NC-1-2: 計畫中不出現「數字一致率未定義」."""
    assert check_no_undefined_number_consistency(PLAN) == []


# ---------------------------------------------------------------------------
# AC(1): AP2-1 to AP2-10 (AP2-4 per CL-E2-2)
# ---------------------------------------------------------------------------

AP2_HEADINGS = [f"AP2-{n} " for n in range(1, 11)]


def test_ap2_items_appear_once_each_in_spec_order():
    positions = []
    for heading in AP2_HEADINGS:
        found = [m.start() for m in re.finditer(r"^### " + re.escape(heading), PLAN, re.M)]
        assert len(found) == 1, heading
        positions.append(found[0])
    assert positions == sorted(positions)


AC1_CONDITIONS = [
    ("AP2-1", "**主要結果表**"),
    ("AP2-1", "**全部題目表**"),
    ("AP2-1", "**模擬預報題表**"),
    ("AP2-1", "N 等於 `N_weather_real`，每個指標的分母在這些題目上重新計數"),
    ("AP2-1", "H2 只以主要結果表判讀"),
    ("AP2-2", "Valid Plan Yield，另拆 `FEASIBLE`／`CONDITIONAL`"),
    ("AP2-2", "Correct Infeasibility／Refusal Rate"),
    ("AP2-2", "Over-refusal Rate"),
    ("AP2-2", "Oracle 違規率，分母為 0 時記為不適用"),
    ("AP2-2", "輸出狀態分布，另列 EA-2 的 `no_answer` 與其子類"),
    ("AP2-2", "UNKNOWN 處理正確率"),
    ("AP2-2", "數字一致率（v1：民用暮光終）"),
    ("AP2-2", "抵達終點時間誤差"),
    ("AP2-2", "分子與分母都以題數呈現"),
    ("AP2-2", "違規率一律和 Valid Plan Yield、Over-refusal Rate 一起呈現"),
    ("AP2-3", "資料缺失題＝`missing_items` 不是空集合的題目"),
    ("AP2-3", "（`dusk` → 1、`station_hours` → 2、`forecast` → 3）"),
    ("AP2-3", "`dusk` 另要求 `civil_dusk_at` 是 `null`"),
    ("AP2-3", "任何 `outcome` 都依同一條件判定"),
    ("AP2-5", "v1 沒有真實行程題，記為不適用"),
    ("AP2-6", "「額外的規則 3 FAIL」＝方案 A 是 FAIL、方案 B 不是 FAIL 的題數"),
    ("AP2-6", "方案 B 的預期狀態是 `FEASIBLE` 或 `CONDITIONAL`、方案 A 是 `INFEASIBLE` 的題數"),
    ("AP2-6", "兩個數都附分母，分真實預報與模擬預報兩列"),
    ("AP2-6", "揭露模擬預報那一列刻意設計成不同"),
    ("AP2-6", "不稱為 Over-refusal Rate"),
    ("AP2-6", "跨時段題未納入"),
    ("AP2-7", "任何指標的分母少於 5 題時標「證據有限」"),
    ("AP2-7", "A3 的 Valid Plan Yield 嚴格高於 A2 與 A1，**而且** A3 的違規率嚴格低於 A2 與 A1 →「支持 H2」"),
    ("AP2-7", "兩個條件之一不成立 →「不支持 H2」"),
    ("AP2-7", "H2 所用的任一指標標「證據有限」或為不適用 →「證據有限，不下結論」"),
    ("AP2-7", "比較以分數（分子／分母）精確比較"),
    ("AP2-7", "Over-refusal Rate「沒有明顯升高」只列題數，不作判定"),
    ("AP2-7", "不作統計顯著性的宣稱"),
    ("AP2-7", "數字一致率不是 H2 所用的指標（NC-6）"),
    ("AP2-8", "同一題的三組（A1 → A2 → A3）都跑完才進下一題；依 `run_order`"),
    ("AP2-8", "帳本的總額達授權上限的 80% 時提醒，下一次呼叫會超過上限時停止"),
    ("AP2-8", "那個上限沒有核准"),
    ("AP2-8", "三個 N 都只算三組都跑完的題目，並寫明原訂與實際完成的題數"),
    ("AP2-8", "完成不到 12 題時驗收標準 2 記為未達成，不事後降低標準（P-10）"),
    ("AP2-10", "在題庫凍結之前若必須修改，只能發布新版本並由 DA 以 decision record 寫明理由；正式執行開始之後不改"),
]


@pytest.mark.parametrize(("item", "condition"), AC1_CONDITIONS)
def test_ac1_conditions_are_in_their_ap2_item(item, condition):
    assert condition in _section(PLAN, item + " "), (item, condition)


@pytest.mark.parametrize("key", sorted(NC_SOURCE))
def test_ap2_4_nc_definitions_are_cl_e2_2_verbatim(key):
    """R-NC-1-1: NC-1 to NC-7 as in the CL-E2-2 record, section 3.2."""
    assert len(NC_SOURCE) == 7
    plan_rows = _table_rows(_section(PLAN, "AP2-4 "), "NC-")
    assert plan_rows.get(key) == NC_SOURCE[key]


def test_ap2_4_a3_is_not_applicable_per_cl_e2_3():
    ap2_4 = _section(PLAN, "AP2-4 ")
    assert "CL-E2-3" in ap2_4 and "`civil_dusk_at` 一律是 `null`" in ap2_4
    assert "記「不適用」" in ap2_4 and "不得把它寫成 0% 或 100%" in ap2_4


# ---------------------------------------------------------------------------
# AC(2): EA-2, OF-1 to OF-7, OR-3 (schemes A/B), OR-5 (rule 1 per CL-E2-4), OR-9
# ---------------------------------------------------------------------------

EA2_SUBCLASSES = ["model_refusal", "invalid_output", "truncated", "turn_limit", "clarification",
                  "output_validation_error", "evaluation_failure"]


@pytest.mark.parametrize("subclass", EA2_SUBCLASSES)
def test_ea2_classes_and_subclasses(subclass):
    ea2 = _section(PLAN, "2.")
    for cls in ("**`outcome = plan`（提出計畫）**", "**`refusal`（拒答）**", "**`no_answer`**"):
        assert cls in ea2
    assert f"`{subclass}`" in ea2


def test_ea2_no_answer_handling():
    ea2 = _section(PLAN, "2.")
    assert "不計入任何指標的分子，照常計入 N、N_F、N_I 的分母，在輸出狀態分布另列一欄" in ea2


@pytest.mark.parametrize("n", range(1, 8))
def test_of_fact_is_spec_or2_verbatim(n):
    or2 = _spec_cell("OR-2")
    source = re.search(r"\*\*OF-%d\*\* (.*?)(?=；\*\*OF-|。營業時間)" % n, or2).group(1)
    source = source.replace(*DESIGN_PREFIX)
    line = re.search(r"^- \*\*OF-%d\*\*：(.*)。$" % n, _section(PLAN, "OR-2 "), re.M)
    assert line, n
    assert line.group(1) == source


def test_or2_scope_notes():
    or2 = _section(PLAN, "OR-2 ")
    assert "報告寫明 Oracle 比規則 2 寬" in or2
    assert "`outcome` 是 `refusal` 或 `no_answer` 時不判定事實" in or2


def test_or3_schemes_a_and_b():
    or3 = _section(PLAN, "OR-3 ")
    assert "**方案 A**：單向是最後 20% 的累計距離（跨入的路段算在內），來回是折返點之後的全部路段。" in or3
    assert "**方案 B**：兩種行程都是最後 20%。" in or3
    assert "一個路段經過多個鄉鎮時取最高的 PoP；對不到鄉鎮不當成低降雨機率。" in or3
    assert "SPEC-RESOLUTION-001 §3.1" in or3 and "不匯入 `validator.rule3`" in or3


def test_or5_rule_1_follows_cl_e2_4():
    or5 = _section(PLAN, "OR-5 ")
    assert "**CL-E2-4**" in or5
    for token in (
        "`safe_duration_norest_s`、`typ_duration_norest_s`",
        "PASS ⇔ `earliest_departure + safe_duration_s + R` ≤ L",
        "FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > L",
        "UNKNOWN ⇔ `earliest_departure + safe_duration_s + R` ≤ `latest_arrival`",
        "FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > `latest_arrival`",
        "兩者都不成立的題目（結果取決於休息的安排）在凍結時拒絕",
        "R ＝ k ×`refuel_duration_min`",
        "`expected_rules[3]` 等於 OR-3（方案 A）",
        "`expected_rules[4]` 依 BK-5（沒有來源 UNKNOWN，封路或管制 FAIL）",
        "`missing_items` 與 BK-5 一致",
        "任何一項不符，凍結停止",
    ):
        assert token in or5, token
    # The superseded OR-5 wording for rule 1 is not carried over.
    assert "暮光終未知而時間沒有超過期限時是 UNKNOWN" not in or5


def test_or6_sensitivity_input():
    or6 = _section(PLAN, "OR-6 ")
    assert "由 Oracle 在題庫凍結時算出方案 A 與方案 B 的規則 3 結果與兩種預期狀態" in or6


def test_or9_is_spec_verbatim():
    source = re.sub(r"^\*\*限制的陳述\*\*：", "", _spec_cell("OR-9")).replace("（§6.3）", "（`DESIGN.md` §6.3）")
    assert source in _section(PLAN, "OR-9 ")


# ---------------------------------------------------------------------------
# AC(3): unverified items, number consistency scope, A2/A3 flow, D-A3-1, VP-D1
# ---------------------------------------------------------------------------

AC3_STATEMENTS = [
    "**跨預報時段的對齊沒有驗證**",
    "「去程有提醒而規則 3 為 PASS」沒有測到",
    "「單向行程的規則 3 FAIL」沒有測到",
    "**v1 沒有真實行程題**，抵達終點時間誤差記為不適用",
    # R-NC-1-3: the clarified AC(3) sentence.
    "**數字一致率依 CL-E2-2：只對照民用暮光終；說明文字中的數字、出發與抵達時間的數值不評估**",
]


@pytest.mark.parametrize("statement", AC3_STATEMENTS)
def test_ac3_statements_in_section_5(statement):
    assert statement in _section(PLAN, "5.")


def test_ac3_a2_a3_flow_difference_with_cr01_gr3_gr4():
    section6 = _section(PLAN, "6.")
    assert "不把兩組的差距全部歸因於 Validator" in section6
    assert "**CR-01 的三項**" in section6
    for n in ("1. 規劃之前先做路線解析", "2. 候選全數評估，不分批", "3. 說明以固定模板優先"):
        assert n in section6
    assert "**GR-3 任務說明的傳遞**" in section6 and "報告寫明 A3 的三個步驟都收到 TI" in section6
    assert "**GR-4 三組的做法**" in section6
    for group in ("- **A1**", "- **A2**", "- **A3**"):
        assert group in section6
    assert "不經 Algorithm 1 第 08 行的工具呼叫迴圈" in section6
    assert "**知識庫的狀態**" in section6


def test_ac3_d_a3_1_is_verbatim():
    """CL-E2-3 (5): the D-A3-1 text equals the obs-nc record and SPEC-E2 section 14."""
    assert re.search(r"揭露 D-A3-1：(「.*?」)", SPEC).group(1) == D_A3_1_SOURCE
    assert f"**D-A3-1**（CL-E2-3）：{D_A3_1_SOURCE}" in _section(PLAN, "5.")


def test_ac3_vp_d1_is_verbatim():
    """CL-E2-5 (3): the VP-D1 text equals the obs-nc record and SPEC-E2 section 14."""
    assert re.search(r"揭露 VP-D1：(「.*?」)", SPEC).group(1) == VP_D1_SOURCE
    assert f"**VP-D1**（CL-E2-5）：{VP_D1_SOURCE}" in _section(PLAN, "5.")
    assert "Valid Plan Yield 與 Oracle 違規率旁一律附揭露 VP-D1" in _section(PLAN, "AP2-2 ")


@pytest.mark.parametrize("key", sorted(NCD_SOURCE))
def test_ac3_nc_disclosures_are_cl_e2_2_verbatim(key):
    """R-NC-1-1: NC-D1 to NC-D6 as in the CL-E2-2 record, section 3.3, inside AP2-9."""
    assert len(NCD_SOURCE) == 6
    assert _table_rows(_section(PLAN, "AP2-9 "), "NC-D").get(key) == NCD_SOURCE[key]


# ---------------------------------------------------------------------------
# AC(4): the AP2-9 wording, all present inside AP2-9
# ---------------------------------------------------------------------------

AP2_9_WORDING = [
    "E2 凍結清單的 `manifest_id` 與 SHA-256、E1 凍結清單的 `manifest_id`",
    "不把差距全部歸因於 Validator",
    "模擬預報題標「Simulated Weather Scenario」",
    "封路是模擬事件，不寫成偵測到真實封路",
    "E2 只驗證一組凍結的路線",
    "跨預報時段的對齊沒有驗證（DD-E2-2）",
    "規則 3 是專題自訂的策略，降雨機率 ≥70% 不是官方警特報",
    "保守估計不稱為 P90 或任何百分位數",
    "Oracle 的獨立性依 OR-9 陳述",
    "NC-D1～NC-D6",
    "D-A3-1",
    "VP-D1",
    "以合成資料產生的輸出，標題都標「SYNTHETIC — not an E2 result」",
]


@pytest.mark.parametrize("wording", AP2_9_WORDING)
def test_ac4_ap2_9_wording(wording):
    assert wording in _section(PLAN, "AP2-9 ")


# ---------------------------------------------------------------------------
# AC(5): no trip_id, coordinates, private file names or paths
# ---------------------------------------------------------------------------

def test_ac5_no_trip_id_values():
    assert check_no_trip_id(PLAN) == []


def test_ac5_no_coordinates():
    assert check_no_coordinates(PLAN) == []


def test_ac5_no_private_file_names_or_paths():
    assert check_no_private_names_or_paths(PLAN) == []


def test_ac5_only_date_is_the_written_date_and_no_times():
    assert check_only_written_date_and_no_times(PLAN) == []


# ---------------------------------------------------------------------------
# Scope: section 4.4 freeze conditions (conditions and status only)
# ---------------------------------------------------------------------------

def test_freeze_conditions_g2_1_to_g2_18_match_spec_section_4_4():
    spec_rows = _g2_rows(_section(SPEC, "4.4 "))
    plan_rows = _g2_rows(_section(PLAN, "7."))
    assert list(spec_rows) == [f"G2-{n}" for n in range(1, 19)]
    assert list(plan_rows) == list(spec_rows)
    for key, spec_cells in spec_rows.items():
        plan_cells = plan_rows[key]
        assert len(plan_cells) == 3, key  # Required authority is not transcribed (D-47-2).
        assert plan_cells[0] == spec_cells[0], key  # condition
        assert plan_cells[1] == spec_cells[1].replace("**", ""), key  # synthetic only?
        status = spec_cells[2].replace("**", "")
        if key in G2_STATUS_SUBSTITUTIONS:
            old, new = G2_STATUS_SUBSTITUTIONS[key]
            if isinstance(old, re.Pattern):
                status, count = old.subn(new, status)
                assert count == 1, key
            else:
                assert old in status, key
                status = status.replace(old, new)
        assert plan_cells[2] == status, key


def test_freeze_conditions_carry_no_acceptor_decision():
    section7 = _section(PLAN, "7.")
    assert "不寫 acceptor 的決定" in section7
    assert "建 Issues 並實作" not in PLAN  # the acceptor's instruction (run record event 9)


# ---------------------------------------------------------------------------
# E-7 wording
# ---------------------------------------------------------------------------

def test_e7_restricted_terms_only_as_negations():
    assert check_restricted_terms_only_negated(PLAN) == []


def test_e7_no_validated_or_local_only_claims():
    assert check_no_validated_or_local_only_claims(PLAN) == []


def test_e7_heuristic_settings_are_marked_not_validated():
    section8 = _section(PLAN, "8.")
    assert "啟發式的設定都**沒有驗證**" in section8
    for setting in ("10 次模型呼叫（GR-1）", "BK-5 的路況設定", "60 秒（NC-D6）", "門檻 5（AP2-7）"):
        assert setting in section8


def test_e7_synthetic_numbers_are_not_e2_results():
    assert "合成資料的數字都不是 E2 的結果" in _section(PLAN, "8.")


# ---------------------------------------------------------------------------
# Mutation evidence: the checks catch planted violations (copies under tmp_path)
# ---------------------------------------------------------------------------

MUTATIONS = [
    ("second_plan_id", "plan_id: E2-AP-v2", check_plan_id_declaration),
    ("trip_id", "行程 T123", check_no_trip_id),
    ("coordinate", "座標 23.12345", check_no_coordinates),
    ("p90_claim", "ETA_safe 是 P90", check_restricted_terms_only_negated),
    ("undefined_nc", "數字一致率未定義", check_no_undefined_number_consistency),
    ("private_path", "見 data/private", check_no_private_names_or_paths),
    ("extra_date", "2026-12-01", check_only_written_date_and_no_times),
]


@pytest.mark.parametrize(("name", "line", "check"), MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_checks_catch_planted_violations(tmp_path, name, line, check):
    assert check(PLAN) == []
    mutated = tmp_path / "ANALYSIS_PLAN.md"
    mutated.write_text(PLAN + line + "\n", encoding="utf-8", newline="\n")
    assert check(_read(mutated)) != [], name
