"""E1-1 (Issue #17): the E1 Lite analysis plan `E1-AP-v1` is a transcription of SPEC-E1.

The plan (`experiments/e1_lite/ANALYSIS_PLAN.md`) must carry SPEC-E1 section 4.1
(AP-1 to AP-13), section 4.1.1 and section 4.2 (RE-1 to RE-9) without adding or
changing content. These tests compare the plan with the tracked SPEC-E1 record
(`docs/governance/records/decisions/derivation-spec-e1.md`) line by line, allowing
only the closed list of editorial substitutions in `EDITORIAL_SUBSTITUTIONS`.

The tests read only these two tracked documents. They read no data, no GPX and no
network; no number here is an E1 Lite result.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "experiments" / "e1_lite" / "ANALYSIS_PLAN.md"
SPEC_PATH = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-e1.md"

AP_IDS = [f"AP-{n}" for n in range(1, 14)]
RE_IDS = [f"RE-{n}" for n in range(1, 10)]

# The only edits allowed between SPEC-E1 and the plan (worklog issue-17, D-17-2).
# Each entry: item id -> (text in SPEC-E1, text in the plan).
EDITORIAL_SUBSTITUTIONS = {
    # Cross-reference: SPEC-E1's own section number becomes the plan's section.
    "AP-11": ("見第 4.2 節 RE-1～RE-9", "見本計畫第 3 節 RE-1～RE-9"),
    # AC(3): the plan lists no private file name or path.
    "RE-1": (
        "另加 `data/private/cr01/routing_c1_candidates.json` 的候選名稱",
        "另加 C1 的候選地標名稱（版控外的私有清單；它的位置見 SPEC-E1 RE-1）",
    ),
}


def _read(path: Path) -> str:
    # The working tree may be checked out with CRLF (core.autocrlf); compare text.
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


PLAN = _read(PLAN_PATH)
SPEC = _read(SPEC_PATH)


def _spec_rows() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """SPEC-E1 table rows: AP id -> (item, decision); RE id -> rule.

    Cells are split on " | ", because the AP-6 decision contains bare `|e|`.
    """
    ap: dict[str, tuple[str, str]] = {}
    re_: dict[str, str] = {}
    for line in SPEC.split("\n"):
        if line.startswith("| AP-"):
            cells = line[2:-2].split(" | ")
            assert len(cells) == 4, line[:20]
            assert cells[0] not in ap
            ap[cells[0]] = (cells[1], cells[2])
        elif line.startswith("| RE-"):
            cells = line[2:-2].split(" | ")
            assert len(cells) == 2, line[:20]
            assert cells[0] not in re_
            re_[cells[0]] = cells[1]
    return ap, re_


SPEC_AP, SPEC_RE = _spec_rows()


def _plan_items() -> list[tuple[str, str, str]]:
    """Plan sections `### <id> [title]` in file order: (id, title, body)."""
    items = []
    current = None
    body: list[str] = []
    for line in PLAN.split("\n"):
        heading = re.match(r"^(#{1,3}) (.*)$", line)
        if heading:
            if current is not None:
                items.append((*current, "\n".join(body).strip()))
                current = None
            m = re.match(r"^### ((?:AP|RE)-\d+)(?: (.+))?$", line)
            if m:
                current = (m.group(1), m.group(2) or "")
                body = []
            continue
        if current is not None:
            body.append(line)
    if current is not None:
        items.append((*current, "\n".join(body).strip()))
    return items


PLAN_ITEMS = _plan_items()
PLAN_BODY = {item_id: body for item_id, _, body in PLAN_ITEMS}
PLAN_TITLE = {item_id: title for item_id, title, _ in PLAN_ITEMS}


def _section(number: int) -> str:
    """Text of the plan's `## <number>.` section up to the next `## ` heading."""
    m = re.search(rf"^## {number}\. .*?$(.*?)(?=^## |\Z)", PLAN, re.S | re.M)
    assert m, number
    return m.group(1)


def _header() -> str:
    return PLAN.split("\n## ", 1)[0]


def _expected(item_id: str, spec_text: str) -> str:
    if item_id in EDITORIAL_SUBSTITUTIONS:
        old, new = EDITORIAL_SUBSTITUTIONS[item_id]
        return spec_text.replace(old, new)
    return spec_text


# --- the SPEC-E1 source itself ------------------------------------------------


def test_spec_e1_has_the_rows_this_plan_transcribes():
    assert list(SPEC_AP) == AP_IDS
    assert list(SPEC_RE) == RE_IDS


def test_editorial_substitutions_are_a_closed_list_that_really_applies():
    """Each substitution matches SPEC-E1 exactly once and its result is in the plan."""
    for item_id, (old, new) in EDITORIAL_SUBSTITUTIONS.items():
        source = SPEC_AP[item_id][1] if item_id.startswith("AP-") else SPEC_RE[item_id]
        assert source.count(old) == 1, item_id
        assert old not in PLAN, item_id
        assert PLAN_BODY[item_id].count(new) == 1, item_id
    assert set(EDITORIAL_SUBSTITUTIONS) == {"AP-11", "RE-1"}


# --- AC(1): every AP and RE item, verbatim -----------------------------------


def test_every_ap_and_re_item_appears_exactly_once_in_spec_order():
    assert [item_id for item_id, _, _ in PLAN_ITEMS] == AP_IDS + RE_IDS


@pytest.mark.parametrize("item_id", AP_IDS)
def test_ap_item_title_and_decision_are_spec_e1_verbatim(item_id):
    title, decision = SPEC_AP[item_id]
    assert PLAN_TITLE[item_id] == title
    assert PLAN_BODY[item_id] == _expected(item_id, decision)


@pytest.mark.parametrize("item_id", RE_IDS)
def test_re_rule_is_spec_e1_verbatim(item_id):
    assert PLAN_BODY[item_id] == _expected(item_id, SPEC_RE[item_id])


def test_section_4_1_1_is_transcribed_verbatim():
    lines = SPEC.split("\n")
    i = lines.index("#### 4.1.1 已寫定、原樣寫入計畫的項目")
    source = lines[i + 2]
    assert source.startswith("兩種時間的定義")
    assert _section(1).strip() == source


# AC(1) lists these values and conditions by name; each must sit in its own item.
AC1_VALUES = [
    ("RE-2", "300 m"),
    ("RE-2", "2 km"),
    ("RE-3", "15 km"),
    ("RE-4", "超過 30 個"),
    ("RE-5", "≥ 95%"),
    ("RE-5", "120 m"),
    ("RE-5", "100 m"),
    ("AP-8", "100 m"),
    ("AP-8", "50 m"),
    ("AP-8", "連續接近少於 3 點的片段不算"),
    ("AP-8", "≥ 50% 為熟悉"),
    ("AP-4", "`min_segments = 30`"),
    ("AP-4", "`method = median_unweighted`"),
    ("AP-9", "少於 3 趟時只列趟數"),
    ("AP-10", "趟數 ≥ 3 而且 M1 的 MAPE **嚴格小於** B0 的 MAPE 時記為「支持 H1」"),
    ("AP-10", "趟數 ≥ 3 而不成立時記為「不支持 H1」"),
    ("AP-10", "少於 3 趟時記為「趟數不足，不下結論」"),
    ("AP-7", "**依建構方式最多兩趟不成立，不是獨立的檢查**"),
]


@pytest.mark.parametrize(("item_id", "token"), AC1_VALUES)
def test_ac1_named_values_and_conditions_are_in_their_items(item_id, token):
    assert token in PLAN_BODY[item_id]


# --- the file header -----------------------------------------------------------


def test_header_has_plan_id_date_invariance_spec_and_outcome_contract():
    header = _header()
    assert "`plan_id: E1-AP-v1`" in header
    dates = re.findall(r"寫定日期：(\d{4}-\d{2}-\d{2})", header)
    assert len(dates) == 1
    assert "讀取任何保留行程之後不改" in header
    assert "SPEC-E1 v1" in header
    assert "`docs/governance/records/decisions/derivation-spec-e1.md`" in header
    assert "OC-1" in header
    assert "`docs/governance/records/outcome-contract.md`" in header


def test_aq_1_to_3_are_listed_as_pending_acceptor():
    rows = [line for line in _section(0).split("\n") if re.match(r"^\| AQ-\d ", line)]
    assert [row.split(" | ")[0] for row in rows] == ["| AQ-1", "| AQ-2", "| AQ-3"]
    for row in rows:
        cells = row[2:-2].split(" | ")
        assert len(cells) == 4
        assert cells[2] == "待 acceptor"


def test_post_freeze_steps_are_in_spec_e1_order_and_reserved_to_the_acceptor():
    section = _section(4)
    steps = re.findall(r"^\d+\. (.*)$", section, re.M)
    assert steps == [
        "正式的配速行程留一趟（E1 的 `pace-geometry`、`report --pace-only`）。",
        "保留行程的解封與 `holdout_eval.py` 的一次執行。",
        "路線引擎時間的取得（RE-4 的真實請求，SPEC-R1 NV-1）。",
        "最後的報告。",
        "`DESIGN.md` §11 的結果（G-DOC）。",
    ]
    assert "全部保留給 acceptor" in section
    assert "這些步驟都要求 RB-7 的授權或 OC-1 §4.2 的指示" in section
    # SPEC-E1 section 5 lists the same steps in the same order.
    spec_para = next(line for line in SPEC.split("\n") if line.startswith("凍結之後（M4"))
    positions = [spec_para.index(s.rstrip("。")) for s in steps]
    assert positions == sorted(positions)


# --- AC(2): the required statements -------------------------------------------


AC2_STATEMENTS = [
    ("AP-2", "不是門到門的總歷時"),
    ("AP-12", "保守估計不是 P90"),
    ("AP-7", "不稱為覆蓋率、P90 或任何百分位數"),
    ("AP-12", "路線引擎的時間不代表 Google Maps 或一般導航，也不是整趟的比較"),
    ("RE-8", "這一欄不是整趟的比較"),
    ("AP-10", "不是事前預測"),
    ("AP-10", "揭露保留行程在 M1 Spike 中的污染"),
]


@pytest.mark.parametrize(("item_id", "statement"), AC2_STATEMENTS)
def test_ac2_statements_in_their_items(item_id, statement):
    assert statement in PLAN_BODY[item_id]


def test_ac2_statements_in_the_limitations_section():
    limits = _section(5)
    for statement in [
        "不是門到門的總歷時",
        "不是 P90",
        "不和 Google Maps 比較",
        "也不是整趟的比較",
        "沒有驗證過",
        "已知的污染",
        "配速行程的數字不是事前預測",
    ]:
        assert statement in limits, statement
    assert "不和 Google Maps 比較" in _section(1)
    assert "已知的污染" in _section(1)


# --- AC(3): no private values --------------------------------------------------


def test_no_trip_id_values():
    # Contract 1: trip_id matches ^T\d{3}$.
    assert re.findall(r"(?<![A-Za-z0-9])T\d{3}(?![0-9])", PLAN) == []


def test_no_coordinates():
    assert "°" not in PLAN
    assert re.findall(r"\d+\.\d{3,}", PLAN) == []
    assert re.findall(r"-?\d{1,3}\.\d+\s*[,，]\s*-?\d{1,3}\.\d+", PLAN) == []
    assert re.findall(r"(?i)\b(lat|lon|lng)\b\s*[=:]", PLAN) == []


def test_the_only_date_is_the_written_date_and_there_are_no_times():
    iso = re.findall(r"\d{4}-\d{2}-\d{2}", PLAN)
    written = re.findall(r"寫定日期：(\d{4}-\d{2}-\d{2})", _header())
    assert iso == written
    assert len(iso) == 1
    assert re.findall(r"(?<![\w./])\d{1,2}/\d{1,2}(?![\w/])", PLAN) == []
    assert re.findall(r"\d{4}年|\d{1,2}月\d{1,2}日", PLAN) == []
    assert re.findall(r"\d{1,2}:\d{2}", PLAN) == []
    assert re.findall(r"T\d{2}:\d{2}|[+-]\d{2}:\d{2}", PLAN) == []


def test_no_private_file_names_or_paths():
    lowered = PLAN.lower()
    for fragment in ["data/", "data\\", "private/", "private\\", ".gpx", ".fit", ".env", "~/", "/users/", "/home/"]:
        assert fragment not in lowered, fragment
    assert re.findall(r"\b[A-Za-z]:[\\/]", PLAN) == []


# --- E-7: wording --------------------------------------------------------------


def _lines_with(pattern: str) -> list[str]:
    return [line for line in PLAN.split("\n") if re.search(pattern, line)]


NEGATION = re.compile(r"不|沒有|非|NOT")


def test_p90_percentile_and_coverage_are_only_mentioned_as_negations():
    lines = _lines_with(r"P90|百分位|分位數|覆蓋率")
    assert lines
    for line in lines:
        for m in re.finditer(r"P90|百分位|分位數|覆蓋率", line):
            assert NEGATION.search(line[max(0, m.start() - 20):m.start()]), line


def test_google_maps_and_navigation_are_only_mentioned_as_negations():
    lines = _lines_with(r"Google Maps|一般導航")
    assert lines
    for line in lines:
        assert NEGATION.search(line), line
    # Any "better than Google Maps" phrasing appears only inside the disclaimer.
    for m in re.finditer(r"比 Google Maps", PLAN):
        assert PLAN[max(0, m.start() - 10):m.start()].endswith("不宣稱個人配速"), m.start()


def test_no_claim_that_a_threshold_or_heuristic_is_validated():
    for line in _lines_with(r"已驗證|驗證過|validated|proven"):
        assert NEGATION.search(line), line
    assert not re.search(r"(?<!沒有)(?<!未)已驗證", PLAN)


def test_no_technical_check_number_is_written_as_an_e1_lite_result():
    # The plan carries no result numbers at all: no percentages other than the
    # thresholds, and no MAPE or error values.
    percents = set(re.findall(r"\d+(?:\.\d+)?%", PLAN))
    assert percents == {"95%", "50%"}
    assert "SYNTHETIC — not an E1 Lite result" in PLAN_BODY["AP-12"]
