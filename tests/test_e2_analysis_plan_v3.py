"""E2-10 (Issue #59): the E2 analysis plan `E2-AP-v3` is a transcription of SPEC-E2 v1.

The plan (`experiments/e2/ANALYSIS_PLAN_v3.md`) re-transcribes everything `E2-AP-v2` carries
(SPEC-E2 section 6.8: AP2-1 to AP2-10, DD-E2-1 to DD-E2-3, EA-2, OR-2, OR-3, OR-5, OR-6, OR-9,
CL-E2-2 to CL-E2-18, the acceptor's decisions D-6, D-7, D-9 and the two-stage freeze) against
SPEC-E2 at commit 22daf32, and adds the parts of CL-E2-19 to CL-E2-25 that affect the question
bank, the run, the answer classification and the report (SPEC-E2 section 6.9, CL-E2-25).

The plan writes every transcribed passage as `- **<label>**（<source>）：<text>` or as a
table row. These tests rebuild each expected passage from the tracked source, read with
`git show 22daf32:<path>` (not the working tree), and require the plan's text to be equal
to it, character for character (whole cells and whole items, not tokens; finding R1-47-02
of Issue #47). The closed list of edits in plan section 0 is checked the same way: a
transcription line with an unknown label, a missing label, a passage in the wrong section,
or a table row that is not a source row, is a violation.

Section 6.9 AC(3) and AC(4) add: the readings CL-E2-21, CL-E2-23 and CL-E2-24 follow EA-3
directly; no clause of the plan writes `not_in_gazetteer` or a `catalog_version` mismatch
that differs only in the route name as a stop; G2-1 reads E2-1 to E2-10; the second-stage
manifest points at `E2-AP-v3`.

The tests read only tracked documents and code (and, for the mutation tests, copies of
the plan written under pytest's tmp_path). They read no data, no GPX, no `.env` and no
network; no number here is an E2 result.
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts import freeze_manifest as fm

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
PLAN_PATH = E2_DIR / "ANALYSIS_PLAN_v3.md"
PLAN_V1_PATH = E2_DIR / "ANALYSIS_PLAN.md"
PLAN_V2_PATH = E2_DIR / "ANALYSIS_PLAN_v2.md"
E1_PLAN_PATH = ROOT / "experiments" / "e1_lite" / "ANALYSIS_PLAN.md"
E1_MANIFEST_PATH = ROOT / "experiments" / "freeze" / "FM-20261120-01.json"
E2_PROMPTS_PATH = E2_DIR / "prompts.py"
PLANNER_PROMPTS_PATH = ROOT / "src" / "moto_copilot" / "planner" / "llm" / "prompts.py"
DECISIONS = ROOT / "docs" / "governance" / "records" / "decisions"
SPEC_PATH = DECISIONS / "derivation-spec-e2.md"
AQ_PATH = DECISIONS / "decision-20261127-e2-aq-answers-qda.md"
ACC_PATH = DECISIONS / "decision-20261127-acceptor-authorizations.md"
NC_PATH = DECISIONS / "decision-20261127-e2-number-consistency-qda.md"
OBS_PATH = DECISIONS / "decision-20261127-e2-obs-nc-qda.md"
PLN_LIVE_PATH = DECISIONS / "decision-20261128-w-pln-live.md"

WRITTEN_DATE = "2026-11-28"
# The acceptor's decision date (D-1, D-6). It is not the written date of this version; it
# appears only inside the verbatim passages listed in DECISION_DATE_PASSAGES below.
DECISION_DATE = "2026-11-27"
# The commit of SPEC-E2 the plan cites: it adds CL-E2-25 and section 6.9 (Ticket E2-10), and
# it is the commit in the citation line of Issue #59. Every source is read at this commit.
SPEC_COMMIT = "22daf32"
# Rule T SHA-256 of `E2-AP-v1` (committed in 59c1eee; worklog issue-47 section 11) and of
# `E2-AP-v2` (committed in c077f79; worklog issue-54 section 13). Section 6.9 AC(5): both
# stay byte-identical (CL-E2-25 (1); AP2-10 does not allow rewriting a published version).
PLAN_V1_SHA256 = "aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a"
PLAN_V2_SHA256 = "14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302"
# Section 6.9 AC(5) and CL-E2-16 (2): the two prompt files are frozen at the first stage and do
# not change afterwards (the values quoted in SPEC-E2 section 14 and the Run 7 dispatch).
E2_PROMPTS_SHA256 = "d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c"
PLANNER_PROMPTS_SHA256 = "de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3"


def _read(path: Path) -> str:
    # The working tree may be checked out with CRLF (core.autocrlf); compare text.
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _at_commit(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    out = subprocess.run(["git", "show", f"{SPEC_COMMIT}:{rel}"], cwd=str(ROOT), capture_output=True, check=True)
    return out.stdout.decode("utf-8").replace("\r\n", "\n")


PLAN = _read(PLAN_PATH)
SPEC = _at_commit(SPEC_PATH)
AQ = _at_commit(AQ_PATH)
ACC = _at_commit(ACC_PATH)
NC = _at_commit(NC_PATH)
OBS = _at_commit(OBS_PATH)
PLN_LIVE = _at_commit(PLN_LIVE_PATH)
# DESIGN.md is maintained (W-DOC-FINAL will add status notes to section 6.3); the frozen plan
# transcribes it as it was at the cited SPEC-E2 commit (the practice of tests/test_e2_groups.py).
DESIGN = _at_commit(ROOT / "DESIGN.md")

# experiments/e2/manifest.py holds the EM-4 rule that the second-stage freeze applies to
# the plan file; it imports its sibling bank.py by name, as a script in experiments/e2/ would.
sys.path.insert(0, str(E2_DIR))
try:
    _SPEC = importlib.util.spec_from_file_location("e2_manifest_for_plan_v3", E2_DIR / "manifest.py")
    e2m = importlib.util.module_from_spec(_SPEC)
    sys.modules[_SPEC.name] = e2m
    _SPEC.loader.exec_module(e2m)
finally:
    sys.path.remove(str(E2_DIR))


# ---------------------------------------------------------------------------
# Source extraction (independent of the plan)
# ---------------------------------------------------------------------------

def _row(text: str, row_id: str) -> list[str]:
    rows = [line for line in text.split("\n") if line.startswith(f"| {row_id} | ")]
    assert len(rows) == 1, row_id
    return rows[0][2:-2].split(" | ")


def s5(row_id: str) -> str:
    """SPEC-E2 section 5: the 決定 cell of a two-column row."""
    cells = _row(SPEC, row_id)
    assert len(cells) == 2, row_id
    return cells[1]


def cl(cl_id: str) -> str:
    """SPEC-E2 section 14: the Clarification cell (the 對象 cell is not transcribed)."""
    cells = _row(SPEC, cl_id)
    assert len(cells) == 3, cl_id
    return cells[2]


# An item number opens after `。`, `」` or the bold title `** `: (1), (2), ... or (i), (ii), (iii).
_ITEM = re.compile(r"(?:(?<=。)|(?<=」)|(?<=\*\* ))\(([0-9]+|i{1,3})\) ")


def items(cl_id: str) -> dict[str, str]:
    text = cl(cl_id)
    marks = list(_ITEM.finditer(text))
    out = {}
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        assert mark.group(1) not in out, (cl_id, mark.group(1))
        out[mark.group(1)] = text[mark.start():end]
    return out


def _quoted(pattern: str, text: str) -> str:
    match = re.search(pattern, text)
    assert match, pattern
    return match.group(1)


def _design_item(prefix: str) -> str:
    lines = [line for line in DESIGN.split("\n") if line.startswith(prefix)]
    assert len(lines) == 1, prefix
    return lines[0]


D6 = _row(ACC, "D-6")[3]
D7 = _row(ACC, "D-7")[3]
D9 = _row(ACC, "D-9")[3]
RT_D1 = _quoted(r"AP2-9 增加揭露 RT-D1\*\*：(「.*?」)", AQ)
D_A3_1 = _quoted(r"\*\*D-A3-1 的內容\*\*：(「.*?」)", OBS)
VP_D1 = _quoted(r"揭露 \*\*VP-D1\*\*：(「.*?」)", OBS)
AQ3 = _quoted(r"\*\*AQ-E2-3 的原文\*\*：\n\n> (.*)", SPEC)
E7 = [line for line in SPEC.split("\n") if line.startswith("- E-7：")][0][len("- E-7："):]
BLOCKED_NOTE = re.search(r"\*\*BLOCKED 的項目.*?（EM-9）。", SPEC).group(0)

_aq2 = AQ[AQ.index("**(2) D-7：兩階段的凍結。**"):AQ.index("**(3) 第 4.4 節")]
AQ2_BULLETS = {}
for _line in _aq2.split("\n"):
    if _line.startswith("- "):
        _name = re.match(r"- \*\*([^（。*]+)", _line).group(1).rstrip("：")
        AQ2_BULLETS["CL-E2-15 (2) 的完整內容：" + _name] = _line[2:]
assert list(AQ2_BULLETS) == ["CL-E2-15 (2) 的完整內容：" + n for n in ("第一階段", "兩階段之間", "第二階段", "正式 E2")]

S51, S52, S54, S56, S14 = ("SPEC-E2 第 5.1 節", "SPEC-E2 第 5.2 節", "SPEC-E2 第 5.4 節",
                           "SPEC-E2 第 5.6 節", "SPEC-E2 第 14 節")
ACC_SRC = "`decision-20261127-acceptor-authorizations.md`"
DCR = "`DESIGN.md` §6.3「CR-01 造成的流程差異」"

# label -> (source text in the parentheses, expected passage, section where it must be)
EXPECTED: dict[str, tuple[str, str, str]] = {
    "D-6 的回答": (f"{ACC_SRC} 第 1 節", D6, "## 0."),
    "D-7 的回答": (f"{ACC_SRC} 第 1 節", D7, "## 0."),
    "D-9 的回答": (f"{ACC_SRC} 第 3 節", D9, "## 0."),
    "CL-E2-17 (4)": (S14, items("CL-E2-17")["4"], "## 0."),
    "DD-E2-1": (S51, s5("DD-E2-1"), "## 1."),
    "CL-E2-2 (8)": (S14, items("CL-E2-2")["8"], "## 1."),
    "DD-E2-2": (S51, s5("DD-E2-2"), "## 1."),
    "DD-E2-3": (S51, s5("DD-E2-3"), "## 1."),
    "CL-E2-15 (1)": (S14, items("CL-E2-15")["1"], "## 1."),
    "EA-1": (S52, s5("EA-1"), "## 2."),
    "EA-2": (S52, s5("EA-2"), "## 2."),
    "EA-3": (S52, s5("EA-3"), "## 2."),
    "CL-E2-21": (S14, cl("CL-E2-21"), "## 2."),
    "CL-E2-23": (S14, cl("CL-E2-23"), "## 2."),
    "CL-E2-24": (S14, cl("CL-E2-24"), "## 2."),
    "CL-E2-3": (S14, cl("CL-E2-3"), "## 2."),
    "CL-E2-11": (S14, cl("CL-E2-11"), "## 2."),
    "OR-2": (S54, s5("OR-2"), "### OR-2 "),
    "OR-3": (S54, s5("OR-3"), "### OR-3 "),
    "CL-E2-7": (S14, cl("CL-E2-7"), "### OR-3 "),
    "OR-4": (S54, s5("OR-4"), "### OR-4 "),
    "CL-E2-10 (i)": (S14, items("CL-E2-10")["i"], "### OR-4 "),
    "OR-5": (S54, s5("OR-5"), "### OR-5 "),
    "CL-E2-4": (S14, cl("CL-E2-4"), "### OR-5 "),
    "CL-E2-9": (S14, cl("CL-E2-9"), "### OR-5 "),
    "OR-6": (S54, s5("OR-6"), "### OR-6 "),
    "OR-9": (S54, s5("OR-9"), "### OR-9 "),
    **{f"AP2-{n}": (S56, s5(f"AP2-{n}"), f"### AP2-{n} ") for n in (1, 2, 3, 5, 6, 7, 8, 9, 10)},
    "CL-E2-5": (S14, cl("CL-E2-5"), "### AP2-2 "),
    "CL-E2-18": (S14, cl("CL-E2-18"), "### AP2-8 "),
    **{f"CL-E2-2 ({k})": (S14, items("CL-E2-2")[k], "### AP2-4 ") for k in "123456"},
    "CL-E2-10 (ii)": (S14, items("CL-E2-10")["ii"], "### AP2-6 "),
    "CL-E2-10 (iii)": (S14, items("CL-E2-10")["iii"], "### AP2-6 "),
    "CL-E2-14": (S14, cl("CL-E2-14"), "### AP2-6 "),
    "D-A3-1": ("`decision-20261127-e2-obs-nc-qda.md` 第 2 節；CL-E2-3 (4)", D_A3_1, "### AP2-9 "),
    "VP-D1": ("`decision-20261127-e2-obs-nc-qda.md` 第 4 節；CL-E2-5 (2)", VP_D1, "### AP2-9 "),
    "RT-D1": ("`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (1)；CL-E2-15 (1)", RT_D1, "### AP2-9 "),
    "CL-E2-15 (5)": (S14, items("CL-E2-15")["5"], "### AP2-10 "),
    "CL-E2-15 (6)": (S14, items("CL-E2-15")["6"], "### AP2-10 "),
    **{f"CL-E2-25 ({k})": (S14, items("CL-E2-25")[k], "### AP2-10 ") for k in "2356"},
    "CL-E2-6": (S14, cl("CL-E2-6"), "## 5."),
    "CL-E2-8": (S14, cl("CL-E2-8"), "## 5."),
    "CL-E2-12": (S14, cl("CL-E2-12"), "## 5."),
    "CL-E2-13": (S14, cl("CL-E2-13"), "## 5."),
    "CL-E2-22": (S14, cl("CL-E2-22"), "## 5."),
    "Pilot": ("`DESIGN.md` §6.3「時程、Pilot 與預算」",
              _design_item("- Pilot 使用 3 題獨立的開發測試案例")[2:], "## 5."),
    "GR-2": (S52, s5("GR-2"), "## 6."),
    "GR-3": (S52, s5("GR-3"), "## 6."),
    "CL-E2-19": (S14, cl("CL-E2-19"), "## 6."),
    "GR-4": (S52, s5("GR-4"), "## 6."),
    "CL-E2-20": (S14, cl("CL-E2-20"), "## 6."),
    "CR-01 第 1 項": (DCR, _design_item("- 規劃之前先做路線解析。")[2:], "## 6."),
    "CR-01 第 2 項": (DCR, _design_item("- 候選全數評估，不分批。")[2:], "## 6."),
    "CR-01 第 3 項": (DCR, _design_item("- 說明以固定模板優先。")[2:], "## 6."),
    "CR-01 之後": (DCR, _design_item("A2 與 A3 仍共用相同的"), "## 6."),
    "CL-E2-15 (2)": (S14, items("CL-E2-15")["2"], "## 7."),
    "CL-E2-15 (3)": (S14, items("CL-E2-15")["3"], "## 7."),
    **{name: ("`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (2)", text, "## 7.")
       for name, text in AQ2_BULLETS.items()},
    **{f"CL-E2-16 ({k})": (S14, items("CL-E2-16")[k], "## 7.") for k in "123456"},
    **{f"CL-E2-17 ({k})": (S14, items("CL-E2-17")[k], "## 7.") for k in "1235"},
    "CL-E2-25 (4)": (S14, items("CL-E2-25")["4"], "## 7."),
    "第 4.4 節的前言": ("SPEC-E2 第 4.4 節", BLOCKED_NOTE, "## 7."),
    "E-7": ("SPEC-E2 第 6.0 節", E7, "## 8."),
}

# Passages the plan's closed edit list (section 0, item 4) does not transcribe.
NOT_TRANSCRIBED = {
    "AP2-4 原文": s5("AP2-4"),
    "CL-E2-2 (7)": items("CL-E2-2")["7"],
    "CL-E2-15 (4)": items("CL-E2-15")["4"],
    "AQ-E2-3 的第 10 節原文": AQ3,  # CL-E2-17 (4) replaces it
    # It holds the `plan_id` mark; EM-4 allows exactly one in the plan (D-59-2).
    "CL-E2-25 (1)": items("CL-E2-25")["1"],
}


def _table_rows(text: str, prefix: str) -> list[str]:
    return [line for line in text.split("\n") if re.match(r"^\| " + prefix, line)]


_s44 = SPEC[SPEC.index("### 4.4 "):SPEC.index("## 5. ")]
G2_ROWS = []
for _line in _s44.split("\n"):
    _m = re.match(r"^\| (G2-[0-9]+) \| (.*) \|$", _line)
    if _m:
        _cells = _m.group(2).split(" | ")
        G2_ROWS.append(f"| {_m.group(1)} | {_cells[0]} | {_cells[1]} |")
assert len(G2_ROWS) == 18
REREAD_ROWS = _table_rows(AQ[AQ.index("**(3) 第 4.4 節的凍結條件"):AQ.index("**(4)")], "G2-")
NC_ROWS = _table_rows(NC, "NC-[1-7] ")
NCD_ROWS = _table_rows(NC, "NC-D[1-6] ")
KB_HEADER = "| E2 需要的東西 | 現況 | 依據 | 對本 Spec 的意義 |"
assert KB_HEADER in SPEC
KB_ROW = _table_rows(SPEC, "知識庫 ")[0]
NCD_HEADER = "| ID | 文字的內容（可以調整排版，不得增刪意思） |"
assert NCD_HEADER in NC
assert len(NC_ROWS) == 7 and len(NCD_ROWS) == 6 and len(REREAD_ROWS) == 8
G2_1_REREAD_ROW = [r for r in REREAD_ROWS if r.startswith("| G2-1 | ")][0]
G2_5_14_REREAD_ROW = [r for r in REREAD_ROWS if r.startswith("| G2-5～G2-14 | ")][0]

# table row -> section where it must be
EXPECTED_ROWS: dict[str, str] = {
    **{r: "### AP2-4 " for r in NC_ROWS},
    **{r: "### AP2-9 " for r in NCD_ROWS},
    KB_ROW: "## 6.",
    **{r: "## 7." for r in G2_ROWS},
    **{r: "## 7." for r in REREAD_ROWS},
}
TABLE_HEADERS = {"| ID | 定義 |", NCD_HEADER, KB_HEADER, "| # | 條件 | 本 Spec 能否以合成資料完成 |",
                 "| # | 改讀 |", "| # | 事項 | 現況 | 依據 |"}
STATUS_IDS = ("AQ-E2-1", "AQ-E2-2", "AQ-E2-3", "AQ-E2-4", "Q-E2-NC")

# The decision date may appear only inside these verbatim passages (D-59-4).
DECISION_DATE_PASSAGES = (EXPECTED["CL-E2-15 (1)"][1], RT_D1, EXPECTED["CL-E2-18"][1], G2_5_14_REREAD_ROW)


# ---------------------------------------------------------------------------
# Plan parsing and checks. Each check takes the plan text and returns violations;
# the tests apply them to the tracked plan, the mutation tests to copies.
# ---------------------------------------------------------------------------

_TRANSCRIPTION = re.compile(r"^- \*\*(?P<label>[^*]+)\*\*（(?P<source>[^）]*)）：(?P<text>.*)$")


def _lines_with_sections(plan: str):
    h2 = h3 = ""
    for line in plan.split("\n"):
        if line.startswith("## "):
            h2, h3 = line, ""
        elif line.startswith("### "):
            h3 = line
        yield line, h2, h3


def _in_section(where: str, h2: str, h3: str) -> bool:
    return (h3 + " ").startswith(where) if where.startswith("### ") else h2.startswith(where)


def transcriptions(plan: str) -> list[tuple[str, str, str, str, str]]:
    out = []
    for line, h2, h3 in _lines_with_sections(plan):
        match = _TRANSCRIPTION.match(line)
        if match:
            out.append((match["label"], match["source"], match["text"], h2, h3))
    return out


def check_transcriptions(plan: str) -> list[str]:
    """Every transcription line has a known label, appears once, has the source and the
    text of the source passage exactly, and sits in its section; no label is missing."""
    bad = []
    seen: dict[str, int] = {}
    for label, source, text, h2, h3 in transcriptions(plan):
        seen[label] = seen.get(label, 0) + 1
        if label not in EXPECTED:
            bad.append(f"unlisted transcription: {label}")
            continue
        want_source, want_text, where = EXPECTED[label]
        if source != want_source:
            bad.append(f"source differs: {label}")
        if text != want_text:
            bad.append(f"text differs from the source: {label}")
        if not _in_section(where, h2, h3):
            bad.append(f"wrong section: {label}")
    bad += [f"missing: {label}" for label in EXPECTED if label not in seen]
    bad += [f"more than once: {label}" for label, n in seen.items() if n > 1]
    return bad


def check_tables(plan: str) -> list[str]:
    """Every table row is a header, a separator, a status row in section 0 or a source row
    (whole row, character for character) in its section; no source row is missing."""
    bad = []
    seen: dict[str, int] = {}
    for line, h2, h3 in _lines_with_sections(plan):
        if not line.startswith("|"):
            continue
        if line in TABLE_HEADERS or re.fullmatch(r"\|( --- \|)+", line):
            continue
        if h2.startswith("## 0.") and any(line.startswith(f"| {i} | ") for i in STATUS_IDS):
            continue
        seen[line] = seen.get(line, 0) + 1
        if line not in EXPECTED_ROWS:
            bad.append(f"row not in the source: {line[:40]}")
        elif not _in_section(EXPECTED_ROWS[line], h2, h3):
            bad.append(f"row in the wrong section: {line[:40]}")
    bad += [f"row missing: {r[:40]}" for r in EXPECTED_ROWS if r not in seen]
    bad += [f"row more than once: {r[:40]}" for r, n in seen.items() if n > 1]
    return bad


def check_not_transcribed(plan: str) -> list[str]:
    return [name for name, text in NOT_TRANSCRIBED.items() if text in plan]


def check_plan_id_declaration(plan: str) -> list[str]:
    """EM-4 (CL-E1-12, CL-E1-14): the rule `experiments/e2/manifest.py` applies."""
    declared = e2m.declared_plan_id(plan.encode("utf-8"))
    return [] if declared == "E2-AP-v3" else [f"declared plan id is {declared!r}"]


def check_no_undefined_number_consistency(plan: str) -> list[str]:
    """CL-E2-2 (7), R-NC-1-2: the plan never says the number consistency rate is undefined."""
    return [w for w in ("數字一致率未定義", "未定義（Q-E2-NC）", "未定義") if w in plan]


# --- Section 6.9 AC(3), AC(4): the readings of EA-3 and the stop wording -----------------

def check_ea3_readings_follow(plan: str) -> list[str]:
    """CL-E2-25 / section 6.9: the EA-3 line is followed directly (the next three lines) by
    CL-E2-21, CL-E2-23 and CL-E2-24, in this order."""
    lines = plan.split("\n")
    at = [i for i, line in enumerate(lines) if line.startswith("- **EA-3**（")]
    if len(at) != 1:
        return ["EA-3 is not transcribed exactly once"]
    following = [(_TRANSCRIPTION.match(line) or {"label": None})["label"] for line in lines[at[0] + 1: at[0] + 4]]
    return [] if following == ["CL-E2-21", "CL-E2-23", "CL-E2-24"] else [f"after EA-3: {following}"]


# A stop: the run or the freeze stops (`不停止` is the negation and is not a stop).
STOP = re.compile(r"(?<!不)(?:停止|停住|中止|終止|中斷|不再執行|拒絕執行)")
GAZETTEER = re.compile(r"not_in_gazetteer|詞彙表以外|詞彙檔以外|不在詞彙")
NAME_ONLY = re.compile(r"route_name_differs|名稱不同|只有名稱|只有路線名稱|路線名稱不同|名稱以外")
ROUTE_SUBJECT = re.compile(r"路線錯誤|route_error|catalog_version|RN-5|not_in_gazetteer|名稱|詞彙")
QUANTIFIER = re.compile(r"所有|一律|全部|都停止|每一|每個|凡")

# Every clause of the plan that states a stop about route errors, route names or the
# catalog version, with what it is about. EA-3 is the general rule that CL-E2-21, CL-E2-23 and
# CL-E2-24 read directly after it; the others are the cases those readings still stop.
ROUTE_STOP_CLAUSES = {
    "路線錯誤、表單被擋下、`catalog_version` 不符（RN-5）是凍結的缺陷，Runner 停止（RN-6），不記為任何一組的結果":
        ("EA-3", "the general rule, read by CL-E2-21, CL-E2-23, CL-E2-24 on the next lines"),
    "不等於、或讀不到 A3 的路線名稱時，照舊以凍結的缺陷停止":
        ("CL-E2-23", "the rebuilt catalog_version differs (content differs) or the name cannot be read"),
    "名稱讀不到時停止": ("CL-E2-23", "the route name cannot be read"),
    "其他代碼的 `route_error`（resolver 的路線錯誤、快照缺漏等）仍是凍結的缺陷，依 EA-3、RN-6 停止":
        ("CL-E2-24", "route errors with a code other than not_in_gazetteer"),
    "(ii) 其他路線錯誤仍停止": ("CL-E2-24", "AC (ii) of E2-9: route errors other than not_in_gazetteer"),
}


def _clauses(plan: str):
    for line in plan.split("\n"):
        for clause in re.split(r"[。；]", line):
            clause = clause.strip()
            if clause:
                yield clause


def check_stop_wording(plan: str) -> list[str]:
    """Section 6.9 AC(4): no clause writes `not_in_gazetteer` (or a name outside the
    vocabulary) or a `catalog_version` mismatch that differs only in the route name as a stop."""
    return [c[:60] for c in _clauses(plan) if (GAZETTEER.search(c) or NAME_ONLY.search(c)) and STOP.search(c)]


def check_route_stop_clauses(plan: str) -> list[str]:
    """Section 6.9 AC(3): the clauses that state a stop about route errors, route names or the
    catalog version are exactly the closed list above, each once, none with a quantifier
    ("所有", "一律", ...) that would make every route error or every mismatch a stop."""
    bad = []
    seen: dict[str, int] = {}
    for clause in _clauses(plan):
        if STOP.search(clause) and ROUTE_SUBJECT.search(clause):
            seen[clause] = seen.get(clause, 0) + 1
            if clause not in ROUTE_STOP_CLAUSES:
                bad.append(f"unlisted route stop: {clause[:60]}")
            if QUANTIFIER.search(clause):
                bad.append(f"quantified route stop: {clause[:60]}")
    bad += [f"missing: {c[:40]}" for c in ROUTE_STOP_CLAUSES if c not in seen]
    bad += [f"more than once: {c[:40]}" for c, n in seen.items() if n > 1]
    return bad


def check_g2_1_reading(plan: str) -> list[str]:
    """Section 6.9 AC(3): G2-1 reads E2-1 to E2-10. The re-reading table keeps its source row
    (E2-1 to E2-8); CL-E2-25 (4) is the first transcription after the table, and the older
    range appears only in that row and in the two sentences of the plan that point to (4)."""
    bad = []
    lines = plan.split("\n")
    if G2_1_REREAD_ROW not in lines:
        return ["G2-1 re-reading row missing"]
    after = lines[lines.index(G2_1_REREAD_ROW):]
    first = next((m["label"] for m in map(_TRANSCRIPTION.match, after) if m), None)
    if first != "CL-E2-25 (4)":
        bad.append(f"first transcription after the re-reading table is {first}")
    g21 = [t for t in transcriptions(plan) if t[0] == "CL-E2-25 (4)"]
    if len(g21) != 1 or "E2-1～E2-10 結案" not in g21[0][2].replace("**", ""):
        bad.append("CL-E2-25 (4) does not read E2-1 to E2-10")
    old = [line for line in lines if "E2-1～E2-8" in line]
    pointers = [line for line in old if line != G2_1_REREAD_ROW]
    if len(pointers) != 2 or not all("CL-E2-25 (4)" in line for line in pointers):
        bad.append(f"E2-1～E2-8 appears outside the re-reading row and its two pointers: {len(pointers)}")
    return bad


TRIP_ID = re.compile(r"(?<![A-Za-z0-9])[Tt][0-9]{3}(?![0-9])")
COORDINATE = re.compile(r"[0-9]+\.[0-9]{4,}")
PRIVATE_MARKERS = ("data/", "data\\", "research-0", "derived-public", ".gpx", ".fit", "c:/",
                   "users", "appdata", "sk-ant-", ".env", "e1_freeze", "private")
FULL_DATE = re.compile(r"[0-9]{4}[-/.][0-9]{1,2}[-/.][0-9]{1,2}")
MONTH_DAY = re.compile(r"(?<![0-9/])[0-9]{1,2}/[0-9]{1,2}(?![0-9/])")
# Decided freeze and execution dates (D-7, D-9, CL-E2-15 (2), CL-E2-16): 12/5 (first stage),
# 12/9 (second stage), 12/10 to 12/12 (formal E2) and 12/8 (the P-10 date that D-7 replaced).
DECIDED_DATES = {"12/5", "12/9", "12/10", "12/12", "12/8"}
# `+08:00` is the time zone of EA-1, not a time of day.
CLOCK = re.compile(r"(?<![0-9+])[0-9]{1,2}:[0-9]{2}(?![0-9])")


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


def check_dates_and_times(plan: str) -> list[str]:
    """Section 6.8 AC(7): the only dates are the written date and the decided freeze and
    execution dates; the acceptor's decision date appears only inside the verbatim passages
    that must carry it (RT-D1 in CL-E2-15 (1) and AP2-9, CL-E2-18 (1), the G2-5 to G2-14
    re-reading row); no time of day."""
    text = plan
    for passage in DECISION_DATE_PASSAGES:
        text = text.replace(passage, "")
    found = [d for d in FULL_DATE.findall(text) if d != WRITTEN_DATE]
    found += [d for d in MONTH_DAY.findall(plan) if d not in DECIDED_DATES]
    return found + CLOCK.findall(plan)


# Restricted terms (root CLAUDE.md wording rules; SPEC-E2 section 6.0 E-7) may appear only
# inside these whole negating phrases; any other occurrence, on the same line or not, fails.
# "警特報屬 Should" (CL-E2-19 (2), the TI leaves out the advisories) says the official warnings
# are a Should item; it is not a claim that the 70% rule is one (D-59-5).
ALLOWED_PHRASES = {
    "P90": ("保守估計不稱為 P90 或任何百分位數", "不把保守估計稱為 P90 或任何百分位數"),
    "百分位": ("保守估計不稱為 P90 或任何百分位數", "不把保守估計稱為 P90 或任何百分位數"),
    "警特報": ("降雨機率 ≥70% 不是官方警特報", "不把降雨機率 ≥70% 寫成官方警特報",
              "取不到預報時的 UNKNOWN、警特報屬 Should"),
    "Google": ("不宣稱個人配速比 Google Maps 或一般導航準",),
    "已驗證": ("不把任何啟發式門檻（含 GR-1 的 10 次、BK-5 的路況設定）描述為已驗證",),
    "驗證過": (),
    "只留在": ("隱私的說明不宣稱檔案只留在使用者的電腦上",),
    "不離開本機": (),
}


def check_restricted_terms(plan: str) -> list[str]:
    bad = []
    for term, phrases in ALLOWED_PHRASES.items():
        text = plan
        for phrase in phrases:
            text = text.replace(phrase, "")
        if term in text:
            bad.append(term)
    return bad


# ---------------------------------------------------------------------------
# Scope: header, status of the open questions, closed edit list
# ---------------------------------------------------------------------------

def _section(heading: str, plan: str = PLAN) -> str:
    """The text of the `##`/`###` section whose heading starts with `heading`."""
    match = re.search(r"^#{2,3} " + re.escape(heading) + r".*$", plan, re.M)
    assert match, heading
    rest = plan[match.end():]
    level = match.group(0).split(" ")[0]
    nxt = re.search(r"^#{2," + str(len(level)) + r"} ", rest, re.M)
    return plan[match.start(): match.end() + (nxt.start() if nxt else len(rest))]


def test_plan_is_strict_utf8_without_bom_and_ends_with_newline():
    raw = PLAN_PATH.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    raw.decode("utf-8")  # strict
    assert PLAN.endswith("\n") and not PLAN.endswith("\n\n")
    assert "\r" not in PLAN


def test_header_has_exactly_one_valid_plan_id_declaration():
    assert PLAN.count("plan_id:") == 1
    assert PLAN.split("\n")[2] == "- `plan_id: E2-AP-v3`"
    assert check_plan_id_declaration(PLAN) == []
    # EM-4 and CL-E2-25 (3): the second-stage manifest may record this path for `E2-AP-v3`.
    assert "experiments/e2/ANALYSIS_PLAN_v3.md" in e2m.plan_paths("E2-AP-v3")


def test_header_has_date_invariance_spec_commit_records_outcome_contract_and_ticket():
    header = PLAN.split("## 0.")[0]
    assert f"- 寫定日期：{WRITTEN_DATE}（本檔加入 commit 的日期；AP2-10）" in header
    assert "**正式執行開始之後不改。**" in header
    assert f"SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit `{SPEC_COMMIT}`）" in header
    assert "第 14 節（clarifications CL-E2-2～CL-E2-25）" in header
    assert "第 6.8 節（Ticket E2-8）、第 6.9 節（Ticket E2-10）" in header
    assert "- 本版本的依據：CL-E2-25（SPEC-E2 第 14 節）。" in header
    assert "`docs/governance/records/audit/spec-SPEC-E2-c1-r1.md` 的 finding SIA-E2-01" in header
    assert "`docs/governance/records/decisions/decision-20261127-e2-aq-answers-qda.md`" in header
    assert "`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`" in header
    assert "`docs/governance/records/decisions/decision-20261128-w-pln-live.md` 第 12 節" in header
    assert "OC-1（`docs/governance/records/outcome-contract.md`）" in header
    assert "E2-10（GitHub Issue #59）" in header


def test_header_states_the_relation_to_e2_ap_v2():
    """Section 6.9 scope: this file replaces `E2-AP-v2` as the plan frozen at the first stage;
    v1 and v2 stay (CL-E2-25 (1), (2))."""
    header = PLAN.split("## 0.")[0]
    assert ("- 與 `E2-AP-v2` 的關係：本檔是 AP2-10 所說的新版本，新檔 `experiments/e2/ANALYSIS_PLAN_v3.md`"
            "（CL-E2-25 (1)）；本檔取代 `E2-AP-v2` 成為第一階段凍結的計畫（CL-E2-25 (2)，本檔第 4 節 AP2-10）。"
            "`experiments/e2/ANALYSIS_PLAN_v2.md`（`E2-AP-v2`）與 `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`）"
            "保留、位元不變，不因本檔改變。") in header
    # The header restates what the untranscribed CL-E2-25 (1) says (D-59-2).
    one = items("CL-E2-25")["1"]
    for fact in ("以**新版本**修正，不修改 `E2-AP-v2`", "新檔 `experiments/e2/ANALYSIS_PLAN_v3.md`",
                 "`ANALYSIS_PLAN.md`（v1）與 `ANALYSIS_PLAN_v2.md`（v2）保留、位元不變"):
        assert fact in one, fact


def test_spec_cited_is_the_one_with_cl_e2_25_and_the_e2_10_ticket_section():
    """The plan cites SPEC-E2 at commit 22daf32, which adds CL-E2-25 and section 6.9; every
    passage is compared with SPEC-E2 as committed there (git show), not with the working tree.
    CL-E2-24 rests on the observation in section 12 of the W-PLN-LIVE decision record."""
    assert "### 6.9 E2-10 分析計畫 `E2-AP-v3`（追加於第 14 節）" in SPEC
    for n in range(19, 26):
        assert f"| CL-E2-{n} | " in SPEC, n
    assert "decision-20261128-w-pln-live.md` 第 12 節" in SPEC
    assert "## 12. " in PLN_LIVE


STATUS = {
    "AQ-E2-1": ("**已決定：(A)**", "D-6"),
    "AQ-E2-2": ("**已決定：(B)**", "D-7"),
    "AQ-E2-3": ("**待 acceptor**，只在知識庫於第二階段之前沒有完成時才需要回答（CL-E2-17 (3)）", "CL-E2-17 (2)～(4)"),
    "AQ-E2-4": ("**已決定：包含**", "D-9"),
    "Q-E2-NC": ("**已裁決：CL-E2-2**", "decision-20261127-e2-number-consistency-qda.md"),
}


@pytest.mark.parametrize("item", STATUS)
def test_open_questions_have_the_section_6_8_status(item):
    row = re.search(r"^\| " + re.escape(item) + r" \| (.*) \|$", _section("0."), re.M)
    assert row, item
    status, basis = STATUS[item]
    assert status in row.group(1) and basis in row.group(1)


def test_closed_edit_list_is_stated():
    section0 = _section("0.")
    assert "**轉寫時只作下列處理（封閉清單）：**" in section0
    for heading in ("1. **標記與位置**", "2. **只取一項**", "3. **表格的欄**", "4. **不轉寫的原文**",
                    "5. **本檔自己的文字**"):
        assert heading in section0
    assert "6. " not in section0.split("**讀法。**")[0].split("**轉寫時只作下列處理（封閉清單）：**")[1]
    assert "只取一項的是 CL-E2-2、CL-E2-10、CL-E2-15、CL-E2-16、CL-E2-17、CL-E2-25；其他 clarification 都轉寫全文" in section0
    assert "CL-E2-25 第 (1) 項（它含 `plan_id` 的宣告標記，而 EM-4 要求計畫中恰有一個" in section0


def test_every_transcription_is_verbatim_known_and_in_its_section():
    assert check_transcriptions(PLAN) == []


@pytest.mark.parametrize("label", sorted(EXPECTED))
def test_transcription_equals_its_source(label):
    found = [t for t in transcriptions(PLAN) if t[0] == label]
    assert len(found) == 1, label
    assert found[0][2] == EXPECTED[label][1], label


def test_every_table_row_is_a_source_row_in_its_section():
    assert check_tables(PLAN) == []


def test_passages_the_edit_list_excludes_are_not_transcribed():
    assert check_not_transcribed(PLAN) == []


def test_split_clarifications_are_only_the_six_declared():
    split = {re.match(r"(CL-E2-[0-9]+) \(", label).group(1) for label in EXPECTED
             if re.match(r"CL-E2-[0-9]+ \(", label)}
    assert split == {"CL-E2-2", "CL-E2-10", "CL-E2-15", "CL-E2-16", "CL-E2-17", "CL-E2-25"}


def test_every_clarification_cl_e2_2_to_cl_e2_25_is_transcribed():
    """Section 6.8 scope (CL-E2-2 to CL-E2-18, through section 6.9 AC(1)) and section 6.9 scope
    (CL-E2-19 to CL-E2-25); each appears whole or by its items."""
    for n in range(2, 26):
        cid = f"CL-E2-{n}"
        assert any(label == cid or label.startswith(cid + " (") for label in EXPECTED), cid
        assert any(label == cid or label.startswith(cid + " (") for label, *_ in transcriptions(PLAN)), cid


def test_v2_transcriptions_are_all_carried_into_v3():
    """Section 6.9 scope: v3 re-transcribes all of `E2-AP-v2`. Every transcription label and
    table row of the tracked v2 plan is also in v3; the passages of v2 still equal SPEC-E2
    at 22daf32 (its later sections only append)."""
    v2 = _read(PLAN_V2_PATH)
    v2_labels = {t[0] for t in transcriptions(v2)}
    assert v2_labels <= {t[0] for t in transcriptions(PLAN)}
    for label, _source, text, _h2, _h3 in transcriptions(v2):
        assert EXPECTED[label][1] == text, label
    v3_lines = set(PLAN.split("\n"))
    for line in v2.split("\n"):
        if line.startswith("| ") and line not in TABLE_HEADERS and not re.fullmatch(r"\|( --- \|)+", line):
            assert line in v3_lines, line[:40]


# ---------------------------------------------------------------------------
# Section 6.8 AC(1): AP2-1 to AP2-10; AP2-4 per CL-E2-2; AP2-6 per CL-E2-10 (ii) and CL-E2-14
# ---------------------------------------------------------------------------

def test_ap2_items_appear_once_each_in_spec_order():
    positions = []
    for n in range(1, 11):
        found = [m.start() for m in re.finditer(rf"^### AP2-{n} ", PLAN, re.M)]
        assert len(found) == 1, n
        positions.append(found[0])
    assert positions == sorted(positions)


AC1_CONDITIONS = [
    ("AP2-1", "**主要結果表**（`N_weather_real` 的題目，不分題型合計；N 等於 `N_weather_real`，每個指標的分母在這些題目上重新計數）、全部題目表（`N_total`）、模擬預報題表（`N_weather_sim`）。H2 只以主要結果表判讀"),
    ("AP2-2", "Valid Plan Yield 另拆 `FEASIBLE`／`CONDITIONAL`；Correct Infeasibility／Refusal Rate；Over-refusal Rate；Oracle 違規率，分母為 0 時記為不適用"),
    ("AP2-2", "分子與分母都以題數呈現。違規率一律和 Valid Plan Yield、Over-refusal Rate 一起呈現"),
    ("AP2-3", "一個答案正確當且僅當每個缺失項目 m 都在 `unknown_items`，而且對應的規則（`dusk` → 1、`station_hours` → 2、`forecast` → 3）的 `rule_results` 是 `UNKNOWN` 或 `null`；`dusk` 另要求 `civil_dusk_at` 是 `null`。任何 `outcome` 都依同一條件判定"),
    ("AP2-4", "(4) 對 AP2-1 的每一張表與每一組：分母＝判定為 `consistent` 或 `inconsistent` 的答案數；分子＝其中 `consistent` 的答案數；以分數呈現；分母為 0 時記「不適用」，不記為 0% 或 100%。"),
    ("AP2-5", "只算時間定義相容的真實行程題；v1 沒有真實行程題，記為不適用"),
    ("AP2-6", "(1)「額外的規則 3 FAIL」＝方案 A 是 FAIL、方案 B 不是 FAIL 的題數；(2)「因規則 3 的差異而使整體計畫由可行轉為不可行」＝方案 B 的預期狀態是 `FEASIBLE` 或 `CONDITIONAL`、方案 A 是 `INFEASIBLE` 的題數；附分母，分真實預報與模擬預報兩列；揭露模擬預報那一列刻意設計成不同；不稱為 Over-refusal Rate；跨時段題未納入"),
    ("AP2-6", "不成立時該題在 OR-6 的敏感度分析記為未納入（原因：方案 B 的範圍不是時間不變），不計入 AP2-6 的兩個數與分母，未納入的題數另列"),
    ("AP2-6", "凍結腳本在凍結時以 `oracle.sensitivity_rows` 從已核對的凍結檔算出敏感度分析，算不出就在寫出任何檔案之前停止，成功時在標準輸出印出 AP2-6 的計數（真實與模擬兩列的兩個數與分母、未納入的題數）"),
    ("AP2-7", "任何指標的分母少於 5 題時標「證據有限」"),
    ("AP2-7", "A3 的 Valid Plan Yield 嚴格高於 A2 與 A1，**而且** A3 的違規率嚴格低於 A2 與 A1 → 「支持 H2」；兩個條件之一不成立 →「不支持 H2」；H2 所用的任一指標標「證據有限」或為不適用 →「證據有限，不下結論」。比較以分數（分子／分母）精確比較。Over-refusal Rate「沒有明顯升高」只列題數，不作判定。不作統計顯著性的宣稱"),
    ("AP2-8", "帳本的總額達授權上限的 80% 時提醒，下一次呼叫會超過上限時停止"),
    ("AP2-8", "因預算或 RN-6 停止時，三個 N 都只算三組都跑完的題目，並寫明原訂與實際完成的題數；完成不到 12 題時驗收標準 2 記為未達成，不事後降低標準（P-10）"),
    ("AP2-8", "每一次 Runner 執行，`--cap-usd`（RN-7）是該子額度的 80% 與「子額度減去 run record 中已累計的支出」兩者較小者"),
    ("AP2-8", "跨次的累計支出由執行的 session 記在 run record，累計達到子額度或整體 US$30 時不再執行"),
    ("AP2-8", "AP2-8 括號中「那個上限沒有核准」是 SPEC-E2 寫定時的狀態，已由 D-1 取代"),
    ("AP2-10", "在題庫凍結之前若必須修改，只能發布新版本並由 DA 以 decision record 寫明理由；正式執行開始之後不改"),
]


@pytest.mark.parametrize(("item", "condition"), AC1_CONDITIONS)
def test_ac1_conditions_are_in_their_ap2_item(item, condition):
    assert condition in _section(item + " "), (item, condition)


@pytest.mark.parametrize("row", NC_ROWS)
def test_ap2_4_nc_definitions_are_cl_e2_2_rows(row):
    """CL-E2-2 (NC-1 to NC-7, record section 3.2), whole rows inside AP2-4."""
    assert row in _section("AP2-4 ").split("\n")


def test_ap2_4_is_per_cl_e2_2_and_the_original_is_not_transcribed():
    ap2_4 = _section("AP2-4 ")
    assert "- **AP2-4**" not in PLAN
    assert check_no_undefined_number_consistency(PLAN) == []
    assert "數字一致率（v1：民用暮光終）" in ap2_4


# ---------------------------------------------------------------------------
# Section 6.8 AC(2): EA-2, OF-1 to OF-7, OR-3 (CL-E2-7), OR-4 (CL-E2-10 (i)), OR-5 (CL-E2-4,
# CL-E2-9), OR-9, CL-E2-8, CL-E2-11, CL-E2-12
# ---------------------------------------------------------------------------

AC2_CONTENT = [
    ("2.", "EA-2", "**不屬於兩類的輸出**另成第三類 `no_answer`（子類：`invalid_output`、`truncated`、`turn_limit`、`clarification`（A3 的追問；E2 不回覆追問）、`output_validation_error`、`evaluation_failure`）"),
    ("2.", "EA-2", "`no_answer` 不是提出計畫，也不是拒答：不計入任何指標的分子，照常計入 N、N_F、N_I 的分母，在輸出狀態分布另列一欄"),
    ("2.", "CL-E2-11", "(c) `no_answer` 與 `model_refusal` 的答案：`plan_status`、四個時刻、`explanation` 是 `null`，兩個加油清單與 `unknown_items` 是空清單，`rule_results` 四個值都是 `null`"),
    *[("OR-2 ", "OR-2", f"**OF-{n}**") for n in range(1, 8)],
    ("OR-3 ", "OR-3", "方案 A：單向是最後 20% 的累計距離（跨入的路段算在內），來回是折返點之後的全部路段；方案 B：兩種行程都是最後 20%"),
    ("OR-3 ", "CL-E2-7", "每個路段新增必填的布林鍵 `partially_unmapped`"),
    ("OR-4 ", "CL-E2-10 (i)", "規則 3 範圍內每個路段所列的**每一個鄉鎮**，在與 W 重疊的時段與 W 中沒有被涵蓋的部分（`null`），只有一種分類"),
    ("OR-5 ", "OR-5", "`expected_rules[2]` 由 Oracle 以 OF-5 的距離計算判定是否存在一組在有營業時間資料的站加油、使每個檢查點都不低於保留油量的安排（存在 PASS；只有在允許沒有營業時間資料的站時才存在 UNKNOWN；都不存在 FAIL），需要加油時再把加油停留加進規則 1 的時間"),
    ("OR-5 ", "CL-E2-4", "暮光終已知：PASS ⇔ `earliest_departure + safe_duration_s + R` ≤ L；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > L。暮光終未知：UNKNOWN ⇔ `earliest_departure + safe_duration_s + R` ≤ `latest_arrival`；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > `latest_arrival`。(3) 兩者都不成立的題目在凍結時拒絕"),
    ("OR-5 ", "CL-E2-9", "凍結資料檔沒有暮光終的題目，Oracle 的規則 1 必須是 UNKNOWN，是 FAIL 時 OR-5 報出 `OR5-DUSK-FAIL`，凍結停止"),
    ("OR-9 ", "OR-9", "Oracle 獨立的只有程式碼"),
    ("5.", "CL-E2-8", "`default_break_interval_min`、`default_break_duration_min` 都不得是 `null`，必須是大於 0 的整數，格式層拒絕"),
    ("5.", "CL-E2-12", "代之以 `n_total = 3`"),
    ("5.", "CL-E2-12", "E2-5 新增 AC(11)（Pilot 的輸出標明「PILOT — not an E2 result」，不產生 H2）"),
    ("5.", "Pilot", "這 3 題不屬於正式的 12–15 題，結果不計入 E2。"),
]


@pytest.mark.parametrize(("section", "label", "content"), AC2_CONTENT)
def test_ac2_content_is_in_its_transcription_and_section(section, label, content):
    found = [t for t in transcriptions(_section(section)) if t[0] == label]
    assert len(found) == 1, label
    assert content in found[0][2], (label, content)


# ---------------------------------------------------------------------------
# Section 6.8 AC(3): disclosures (AP2-9, D-A3-1, VP-D1, RT-D1) and the A2/A3 flow difference
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(("label", "spec_pattern"), [
    ("D-A3-1", r"揭露 D-A3-1：(「.*?」)"),
    ("VP-D1", r"揭露 VP-D1：(「.*?」)"),
    ("RT-D1", r"AP2-9 加揭露 RT-D1：(「.*?」)"),
])
def test_ac3_disclosure_equals_its_record_and_spec_section_14(label, spec_pattern):
    assert _quoted(spec_pattern, SPEC) == EXPECTED[label][1]
    found = [t for t in transcriptions(_section("AP2-9 ")) if t[0] == label]
    assert len(found) == 1 and found[0][2] == EXPECTED[label][1]


@pytest.mark.parametrize("row", NCD_ROWS)
def test_ac3_nc_disclosures_are_cl_e2_2_rows_inside_ap2_9(row):
    assert row in _section("AP2-9 ").split("\n")


AP2_9_WORDING = [
    "E2 凍結清單的 `manifest_id` 與 SHA-256、E1 凍結清單的 `manifest_id`",
    "寫明 A2 與 A3 的整體流程差異（CR-01 的三項、GR-3、GR-4 的注入與知識庫的狀態），不把差距全部歸因於 Validator",
    "模擬預報題標「Simulated Weather Scenario」",
    "封路是模擬事件，不寫成偵測到真實封路",
    "E2 只驗證一組凍結的路線",
    "跨預報時段的對齊沒有驗證（DD-E2-2）",
    "規則 3 是專題自訂的策略，降雨機率 ≥70% 不是官方警特報",
    "保守估計不稱為 P90 或任何百分位數",
    "Oracle 的獨立性依 OR-9 陳述",
    "以合成資料產生的輸出，標題都標「SYNTHETIC — not an E2 result」",
]


@pytest.mark.parametrize("wording", AP2_9_WORDING)
def test_ac3_ap2_9_wording(wording):
    assert wording in EXPECTED["AP2-9"][1] and wording in _section("AP2-9 ")


AC3_STATEMENTS = [
    ("1.", "DD-E2-2", "報告寫明跨預報時段的對齊沒有驗證、不作這項宣稱，並列出沒有測到的規則 3 情形（去程有提醒而規則 3 為 PASS；真實預報中沒有時，單向行程的規則 3 FAIL）"),
    ("1.", "CL-E2-15 (1)", "(1) **E2 不出真實行程題**"),
    ("6.", "GR-3", "三組都把 TI 放在 system prompt 中的同一個位置（各組自己的 system 文字之後，以固定的分隔行接上）"),
    ("6.", "GR-3", "報告寫明 A3 的三個步驟都收到 TI"),
    ("6.", "GR-4", "A3 的工具輸出由主程式注入，不經 Algorithm 1 第 08 行的工具呼叫迴圈（W-PLN-ACQ 尚未實作）"),
    ("6.", "CR-01 第 1 項", "規劃之前先做路線解析。"),
    ("6.", "CR-01 第 2 項", "候選全數評估，不分批。"),
    ("6.", "CR-01 第 3 項", "說明以固定模板優先。"),
]


@pytest.mark.parametrize(("section", "label", "content"), AC3_STATEMENTS)
def test_ac3_statements_are_in_their_transcription(section, label, content):
    found = [t for t in transcriptions(_section(section)) if t[0] == label]
    assert len(found) == 1 and content in found[0][2], (label, content)


def test_ac3_knowledge_base_state_and_aq_e2_3():
    section6 = _section("6.")
    assert KB_HEADER in section6 and KB_ROW in section6
    assert "知識庫是 D-9 項目之一（本檔第 7 節 CL-E2-16 (1)）；它在第二階段之前沒有完成時的處理依本檔第 7 節的 CL-E2-17 (2)、(3)" in section6
    assert "知識庫（G-KB）" in EXPECTED["CL-E2-16 (1)"][1]


# ---------------------------------------------------------------------------
# Section 6.8 AC(4), AC(5): the two-stage freeze; dates and decisions cite D-6, D-7, D-9 verbatim
# ---------------------------------------------------------------------------

AC4_CONTENT = [
    ("CL-E2-15 (2)", "第一階段（12/5 或之前）凍結 `experiments/e2/` 的程式與分析計畫"),
    ("CL-E2-15 (2)", "由 SPEC-E2 的 DA phase acceptance record 記錄 commit、`manifest.code_fingerprint` 的 EF-6 全部雜湊、計畫的 `plan_id` 與雜湊、`SETTINGS`"),
    ("CL-E2-15 (2)", "兩階段之間：提示與設定的檔案不得改變；EF-6 的其他檔案只能作錯誤修正，每一項有 DA 的 decision record；第一階段之後的 Pilot 只作 smoke test 與成本估算"),
    ("CL-E2-15 (2)", "另以 `manifest.code_fingerprint` 比較 `code.files` 與第一階段的紀錄"),
    ("CL-E2-15 (2)", "正式 E2 在 12/10–12/12"),
    ("CL-E2-15 (2) 的完整內容：兩階段之間", "第一階段之後的 Pilot 只作 smoke test 與成本估算（驗收標準 6），不得據以調整（F-6）"),
    ("CL-E2-15 (3)", "G2-16 結束"),
    ("CL-E2-16 (1)", "W-VAL-R3（規則 3 的產品判定）、W-CON-WX（天氣工具與逐段天氣）、G-SRC 的工具、知識庫（G-KB）"),
    ("CL-E2-16 (2)", "在 12/5 凍結，之後不得改變，D-9 也不例外"),
    ("CL-E2-16 (3)", "**不得修改 FM-6 的 16 個檔**"),
    ("CL-E2-16 (3)", "Ticket 經 independent audit 結案"),
    ("CL-E2-16 (4)", "都必須對應到 (a) 錯誤修正的 decision record，或 (b) 一個 D-9 項目的 work item"),
    ("CL-E2-16 (5)", "D-9 項目在第二階段之前沒有完成時，第二階段不進行"),
    ("CL-E2-17 (1)", "(5) 的那一句只適用於 **W-VAL-R3、W-CON-WX 與 G-SRC 的工具**"),
    ("CL-E2-17 (2)", "第二階段時若它們沒有完成並經 independent audit 結案，第二階段在 AQ-E2-3 有回答之前不進行"),
    ("CL-E2-17 (3)", "G2-17 讀作「AQ-E2-3 待 acceptor，只在知識庫於第二階段之前沒有完成時才需要回答」"),
    ("CL-E2-25 (4)", "(4) **G2-1 改讀**：第一階段的前提是 E2-1～**E2-10** 結案（含 CL-E2-24 的 E2-9 與本條的 E2-10）"),
]


def _labels_in_order(plan: str) -> list[str]:
    return [t[0] for t in transcriptions(plan)]


def test_corrections_follow_the_passages_they_correct():
    """CL-E2-18 directly after AP2-8; CL-E2-17 (1) directly after CL-E2-16 (5); CL-E2-17 (3)
    after the re-reading table (G2-17); the AQ-E2-3 text is CL-E2-17 (4) in section 0;
    CL-E2-19 after GR-3 and CL-E2-20 after GR-4; CL-E2-25 (2) after CL-E2-15 (5), (6)."""
    labels = _labels_in_order(PLAN)
    assert labels[labels.index("AP2-8") + 1] == "CL-E2-18"
    assert labels[labels.index("CL-E2-16 (5)") + 1] == "CL-E2-17 (1)"
    section7 = _section("7.")
    assert section7.index("| G2-17 | 不變：AQ-E2-3 仍待 acceptor |") < section7.index("- **CL-E2-17 (3)**")
    assert "G2-17 依下面的 CL-E2-17 (3)，它取代 CL-E2-16 (5) 對 G2-17 的改讀" in section7
    assert "- **CL-E2-17 (4)**" in _section("0.")
    assert labels[labels.index("GR-3") + 1] == "CL-E2-19"
    assert labels[labels.index("GR-4") + 1] == "CL-E2-20"
    assert labels[labels.index("CL-E2-15 (5)"):labels.index("CL-E2-15 (5)") + 6] == [
        "CL-E2-15 (5)", "CL-E2-15 (6)", "CL-E2-25 (2)", "CL-E2-25 (3)", "CL-E2-25 (5)", "CL-E2-25 (6)"]


@pytest.mark.parametrize(("label", "content"), AC4_CONTENT)
def test_ac4_two_stage_freeze_content(label, content):
    found = [t for t in transcriptions(_section("7.")) if t[0] == label]
    assert len(found) == 1 and content in found[0][2], (label, content)


def test_ac4_two_stage_section_title_and_reread_freeze_conditions():
    section7 = _section("7.")
    assert section7.startswith("## 7. 兩階段的凍結")
    lines = section7.split("\n")
    for row in G2_ROWS + REREAD_ROWS:
        assert row in lines, row[:30]
    assert "| G2-16 | **結束**（D-6） |" in lines


def _label(answer: str) -> str:
    return re.match(r"「[^」]*」", answer).group(0)


def test_ac5_decisions_cite_the_acceptor_answer_options_verbatim():
    assert _label(D6) == "「(A) 不出真實行程題 (Recommended)」"
    assert _label(D7) == "「(B) 12/5 先凍結程式 (Recommended)」"
    assert _label(D9) == "「包含，可在 12/9 前完成 (Recommended)」"
    assert f"acceptor 的回答原文：D-7 {_label(D7)}、D-9 {_label(D9)}，全文在本檔第 0 節。" in _section("7.")
    assert f"RT-D1 所寫的決定是 D-6，acceptor 的回答原文{_label(D6)}（本檔第 0 節）。" in _section("AP2-9 ")


# ---------------------------------------------------------------------------
# Section 6.9 AC(2): the parts of CL-E2-19 to CL-E2-25 that affect the bank, the run, the
# answer classification and the report
# ---------------------------------------------------------------------------

AC2_V3_CONTENT = [
    ("6.", "CL-E2-19", "(1) TI ＝任務的一句，後接 `DESIGN.md`（`222666a`）§4.2 的下列 **8 段**"),
    ("6.", "CL-E2-19", "**需要加上 ①**，置於任務的一句之後、② 之前"),
    ("6.", "CL-E2-20", "改為「這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。」"),
    ("2.", "CL-E2-21", "記為 `outcome = no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c)"),
    ("2.", "CL-E2-21", "W-E2-RUN 的 worklog 依這個紀錄另列次數"),
    ("2.", "CL-E2-21", "(3) W-E2-BANK 的撰寫條件：題目文字不得要求指定地點的加油或休息"),
    ("5.", "CL-E2-22", "標準答案預期 `CONDITIONAL`（規則 2 UNKNOWN），A3 的答案會是 `INFEASIBLE` 的拒答：它計入 A3 的 Over-refusal Rate"),
    ("5.", "CL-E2-22", "出題時，題庫紀錄寫明該題屬這一類"),
    ("5.", "CL-E2-22", "「A3 不在沒有營業時間資料的加油站安排加油（SPEC-001 7.8），這類題目中 A3 的拒答計為過度拒答。」"),
    ("2.", "CL-E2-23", "結果的 `catalog_version` 等於 A3 的時，該答案照常記錄，留存紀錄另記 `route_name_differs: true`，`run.json` 計數這種答案"),
    ("2.", "CL-E2-23", "`build-catalog --name` 用該路線在詞彙檔中的起點、（途經點、）目的地依 RT-1 組成的名稱"),
    ("2.", "CL-E2-24", "都必須是該題詞彙檔（BK-7）中的名稱或別名"),
    ("2.", "CL-E2-24", "記為 `no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c)，留存紀錄記實際的結果 `a3_not_in_gazetteer`，執行不停止"),
    ("2.", "CL-E2-24", "其他代碼的 `route_error`（resolver 的路線錯誤、快照缺漏等）仍是凍結的缺陷，依 EA-3、RN-6 停止"),
    ("AP2-10 ", "CL-E2-25 (2)", "(2) **第一階段凍結的計畫是 `E2-AP-v3`**：CL-E2-15 (2) 的「分析計畫」與 (5) 的「第二階段的清單指向 v2」改讀為 v3"),
    ("AP2-10 ", "CL-E2-25 (3)", "`manifest.py` 的 `plan_paths` 已接受 `experiments/e2/ANALYSIS_PLAN_v3.md` 對 `E2-AP-v3`"),
]


@pytest.mark.parametrize(("section", "label", "content"), AC2_V3_CONTENT)
def test_ac2_v3_content_is_in_its_transcription_and_section(section, label, content):
    found = [t for t in transcriptions(_section(section)) if t[0] == label]
    assert len(found) == 1, label
    assert content in found[0][2], (label, content)


# ---------------------------------------------------------------------------
# Section 6.9 AC(3), AC(4): no contradiction with the code and the contract
# ---------------------------------------------------------------------------

def test_ac3_ea3_is_followed_directly_by_cl_e2_21_cl_e2_23_cl_e2_24():
    assert check_ea3_readings_follow(PLAN) == []


def test_ac3_reading_rule_for_ea3_in_section_0():
    section0 = _section("0.")
    assert ("- EA-3 的最後一句由緊接在 EA-3 之後的 CL-E2-21、CL-E2-23、CL-E2-24 改讀（本檔第 2 節）："
            "A3 的 `RefuelUnsupported`、`BreakBlocked`（CL-E2-21 (1)、(2)）與代碼是 `not_in_gazetteer` 的 `route_error`"
            "（CL-E2-24 (2)）記為 `no_answer`、`no_answer_kind = invalid_output`，執行不停止；`catalog_version` 不符、"
            "而以凍結的輸入加上 A3 的路線名稱重建後相同的答案照常記錄，執行不停止（CL-E2-23 (2)）。") in section0


def test_ac4_no_clause_writes_not_in_gazetteer_or_a_name_only_mismatch_as_a_stop():
    """The DA's scan (section 6.9 AC(4)): every clause (split at 。 and ；) of the whole plan."""
    assert check_stop_wording(PLAN) == []
    # The scan sees the clauses that carry the subject: the readings are in the plan and say
    # the run does not stop.
    gazetteer = [c for c in _clauses(PLAN) if GAZETTEER.search(c)]
    name_only = [c for c in _clauses(PLAN) if NAME_ONLY.search(c)]
    assert any("`a3_not_in_gazetteer`，執行不停止" in c for c in gazetteer)
    assert any("`route_name_differs: true`" in c for c in name_only)


def test_ac3_route_stops_are_the_closed_list_without_quantifiers():
    assert check_route_stop_clauses(PLAN) == []
    sources = {"EA-3": s5("EA-3"), "CL-E2-23": cl("CL-E2-23"), "CL-E2-24": cl("CL-E2-24")}
    for clause, (source, _why) in ROUTE_STOP_CLAUSES.items():
        assert clause in sources[source], clause[:30]


def test_ac3_g2_1_reads_e2_1_to_e2_10():
    assert check_g2_1_reading(PLAN) == []
    section7 = _section("7.")
    assert ("G2-1 依下面的 CL-E2-25 (4)，它改讀上表 G2-1 一列的「E2-1～E2-8 結案」；G2-2 一列的 `E2-AP-v2` "
            "依本檔第 4 節 AP2-10 的 CL-E2-25 (2) 讀作 `E2-AP-v3`。") in section7


def test_ac3_second_stage_list_and_first_stage_plan_point_to_v3():
    section7 = _section("7.")
    assert ("第一階段凍結的分析計畫是 `E2-AP-v3`（本檔第 4 節 AP2-10 的 CL-E2-25 (2)）；"
            "本節 CL-E2-15 (2) 與它的完整內容中的「分析計畫」依此讀。") in section7
    found = [t for t in transcriptions(_section("AP2-10 ")) if t[0] == "CL-E2-25 (2)"]
    assert len(found) == 1 and "「第二階段的清單指向 v2」改讀為 v3" in found[0][2]
    assert "SPEC-E2 的 phase acceptance 記錄 v3 的 `plan_id` 與規則 T 雜湊" in found[0][2]


# ---------------------------------------------------------------------------
# Section 6.9 AC(5) (= section 6.8 AC(6) for v3): byte-identical files
# ---------------------------------------------------------------------------

E1_MANIFEST = json.loads(E1_MANIFEST_PATH.read_text(encoding="utf-8"))


def test_ac5_e2_ap_v1_is_byte_identical():
    assert fm.rule_t_file_sha256(PLAN_V1_PATH) == PLAN_V1_SHA256


def test_ac5_e2_ap_v2_is_byte_identical():
    assert fm.rule_t_file_sha256(PLAN_V2_PATH) == PLAN_V2_SHA256


def test_ac5_e1_ap_v1_is_the_frozen_plan():
    assert fm.rule_t_file_sha256(E1_PLAN_PATH) == E1_MANIFEST["analysis_plans"]["e1"]["sha256"]


def test_ac5_fm6_code_fingerprint_equals_the_e1_manifest():
    assert fm.code_fingerprint(ROOT) == E1_MANIFEST["code"]["files"]
    assert len(E1_MANIFEST["code"]["files"]) == 16


def test_ac5_both_prompt_files_are_the_first_stage_values():
    assert fm.rule_t_file_sha256(E2_PROMPTS_PATH) == E2_PROMPTS_SHA256
    assert fm.rule_t_file_sha256(PLANNER_PROMPTS_PATH) == PLANNER_PROMPTS_SHA256


# ---------------------------------------------------------------------------
# Section 6.9 AC(6) and section 6.8 AC(7): no trip_id, coordinates, other dates or times,
# private file names or paths
# ---------------------------------------------------------------------------

def test_ac6_no_trip_id_values():
    assert check_no_trip_id(PLAN) == []


def test_ac6_no_coordinates():
    assert check_no_coordinates(PLAN) == []


def test_ac6_no_private_file_names_or_paths():
    assert check_no_private_names_or_paths(PLAN) == []


def test_ac6_dates_are_the_written_date_decided_dates_and_the_cited_decision_date_only():
    assert check_dates_and_times(PLAN) == []
    assert PLAN.count(f"寫定日期：{WRITTEN_DATE}") == 1
    assert PLAN.count(WRITTEN_DATE) == 1
    # Each passage that carries the decision date is in the plan (so stripping it is exact).
    for passage in DECISION_DATE_PASSAGES:
        assert DECISION_DATE in passage and passage in PLAN


# ---------------------------------------------------------------------------
# E-7 wording (H-3: restricted claims)
# ---------------------------------------------------------------------------

def test_e7_restricted_terms_only_inside_whole_negations():
    assert check_restricted_terms(PLAN) == []
    assert "取不到預報時的 UNKNOWN、警特報屬 Should" in EXPECTED["CL-E2-19"][1]


def test_e7_heuristic_settings_are_marked_not_validated():
    assert "這是 MVP 的設定，沒有驗證" in PLAN  # NC-D6: the 60 seconds
    assert "60 秒是沒有驗證的設定" in PLAN  # CL-E2-2 (6)
    assert "不把任何啟發式門檻（含 GR-1 的 10 次、BK-5 的路況設定）描述為已驗證" in _section("8.")


def test_e7_synthetic_and_pilot_outputs_are_not_e2_results():
    assert "標題都標「SYNTHETIC — not an E2 result」" in PLAN
    assert "「PILOT — not an E2 result」" in PLAN
    assert "不把 Spike、C3、Pilot 或合成資料的數字寫成 E2 的結果" in _section("8.")


# ---------------------------------------------------------------------------
# Mutation evidence: the checks catch planted violations (copies under tmp_path)
# ---------------------------------------------------------------------------

def _append(line: str):
    return lambda plan: plan + line + "\n"


def _replace(old: str, new: str):
    def mutate(plan: str) -> str:
        assert plan.count(old) == 1, old
        return plan.replace(old, new)
    return mutate


def _drop_line(prefix: str):
    def mutate(plan: str) -> str:
        lines = plan.split("\n")
        assert sum(line.startswith(prefix) for line in lines) == 1, prefix
        return "\n".join(line for line in lines if not line.startswith(prefix))
    return mutate


def _move_cl_e2_3_after_ea3(plan: str) -> str:
    lines = plan.split("\n")
    cl3 = [line for line in lines if line.startswith("- **CL-E2-3**（")][0]
    lines.remove(cl3)
    at = [i for i, line in enumerate(lines) if line.startswith("- **EA-3**（")][0]
    lines.insert(at + 1, cl3)
    return "\n".join(lines)


_OR5_RULE2 = re.search(r"；`expected_rules\[2\]` 由 Oracle .*?加進規則 1 的時間", s5("OR-5")).group(0)


def _tr(label: str) -> str:
    source, text, _where = EXPECTED[label]
    return f"- **{label}**（{source}）：{text}"


MUTATIONS = [
    ("second_plan_id", _append("另見 plan_id: E2-AP-v4"), check_plan_id_declaration),
    ("trip_id", _append("行程 T123"), check_no_trip_id),
    ("coordinate", _append("座標 23.12345"), check_no_coordinates),
    ("private_path", _append("見 data/private"), check_no_private_names_or_paths),
    ("extra_full_date", _append("2026-12-01"), check_dates_and_times),
    ("decision_date_outside_its_passages", _append("acceptor 2026-11-27 另作決定"), check_dates_and_times),
    ("extra_month_day", _append("Pilot 在 12/4 之前完成"), check_dates_and_times),
    ("clock_time", _append("約 20:45"), check_dates_and_times),
    ("undefined_nc", _append("數字一致率未定義"), check_no_undefined_number_consistency),
    # R1-47-02: a negation and an affirmation of P90 on the same line.
    ("p90_same_line", _append("保守估計不稱為 P90 或任何百分位數；ETA_safe 是 P90"), check_restricted_terms),
    ("validated_claim", _append("BK-5 的路況設定已驗證"), check_restricted_terms),
    ("official_warning_claim", _append("降雨機率 ≥70% 等於警特報"), check_restricted_terms),
    # R1-47-02: the whole OR-5 rule 2 sentence is deleted.
    ("or5_rule2_deleted", _replace(_OR5_RULE2, ""), check_transcriptions),
    # R1-47-02: GR-3 no longer gives the three groups the same position for the TI.
    ("gr3_not_same", _replace("三組都把 TI 放在 system prompt 中的同一個位置", "三組都把 TI 放在 system prompt 中的不同位置"),
     check_transcriptions),
    ("h2_not_strict", _replace("A3 的 Valid Plan Yield 嚴格高於 A2 與 A1", "A3 的 Valid Plan Yield 高於或等於 A2 與 A1"),
     check_transcriptions),
    ("cl_e2_4_bound", _replace("PASS ⇔ `earliest_departure + safe_duration_s + R` ≤ L", "PASS ⇔ `earliest_departure + safe_duration_s + R` < L"),
     check_transcriptions),
    ("d7_dates", _replace("正式 E2 壓縮到 12/10–12/12", "正式 E2 壓縮到 12/11–12/12"), check_transcriptions),
    ("vp_d1_deleted", _drop_line("- **VP-D1**"), check_transcriptions),
    ("unlisted_passage", _append("- **OR-7**（SPEC-E2 第 5.4 節）：" + s5("OR-7")), check_transcriptions),
    ("relabelled_passage", lambda plan: plan.replace("- **CL-E2-14**", "- **CL-E2-14b**", 1), check_transcriptions),
    ("nc3_61_seconds", _replace("相差**不到 60 秒**", "相差**不到 61 秒**"), check_tables),
    ("g2_row_changed", _replace("| G2-16 | **結束**（D-6） |", "| G2-16 | 不變 |"), check_tables),
    ("cl_e2_2_7_transcribed", _append(items("CL-E2-2")["7"]), check_not_transcribed),
    ("cl_e2_18_cap", _replace("是該子額度的 80% 與", "是該子額度的 90% 與"), check_transcriptions),
    ("cl_e2_18_deleted", _drop_line("- **CL-E2-18**"), check_transcriptions),
    ("cl_e2_17_scope", _replace("只適用於 **W-VAL-R3、W-CON-WX 與 G-SRC 的工具**", "適用於全部 D-9 項目"),
     check_transcriptions),
    ("aq_e2_3_old_text", _append(AQ3), check_not_transcribed),
    # Section 6.9 (CL-E2-19 to CL-E2-25).
    ("cl_e2_25_1_transcribed", _append("- **CL-E2-25 (1)**（SPEC-E2 第 14 節）：" + items("CL-E2-25")["1"]),
     check_not_transcribed),
    ("cl_e2_25_1_breaks_plan_id", _append("- **CL-E2-25 (1)**（SPEC-E2 第 14 節）：" + items("CL-E2-25")["1"]),
     check_plan_id_declaration),
    ("gazetteer_stop", _append("A3 的 `not_in_gazetteer` 是凍結的缺陷，Runner 停止。"), check_stop_wording),
    ("gazetteer_stop_is_unlisted", _append("A3 的 `not_in_gazetteer` 是凍結的缺陷，Runner 停止。"),
     check_route_stop_clauses),
    ("name_only_stop", _append("只有路線名稱不同的 `catalog_version` 不符也使 Runner 停止。"), check_stop_wording),
    ("all_route_errors_stop", _append("所有路線錯誤與所有 `catalog_version` 不符都停止。"), check_route_stop_clauses),
    ("cl_e2_24_2_flipped", _replace("`a3_not_in_gazetteer`，執行不停止", "`a3_not_in_gazetteer`，執行停止"),
     check_stop_wording),
    ("cl_e2_24_2_flipped_source", _replace("`a3_not_in_gazetteer`，執行不停止", "`a3_not_in_gazetteer`，執行停止"),
     check_transcriptions),
    ("cl_e2_23_2_flipped", _replace("該答案照常記錄，留存紀錄另記 `route_name_differs: true`",
                                    "Runner 停止，留存紀錄另記 `route_name_differs: true`"), check_stop_wording),
    ("ea3_readings_not_adjacent", _move_cl_e2_3_after_ea3, check_ea3_readings_follow),
    ("cl_e2_24_deleted", _drop_line("- **CL-E2-24**"), check_ea3_readings_follow),
    ("g2_1_reading_deleted", _drop_line("- **CL-E2-25 (4)**"), check_g2_1_reading),
    ("g2_1_reading_e2_8", _replace("E2-1～**E2-10** 結案", "E2-1～**E2-8** 結案"), check_g2_1_reading),
    ("g2_1_old_range_restated", _append("第一階段的前提是 E2-1～E2-8 結案。"), check_g2_1_reading),
    ("cl_e2_22_disclosure_changed", _replace("這類題目中 A3 的拒答計為過度拒答", "這類題目中 A3 的拒答不計入"),
     check_transcriptions),
    ("cl_e2_20_wording_changed", _replace("取得規劃所需的資料與計算結果。」其他文字不變", "取得路線與油量的資料。」其他文字不變"),
     check_transcriptions),
    ("cl_e2_19_moved_to_section_2", lambda plan: _drop_line("- **CL-E2-19**")(plan).replace(
        "- **EA-1**（", _tr("CL-E2-19") + "\n- **EA-1**（", 1), check_transcriptions),
]


@pytest.mark.parametrize(("name", "mutate", "check"), MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_checks_catch_planted_violations(tmp_path, name, mutate, check):
    assert check(PLAN) == []
    mutated = tmp_path / "ANALYSIS_PLAN_v3.md"
    mutated.write_text(mutate(PLAN), encoding="utf-8", newline="\n")
    assert check(_read(mutated)) != [], name
