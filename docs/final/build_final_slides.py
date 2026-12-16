"""Build the Final PPT (docs/final/final-slides.pptx) and its speaker script.

Run from the repository root:
    py -3 docs/final/build_final_slides.py

Needs python-pptx (not a project dependency). Every figure on the slides comes
from DESIGN.md (baseline 058b19e); the line numbers are in the worklog
docs/governance/records/worklog/20261205-final-ppt.md. The interface slide,
the test count and the limitations were brought to the MVP+ baseline 85a5c5a
(src/ equal to 058b19e) by W-MVP-HANDOVER
(docs/governance/records/worklog/20261213-mvp-handover.md); the screenshots on
slide 18 are s01-a-input, s01-r2-clock, s01-r3-daylight and s01-v2-matrix under
docs/final/ui-guide/img/ (demo entry, synthetic; W-SLIDES-FINAL, D-102).
The speaker notes are split into one paragraph per sentence or point, wording
unchanged (W-NOTES-27-READ, D-112).

With --talk20 (W-SLIDES-20, D-111) the same 27 slides are built in memory, then
7 of them are dropped and the speaker notes replaced by about 80-90% of each
page's 27-slide notes (D-113, replacing the short notes of D-111);
it writes docs/final/final-slides-20.pptx and docs/final/final-slides-20-script.md
only, and leaves final-slides.pptx and final-slides-script.md untouched:
    py -3 docs/final/build_final_slides.py --talk20
"""
import argparse
import math
import re
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

_ap = argparse.ArgumentParser(description="Build the Final PPT and its speaker script.")
_ap.add_argument("--talk20", action="store_true",
                 help="write the 20-slide talk version (final-slides-20.pptx and its script) instead")
ARGS = _ap.parse_args()

OUT_DIR = Path(__file__).resolve().parent
PPTX = OUT_DIR / "final-slides.pptx"
SCRIPT = OUT_DIR / "final-slides-script.md"
PPTX20 = OUT_DIR / "final-slides-20.pptx"
SCRIPT20 = OUT_DIR / "final-slides-20-script.md"

FONT = "Microsoft JhengHei"
MONO = "Consolas"

ASPHALT = RGBColor(0x1F, 0x2A, 0x30)
INK = RGBColor(0x22, 0x31, 0x3A)
MUTED = RGBColor(0x5E, 0x6B, 0x73)
CARD = RGBColor(0xF1, 0xF4, 0xF5)
LINE = RGBColor(0xD5, 0xDC, 0xDF)
ORANGE = RGBColor(0xE8, 0x76, 0x2C)
TEAL = RGBColor(0x3F, 0x7F, 0x86)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE_ORANGE = RGBColor(0xFC, 0xEB, 0xDF)
PALE_TEAL = RGBColor(0xE2, 0xEF, 0xF0)
GREY = RGBColor(0xA9, 0xB4, 0xBA)
ARROW = RGBColor(0x6B, 0x7A, 0x84)
DARK_ORANGE = RGBColor(0xB8, 0x55, 0x14)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SCRIPT_LINES = []
TITLES = []        # slide title per slide (for the --talk20 mapping table)
NOTES27 = []       # the 27-slide notes per slide, before paragraphs (for the --talk20 ratios)
PAGE_NO = {}       # slide number -> its page-number text box (light slides only)
_count = [0]


# ---------- helpers ----------
def _font(run, size, bold=False, color=INK, mono=False, italic=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    face = MONO if mono else FONT
    run.font.name = face
    rpr = run._r.get_or_add_rPr()
    rpr.set("lang", "zh-TW")
    rpr.set("altLang", "en-US")
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", FONT if tag == "a:ea" else face)


def _bullet(p, level=0):
    ppr = p._p.get_or_add_pPr()
    ppr.set("marL", str(int(Inches(0.28 + 0.28 * level))))
    ppr.set("indent", str(int(-Inches(0.24))))
    bf = etree.SubElement(ppr, qn("a:buFont"))
    bf.set("typeface", "Arial")
    bc = etree.SubElement(ppr, qn("a:buChar"))
    bc.set("char", "•")


def text(slide, x, y, w, h, paras, size=16, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margin=0.05, name=None):
    """paras: list of str or dict(t=, size=, bold=, color=, bullet=, mono=, runs=[...])."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    first = True
    for item in paras:
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = item.get("align", align)
        p.space_after = Pt(item.get("after", 6))
        if item.get("bullet"):
            _bullet(p, item.get("level", 0))
        runs = item.get("runs") or [dict(t=item["t"])]
        for r in runs:
            run = p.add_run()
            run.text = r["t"]
            _font(run, r.get("size", item.get("size", size)),
                  r.get("bold", item.get("bold", False)),
                  r.get("color", item.get("color", color)),
                  r.get("mono", item.get("mono", False)),
                  r.get("italic", item.get("italic", False)))
    return tb


def box(slide, x, y, w, h, fill=CARD, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        radius=0.08, name=None):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        shp.name = name
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.25)
    shp.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = radius
    shp.text_frame.text = ""
    return shp


def shape_text(shp, paras, size=14, color=INK, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE, margin=0.08):
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    first = True
    for item in paras:
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = item.get("align", align)
        p.space_after = Pt(item.get("after", 2))
        run = p.add_run()
        run.text = item["t"]
        _font(run, item.get("size", size), item.get("bold", False),
              item.get("color", color), item.get("mono", False))


def circle_num(slide, x, y, d, label, fill=ORANGE, color=WHITE, size=16):
    c = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    shape_text(c, [dict(t=label, bold=True, size=size, color=color)], margin=0)
    return c


def arrow(slide, x1, y1, x2, y2, color=ARROW, width=2.0, head=True, both=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if both:
        start = etree.SubElement(ln, qn("a:headEnd"))
        start.set("type", "triangle")
        start.set("w", "med")
        start.set("len", "med")
    if head:
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
    return c


def _talk_paras(note):
    """Split a note into paragraphs after 。；？ (only line breaks are added, no characters change);
    a question stays with its answer ("由 ...") and the D-98 sentence stays in one paragraph.
    Used for the 27-slide notes (W-NOTES-27-READ, D-112) and the 20-slide talk notes (W-SLIDES-20)."""
    return re.sub(r"([。；？])(?!$)(?!由 |示範完)", "\\1\n", note).split("\n")


def new_slide(section, title, notes, dark=False, kicker=None):
    _count[0] += 1
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = ASPHALT if dark else WHITE
    if title and not dark:
        text(s, 0.6, 0.28, 12.1, 0.35, [dict(t=kicker or section, size=12, bold=True,
                                               color=ORANGE)], margin=0)
        text(s, 0.6, 0.6, 12.1, 0.8, [dict(t=title, size=30, bold=True, color=INK)],
             margin=0, name="Title")
    if not dark:
        text(s, 0.6, 7.02, 6.0, 0.3, [dict(t="Moto Touring Copilot · 第 12 組", size=10,
                                            color=GREY)], margin=0)
        PAGE_NO[_count[0]] = text(s, 11.73, 7.02, 1.0, 0.3, [dict(t=str(_count[0]), size=10, color=GREY,
                                                                  align=PP_ALIGN.RIGHT)], margin=0)
    TITLES.append(title or section)
    NOTES27.append(notes)
    # one paragraph per sentence or point ("\n" starts a new paragraph in python-pptx; D-112)
    assert "\n" not in notes
    paras = _talk_paras(notes)
    s.notes_slide.notes_text_frame.text = "\n".join(paras)
    SCRIPT_LINES.append(f"## {_count[0]}. {title or section}\n\n" + "\n\n".join(paras) + "\n")
    return s


def table(slide, x, y, w, col_w, rows, size=13, head_fill=ASPHALT, row_h=0.42,
          first_col_bold=True):
    nrows, ncols = len(rows), len(rows[0])
    gf = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w),
                                Inches(row_h * nrows))
    tbl = gf.table
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw)
    for r in range(nrows):
        tbl.rows[r].height = Inches(row_h)
        for c in range(ncols):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = head_fill
            else:
                cell.fill.fore_color.rgb = CARD if r % 2 else WHITE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = rows[r][c]
            _font(run, size, bold=(r == 0 or (c == 0 and first_col_bold)),
                  color=WHITE if r == 0 else INK)
    return tbl


def callout(slide, x, y, w, h, head, body, fill=PALE_ORANGE, head_color=ORANGE, size=14):
    b = box(slide, x, y, w, h, fill=fill)
    text(slide, x + 0.2, y + 0.12, w - 0.4, h - 0.24,
         [dict(t=head, size=size + 1, bold=True, color=head_color)] +
         [dict(t=t, size=size) for t in body], margin=0)
    return b


def _paras(lines, size, color):
    """Each str or dict is one paragraph; a str with "\n" becomes several."""
    out = []
    for item in lines:
        if isinstance(item, str):
            out += [dict(t=t, size=size, color=color) for t in item.split("\n")]
        else:
            out.append(dict(dict(size=size, color=color), **item))
    return out


def fbox(x, y, w, h, lines, fill=CARD, color=INK, line=None, size=12, margin=0.06):
    """A box with centred lines on the current slide `s` (slides 8 and 10)."""
    bx = box(s, x, y, w, h, fill=fill, line=line)
    shape_text(bx, _paras(lines, size, color), margin=margin)
    return bx


def label(x, y, t, w=0.9, size=11, color=INK):
    """A small bold label next to an arrow on the current slide `s`."""
    text(s, x, y, w, 0.25, [dict(t=t, size=size, bold=True, color=color)], margin=0)


# ---------- slides ----------
# 1 Title
s = new_slide("封面", "Moto Touring Copilot", dark=True, notes=(
    "大家好，我們是第 12 組。我們的期末專題是 Moto Touring Copilot，重機旅遊規劃顧問。"
    "它是一個 Domain AI Agent：用騎士自己的歷史 GPX 建立配速表，再結合中央氣象署的預報與日出日沒、"
    "沿線加油站和路況情境，規劃重機的一日行程，並且說明每一項建議的依據。"
    "接下來大約十多分鐘，我會從問題、架構、資料與演算法，一路講到實作、實驗結果與限制。"))
# W-SLIDE-COVER-BG (D-110): the rider's photo is a full-slide background (added at the end of the
# script, behind everything); the text stays in the clean ASPHALT area on the left (x < 6.5 in).
# Text, sizes and colours are unchanged; only positions and widths changed (the title wraps).
COVER_TEXT_W = 5.6
text(s, 0.9, 1.15, COVER_TEXT_W, 0.4, [dict(t="NCHU AIoT 期末專題 · 第 12 組", size=16, bold=True,
                                            color=ORANGE)], margin=0)
text(s, 0.9, 1.65, COVER_TEXT_W, 1.95, [dict(t="Moto Touring Copilot", size=54, bold=True,
                                             color=WHITE)], margin=0, name="Title")
text(s, 0.9, 3.6, COVER_TEXT_W, 0.65, [dict(t="重機旅遊規劃顧問", size=30, bold=True, color=WHITE)],
     margin=0)
box(s, 0.92, 4.38, 0.8, 0.05, fill=ORANGE, shape=MSO_SHAPE.RECTANGLE, name="Cover rule")
text(s, 0.9, 4.6, 5.3, 0.85, [dict(  # 5.3 in: the line breaks after "加油，"
    t="依騎士自己的 GPX 配速、天氣、日照與加油，規劃一日行程，並說明每一項建議的依據",
    size=18, color=GREY)], margin=0)
for i, lab in enumerate(["個人配速", "天氣與日照", "加油與路況", "獨立驗證"]):
    b = box(s, 0.9 + i * 1.42, 5.65, 1.3, 0.58, fill=RGBColor(0x2C, 0x3A, 0x42))
    shape_text(b, [dict(t=lab, size=15, bold=True, color=WHITE)], margin=0.04)
text(s, 0.9, 6.6, 6.6, 0.4, [dict(t="Final Presentation · 2026-12 · github.com/yotsubamomo/moto-touring-copilot",
                                  size=12, color=GREY)], margin=0)

# 2 Agenda
s = new_slide("大綱", "今天的內容", notes=(
    "今天分成六個部分。先講騎士遇到的問題與我們的兩個研究問題；再講需求與範圍，包括從 Proposal 到 MVP 的範圍縮減；"
    "接著是系統架構、元件與演算法；然後是資料、配速模型與領域知識；第五部分是實作、介面，以及兩個正式實驗的結果；"
    "最後是限制、貢獻，以及我們怎麼用 AI 與治理流程完成這個專題。報告最後，我會用正式入口實際操作一次系統。"))
items = [("問題與研究問題", "騎士出發前的判斷難題、RQ1／RQ2"),
         ("需求與範圍", "FR／NFR、Scope Reduction"),
         ("架構與演算法", "八模組架構、Planner＋工具＋Validator、Algorithm 1"),
         ("資料、配速與知識", "資料來源與隱私、配速表與 ETA、知識庫"),
         ("實作與實驗", "模組、介面與示範、E1 Lite、E2、W-LIVE-4"),
         ("限制與貢獻", "限制、貢獻、Future Work、開發流程")]
for i, (h, d) in enumerate(items):
    col, row = i % 3, i // 3
    x, y = 0.6 + col * 4.1, 1.75 + row * 2.45
    box(s, x, y, 3.8, 2.1)
    circle_num(s, x + 0.25, y + 0.3, 0.6, str(i + 1))
    text(s, x + 0.25, y + 1.0, 3.35, 0.45, [dict(t=h, size=19, bold=True)], margin=0)
    text(s, x + 0.25, y + 1.45, 3.35, 0.6, [dict(t=d, size=13, color=MUTED)], margin=0)

# 3 Problem
s = new_slide("1 · 問題", "騎士出發前最常問、也最容易判斷錯的問題", notes=(
    "騎士出發前最常問的是：照我的騎法，這趟山路幾點出發才能在天黑前回家？中途哪裡加油？哪一段可能下雨或封路？"
    "一般導航的預估時間是群體平均，不知道個別騎士在彎道與坡道的騎法；天氣、日落、路況、加油站又分散在不同平台，"
    "騎士要自己換算抵達某一段路時的狀況。我們的定位是個人化的出發前決策輔助，不做事故預測，也不宣稱能降低事故率。"))
callout(s, 0.6, 1.6, 12.1, 1.25, "騎士的問題",
        ["「照我的騎法，這趟山路幾點出發才能在天黑前回家？中途哪裡加油？哪一段可能下雨或封路？」"],
        size=17)
cards = [("導航時間是群體平均", "不知道個別騎士在彎道與坡道的騎法"),
         ("資料分散在不同平台", "天氣、日落、路況、加油站，要自己換算「抵達該路段時」的狀況"),
         ("定位：出發前決策輔助", "不做事故預測，也不宣稱能降低事故率")]
for i, (h, d) in enumerate(cards):
    x = 0.6 + i * 4.1
    box(s, x, 3.2, 3.8, 3.4)
    circle_num(s, x + 0.25, 3.45, 0.6, str(i + 1), fill=TEAL)
    text(s, x + 0.25, 4.25, 3.3, 0.9, [dict(t=h, size=19, bold=True)], margin=0)
    text(s, x + 0.25, 5.1, 3.3, 1.4, [dict(t=d, size=15, color=MUTED)], margin=0)

# 4 Why not LLM alone
s = new_slide("1 · 問題", "只靠大型語言模型規劃行程並不可靠", notes=(
    "那為什麼不直接問大型語言模型？文獻顯示，在 TravelPlanner 基準中，GPT-4-Turbo 同時滿足所有限制的最終通過率只有 0.6%；"
    "RETAIL 中最強的既有模型也只有 1.0%。近期的多 Agent 規劃系統，例如 Vaiage 與 ROAM，已經把天氣、道路距離與營業時間帶進規劃，"
    "但對象是城市景點行程，沒有依個人速度推算各點的抵達時間。所以我們的方向是：讓語言模型負責理解與說明，"
    "數字交給外部的確定性工具計算，再由獨立的驗證機制檢查。"))
for i, (num, lab) in enumerate([("0.6%", "TravelPlanner：GPT-4-Turbo 同時滿足所有限制的最終通過率"),
                                ("1.0%", "RETAIL：最強的既有模型")]):
    x = 0.6 + i * 3.3
    box(s, x, 1.75, 3.0, 3.1, fill=PALE_ORANGE)
    text(s, x + 0.2, 2.0, 2.6, 1.2, [dict(t=num, size=54, bold=True, color=ORANGE)], margin=0)
    text(s, x + 0.2, 3.3, 2.6, 1.4, [dict(t=lab, size=14, color=INK)], margin=0)
box(s, 7.3, 1.75, 5.4, 3.1)
text(s, 7.55, 1.95, 4.9, 2.8, [
    dict(t="既有的多 Agent 規劃", size=18, bold=True),
    dict(t="Vaiage、ROAM 已把天氣、道路距離與營業時間帶進規劃", size=15, bullet=True),
    dict(t="對象是城市景點行程", size=15, bullet=True),
    dict(t="沒有依個人速度推算各點抵達時間", size=15, bullet=True)], margin=0)
b = box(s, 0.6, 5.25, 12.1, 1.35, fill=ASPHALT)
shape_text(b, [dict(t="我們的方向：語言模型負責理解與說明，數字由確定性工具計算，再由獨立驗證檢查",
                    size=19, bold=True, color=WHITE)])

# 5 Research questions
s = new_slide("1 · 研究問題", "兩個研究問題", notes=(
    "依照這個方向，我們定了兩個研究問題。研究問題一：依路段類別的個人配速表估計騎乘時間，誤差有多大？在山路與沒騎過的路上，"
    "和單一平均速度、路線引擎的時間相比如何？由 E1 Lite 回答。研究問題二：AI Agent 結合確定性工具與獨立驗證機制，"
    "能否提高重機旅遊行程規劃的可行性？由 E2 回答。要先說明的是，E1 Lite 分開報告各個比較對象，"
    "我們不宣稱個人配速比 Google Maps 或一般導航準。"))
for i, (tag, q, exp) in enumerate([
        ("RQ1", "依路段類別的個人配速表估計騎乘時間，誤差有多大？在山路段與沒騎過的路上，和單一平均速度、路線引擎的時間相比如何？", "E1 Lite"),
        ("RQ2", "AI Agent 結合確定性工具與獨立驗證機制，能否提高重機旅遊行程規劃的可行性？", "E2")]):
    x = 0.6 + i * 6.15
    box(s, x, 1.7, 5.95, 3.9)
    circle_num(s, x + 0.3, 1.95, 0.9, tag, size=18)
    text(s, x + 0.3, 3.0, 5.35, 1.9, [dict(t=q, size=17)], margin=0)
    b = box(s, x + 0.3, 4.85, 2.2, 0.5, fill=TEAL)
    shape_text(b, [dict(t="→ " + exp, size=15, bold=True, color=WHITE)])
text(s, 0.6, 5.95, 12.1, 0.8, [dict(
    t="E1 Lite 分開報告單一平均速度、個人配速與路線引擎的時間；本專題不宣稱個人配速比 Google Maps 或一般導航準。",
    size=14, color=MUTED)], margin=0)

# 6 Requirements
s = new_slide("2 · 需求與範圍", "功能需求與非功能需求", notes=(
    "功能需求有七項，都是 Must：自然語言行程描述加表單、由路線引擎產生實際道路路線；"
    "在介面上傳歷史 GPX 並更新 Profile；輸出典型與保守的抵達時間；查各段抵達時段的降雨機率，以及當天的天黑時間；檢查沿線加油與封路；"
    "用規則一到五驗證並在必要時重新規劃；最後用 Streamlit 呈現。"
    "右邊是四個重要的非功能需求：數字要可追溯、私有資料不送第三方、資料不足就回報 UNKNOWN、模擬資料必須標示來源。"))
rows = [["ID", "需求（MVP 版本）", "範圍"],
        ["FR1", "自然語言行程描述＋表單；路線引擎產生實際道路路線；來回／單向；缺條件時追問", "Must"],
        ["FR2", "介面上傳歷史 GPX：以內容去重複、更新 Profile、顯示涵蓋度", "Must"],
        ["FR3", "各點的典型與保守抵達時間（保守估計不是 P90）", "Must"],
        ["FR4", "依各段抵達時間，查降雨機率與天黑時間（民用暮光終）", "Must"],
        ["FR5", "沿線加油站與逐段油量；封路以情境檔提供並標示來源", "Must"],
        ["FR6", "驗證規則 1–5；必要時重新規劃；無解時說明原因", "Must"],
        ["FR7", "Streamlit：Profile 區塊與三個畫面，附出處", "Must"],
        ["FR8", "騎乘中 MQTT 定位與語音提醒", "Won't"]]
table(s, 0.6, 1.6, 8.3, [0.75, 6.6, 0.95], rows, size=12, row_h=0.56)
for i, (h, d) in enumerate([("NFR1 可追溯", "每個時間、距離、機率都來自工具輸出"),
                            ("NFR2 隱私", "私有 GPX 與住家位置不送第三方"),
                            ("NFR4 不猜測", "API 失敗或資料缺漏時標 UNKNOWN"),
                            ("NFR5 標示來源", "模擬資料與真實事件分開呈現")]):
    y = 1.6 + i * 1.27
    box(s, 9.2, y, 3.5, 1.1, fill=PALE_TEAL)
    text(s, 9.38, y + 0.1, 3.15, 0.95, [dict(t=h, size=15, bold=True, color=TEAL),
                                        dict(t=d, size=13)], margin=0)

# 7 Scope reduction
s = new_slide("2 · 需求與範圍", "從 Proposal 到 MVP：已接受的範圍縮減", notes=(
    "Proposal 階段的完整設計估計大約 33 人日，超出一學期可以做完的量，所以我們做了範圍縮減，Must 估計收斂到 18.5 到 23 人日。"
    "Proposal 的五個 Agent 功能分工架構收斂為單一 Planner 加確定性工具加獨立 Validator，因為配速、天氣、補給本來就是確定性的計算；"
    "LightGBM 的分位數與 P90 改成配速表加安全餘裕；Google Maps 不是必要依賴，路線改用公開的 Valhalla；E3 不做、E4 併入 Demo。"
    "不變的是：規劃與驗證分離、用獨立的 Oracle 評分、不宣稱降低事故率，以及隱私處理。"))
# W-SLIDES-FINAL (D-102): the Proposal's verification Agent used fixed rules, not an LLM
# (docs/proposal/source/slides.md line 141), so the left box no longer says "LLM".
pairs = [("五 Agent 功能分工架構", "單一 Planner LLM＋確定性工具＋獨立 Validator"),
         ("LightGBM 分位數、P90", "配速表＋安全餘裕（ETA_safe，不是百分位數）"),
         ("279 趟全量處理", "現有 21 趟 GPX（配速 16、保留 4、排除 1）"),
         ("Google Maps 作為依賴", "公開 Valhalla 路線引擎（OpenStreetMap 圖資）"),
         ("E3 歷史封路回測、E4 案例研究", "E3 不做；E4 併入 Demo")]
text(s, 0.6, 1.5, 5.4, 0.4, [dict(t="Proposal", size=16, bold=True, color=MUTED)], margin=0)
text(s, 6.9, 1.5, 5.8, 0.4, [dict(t="MVP（現況）", size=16, bold=True, color=ORANGE)], margin=0)
for i, (a, b2) in enumerate(pairs):
    y = 1.95 + i * 0.78
    bx = box(s, 0.6, y, 5.4, 0.64)
    shape_text(bx, [dict(t=a, size=14, color=MUTED, align=PP_ALIGN.LEFT)], align=PP_ALIGN.LEFT, margin=0.15)
    arrow(s, 6.1, y + 0.32, 6.8, y + 0.32, color=ORANGE)
    bx = box(s, 6.9, y, 5.8, 0.64, fill=PALE_ORANGE)
    shape_text(bx, [dict(t=b2, size=14, bold=True, align=PP_ALIGN.LEFT)], align=PP_ALIGN.LEFT, margin=0.15)
callout(s, 0.6, 5.9, 12.1, 0.8, "保留不變",
        ["規劃與驗證分離 · E2 以獨立 Oracle 評分 · 不宣稱降低事故率 · 隱私處理 · 期末必繳項目"],
        fill=PALE_TEAL, head_color=TEAL, size=13)

# 8 Architecture
s = new_slide("3 · 架構", "系統架構：對應課程框架的八個模組", notes=(
    "這是對應課程框架的八個模組。一，使用者是在台灣騎重機旅遊的騎士；二，在 Trip Planner 畫面輸入行程描述與表單，歷史 GPX 在 Profile 區塊上傳；"
    "三，單一 Planner 負責理解、追問、重新規劃與說明，獨立的 Validator 檢查規則並決定計畫狀態；四，資料取得；五，分析引擎，全部是確定性的 Python 工具；"
    "六，領域知識，包括知識庫與公路地標詞彙表；七，決策與建議；八，輸出與互動：寬版頁面右側的 Trip Result 區，"
    "其中的圖由 Presentation Module 畫出，它只呈現 Validator 已經算出的結果，不另外做判定。"
    "要誠實說明：演算法第 08 行原本設計由 Planner 規劃工具呼叫，這一項依專題負責人的決定提前放掉，沒有實作；"
    "現在由主程式在路線解析之後以固定順序呼叫工具。"))
# W-SLIDES-VIS (D-100): a layered diagram; the relations follow DESIGN.md section 3 (the table of
# the modules and their implementation): the main program (planner/run.py) calls the Planner steps,
# the tools in a fixed order and the Validator; the Planner does not choose or call tools; the
# knowledge base reaches only EXPLAIN, the vocabulary UNDERSTAND and the route resolution.


def mod(x, y, w, h, num, head, lines, fill=WHITE, line=LINE, color=INK, sub=MUTED, size=12):
    box(s, x, y, w, h, fill=fill, line=line)
    circle_num(s, x + 0.1, y + 0.08, 0.4, num, size=13)
    text(s, x + 0.58, y + 0.1, w - 0.68, 0.36, [dict(t=head, size=14, bold=True, color=color)], margin=0)
    text(s, x + 0.14, y + 0.5, w - 0.28, h - 0.55, [dict(t=t, size=size, color=sub, after=2) for t in lines],
         margin=0)


# user layer: the rider and the two zones of the Streamlit page
mod(0.6, 1.55, 2.4, 0.95, "①", "使用者與情境", ["在台灣騎重機旅遊的騎士"])
arrow(s, 3.0, 2.02, 3.3, 2.02)
mod(3.3, 1.55, 4.45, 0.95, "②", "問題輸入（Streamlit 左側 Mission Input）",
    ["行程描述＋表單；歷史 GPX 在 Profile 區塊上傳"], line=INK)
mod(8.05, 1.55, 4.65, 0.95, "⑧", "輸出與互動（Streamlit 右側 Trip Result 區）",
    ["兩個分頁；Presentation Module 只呈現結果"], fill=PALE_TEAL, line=TEAL)
# ③ Planner & Reasoning: Planner (LLM), main program, Validator
box(s, 0.5, 2.68, 9.35, 1.62, fill=WHITE, line=LINE)
circle_num(s, 0.6, 2.74, 0.4, "③", size=13)
text(s, 1.08, 2.76, 5.0, 0.36, [dict(t="Planner & Reasoning", size=14, bold=True)], margin=0)
# W-SLIDES-MODEL (D-105): the model of the Planner (PD-5; planner/llm/budget.py MODEL)
fbox(0.6, 3.15, 2.75, 1.05, [dict(t="Planner（單一 LLM）", bold=True, size=14, color=DARK_ORANGE, after=0),
                             dict(t="claude-sonnet-5-5（Anthropic API）", size=11, color=DARK_ORANGE),
                             dict(t="UNDERSTAND・REPLAN・EXPLAIN", size=11), "由主程式呼叫；不選擇工具"],
     fill=PALE_ORANGE, line=ORANGE, margin=0.04)
arrow(s, 3.65, 3.5, 3.35, 3.5)
arrow(s, 3.35, 3.85, 3.65, 3.85)
fbox(3.65, 3.15, 2.95, 1.05, [dict(t="主程式（Orchestrator）", bold=True, size=14),
                              dict(t="planner/run.py", mono=True), "以固定順序呼叫工具與 Validator"],
     fill=CARD, line=GREY)
arrow(s, 4.3, 2.5, 4.3, 3.15)
label(4.36, 2.76, "規劃請求")
arrow(s, 6.6, 3.67, 6.95, 3.67)
fbox(6.95, 3.15, 2.8, 1.05, [dict(t="Validator（不含 LLM）", bold=True, size=14),
                             "規則 1–5：PASS／FAIL／UNKNOWN", "計畫狀態與候選排序"],
     fill=ASPHALT, color=WHITE, size=11, margin=0.04)
arrow(s, 9.75, 3.67, 10.15, 3.67)
mod(10.15, 3.15, 2.55, 1.15, "⑦", "決策與建議", ["計畫狀態、UNKNOWN 項目", "典型／保守抵達時間"],
    line=TEAL)
arrow(s, 11.42, 3.15, 11.42, 2.5)
# ⑥ Domain Knowledge and ⑤ Analytics Engine
mod(0.6, 4.45, 2.85, 0.95, "⑥", "Domain Knowledge", ["知識庫（附出處）→ EXPLAIN", "詞彙表 → UNDERSTAND、路線解析"],
    size=11)
arrow(s, 3.05, 4.45, 3.9, 4.2)
box(s, 3.65, 4.45, 9.05, 0.95, fill=WHITE, line=LINE)
circle_num(s, 3.75, 4.5, 0.4, "⑤", size=13)
text(s, 4.23, 4.52, 8.3, 0.36, [dict(t="Analytics Engine：確定性 Python 工具，由主程式以固定順序呼叫", size=14,
                                     bold=True)], margin=0)
arrow(s, 5.1, 4.2, 5.1, 4.45)
for i, t in enumerate(["路線解析", "Profile 管理", "配速與 ETA", "天氣與日照", "油量", "路況事件"]):
    fbox(3.75 + i * 1.49, 4.93, 1.39, 0.4, [t], fill=CARD, line=GREY, margin=0.02)
# ④ data
arrow(s, 8.0, 5.4, 8.0, 5.65, both=True)
box(s, 0.6, 5.65, 12.1, 0.7, fill=WHITE, line=LINE)
circle_num(s, 0.7, 5.8, 0.4, "④", size=13)
text(s, 1.18, 5.84, 1.4, 0.36, [dict(t="資料取得", size=14, bold=True)], margin=0)
for i, t in enumerate(["歷史 GPX", "路線快照", "氣象署預報與日出日沒", "加油站快照", "路況情境檔"]):
    fbox(2.65 + i * 1.99, 5.79, 1.89, 0.42, [t], fill=CARD, line=GREY, margin=0.02)
text(s, 0.6, 6.45, 12.1, 0.5, [dict(
    t="第 08 行 PLANNER_ACQUIRE（由 Planner 規劃工具呼叫）依專題負責人 2026-12-05 的決定（D-61）提前放掉，沒有實作；工具由主程式以固定順序呼叫。",
    size=12, color=MUTED)], margin=0)

# 9 Components
s = new_slide("3 · 架構", "一個 Planner、七個確定性工具、一個獨立 Validator", notes=(
    "元件上，Planner 是系統裡唯一的語言模型，只做三件事：UNDERSTAND 理解行程、REPLAN 重新安排休息與加油、EXPLAIN 產生說明。"
    "計畫裡的數值不由 Planner 填，而是由主程式從工具輸出填入。中間是七個確定性工具：路線、配速與 ETA、天氣、日照、加油站與油量、路況事件，以及知識庫檢索。"
    "右邊的 Validator 不含語言模型，負責規則一到五與計畫狀態，Planner 不能略過或改寫它的結果。資料不足時一律回報 UNKNOWN，不猜測補值。"))
b = box(s, 0.6, 1.7, 3.3, 4.2, fill=PALE_ORANGE)
text(s, 0.85, 1.9, 2.9, 3.9, [dict(t="Planner", size=22, bold=True, color=ORANGE),
                              dict(t="唯一的 LLM", size=14, color=MUTED, after=2),
                              # W-SLIDES-MODEL (D-105): the model of the Planner (PD-5)
                              dict(t="claude-sonnet-5-5", size=14, bold=True, color=DARK_ORANGE, after=0),
                              dict(t="經 Anthropic API 呼叫", size=13, color=MUTED, after=12),
                              dict(t="UNDERSTAND", size=15, bold=True, bullet=True),
                              dict(t="REPLAN（只調休息與加油）", size=14, bullet=True),
                              dict(t="EXPLAIN（說明）", size=14, bullet=True, after=12),
                              dict(t="數值由主程式從工具輸出填入，不由 Planner 填", size=13, color=MUTED)],
     margin=0)
tools = ["路線（快照／國道檢查）", "配速與 ETA", "天氣（氣象署預報）", "日照（民用暮光終）",
         "加油站與油量", "路況事件（標示來源）", "知識庫檢索"]
text(s, 4.35, 1.6, 4.6, 0.4, [dict(t="確定性工具（Python）", size=15, bold=True, color=TEAL)], margin=0)
for i, t in enumerate(tools):
    bx = box(s, 4.35, 2.05 + i * 0.55, 4.6, 0.46, fill=PALE_TEAL)
    shape_text(bx, [dict(t=t, size=13, align=PP_ALIGN.LEFT)], align=PP_ALIGN.LEFT, margin=0.15)
arrow(s, 3.95, 3.8, 4.3, 3.8)
arrow(s, 9.0, 3.8, 9.35, 3.8)
box(s, 9.4, 1.7, 3.3, 4.2, fill=ASPHALT)
text(s, 9.65, 1.9, 2.9, 3.9, [dict(t="Validator", size=22, bold=True, color=WHITE),
                              dict(t="不含 LLM", size=14, color=GREY, after=12),
                              dict(t="規則 1–5：PASS／FAIL／UNKNOWN", size=14, color=WHITE, bullet=True),
                              dict(t="計畫狀態與候選排序", size=14, color=WHITE, bullet=True),
                              dict(t="Planner 不能略過或改寫它的結果", size=14, color=WHITE, bullet=True)],
     margin=0)
text(s, 0.6, 6.15, 12.1, 0.6, [dict(t="設計原則：所有數字由確定性工具計算 · 規劃與驗證分離 · 資料不足回報 UNKNOWN · 模擬與真實分開標示",
                                    size=14, color=MUTED)], margin=0)

# 10 System Flow (Flowchart): the two Streamlit entries, the Planner (LLM) steps, the checks and the
# output. Facts: app/demo.py, app/main.py, app/mtc_demo/scripted.py, planner/llm/budget.py (MODEL),
# app/mtc_app/page.py, results.py, session.py, docs/final/ui-guide/index.html, DESIGN.md §3, §3.1;
# contract D-86 in docs/governance/records/worklog/20261214-system-flow.md.
s = new_slide("3 · 架構", "System Flow（Flowchart）：入口、LLM、判斷與輸出", notes=(
    "這一頁是整個系統的流程。左邊是兩個 Streamlit 入口：示範入口 app/demo.py 使用合成資料，Planner 的回覆是預先寫好的腳本，"
    "不呼叫模型，也不需要金鑰；正式入口 app/main.py 以 --config 指定設定檔啟動，金鑰存在時建立 Planner，經 Anthropic API 呼叫 claude-sonnet-5-5。"
    "兩個入口後面是同一條流程。橘色框是 Planner，也就是語言模型的三個步驟。UNDERSTAND 先理解需求；缺起點、來回或單向等條件時，"
    "在左側的 Mission Input 追問騎士，這是人機互動的部分。接著路線解析不經過語言模型：路線引擎、路線快照、國道檢查，"
    "失敗就在左側回報明確的錯誤。然後對每 15 分鐘一個的出發候選全部評估，計算配速、天氣、日照、油量與路況，交給 Validator；"
    "這些工具由主程式以固定順序呼叫，不由 Planner 規劃。如果沒有可用的計畫，就由 REPLAN 重新規劃，最多兩次，而且只能調整休息與加油；"
    "用盡仍沒有可行解，就輸出不可行報告，說明原因與替代方案。有可用計畫時，先用固定模板說明，再附上 EXPLAIN 的補充說明，"
    "但只有通過規則五的可追溯檢查才會附加。結果顯示在右側 Trip Result 區的兩個分頁：Trip Result 與 Validation & Replanning；"
    "不可行報告也顯示在這兩個分頁。"))



# W-SLIDES-VIS (D-100): horizontal main flow by stage; the human interaction, the error exits and
# the REPLAN loop below it. Colours: orange = Planner (LLM), grey = deterministic, ASPHALT =
# Validator / checks, TEAL = result output; white = the interface (Mission Input) and error exits.
DET = dict(fill=CARD, line=GREY)
LLM_BOX = dict(fill=PALE_ORANGE, line=ORANGE)
VAL_BOX = dict(fill=ASPHALT, color=WHITE)
OUT_BOX = dict(fill=PALE_TEAL, line=TEAL)
EXIT_BOX = dict(fill=WHITE, line=MUTED, margin=0.04)
LLM_TAG = dict(t="Planner（LLM）", bold=True, color=DARK_ORANGE)
C1, C2, C3, C4, C5, C6 = 0.6, 3.15, 4.9, 6.65, 8.65, 10.45      # column left edges
W1, W2, W3, W4, W5, W6 = 2.3, 1.5, 1.5, 1.75, 1.55, 2.25
MT, MH = 1.9, 1.4                                              # main row
MB, MC = MT + MH, MT + MH / 2
LT = 4.05                                                      # lower region, first row
for x, w, t in [(C1, W1, "01 INPUT"), (C2, W2, "02 UNDERSTAND"), (C3, C4 + W4 - C3, "03 ANALYTICS（無 LLM）"),
                (C5, W5, "04 VALIDATION"), (C6, W6, "05 OUTPUT")]:
    st = box(s, x, 1.45, w, 0.32, fill=WHITE, line=LINE, radius=0.3)
    shape_text(st, [dict(t=t, size=11, bold=True, color=MUTED)], margin=0.02)
box(s, C2 - 0.08, 3.72, C5 + W5 - C2 + 0.16, 2.5, fill=WHITE, line=LINE)    # lower region
text(s, C2 + 0.05, 5.4, 3.2, 0.7, [dict(t="主流程下方：", size=12, bold=True, color=MUTED, after=0),
                                    dict(t="人機互動・例外出口・REPLAN 迴圈", size=12, bold=True, color=MUTED)],
     margin=0)
# 01 INPUT: one starting point, the two entries kept apart
box(s, C1, MT, W1, 3.0, fill=WHITE, line=INK)
text(s, C1 + 0.12, MT + 0.06, W1 - 0.24, 0.55, [dict(t="Mission Input", size=13, bold=True, after=0),
                                                 dict(t="兩個入口，同一條流程", size=11, color=MUTED)], margin=0)
# W-SLIDES-FINAL (D-102): the start commands moved to the speaker notes
fbox(C1 + 0.1, 2.5, W1 - 0.2, 1.1, [dict(t="示範入口（合成資料）", bold=True), "Planner 是腳本",
                                   "不呼叫模型・不需要金鑰"], fill=WHITE, line=LINE, margin=0.04)
# W-SLIDES-MODEL (D-105): the model name is back on the slide; the start commands stay in the notes
fbox(C1 + 0.1, 3.7, W1 - 0.2, 1.1, [dict(t="正式入口", bold=True), "Planner 經 Anthropic API",
                                   dict(t="呼叫 claude-sonnet-5-5", bold=True, color=DARK_ORANGE)],
     fill=WHITE, line=LINE, margin=0.04)
arrow(s, C1 + W1, MC, C2, MC)
# main row
fbox(C2, MT, W2, MH, [dict(t="UNDERSTAND", bold=True), LLM_TAG, "理解行程描述"], **LLM_BOX)
arrow(s, C2 + W2, MC, C3, MC)
fbox(C3, MT, W3, MH, [dict(t="路線解析", bold=True), "路線引擎", "路線快照", "國道檢查"], **DET)
arrow(s, C3 + W3, MC, C4, MC)
fbox(C4, MT, W4, MH, [dict(t="評估全部候選", bold=True), "每 15 分鐘一個", "不截斷", "配速・天氣・日照", "油量・路況"],
     **DET)
arrow(s, C4 + W4, MC, C5, MC)
fbox(C5, MT, W5, MH, [dict(t="Validator", bold=True), "規則 1–4", "（無 LLM）", dict(t="有可用計畫？", bold=True)],
     **VAL_BOX)
arrow(s, C5 + W5, 2.3, C6, 2.3)
label(C5 + W5 + 0.02, 1.98, "是", w=0.25)
# 05 OUTPUT: template first, EXPLAIN only after rule 5, then the two tabs of the Trip Result zone
fbox(C6, MT, W6, 0.85, ["固定模板先出（無 LLM）", dict(t="＋ EXPLAIN 補充說明", bold=True), LLM_TAG], **LLM_BOX)
arrow(s, C6 + W6 / 2, MT + 0.85, C6 + W6 / 2, 2.95)
fbox(C6, 2.95, W6, 0.7, [dict(t="規則 5 可追溯檢查", bold=True), "EXPLAIN 通過才附加"], **VAL_BOX)
arrow(s, C6 + W6 / 2, 3.65, C6 + W6 / 2, 3.85)
box(s, C6, 3.85, W6, 2.35, fill=WHITE, line=TEAL)
text(s, C6 + 0.1, 3.89, W6 - 0.2, 0.3, [dict(t="Trip Result 區：兩個分頁", size=12, bold=True, color=TEAL)],
     margin=0)
fbox(C6 + 0.08, 4.3, W6 - 0.16, 0.8, [dict(t="Trip Result", bold=True), "分頁"],
     fill=TEAL, color=WHITE, size=12, margin=0.04)
fbox(C6 + 0.08, 5.25, W6 - 0.16, 0.8, [dict(t="Validation & Replanning", bold=True), "分頁"],
     fill=TEAL, color=WHITE, size=12, margin=0.04)
# below the main row: clarification (human interaction), error exits, REPLAN loop
arrow(s, C2 + 0.75, MB, C2 + 0.75, LT)
label(C2 + 0.8, 3.38, "缺條件")
fbox(C2, LT, W2, 1.05, [dict(t="追問騎士", bold=True), "（人機互動）", dict(t="左側 Mission Input", size=11),
                       "回覆後繼續"], **EXIT_BOX)
arrow(s, C2 + W2, 4.9, C3 - 0.125, 4.9, head=False)          # the reply joins the flow before
arrow(s, C3 - 0.125, 4.9, C3 - 0.125, MC + 0.05)               # the route resolution
arrow(s, C3 + 0.75, MB, C3 + 0.75, LT)
label(C3 + 0.8, 3.38, "路線錯誤")
fbox(C3, LT, W3, 1.05, [dict(t="路線錯誤", bold=True), "明確錯誤", dict(t="左側 Mission Input", size=11),
                       "不進入評估"], **EXIT_BOX)
arrow(s, C4 + 0.45, MB, C4 + 0.45, 5.3)
label(C4 + 0.5, 3.38, "評估失敗")
fbox(C4, 5.3, W4, 0.8, [dict(t="評估失敗", bold=True), "不宣稱最晚出發時間"], **EXIT_BOX)
RX = C5 + W5 / 2
arrow(s, RX, MB, RX, 3.95)
label(RX + 0.05, 3.4, "否")
fbox(C5, 3.95, W5, 1.0, [dict(t="REPLAN", bold=True), LLM_TAG, "最多 2 次", "只調休息與加油"], margin=0.04,
     **LLM_BOX)
LX = C4 + 1.45                                                  # the loop back to the evaluation
arrow(s, C5, 4.45, LX, 4.45, color=ORANGE, head=False)
arrow(s, LX, 4.45, LX, MB, color=ORANGE)
label(C4 + 0.72, 3.85, "重新評估", w=0.7, color=DARK_ORANGE)
arrow(s, RX, 4.95, RX, 5.3)
label(RX + 0.05, 4.98, "用盡")
fbox(C5, 5.3, W5, 0.8, [dict(t="不可行報告", bold=True), "原因與替代方案"], **OUT_BOX)
arrow(s, C5 + W5, 5.7, C6, 5.7)
# legend (left column, under the entries)
box(s, C1, 5.0, W1, 1.2, fill=WHITE, line=LINE)
text(s, C1 + 0.12, 5.06, W1 - 0.2, 1.1, [
    dict(runs=[dict(t="■ ", color=ORANGE), dict(t="Planner（LLM）")], size=12, after=0),
    dict(runs=[dict(t="■ ", color=GREY), dict(t="確定性運算（無 LLM）")], size=12, after=0),
    dict(runs=[dict(t="■ ", color=ASPHALT), dict(t="Validator／驗證")], size=12, after=0),
    dict(runs=[dict(t="■ ", color=TEAL), dict(t="結果輸出")], size=12, after=0),
    dict(runs=[dict(t="□ ", color=MUTED), dict(t="介面與例外出口")], size=12, after=0)], margin=0)
text(s, 0.6, 6.3, 12.1, 0.65, [
    dict(t="工具由主程式以固定順序呼叫，不由 Planner 選擇（D-61）；示範入口的 Planner 步驟是腳本，不呼叫模型。",
         size=12, color=MUTED, after=2),
    dict(t="例外出口：路線錯誤 · 評估失敗（不宣稱最晚出發時間）· 不可行報告 · 最終輸出未通過規則 5（不顯示計畫狀態）。",
         size=12, color=MUTED)], margin=0)

# 11 Rules
s = new_slide("3 · 架構", "驗證規則 1–5 與計畫狀態", notes=(
    "Validator 有五條規則。規則一日照：保守抵達時間不能晚於民用暮光終與期限。規則二油量：從出發油量逐段扣除，每個檢查點都要高於安全保留油量，"
    "抵達加油站時要在營業時間內。規則三天氣是本專題自訂的策略：單向看最後 20% 的距離，來回看整段回程，有高降雨機率路段就是 FAIL。"
    "這裡的 70% 門檻我們稱為高降雨機率提醒，是專題自訂、沒有驗證過的設定，不是氣象署的警特報。規則四路況：沒有事件來源時是 UNKNOWN，不能預設為 PASS。"
    "規則五可追溯：說明裡的數字必須出現在工具輸出中。計畫狀態有三種；因為沒有即時路況來源，真實日期的規則四是 UNKNOWN，所以計畫最多是 CONDITIONAL，"
    "這是刻意的設計結果。"))
rows = [["規則", "PASS 的條件（摘要）", "UNKNOWN"],
        ["1 日照", "終點 ETA_safe ≤ min(民用暮光終, 期限)；來回檢查回到出發點", "取不到暮光終且未超過期限"],
        ["2 油量", "逐段剩餘油量 ≥ 安全保留；抵達加油站時在營業時間內", "缺油箱容量、油耗或營業時間"],
        ["3 天氣\n（自訂）", "範圍內沒有高降雨機率路段；單向看最後 20% 距離，來回看整段回程", "範圍內有路段沒有降雨機率"],
        ["4 路況", "路線上沒有封閉或管制事件", "沒有事件來源（不得預設 PASS）"],
        ["5 可追溯", "數值由工具輸出填入；說明中的數字都出現在工具輸出", "只有 PASS／FAIL"]]
table(s, 0.6, 1.6, 8.6, [1.15, 4.75, 2.7], rows, size=12, row_h=0.72)
for i, (st, d, f) in enumerate([("FEASIBLE", "所有規則 PASS", TEAL),
                                ("CONDITIONAL", "沒有 FAIL，至少一條 UNKNOWN；逐條列出要自行確認的事", DARK_ORANGE),
                                ("INFEASIBLE", "至少一條 FAIL；只說明原因與替代方案", ASPHALT)]):
    y = 1.6 + i * 1.12
    bx = box(s, 9.5, y, 3.2, 0.98, fill=f)
    text(s, 9.65, y + 0.08, 2.9, 0.85, [dict(t=st, size=15, bold=True, color=WHITE),
                                        dict(t=d, size=11, color=WHITE)], margin=0)
text(s, 9.5, 5.0, 3.2, 1.5, [dict(t="沒有即時路況來源 → 規則 4 UNKNOWN → 計畫最多 CONDITIONAL（刻意的設計結果）",
                                  size=12, color=MUTED)], margin=0)
text(s, 0.6, 6.15, 12.1, 0.7, [dict(
    t="降雨機率 ≥70% 稱為「高降雨機率提醒」：本專題自訂、沒有經過驗證，不是氣象署的警特報；降雨機率是整個預報時段的數值，不是抵達那一刻的預報。",
    size=12, color=MUTED)], margin=0)

# 12 Data
s = new_slide("4 · 資料", "資料來源與隱私", notes=(
    "資料來源有八類。騎士自己的 BMW Motorrad Connected GPX，用來建立配速表，它不進版控，也不送第三方。路線由公開的 Valhalla 路線引擎以 OpenStreetMap 圖資計算，"
    "對外請求只用公開地標。另外有公路與地標詞彙表、中央氣象署的鄉鎮預報與日出日沒時刻、中油加油站的靜態快照、鄉鎮界線，以及路況事件的情境檔，每一筆都標示是模擬還是真實。"
    "隱私上，送給語言模型的只有騎士輸入的行程文字、結構化條件，以及不含座標與軌跡點的工具輸出。要特別說明，live 模式的路線請求會離開使用者的電腦，"
    "所以我們不宣稱檔案只留在使用者的電腦上。"))
srcs = [("騎士 GPX", "BMW Motorrad Connected；不進版控、不送第三方"),
        ("路線引擎", "公開 Valhalla，OpenStreetMap 圖資；只送公開地標"),
        ("公路與地標詞彙表", "VOCAB-v1：8 條公路、11 個地標"),
        ("氣象署 鄉鎮預報", "opendata.cwa.gov.tw；超出涵蓋期間為 UNKNOWN"),
        ("氣象署 日出日沒", "民用暮光終"),
        ("中油加油站快照", "data.gov.tw；2024-05-24 版，不含台塑"),
        ("鄉鎮界線", "國土測繪中心；在本機對應，不送出座標"),
        ("路況事件情境檔", "每筆標示 simulated 或 real")]
for i, (h, d) in enumerate(srcs):
    col, row = i % 4, i // 4
    x, y = 0.6 + col * 3.1, 1.65 + row * 1.95
    box(s, x, y, 2.85, 1.7)
    circle_num(s, x + 0.18, y + 0.18, 0.45, str(i + 1), fill=TEAL, size=13)
    text(s, x + 0.75, y + 0.2, 2.0, 0.5, [dict(t=h, size=14, bold=True)], margin=0)
    text(s, x + 0.18, y + 0.75, 2.5, 0.9, [dict(t=d, size=12, color=MUTED)], margin=0)
callout(s, 0.6, 5.6, 12.1, 1.1, "隱私（NFR2）",
        ["送給語言模型的只有行程文字、結構化條件，以及不含座標與軌跡點的工具輸出。live 模式的路線請求會離開使用者的電腦，本系統不宣稱檔案只留在使用者的電腦上。"],
        size=13)

# 13 GPX pipeline
s = new_slide("4 · 資料", "GPX 處理流程與歷史 GPX 保存區", notes=(
    "GPX 的處理分六步。第一，裁掉每一趟起訖附近的路段，保護住家與工作地點；第二，清理車速跳點並平滑；第三，分離移動時間與停留時間；"
    "第四，切段，並依軌跡幾何的曲率把路段分成 C1、C2、C3 三類；第五，新的檔案以內容去重複，接續編號併入行程清單；第六，用配速行程重建配速表，並顯示涵蓋度摘要。"
    "歷史 GPX 保存區支援多檔上傳與之後再加，資料不一致時 fail closed。這部分的驗收只用合成 GPX；以真實 GPX 經介面上傳與 Profile 更新，目前是 NOT RUN。"))
steps = ["裁掉起訖附近\n（隱私）", "清理車速跳點\n並平滑", "分離移動\n與停留時間", "切段＋曲率分類\nC1／C2／C3",
         "以內容去重複\n併入行程清單", "重建配速表\n＋涵蓋度摘要"]
for i, t in enumerate(steps):
    x = 0.6 + i * 2.05
    bx = box(s, x, 2.0, 1.85, 1.6, fill=PALE_ORANGE if i in (0, 5) else CARD)
    shape_text(bx, [dict(t=t, size=14, bold=True)])
    circle_num(s, x + 0.68, 1.55, 0.5, str(i + 1), size=13)
    if i < 5:
        arrow(s, x + 1.86, 2.8, x + 2.04, 2.8)
for i, (h, d) in enumerate([("多檔上傳、之後再加", "不設最少檔數；資料不足時結果為 UNKNOWN 並說明還缺什麼"),
                            ("fail closed", "保存區不一致或中途失敗時拒絕，不以猜測繼續"),
                            ("現況", "已實作，以合成 GPX 測試；以真實 GPX 經介面上傳 NOT RUN")]):
    x = 0.6 + i * 4.1
    box(s, x, 4.15, 3.8, 2.3)
    text(s, x + 0.25, 4.35, 3.3, 2.0, [dict(t=h, size=17, bold=True, color=TEAL),
                                       dict(t=d, size=14)], margin=0)

# 14 Pace and ETA
s = new_slide("4 · 配速與 ETA", "配速表、ETA 與安全餘裕", notes=(
    "配速表很單純：每個曲率類別只有兩個數字，移動速度的中位數，以及短停留與移動時間的比例。短停留是 3 秒以上、未滿 180 秒的停等，例如紅燈與車流；"
    "180 秒以上的長停留，例如休息、加油、拍照，不進配速表，要在規劃時安排。典型抵達時間 ETA_typ 是出發時間加上累計騎乘時間與排入的休息；"
    "保守估計 ETA_safe 再加上餘裕係數乘以累計騎乘時間。餘裕係數用留一趟的方式取得，是描述性的設定值。"
    "這裡要強調：ETA_safe 是加了安全餘裕的保守估計，不是 P90，不是任何百分位數，也沒有覆蓋率的保證。"))
box(s, 0.6, 1.65, 6.0, 2.8, fill=ASPHALT)
text(s, 0.85, 1.85, 5.6, 2.5, [dict(t=l, size=15, mono=True, color=WHITE, after=4) for l in [
    "typ_mov(s)   = length(s) ÷ speed(c)",
    "stop_allow(s)= stop_ratio(c) × typ_mov(s)",
    "typ_ride(s)  = typ_mov(s) + stop_allow(s)",
    "RIDE(k)      = Σ(s ≤ k) typ_ride(s)",
    "ETA_typ(k)   = 出發 + RIDE(k) + BREAK(k)",
    "ETA_safe(k)  = ETA_typ(k)",
    "             + margin_coeff × RIDE(k)"]], margin=0)
# Illustrative timeline (D-101): 08:00 + ride 180 + break 30 -> ETA_typ 11:30;
# margin 0.20 x ride 180 = 36 -> ETA_safe 12:06. The break is not multiplied by the margin.
box(s, 6.85, 1.65, 5.85, 2.8, fill=WHITE, line=LINE)
text(s, 7.05, 1.76, 5.45, 0.52, [
    dict(t="概念示例，非實驗數據", size=13, bold=True, color=DARK_ORANGE, after=0),
    dict(t="示例採預設餘裕 0.20（資料足夠時由留一趟算出）", size=13, color=MUTED, after=0)], margin=0)
TL_X, TL_W, TL_MIN = 7.05, 5.45, 246.0          # 180 ride + 30 break + 36 margin
def _tx(minutes):
    return TL_X + TL_W * minutes / TL_MIN
BAR_Y, BAR_H = 2.62, 0.5
X_RIDE, X_TYP, X_SAFE = _tx(180), _tx(210), _tx(246)
for x0, x1, fill, lines in [(TL_X, X_RIDE, TEAL, [dict(t="騎乘 180 分（移動＋短停留）", bold=True, color=WHITE)]),
                            (X_RIDE, X_TYP, GREY, [dict(t="休息", after=0), dict(t="30 分", after=0)]),
                            (X_TYP, X_SAFE, ORANGE, [dict(t="+36 分", bold=True, color=WHITE)])]:
    bar = box(s, x0, BAR_Y, x1 - x0, BAR_H, fill=fill, shape=MSO_SHAPE.RECTANGLE)
    shape_text(bar, lines, size=13, margin=0)
for x, y0, y1 in [(TL_X, 2.32, BAR_Y), (X_TYP, 2.32, BAR_Y), (X_SAFE, BAR_Y + BAR_H, 3.4)]:
    arrow(s, x, y0, x, y1, color=INK, width=1.0, head=False)
text(s, TL_X + 0.05, 2.3, 1.4, 0.27, [dict(t="08:00 出發", size=13, bold=True)], margin=0)
text(s, X_TYP - 1.45, 2.3, 1.4, 0.27, [dict(t="ETA_typ 11:30", size=13, bold=True,
                                             align=PP_ALIGN.RIGHT)], margin=0)
text(s, X_SAFE - 1.45, 3.17, 1.4, 0.27, [dict(t="ETA_safe 12:06", size=13, bold=True,
                                               color=DARK_ORANGE, align=PP_ALIGN.RIGHT)], margin=0)
arrow(s, TL_X, BAR_Y + BAR_H + 0.08, X_RIDE, BAR_Y + BAR_H + 0.08, color=ORANGE, width=1.5, head=False)
text(s, TL_X, BAR_Y + BAR_H + 0.12, 3.9, 0.27, [dict(t="× 0.20（只乘騎乘）= 36 分", size=13, bold=True,
                                                    color=DARK_ORANGE)], margin=0)
text(s, TL_X, 3.57, 5.45, 0.5, [
    dict(t="ETA_typ 11:30 = 08:00 + 騎乘 180 分 + 休息 30 分", size=13, after=0),
    dict(t="餘裕 36 分 = 0.20 × 騎乘 180 分；休息不乘餘裕", size=13, after=0)], margin=0)
lx = TL_X
for fill, t, w in [(TEAL, "騎乘（移動＋短停留）", 1.95), (GREY, "休息（長停留）", 1.45), (ORANGE, "安全餘裕", 1.0)]:
    box(s, lx, 4.1, 0.18, 0.18, fill=fill, shape=MSO_SHAPE.RECTANGLE)
    text(s, lx + 0.24, 4.07, w, 0.27, [dict(t=t, size=13, color=MUTED)], margin=0)
    lx += 0.24 + w + 0.15
box(s, 0.6, 4.6, 12.1, 0.75)
text(s, 0.8, 4.66, 11.7, 0.65, [
    dict(runs=[dict(t="配速表", bold=True), dict(t="：每個類別 C1／C2／C3 兩個數字（移動速度中位數、短停留比例）")],
         size=13, after=2),
    dict(runs=[dict(t="短停留 3 秒以上、未滿 180 秒", bold=True), dict(t="（紅燈、車流）計入配速表，作為停等寬放；"),
               dict(t="長停留 ≥180 秒", bold=True), dict(t="（休息、加油、拍照）不進配速表，規劃時安排")],
         size=13, after=0)], margin=0)
callout(s, 0.6, 5.5, 12.1, 1.15, "ETA_safe 不是 P90",
        ["ETA_safe 是加了安全餘裕的保守估計，不是 P90、不是任何百分位數，也沒有覆蓋率的保證。餘裕係數由留一趟取得，是描述性的設定值。"],
        size=14)

# 15 Domain knowledge
s = new_slide("4 · 領域知識", "知識庫與公路地標詞彙表", notes=(
    "領域知識有兩個部分。知識庫 KB-v1 有 10 筆，都是中央氣象署與政府資料開放平臺的公開說明，例如降雨機率的意義、民用暮光終的定義、山區不同高度的天氣差異。"
    "檢索很保守：只比對標籤與道路名稱是否完全相同，最多取三筆，不用向量或嵌入。語言模型用到的條目要標出代號，不在檢索結果中的代號一律 fail closed，"
    "而且只有說明通過規則五時才會附上出處。詞彙表 VOCAB-v1 有 8 條公路與 11 個地標，其中 6 個地標有路線錨點；出處是維基百科條目，不是公路主管機關的資料。"
    "知識庫是公開出處的摘要，不是我們查證過的事實；道路管制、休息與續航的知識還沒有取得，我們不宣稱知識庫已經足夠。"))
for i, (num, lab) in enumerate([("10", "KB-v1 條目：中央氣象署與政府資料開放平臺的公開說明"),
                                ("8＋11", "VOCAB-v1：8 條公路、11 個地標，其中 6 個有路線錨點（出處：維基百科條目，2026-12-04 取得）")]):
    y = 1.65 + i * 2.05
    box(s, 0.6, y, 4.6, 1.85, fill=PALE_ORANGE)
    text(s, 0.85, y + 0.12, 4.1, 0.9, [dict(t=num, size=40, bold=True, color=ORANGE)], margin=0)
    text(s, 0.85, y + 0.98, 4.1, 0.85, [dict(t=lab, size=13)], margin=0)
box(s, 5.5, 1.65, 7.2, 3.9)
text(s, 5.75, 1.85, 6.7, 3.6, [
    dict(t="檢索與出處", size=18, bold=True),
    dict(t="只比對 tags 與 road_names 中完全相同的字串；最多 3 筆；不用向量或嵌入", size=14, bullet=True),
    dict(t="關鍵字由主程式確定性產生，不經 LLM", size=14, bullet=True),
    dict(t="LLM 以 cited_doc_ids 標出用到的摘要；不在檢索結果中 → fail closed", size=14, bullet=True),
    dict(t="說明通過規則 5 才附加 citations", size=14, bullet=True),
    dict(t="條目不含數字字元，不會成為無法追溯的數值來源", size=14, bullet=True)], margin=0)
text(s, 0.6, 5.85, 12.1, 1.0, [dict(
    t="知識庫是公開出處的摘要，不是本專題查證的事實。缺口：道路管制資訊（規則 4 沒有對應條目）、休息、油量與續航的一般知識尚未取得；不寫成知識庫已經足夠。",
    size=13, color=MUTED)], margin=0)

# 16 Algorithm
s = new_slide("3 · 演算法", "Algorithm 1（節錄，行號 Pseudocode）", notes=(
    "這是 Algorithm 1 的節錄。第 01 行由 Planner 理解需求，第 02 行缺條件就追問；第 03、04 行的路線解析沒有語言模型，路線有錯就回報明確的錯誤，"
    "語言模型不會產生或修改路線。第 10 到 12 行對每個候選計算 ETA、從工具輸出填入計畫，再交給 Validator。第 17、18 行是重新規劃，最多兩次，"
    "而且只調整休息與加油。第 21 行沒有可行解時輸出不可行報告；第 24 行說明通過規則五才附加。"
    "設計上語言模型出現在第 01、08、18、23 行；實際執行的是第 01、18、23 行，第 08 行由 Planner 規劃工具呼叫，依專題負責人的決定提前放掉，沒有實作。"))
lines = [
    "01: ctx ← PLANNER_UNDERSTAND(Q, U, KB)          ▷ LLM",
    "02: if AMBIGUOUS(ctx) ≠ ∅ then return ASK_RIDER(…)",
    "03: route ← RESOLVE_ROUTE(ctx.route_request, GZ) ▷ no LLM",
    "04: if route is an error then return ROUTE_ERROR(route)",
    "08:   data ← PLANNER_ACQUIRE(route, ctx, D)   ▷ not built (D-61)",
    "10:     E ← PACE_TOOL(route, d, PT, ctx.breaks) ▷ not a P90",
    "11:     plan ← FILL_PLAN(d, E, data, ctx)  ▷ numbers from tools",
    "12:     V ← VALIDATE(plan)              ▷ PASS / FAIL / UNKNOWN",
    "17:   if best ≠ ∅ or replans = MAX_REPLANS then exit  ▷ = 2",
    "18:   next ← PLANNER_REPLAN(ctx, V_all)  ▷ breaks, refuelling",
    "21: if best = ∅ then return INFEASIBILITY_REPORT(…)",
    "24: if TRACEABLE(note) then text ← text + note   ▷ rule 5"]
box(s, 0.6, 1.6, 8.4, 5.05, fill=ASPHALT)
text(s, 0.8, 1.72, 8.05, 4.85, [dict(t=l, size=13, mono=True,
                                    color=(GREY if l.startswith("08") else WHITE), after=3)
                               for l in lines], margin=0)
box(s, 9.3, 1.6, 3.4, 5.05)
text(s, 9.5, 1.8, 3.0, 4.75, [
    dict(t="LLM 實際執行的位置", size=16, bold=True),
    dict(t="第 01、18、23 行（設計另有第 08 行，沒有實作）", size=13, after=10),
    dict(t="人機互動", size=16, bold=True),
    dict(t="第 02 行追問騎士", size=13, after=10),
    dict(t="沒有 LLM", size=16, bold=True),
    dict(t="第 03–04 行、第 09–15 行", size=13, after=10),
    dict(t="候選", size=16, bold=True),
    dict(t="每 15 分鐘一個，全部評估，不靜默截斷", size=13, after=10),
    dict(t="第 08 行現況", size=16, bold=True, color=ORANGE),
    dict(t="沒有實作（D-61 提前放掉），不是完成；輸入由主程式以固定順序建立", size=13)], margin=0)

# 17 Implementation
s = new_slide("5 · 實作", "實作：模組對應與測試", notes=(
    "實作上，程式在 src/moto_copilot 底下分成十一個套件：GPX 匯入與歷史保存區、路線、路段、配速、資料來源、Planner、Validator、計畫結果、知識庫、正式入口的組裝，以及資料契約。"
    "技術棧是 Python 3.11、Streamlit 1.67.0、jsonschema，語言模型透過 Anthropic 官方 SDK 使用 claude-sonnet-5-5，路線引擎是公開的 Valhalla。"
    "測試的數字要分清楚基線。現在的程式基線是 MVP+，pytest 是 17,538 個測試全部通過，這是實作的 gate 與合併後在本機 checkout 的執行，不是全新 checkout；"
    "在全新的 checkout 與全新的虛擬環境中照著 How to Run 的文字執行，是在前一個基線 B4 上做的，當時是 17,382 個全部通過。MVP+ 只改了介面的呈現層，src 底下的程式和 B4 相同。"
    "要說明的是，測試全部使用合成資料，不讀 GPX，也不呼叫 API。"))
rows = [["套件", "功能"],
        ["ingest/、history/", "GPX 匯入、裁切、切段；歷史 GPX 保存區"],
        ["routing/、routes/", "路線快照、國道檢查；切段、檢查點、鄉鎮對應"],
        ["pace/", "配速表、ETA、停等寬放、安全餘裕"],
        ["sources/", "氣象署、暮光終、加油站、油量、路況情境"],
        ["planner/", "主程式、候選評估、重新規劃、三個 LLM 步驟"],
        ["validator/、plan/", "規則 1–5、計畫狀態；結果 Schema 與固定文字"],
        ["kb/、product/", "知識庫與詞彙表；正式入口的設定與組裝"],
        ["app/", "Streamlit 介面（示範入口、正式入口）；Presentation Module"]]
table(s, 0.6, 1.6, 7.6, [2.4, 5.2], rows, size=12, row_h=0.56)
box(s, 8.5, 1.6, 4.2, 2.4, fill=PALE_ORANGE)
text(s, 8.75, 1.7, 3.7, 2.25, [dict(t="17,538", size=40, bold=True, color=ORANGE),
                               dict(t="pytest passed：MVP+（85a5c5a）", size=14, bold=True),
                               dict(t="實作的 gate 與合併後的本機 checkout，不是全新 checkout", size=11, color=MUTED),
                               dict(t="B4（058b19e）全新 checkout、全新 .venv：17,382 passed", size=11, color=MUTED),
                               dict(t="合成資料，不讀 GPX、不呼叫 API", size=11, color=MUTED)], margin=0)
chips = ["Python 3.11", "Streamlit 1.67.0", "jsonschema", "Anthropic SDK", "claude-sonnet-5-5", "Valhalla（OSM）"]
for i, c in enumerate(chips):
    col, row = i % 2, i // 2
    bx = box(s, 8.5 + col * 2.15, 4.3 + row * 0.7, 2.05, 0.55, fill=PALE_TEAL)
    shape_text(bx, [dict(t=c, size=13, bold=True, color=TEAL)])

# 18 UI
s = new_slide("5 · 實作", "介面：寬版的兩區版面", notes=(
    "介面用 Streamlit。現在的版本是 MVP+：寬版的頁面分成左右兩區。左邊是 Mission Input，放示範情境、騎士 Profile 與歷史 GPX、Trip Planner 的行程描述與表單，"
    "按下規劃之後，進度、追問與路線摘要也在左邊；右邊是 Trip Result 區，有 Trip Result 與 Validation & Replanning 兩個分頁。"
    "右邊的 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 由 Presentation Module 畫出；它只把 Validator 已經算出的結果畫成圖，不另外計算或改變任何判定，"
    "同樣的規則結果也以文字逐條列出。截圖是示範入口：合成資料與腳本化的 Planner，不呼叫任何 API，全頁標示「模擬」。"
    "正式入口以設定檔啟動，金鑰存在時建立 Planner，就可以實際規劃；它和示範入口使用同一個頁面。報告最後，我會用正式入口實際操作一次。"))
# W-SLIDES-FINAL (D-102): larger real screenshots of the demo entry (S-01, synthetic data),
# numbered with circle_num; only files under docs/final/ui-guide/img/ are used.
UI_IMG = OUT_DIR / "ui-guide" / "img"


def shot(name, x, y, w, px_w, px_h, keep_h=None):
    """Place a screenshot at width w, keeping only its top keep_h pixels."""
    keep_h = keep_h or px_h
    p = s.shapes.add_picture(str(UI_IMG / name), Inches(x), Inches(y), width=Inches(w))
    p.crop_bottom = 1 - keep_h / px_h
    p.height = Inches(w * keep_h / px_w)
    return p


def tag(x, y, num, t, color=WHITE, w=1.45):
    circle_num(s, x, y, 0.32, num, size=13)
    text(s, x + 0.38, y + 0.02, w, 0.3, [dict(t=t, size=13, bold=True, color=color)], margin=0)


shot("s01-a-input.png", 0.6, 1.55, 3.3, 742, 1752, keep_h=1095)        # Mission Input (Trip Planner form)
tag(0.6 + 1.45, 1.6, "1", "Mission Input", w=1.25)
shot("s01-r2-clock.png", 4.1, 1.55, 4.4, 1043, 634, keep_h=590)         # Departure Clock
tag(4.1 + 2.45, 1.6, "2", "Departure Clock")
shot("s01-r3-daylight.png", 4.1, 4.2, 2.55 * 1043 / 433, 1043, 433)     # Daylight Window
tag(4.1 + 2.7, 4.23, "3", "Daylight Window", w=1.9)
tag(8.7, 1.55, "4", "Validation Matrix", color=INK, w=2.5)
shot("s01-v2-matrix.png", 8.7, 1.98, 4.0, 1043, 333, keep_h=290)        # Validation Matrix
text(s, 8.7, 3.2, 4.0, 0.8, [dict(t="2–4 由 Presentation Module 畫出：只呈現 Validator 已算出的結果，不另外計算或改變判定",
                                  size=12, color=MUTED)], margin=0)
box(s, 10.45, 4.2, 2.25, 2.55, fill=PALE_ORANGE)
text(s, 10.6, 4.32, 2.0, 2.35, [
    dict(t="示範入口（模擬）", size=14, bold=True, color=DARK_ORANGE, after=4),
    dict(t="S-01・合成資料", size=12, after=2),
    dict(t="Planner 是腳本", size=12, after=2),
    dict(t="不呼叫模型", size=12, after=10),
    dict(t="左：Mission Input", size=12, color=MUTED, after=2),
    dict(t="右：Trip Result 區（兩個分頁）", size=12, color=MUTED)], margin=0)

# 19 E1 design
s = new_slide("5 · 實驗", "E1 Lite：個人配速的誤差（設計）", notes=(
    "E1 Lite 回答研究問題一。資料是 16 趟配速行程，用留一趟交叉驗證；另外 4 趟保留行程在最後才讀，只作描述。評估單位是整趟，"
    "指的是一個 GPX 檔裁切後的記錄範圍，不是門到門的總歷時。移動時間比較 M1 個人配速表與 B0 單一移動速度；騎乘時間比較 M1 與 B1 單一騎乘速度。"
    "分層是低曲率 C1 與代表山路的 C2 加 C3。事前寫定的假設 H1 是：在山路的代理路段，就移動時間而言，M1 的 MAPE 低於 B0。"
    "程式與分析計畫在執行前凍結，2026 年 11 月 28 日正式執行一次。"))
rows = [["項目", "設計"],
        ["資料", "16 趟配速行程（留一趟交叉驗證）；4 趟保留行程只作描述"],
        ["評估單位", "整趟：GPX 裁切後的記錄範圍，不是門到門的總歷時"],
        ["比較", "移動時間：M1 個人配速表 vs B0 單一移動速度；騎乘時間：M1 vs B1"],
        ["分層", "C1 低曲率；C2＋C3 山路的代理；熟悉／不熟悉"],
        ["指標", "MAE、MAPE、平均帶符號誤差（以趟為單位）"],
        ["執行", "凍結清單 FM-20261120-01；2026-11-28 正式執行一次"]]
table(s, 0.6, 1.6, 8.0, [1.6, 6.4], rows, size=13, row_h=0.62)
callout(s, 8.9, 1.6, 3.8, 4.35, "H1（事前寫定）",
        ["在山路的代理路段（C2＋C3），就移動時間的比較而言，M1 的 MAPE 低於 B0。",
         "B0 是單一移動速度，不是 Google Maps 或任何導航服務。"], size=14)

# 20 E1 results
s = new_slide("5 · 實驗結果", "E1 Lite 結果：移動時間的 MAPE（16 趟，留一趟）", notes=(
    "這是 E1 Lite 移動時間的 MAPE，16 趟配速行程、留一趟。整體上 M1 是 8.31%，B0 是 17.75%；山路代理 C2 加 C3，M1 是 9.97%，B0 是 14.56%，"
    "所以結果檔對 H1 的判定是 supported。但有幾個限定必須一起說：第一，這是開發的數字，不是事前預測，同一批行程先前預覽過；"
    "第二，B0 是單一移動速度，不是 Google Maps，所以這不表示個人配速比任何導航服務準；第三，路線引擎的時間這一欄沒有比較，因為凍結時沒有提供地標座標；"
    "第四，保留行程只有 3 趟可比較，只作描述，不判定 H1。另外低曲率 C1 的 MAPE 兩者都在 20% 以上，平均帶符號誤差顯示 M1 在 C1 偏樂觀。"))
cd = CategoryChartData()
cd.categories = ["all", "C1", "C2+C3"]
cd.add_series("M1 個人配速表", (8.31, 20.28, 9.97))
cd.add_series("B0 單一移動速度", (17.75, 25.87, 14.56))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.55), Inches(7.4),
                        Inches(5.3), cd)
ch = gf.chart
ch.font.size = Pt(13)
ch.font.name = FONT
ch.has_title = True
ch.chart_title.text_frame.text = "移動時間 MAPE（%）"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
plot = ch.plots[0]
plot.gap_width = 80
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format = "0.00"
dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(13)
for ser, col, pale in zip(plot.series, (ORANGE, GREY), (PALE_ORANGE, CARD)):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = col
    for idx in (0, 1):            # W-SLIDES-VIS: "all" and C1 lighter, so that C2+C3 is the focus
        pt = ser.points[idx].format
        pt.fill.solid()
        pt.fill.fore_color.rgb = pale
        pt.line.color.rgb = col
va = ch.value_axis
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = LINE
va.tick_labels.font.size = Pt(12)
va.format.line.fill.background()
ch.category_axis.tick_labels.font.size = Pt(13)
box(s, 8.3, 1.55, 4.4, 2.0, fill=PALE_ORANGE)
text(s, 8.5, 1.67, 4.0, 1.8, [
    dict(t="C2＋C3 · 移動時間 MAPE", size=15, bold=True, color=ORANGE, after=4),
    dict(runs=[dict(t="B0 14.56%", color=MUTED), dict(t=" vs ", color=MUTED, size=18),
               dict(t="M1 9.97%", color=ORANGE)], size=26, bold=True, after=4),
    dict(t="相對降幅 31.5%＝(14.56−9.97)／14.56", size=13, after=8),
    dict(t="H1：supported（結果檔的判定）", size=15, bold=True)], margin=0)
text(s, 8.3, 3.8, 4.4, 3.1, [
    dict(t="判讀的限定", size=15, bold=True),
    dict(t="開發的數字，不是事前預測", size=13, bullet=True),
    dict(t="B0 不是 Google Maps；不表示個人配速比任何導航服務準", size=13, bullet=True),
    dict(t="路線引擎欄未比較（凍結時 landmarks: null）", size=13, bullet=True),
    dict(t="保留行程 3 趟只作描述，不判定 H1", size=13, bullet=True),
    dict(t="整趟不是門到門的總歷時", size=13, bullet=True)], margin=0)

# 21 E2 design
s = new_slide("5 · 實驗", "E2：工具與獨立驗證能否提高可行性（設計）", notes=(
    "E2 回答研究問題二。三組使用同一個模型 claude-sonnet-5-5、相同設定與輸出格式：A1 只有語言模型；A2 可以呼叫工具與知識庫，但自己評估與決策；"
    "A3 是完整的 MVP，加上確定性的驗證與排序。題目共 15 題，都是模擬情境題，其中 13 題使用真實的氣象署預報、2 題使用模擬預報，路線只用三條凍結的路線。"
    "評分由另外實作的 Oracle 腳本執行，它不匯入 Planner、Validator 或工具，但要說明，獨立的只有程式碼，路線目錄等輸入是共用的。"
    "事前寫定的 H2 是：A3 的有效計畫產出率高於 A2 與 A1，Oracle 違規率低於兩者，而且過度拒答沒有明顯升高。"))
for i, (g, h, d) in enumerate([("A1", "LLM Only", "沒有工具、知識庫與 Validator"),
                               ("A2", "LLM + Tools", "可呼叫工具與知識庫；自行評估候選與決策"),
                               ("A3", "LLM + Tools + Validator", "完整 MVP：確定性的驗證與排序")]):
    x = 0.6 + i * 2.75
    box(s, x, 1.65, 2.55, 2.9, fill=PALE_ORANGE if g == "A3" else CARD)
    circle_num(s, x + 0.2, 1.85, 0.7, g, size=16)
    text(s, x + 0.2, 2.7, 2.2, 0.75, [dict(t=h, size=15, bold=True)], margin=0)
    text(s, x + 0.2, 3.45, 2.2, 1.0, [dict(t=d, size=13, color=MUTED)], margin=0)
text(s, 0.6, 4.8, 8.1, 2.1, [
    dict(t="15 題模擬情境題：真實預報 13 題、模擬預報 2 題；路線 R1～R3（凍結）", size=14, bullet=True),
    dict(t="三組同模型 claude-sonnet-5-5、同設定、同輸出格式", size=14, bullet=True),
    dict(t="Oracle 是獨立腳本，不匯入 Planner、Validator 或工具；獨立的只有程式碼", size=14, bullet=True),
    dict(t="凍結清單 E2FM-20261129-01；2026-12-03 正式執行一次", size=14, bullet=True)], margin=0)
callout(s, 9.0, 1.65, 3.7, 2.9, "H2（事前寫定）",
        ["A3 的 Valid Plan Yield 高於 A2 與 A1，提出計畫中的 Oracle 違規率低於 A2 與 A1，且 Over-refusal Rate 沒有因此明顯升高。",
         "H2 只以真實預報 13 題的主要結果表判讀。"], size=14)

# 22 E2 results
s = new_slide("5 · 實驗結果", "E2 結果：不支持 H2", notes=(
    "E2 的主要結果表是真實預報的 13 題，其中 8 題可行、5 題不可行。有效計畫產出率：A1 是 0/8，A2 與 A3 都是 8/8；Oracle 違規率：A1 是 8/8，A2 與 A3 都是 0/8；"
    "過度拒答：A1 是 2/8，A2 與 A3 都是 0/8；不可行情境的正確拒答率：A1 是 3/5，A2 與 A3 都是 5/5。報告的判讀是不支持 H2，因為 H2 要求 A3 高於 A2，"
    "而主要結果表中 A3 與 A2 相同。另外要說明：A1、A2 的時間由語言模型自己寫出，Oracle 只檢查計畫在自己宣告的時間下是否滿足限制，"
    "所以有效計畫不表示實際可行，這個偏差有利於 A1、A2。題數少，我們不作統計顯著性的宣稱。這次執行的 API 支出估計是 2.11 美元，是估計，不是帳單。"))
cd = CategoryChartData()
cd.categories = ["A1", "A2", "A3"]
cd.add_series("有效計畫（/8）", (0, 8, 8))
cd.add_series("Oracle 違規（/8）", (8, 0, 0))
cd.add_series("過度拒答（/8）", (2, 0, 0))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.55), Inches(7.0),
                        Inches(4.3), cd)
ch = gf.chart
ch.font.size = Pt(13)
ch.font.name = FONT
ch.has_title = True
ch.chart_title.text_frame.text = "主要結果表（真實預報 13 題：可行 8、不可行 5）"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
plot = ch.plots[0]
plot.gap_width = 70
plot.has_data_labels = True
plot.data_labels.number_format = "0"
plot.data_labels.number_format_is_linked = False
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
plot.data_labels.font.size = Pt(13)
for ser, col in zip(plot.series, (TEAL, ORANGE, GREY)):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = col
va = ch.value_axis
va.maximum_scale = 9
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = LINE
va.tick_labels.font.size = Pt(12)
ch.category_axis.tick_labels.font.size = Pt(13)
text(s, 0.6, 6.0, 7.0, 0.9, [dict(t="不可行情境的正確拒答：A1 3/5、A2 5/5、A3 5/5。", size=12, color=MUTED, after=2),
                                   dict(t="估計支出 US$2.112178（88 次呼叫；估計，不是帳單）。", size=12, color=MUTED)], margin=0)
# W-SLIDES-VIS: the valid plan yield and the H2 reading are the two focal points, equally prominent
text(s, 7.9, 1.5, 4.8, 0.35, [dict(t="有效計畫產出（主要結果表的可行 8 題）", size=14, bold=True, color=TEAL)],
     margin=0)
for i, (g, v) in enumerate([("A1", "0/8"), ("A2", "8/8"), ("A3", "8/8")]):
    tile = box(s, 7.9 + i * 1.62, 1.9, 1.5, 1.15, fill=CARD if g == "A1" else PALE_TEAL)
    shape_text(tile, [dict(t=g, size=14, bold=True, color=MUTED),
                      dict(t=v, size=30, bold=True, color=INK if g == "A1" else TEAL)], margin=0.02)
box(s, 7.9, 3.2, 4.8, 1.3, fill=ASPHALT)
text(s, 8.1, 3.3, 4.4, 1.15, [dict(t="判讀：不支持 H2", size=24, bold=True, color=WHITE, after=4),
                              dict(t="H2 要求 A3 高於 A2 與 A1；", size=13, color=WHITE, after=0),
                              dict(t="主要結果表中 A3 與 A2 相同。", size=13, color=WHITE)], margin=0)
text(s, 7.9, 4.62, 4.8, 2.35, [
    dict(t="判讀的限定", size=14, bold=True, after=4),
    dict(t="A1、A2 的時間由 LLM 寫出；Oracle 只檢查「自己宣告的時間」下是否滿足限制，有效計畫不表示實際可行", size=13, bullet=True),
    dict(t="A3 與 A2 的差距不只來自 Validator", size=13, bullet=True),
    dict(t="沒有真實行程題；執行時沒有知識庫", size=13, bullet=True),
    dict(t="題數少，不作統計顯著性的宣稱", size=13, bullet=True)], margin=0)

# 23 W-LIVE-4
s = new_slide("5 · 實際執行", "W-LIVE-4：以產品實際規劃五次（不是 E1 Lite 或 E2 的結果）", notes=(
    "除了兩個正式實驗，我們也用產品實際規劃過。W-LIVE-4 在程式基線 B4 上規劃了五次：三次以程式呼叫產品的後端，兩次在 Streamlit 正式入口操作。"
    "路線是公開地標埔里酒廠與武嶺之間，使用 Snapshot Mode，也就是路線是資料快照，預報與暮光終是當天取得的快照，不是 live。"
    "五次都是 CONDITIONAL，因為沒有路況事件的來源，規則四一律是 UNKNOWN；正式入口的第一次規劃，規則一與規則三用當天取得的快照判定為 PASS。"
    "以程式呼叫的三次，說明都引用了知識庫的條目，例如民用暮光終的定義；正式入口一次顯示出處、一次沒有。只有五次，不表示一般行程都會附出處，"
    "我們也不推論新的提示規則是引用的原因。另外，說明裡出現了程式內部的欄位名稱，列在限制中。"))
for i, (num, lab) in enumerate([("5 次", "規劃：後端 3 次、正式入口 2 次"),
                                ("5/5", "CONDITIONAL\n規則 4 UNKNOWN：沒有路況事件來源"),
                                ("3/3", "以程式呼叫的規劃，說明引用知識庫條目（KB-CWA-DUSK 等）")]):
    x = 0.6 + i * 4.1
    box(s, x, 1.65, 3.8, 2.1, fill=PALE_ORANGE if i == 2 else CARD)
    text(s, x + 0.25, 1.8, 3.3, 0.9, [dict(t=num, size=38, bold=True, color=ORANGE)], margin=0)
    text(s, x + 0.25, 2.75, 3.3, 0.95, [dict(t=lab, size=13)], margin=0)
text(s, 0.6, 4.05, 6.0, 2.9, [
    dict(t="執行的條件", size=16, bold=True),
    dict(t="程式基線 B4（058b19e），2026-12-05", size=13, bullet=True),
    dict(t="路線：公開地標埔里酒廠與武嶺之間", size=13, bullet=True),
    dict(t="Snapshot Mode：路線是資料快照；預報與暮光終是當天取得的快照，不是 live", size=13, bullet=True),
    dict(t="正式入口第一次：規則 1、3 以當天的快照判定 PASS", size=13, bullet=True),
    dict(t="估計支出 US$0.849108（估計，不是帳單）", size=13, bullet=True)], margin=0)
text(s, 6.9, 4.05, 5.8, 2.9, [
    dict(t="不能這樣讀", size=16, bold=True, color=ORANGE),
    dict(t="不是 E1 Lite 或 E2 的結果，也不是產品的驗證", size=13, bullet=True),
    dict(t="只有五次，不表示一般行程都會附出處", size=13, bullet=True),
    dict(t="不推論新增的知識庫規則是引用的原因", size=13, bullet=True),
    dict(t="說明中出現內部欄位名稱（eta_safe、eta_typ），列為限制", size=13, bullet=True)], margin=0)

# 24 Limitations
s = new_slide("6 · 限制", "限制", notes=(
    "限制有幾個重點。只有一位騎士，配速不能推廣到其他人；樣本小，行程 21 趟、E2 15 題，結果都是描述性的，不能做統計推論。沒有即時路況來源，所以計畫最多是 CONDITIONAL，封路只有模擬情境。"
    "保守估計是安全餘裕，不是校正過的分位數。路線名稱限於詞彙表，任意地名不會自動解析。"
    "Planner 不規劃工具呼叫，預報是規劃之前取得的快照，規則三一次只讀一個縣市。國道檢查和路線用同一個引擎與圖資，不是主管機關的獨立驗證。"
    "E2 只涵蓋一組凍結路線、沒有真實行程題，真實預報下的規則三 FAIL 也沒有測到。最後，輸入保護與規則五都只比對樣式。"
    "介面方面，MVP+ 的深色畫面在投影機上是否看得清楚，還沒有在實際的投影機上確認；手機寬度的 375 px 只做過 smoke test。"))
# W-SLIDES-FINAL (D-102): the same nine limitations, grouped as Data / Model / System / Evaluation
lim_groups = [
    ("Data 資料", [("n = 1", "只有一位騎士，配速不能推廣到其他人"),
                  ("小樣本", "行程 21 趟、E2 15 題；結果是描述性的，不能做統計推論"),
                  ("路況", "沒有即時來源：規則 4 UNKNOWN、計畫最多 CONDITIONAL；封路只有模擬")]),
    ("Model 模型", [("保守估計", "安全餘裕，不是校正過的分位數，沒有覆蓋率保證")]),
    ("System 系統", [("詞彙表", "路線名稱限於詞彙表；任意地名不自動解析"),
                    ("快照", "Planner 不規劃工具呼叫；預報是規劃前取得的快照；規則 3 一次只讀一個縣市"),
                    ("國道檢查", "與路線同一個引擎與圖資，不是主管機關的獨立驗證")]),
    ("Evaluation 評估", [("E2 範圍", "一組凍結路線、沒有真實行程題；真實預報下的規則 3 FAIL 沒有測到"),
                        ("介面（MVP+）", "投影機上的可讀性尚未確認（AC-9）；375 px 只做過 smoke test")])]
lim_n = 0
for gi, (gh, items) in enumerate(lim_groups):
    x = 0.6 + gi * 3.075
    hd = box(s, x, 1.55, 2.9, 0.48, fill=TEAL)
    shape_text(hd, [dict(t=gh, size=15, bold=True, color=WHITE)])
    for ii, (h, d) in enumerate(items):
        lim_n += 1
        y = 2.15 + ii * 1.6
        box(s, x, y, 2.9, 1.48)
        circle_num(s, x + 0.12, y + 0.12, 0.4, str(lim_n), fill=TEAL, size=13)
        text(s, x + 0.6, y + 0.14, 2.2, 0.35, [dict(t=h, size=15, bold=True)], margin=0)
        text(s, x + 0.15, y + 0.56, 2.62, 0.88, [dict(t=d, size=12, color=MUTED)], margin=0)

# 25 Contributions
s = new_slide("6 · 貢獻", "貢獻與 Future Work", notes=(
    "我們的貢獻有五點。第一，確定性工具與獨立驗證：Planner 負責理解、重新規劃與說明，數值由工具輸出填入，判定與排序由確定性程式執行。"
    "第二，用騎士自己的 GPX 建立配速表與保守估計，並以凍結的 E1 Lite 正式評估。第三，用獨立的 Oracle 評估 A1、A2、A3 三組，E2 正式執行一次。"
    "第四，附出處的說明，引用不在檢索結果中的條目時 fail closed。第五，可接續的歷史 GPX 保存區。"
    "Future Work 包括補齊道路管制、休息與續航的知識、讓理解與重新規劃也使用知識庫、規則三支援跨縣市路線，以及把說明中的內部欄位名稱換成使用者的用語；"
    "更長期的是本次列為 Won't 的分位數模型、多 Agent 分工與騎乘中的即時提醒。"))
contribs = [("確定性工具＋獨立驗證", "數值由工具輸出填入；判定與排序由確定性程式執行"),
            ("個人 GPX 配速表", "ETA_safe 是安全餘裕；E1 Lite 凍結後正式執行"),
            ("獨立 Oracle 評估", "A1／A2／A3 三組；E2 正式執行一次（15 題）"),
            ("附出處的說明", "關鍵字檢索；規則 5 通過才帶出處；fail closed"),
            ("歷史 GPX 保存區", "去重複、接續編號、不一致時 fail closed")]
text(s, 0.6, 1.5, 7.0, 0.4, [dict(t="Contributions", size=17, bold=True, color=ORANGE)], margin=0)
for i, (h, d) in enumerate(contribs):
    y = 1.95 + i * 0.97
    box(s, 0.6, y, 7.0, 0.85)
    circle_num(s, 0.78, y + 0.15, 0.55, str(i + 1), size=14)
    text(s, 1.5, y + 0.07, 6.0, 0.75, [dict(t=h, size=14, bold=True), dict(t=d, size=12, color=MUTED)],
         margin=0)
box(s, 7.9, 1.5, 4.8, 5.15, fill=PALE_TEAL)
text(s, 8.15, 1.65, 4.3, 4.95, [
    dict(t="Future Work", size=17, bold=True, color=TEAL),
    dict(t="補齊知識庫：道路管制、休息、油量與續航", size=13, bullet=True),
    dict(t="UNDERSTAND 與 REPLAN 也使用知識庫", size=13, bullet=True),
    dict(t="規則 3 支援跨縣市路線", size=13, bullet=True),
    dict(t="說明中的內部欄位名稱換成使用者用語", size=13, bullet=True),
    dict(t="認出重新匯出的同一趟行程；刪除已上傳行程", size=13, bullet=True, after=10),
    dict(t="長期（本次 Won't）", size=14, bold=True),
    dict(t="分位數模型與 conformal 校正、多 Agent 分工、任意地名解析、L3 即時串流與語音提醒", size=13)],
     margin=0)

# 26 Process
s = new_slide("6 · 開發流程", "開發流程：AI 協作與治理", notes=(
    "最後說明開發流程。這個專題是一人進行，大量使用 AI 協作，所以我們採用一套輕量的治理流程：契約清楚的小工作走 Lightweight，"
    "模組實作走 Formal，也就是先寫 Spec、拆成 Tickets，由 Executor 實作，再由不同的審查者做獨立審查。所有的決定、執行紀錄與審查紀錄都放在 docs/governance/records 底下，可以追溯。"
    "實驗方面，程式、題庫與分析計畫都在執行前凍結，結果逐字取自凍結程式的輸出，沒有執行的就寫 NOT RUN。"
    "API 支出全程估計約 6.63 美元，在 30 美元的額度之內；這是依 token 數的估計，實際帳單沒有核對。"))
flow = ["契約\n（Spec／指示）", "Executor\n實作與自我驗證", "獨立審查\n（不同的審查者）", "接受與結案\n（紀錄可追溯）"]
for i, t in enumerate(flow):
    x = 0.6 + i * 3.1
    bx = box(s, x, 1.75, 2.75, 1.4, fill=PALE_ORANGE if i == 2 else CARD)
    shape_text(bx, [dict(t=t, size=15, bold=True)])
    if i < 3:
        arrow(s, x + 2.77, 2.45, x + 3.08, 2.45, color=ORANGE)
for i, (h, d) in enumerate([("兩種 lane", "Lightweight：契約清楚、一次完成；Formal：Spec＋Tickets＋Orchestrator（模組實作）"),
                            ("實驗誠信", "程式、題庫、分析計畫在執行前凍結；結果逐字取自凍結程式的輸出；沒有執行的寫 NOT RUN"),
                            ("紀錄", "決定、執行、審查都在 docs/governance/records；API 支出估計 US$6.629282（額度 US$30；估計，不是帳單）")]):
    x = 0.6 + i * 4.1
    box(s, x, 3.55, 3.8, 3.2)
    text(s, x + 0.25, 3.75, 3.3, 2.9, [dict(t=h, size=17, bold=True, color=TEAL), dict(t=d, size=14)],
         margin=0)

# 27 Closing (W-CLOSING-SLIDE, D-89: the command block moved out; README.md and DESIGN.md section 10 keep it)
s = new_slide("結尾", "結語", dark=True, notes=(
    "以上是我們的報告。總結來說，Moto Touring Copilot 依騎士自己的 GPX 配速、天氣、日照與加油，規劃一日行程，並說明每一項建議的依據；"
    "數值由工具輸出填入，判定與排序由確定性程式執行。執行方式與限制都寫在 GitHub 的 README 與 DESIGN.md。"
    "回到兩個研究問題：研究問題一，在山路的代理路段，也就是中高曲率的 C2 加 C3，移動時間的 MAPE 是 B0 14.56%、M1 9.97%，"
    "結果檔對 H1 的判定是 supported，但這是開發的數字、留一趟，也不是和導航比較；研究問題二，有效計畫產出 A1 是 0/8、A2 與 A3 都是 8/8，"
    "判讀是不支持 H2，A3 與 A2 相同，Validator 的額外效益尚未證實。"
    "接下來實際操作一次系統；示範完回到這一頁。謝謝大家，歡迎提問。"))
# W-SLIDES-FINAL (D-102): answer RQ1 and RQ2 side by side; figures as on slides 20 and 22
text(s, 0.9, 0.45, 11.5, 0.4, [dict(t="Moto Touring Copilot · 重機旅遊規劃顧問", size=16, bold=True,
                                    color=ORANGE)], margin=0)
text(s, 0.9, 0.82, 11.5, 0.8, [dict(t="結語", size=36, bold=True, color=WHITE)], margin=0,
     name="Title")
for i, (tag_, head, sub, big, mid, lim) in enumerate([
        ("RQ1", "個人配速表的誤差（E1 Lite）", "C2＋C3（中高曲率，山路的代理路段）· 移動時間 MAPE",
         [dict(t="B0 14.56%", color=GREY), dict(t=" vs ", color=GREY, size=18), dict(t="M1 9.97%", color=ORANGE)],
         "相對降幅 31.5%；H1：supported（結果檔的判定）",
         "限定：開發的數字；16 趟留一趟（LOOCV）；B0 是單一移動速度，不是導航比較"),
        ("RQ2", "工具與獨立驗證（E2）", "有效計畫產出（主要結果表的可行 8 題）",
         [dict(t="A1 0/8", color=GREY), dict(t=" · ", color=GREY, size=18), dict(t="A2 8/8", color=WHITE),
          dict(t=" · ", color=GREY, size=18), dict(t="A3 8/8", color=ORANGE)],
         "判讀：不支持 H2",
         "A2、A3 的有效計畫產出高於 A1（Oracle 只檢查自己宣告的時間）；A3 與 A2 相同，Validator 的額外效益尚未證實")]):
    x = 0.9 + i * 5.85
    box(s, x, 1.75, 5.6, 2.75, fill=INK, line=TEAL if i == 0 else ORANGE)
    circle_num(s, x + 0.22, 1.92, 0.62, tag_, size=14)
    text(s, x + 1.0, 1.98, 4.45, 0.5, [dict(t=head, size=17, bold=True, color=WHITE)], margin=0)
    text(s, x + 0.25, 2.68, 5.15, 2.05, [
        dict(t=sub, size=13, color=GREY, after=2),
        dict(runs=big, size=26, bold=True, after=4),
        dict(t=mid, size=15, bold=True, color=WHITE, after=6),
        dict(t=lim, size=13, color=GREY)], margin=0)
box(s, 0.9, 4.75, 11.45, 0.95, fill=INK)
text(s, 1.15, 4.82, 11.0, 0.85, [
    dict(runs=[dict(t="Engineering Contribution：", color=ORANGE),
               dict(t="個人化配速 × 確定性工具 × 獨立驗證 × 可追溯說明", color=WHITE)], size=17, bold=True, after=2),
    dict(t="LLM proposes. Tools compute. Validator decides.", size=17, bold=True, color=ORANGE)], margin=0)
text(s, 0.9, 6.2, 4.5, 0.7, [dict(t="謝謝，歡迎提問", size=28, bold=True, color=ORANGE)], margin=0)
text(s, 5.6, 6.2, 6.75, 0.35, [dict(t="執行方式與限制：README.md、DESIGN.md", size=14, color=WHITE,
                                    align=PP_ALIGN.RIGHT)], margin=0)
text(s, 5.6, 6.6, 6.75, 0.35, [dict(t="github.com/yotsubamomo/moto-touring-copilot · README.md · DESIGN.md",
                                    size=13, color=GREY, align=PP_ALIGN.RIGHT)], margin=0)

# 1 Title, background. W-SLIDE-COVER-BG (D-110, replaces the small photo of D-109): the rider's
# own motorcycle as a faded full-slide background. docs/final/img/cover-bg.jpg is a pre-composed
# 1920x1080 JPEG (ASPHALT on the left, the photo darkened, desaturated and blended in from the
# right; no EXIF or other metadata); the compositing parameters are in the worklog
# docs/governance/records/worklog/20261216-slide-cover-bg.md. It is added after all slides so the
# media part names of slide 18 stay the same, then moved to the back of slide 1.
COVER_IMG = OUT_DIR / "img" / "cover-bg.jpg"
s = prs.slides[0]
pic = s.shapes.add_picture(str(COVER_IMG), 0, 0, width=prs.slide_width, height=prs.slide_height)
pic.name = "Cover background"
pic._element.nvPicPr.cNvPr.set("descr", "背景：騎士自己的重機（示意）")
_tree = s.shapes._spTree
_tree.remove(pic._element)
_tree.insert(2, pic._element)  # after nvGrpSpPr and grpSpPr: the bottom of the z-order

cp = prs.core_properties  # replace the template's author fields; no local names in the file
cp.author = cp.last_modified_by = ""
cp.title = "Moto Touring Copilot Final PPT"


# ---------- 20-slide talk version (--talk20; W-SLIDES-20, D-111) ----------
# The slides kept, in the original order (original slide numbers). Dropped: 2 (agenda), 6 (requirements),
# 13 (GPX processing), 17 (implementation), 19 (E1 Lite design), 21 (E2 design), 23 (W-LIVE-4).
TALK20_KEEP = [1, 3, 4, 5, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20, 22, 24, 25, 26, 27]
# Speaker notes per original slide number (D-113, replaces the short D-111 notes): each list holds the
# paragraphs kept from the current 27-slide notes (D-112 paragraphs), in order; only repeated or minor
# sentences and phrases are left out, nothing is rewritten or added, and every paragraph is a substring of
# a paragraph of the same page in the 27-slide notes. About 80-90% of the Han characters of each page are
# kept (the ratios are in final-slides-20-script.md and the worklog).
TALK20_NOTES = {
    1: [
        '大家好，我們是第 12 組。',
        'Moto Touring Copilot，重機旅遊規劃顧問。',
        '它是一個 Domain AI Agent：用騎士自己的歷史 GPX 建立配速表，再結合中央氣象署的預報與日出日沒、沿線加油站和路況情境，規劃重機的一日行程，並且說明每一項建議的依據。',
        '我會從問題、架構、資料與演算法，一路講到實作、實驗結果與限制。',
    ],
    3: [
        '騎士出發前最常問的是：照我的騎法，這趟山路幾點出發才能在天黑前回家？',
        '一般導航的預估時間是群體平均，不知道個別騎士在彎道與坡道的騎法；',
        '天氣、日落、路況、加油站又分散在不同平台，騎士要自己換算抵達某一段路時的狀況。',
        '我們的定位是個人化的出發前決策輔助，不做事故預測，也不宣稱能降低事故率。',
    ],
    4: [
        '那為什麼不直接問大型語言模型？',
        '在 TravelPlanner 基準中，GPT-4-Turbo 同時滿足所有限制的最終通過率只有 0.6%；',
        '近期的多 Agent 規劃系統，例如 Vaiage 與 ROAM，已經把天氣、道路距離與營業時間帶進規劃，但對象是城市景點行程，沒有依個人速度推算各點的抵達時間。',
        '所以我們的方向是：讓語言模型負責理解與說明，數字交給外部的確定性工具計算，再由獨立的驗證機制檢查。',
    ],
    5: [
        '研究問題一：依路段類別的個人配速表估計騎乘時間，誤差有多大？',
        '在山路與沒騎過的路上，和單一平均速度、路線引擎的時間相比如何？由 E1 Lite 回答。',
        '研究問題二：AI Agent 結合確定性工具與獨立驗證機制，能否提高重機旅遊行程規劃的可行性？由 E2 回答。',
        '要先說明的是，E1 Lite 分開報告各個比較對象，我們不宣稱個人配速比 Google Maps 或一般導航準。',
    ],
    7: [
        'Proposal 階段的完整設計估計大約 33 人日，超出一學期可以做完的量，所以我們做了範圍縮減，Must 估計收斂到 18.5 到 23 人日。',
        'Proposal 的五個 Agent 功能分工架構收斂為單一 Planner 加確定性工具加獨立 Validator，因為配速、天氣、補給本來就是確定性的計算；',
        'LightGBM 的分位數與 P90 改成配速表加安全餘裕；',
        '不變的是：規劃與驗證分離、用獨立的 Oracle 評分、不宣稱降低事故率，以及隱私處理。',
    ],
    8: [
        '這是對應課程框架的八個模組。',
        '一，使用者是在台灣騎重機旅遊的騎士；',
        '二，在 Trip Planner 畫面輸入行程描述與表單，歷史 GPX 在 Profile 區塊上傳；',
        '三，單一 Planner 負責理解、追問、重新規劃與說明，獨立的 Validator 檢查規則並決定計畫狀態；',
        '四，資料取得；',
        '五，分析引擎，全部是確定性的 Python 工具；',
        '六，領域知識，包括知識庫與公路地標詞彙表；',
        '七，決策與建議；',
        '要誠實說明：演算法第 08 行原本設計由 Planner 規劃工具呼叫，這一項依專題負責人的決定提前放掉，沒有實作；',
        '現在由主程式在路線解析之後以固定順序呼叫工具。',
    ],
    9: [
        'Planner 是系統裡唯一的語言模型，只做三件事：UNDERSTAND 理解行程、REPLAN 重新安排休息與加油、EXPLAIN 產生說明。',
        '計畫裡的數值不由 Planner 填，而是由主程式從工具輸出填入。',
        '中間是七個確定性工具：路線、配速與 ETA、天氣、日照、加油站與油量、路況事件，以及知識庫檢索。',
        '右邊的 Validator 不含語言模型，負責規則一到五與計畫狀態，Planner 不能略過或改寫它的結果。',
    ],
    10: [
        '這一頁是整個系統的流程。',
        '左邊是兩個 Streamlit 入口：示範入口 app/demo.py 使用合成資料，Planner 的回覆是預先寫好的腳本，不呼叫模型，也不需要金鑰；',
        '正式入口 app/main.py 以 --config 指定設定檔啟動，金鑰存在時建立 Planner，經 Anthropic API 呼叫 claude-sonnet-5-5。',
        '兩個入口後面是同一條流程。',
        'UNDERSTAND 先理解需求；',
        '缺起點、來回或單向等條件時，在左側的 Mission Input 追問騎士，這是人機互動的部分。',
        '接著路線解析不經過語言模型：路線引擎、路線快照、國道檢查，失敗就在左側回報明確的錯誤。',
        '然後對每 15 分鐘一個的出發候選全部評估，計算配速、天氣、日照、油量與路況，交給 Validator；',
        '這些工具由主程式以固定順序呼叫，不由 Planner 規劃。',
        '如果沒有可用的計畫，就由 REPLAN 重新規劃，最多兩次，而且只能調整休息與加油；',
        '用盡仍沒有可行解，就輸出不可行報告，說明原因與替代方案。',
        '有可用計畫時，先用固定模板說明，再附上 EXPLAIN 的補充說明，但只有通過規則五的可追溯檢查才會附加。',
    ],
    11: [
        'Validator 有五條規則。',
        '規則一日照：保守抵達時間不能晚於民用暮光終與期限。',
        '規則三天氣是本專題自訂的策略：單向看最後 20% 的距離，來回看整段回程，有高降雨機率路段就是 FAIL。',
        '這裡的 70% 門檻我們稱為高降雨機率提醒，是專題自訂、沒有驗證過的設定，不是氣象署的警特報。',
        '規則四路況：沒有事件來源時是 UNKNOWN，不能預設為 PASS。',
        '規則五可追溯：說明裡的數字必須出現在工具輸出中。',
        '計畫狀態有三種；',
        '因為沒有即時路況來源，真實日期的規則四是 UNKNOWN，所以計畫最多是 CONDITIONAL，這是刻意的設計結果。',
    ],
    12: [
        '騎士自己的 BMW Motorrad Connected GPX，用來建立配速表，它不進版控，也不送第三方。',
        '另外有公路與地標詞彙表、中央氣象署的鄉鎮預報與日出日沒時刻、中油加油站的靜態快照、鄉鎮界線，以及路況事件的情境檔，每一筆都標示是模擬還是真實。',
        '隱私上，送給語言模型的只有騎士輸入的行程文字、結構化條件，以及不含座標與軌跡點的工具輸出。',
        '要特別說明，live 模式的路線請求會離開使用者的電腦，所以我們不宣稱檔案只留在使用者的電腦上。',
    ],
    14: [
        '配速表很單純：每個曲率類別只有兩個數字，移動速度的中位數，以及短停留與移動時間的比例。',
        '短停留是 3 秒以上、未滿 180 秒的停等，例如紅燈與車流；',
        '典型抵達時間 ETA_typ 是出發時間加上累計騎乘時間與排入的休息；',
        '保守估計 ETA_safe 再加上餘裕係數乘以累計騎乘時間。',
        '餘裕係數用留一趟的方式取得，是描述性的設定值。',
        '這裡要強調：ETA_safe 是加了安全餘裕的保守估計，不是 P90，不是任何百分位數，也沒有覆蓋率的保證。',
    ],
    15: [
        '知識庫 KB-v1 有 10 筆，都是中央氣象署與政府資料開放平臺的公開說明，例如降雨機率的意義、民用暮光終的定義、山區不同高度的天氣差異。',
        '語言模型用到的條目要標出代號，不在檢索結果中的代號一律 fail closed，而且只有說明通過規則五時才會附上出處。',
        '詞彙表 VOCAB-v1 有 8 條公路與 11 個地標，其中 6 個地標有路線錨點；',
        '出處是維基百科條目，不是公路主管機關的資料。',
        '知識庫是公開出處的摘要，不是我們查證過的事實；',
        '道路管制、休息與續航的知識還沒有取得，我們不宣稱知識庫已經足夠。',
    ],
    16: [
        '第 01 行由 Planner 理解需求，第 02 行缺條件就追問；',
        '第 03、04 行的路線解析沒有語言模型，路線有錯就回報明確的錯誤，語言模型不會產生或修改路線。',
        '第 10 到 12 行對每個候選計算 ETA、從工具輸出填入計畫，再交給 Validator。',
        '第 17、18 行是重新規劃，最多兩次，而且只調整休息與加油。',
        '第 24 行說明通過規則五才附加。',
        '設計上語言模型出現在第 01、08、18、23 行；',
        '實際執行的是第 01、18、23 行，第 08 行由 Planner 規劃工具呼叫，依專題負責人的決定提前放掉，沒有實作。',
    ],
    18: [
        '左邊是 Mission Input，放示範情境、騎士 Profile 與歷史 GPX、Trip Planner 的行程描述與表單，按下規劃之後，進度、追問與路線摘要也在左邊；',
        '右邊是 Trip Result 區，有 Trip Result 與 Validation & Replanning 兩個分頁。',
        '右邊的 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix 由 Presentation Module 畫出；',
        '它只把 Validator 已經算出的結果畫成圖，不另外計算或改變任何判定，同樣的規則結果也以文字逐條列出。',
        '截圖是示範入口：合成資料與腳本化的 Planner，不呼叫任何 API，全頁標示「模擬」。',
        '正式入口以設定檔啟動，金鑰存在時建立 Planner，就可以實際規劃；',
        '報告最後，我會用正式入口實際操作一次。',
    ],
    20: [
        '這是 E1 Lite 移動時間的 MAPE，16 趟配速行程、留一趟。',
        '整體上 M1 是 8.31%，B0 是 17.75%；',
        '山路代理 C2 加 C3，M1 是 9.97%，B0 是 14.56%，所以結果檔對 H1 的判定是 supported。',
        '但有幾個限定必須一起說：第一，這是開發的數字，不是事前預測，同一批行程先前預覽過；',
        '第二，B0 是單一移動速度，不是 Google Maps，所以這不表示個人配速比任何導航服務準；',
        '第三，路線引擎的時間這一欄沒有比較，因為凍結時沒有提供地標座標；',
        '第四，保留行程只有 3 趟可比較，只作描述，不判定 H1。',
    ],
    22: [
        'E2 的主要結果表是真實預報的 13 題，其中 8 題可行、5 題不可行。',
        '有效計畫產出率：A1 是 0/8，A2 與 A3 都是 8/8；',
        'Oracle 違規率：A1 是 8/8，A2 與 A3 都是 0/8；',
        '不可行情境的正確拒答率：A1 是 3/5，A2 與 A3 都是 5/5。',
        '報告的判讀是不支持 H2，因為 H2 要求 A3 高於 A2，而主要結果表中 A3 與 A2 相同。',
        '另外要說明：A1、A2 的時間由語言模型自己寫出，Oracle 只檢查計畫在自己宣告的時間下是否滿足限制，所以有效計畫不表示實際可行，這個偏差有利於 A1、A2。',
        '題數少，我們不作統計顯著性的宣稱。',
    ],
    24: [
        '只有一位騎士，配速不能推廣到其他人；',
        '樣本小，行程 21 趟、E2 15 題，結果都是描述性的，不能做統計推論。',
        '沒有即時路況來源，所以計畫最多是 CONDITIONAL，封路只有模擬情境。',
        '保守估計是安全餘裕，不是校正過的分位數。',
        '路線名稱限於詞彙表，任意地名不會自動解析。',
        'Planner 不規劃工具呼叫，預報是規劃之前取得的快照，規則三一次只讀一個縣市。',
        '國道檢查和路線用同一個引擎與圖資，不是主管機關的獨立驗證。',
        'E2 只涵蓋一組凍結路線、沒有真實行程題，真實預報下的規則三 FAIL 也沒有測到。',
        '介面方面，MVP+ 的深色畫面在投影機上是否看得清楚，還沒有在實際的投影機上確認；',
    ],
    25: [
        '我們的貢獻有五點。',
        '第一，確定性工具與獨立驗證：Planner 負責理解、重新規劃與說明，數值由工具輸出填入，判定與排序由確定性程式執行。',
        '第二，用騎士自己的 GPX 建立配速表與保守估計，並以凍結的 E1 Lite 正式評估。',
        '第三，用獨立的 Oracle 評估 A1、A2、A3 三組，E2 正式執行一次。',
        '第四，附出處的說明，引用不在檢索結果中的條目時 fail closed。',
        '第五，可接續的歷史 GPX 保存區。',
        'Future Work 包括補齊道路管制、休息與續航的知識、讓理解與重新規劃也使用知識庫、規則三支援跨縣市路線，以及把說明中的內部欄位名稱換成使用者的用語；',
    ],
    26: [
        '這個專題是一人進行，大量使用 AI 協作，所以我們採用一套輕量的治理流程：契約清楚的小工作走 Lightweight，模組實作走 Formal，也就是先寫 Spec、拆成 Tickets，由 Executor 實作，再由不同的審查者做獨立審查。',
        '實驗方面，程式、題庫與分析計畫都在執行前凍結，結果逐字取自凍結程式的輸出，沒有執行的就寫 NOT RUN。',
        'API 支出全程估計約 6.63 美元，在 30 美元的額度之內；',
        '這是依 token 數的估計，實際帳單沒有核對。',
    ],
    27: [
        '總結來說，Moto Touring Copilot 依騎士自己的 GPX 配速、天氣、日照與加油，規劃一日行程，並說明每一項建議的依據；',
        '數值由工具輸出填入，判定與排序由確定性程式執行。',
        '研究問題一，在山路的代理路段，也就是中高曲率的 C2 加 C3，移動時間的 MAPE 是 B0 14.56%、M1 9.97%，結果檔對 H1 的判定是 supported，但這是開發的數字、留一趟，也不是和導航比較；',
        '研究問題二，有效計畫產出 A1 是 0/8、A2 與 A3 都是 8/8，判讀是不支持 H2，A3 與 A2 相同，Validator 的額外效益尚未證實。',
        '接下來實際操作一次系統；示範完回到這一頁。',
        '謝謝大家，歡迎提問。',
    ],
}
# Sentences merged from dropped slides, verbatim from the D-111 notes (commit d57eef0), at the end of the
# page: slide 2 (the live run at the end) -> 1; slide 13 (real GPX upload NOT RUN) -> 12; slide 17
# (test count) -> 18; slide 19 (E1 Lite design) -> 20; slide 21 (E2 design) -> 22.
TALK20_MERGED = {
    1: ['報告最後，我會用正式入口實際操作一次系統。'],
    12: ['以真實 GPX 經介面上傳目前是 NOT RUN。'],
    18: ['MVP+ 的 17,538 個測試全部通過，這是本機 checkout，不是全新 checkout；', '測試只用合成資料。'],
    20: ['E1 Lite 用 16 趟配速行程留一趟交叉驗證，比較個人配速表 M1 與單一移動速度 B0，程式與分析計畫在執行前凍結。'],
    22: ['E2 的三組用同一個模型：A1 只有語言模型，A2 加上工具但自己決策，A3 是完整的 MVP；', '評分由另外實作的 Oracle 腳本執行，獨立的只有程式碼。'],
}
# Where the content of each dropped slide went (for the script header).
TALK20_DROPPED = [
    (2, "報告最後用正式入口實際操作一次系統：併入新第 1 頁"),
    (6, "略過（需求的細節留在 27 頁版）"),
    (13, "「以真實 GPX 經介面上傳目前是 NOT RUN」：併入新第 10 頁"),
    (17, "17,538 個測試與其限定（本機 checkout、只用合成資料）：併入新第 14 頁"),
    (19, "E1 Lite 的設計（16 趟留一趟、M1 對 B0、執行前凍結）：併入新第 15 頁"),
    (21, "E2 的設計（三組同模型、Oracle 獨立的只有程式碼）：併入新第 16 頁"),
    (23, "不在 20 頁版的講稿中；W-LIVE-4 不是 E1 Lite 或 E2 的結果，問答時可用 27 頁版說明"),
]
# Pages that can be skipped when time runs out (original slide number -> the one paragraph still worth saying;
# each is a paragraph of that page's notes, so the page keeps its qualifier).
TALK20_SHORT = {
    8: "要誠實說明：演算法第 08 行原本設計由 Planner 規劃工具呼叫，這一項依專題負責人的決定提前放掉，沒有實作；",
    9: "右邊的 Validator 不含語言模型，負責規則一到五與計畫狀態，Planner 不能略過或改寫它的結果。",
    15: "知識庫是公開出處的摘要，不是我們查證過的事實；",
    16: "實際執行的是第 01、18、23 行，第 08 行由 Planner 規劃工具呼叫，依專題負責人的決定提前放掉，沒有實作。",
    25: "我們的貢獻有五點。",
    26: "實驗方面，程式、題庫與分析計畫都在執行前凍結，結果逐字取自凍結程式的輸出，沒有執行的就寫 NOT RUN。",
}
HAN = re.compile("[一-鿿]")


def _han(t):
    return len(HAN.findall(t))


def _sec(t):
    return math.ceil(_han(t) / 4.5)


def _mmss(sec):
    return f"{sec // 60}:{sec % 60:02d}"


def _talk20_paras(old_no):
    """The 20-slide notes of one page as paragraphs: kept 27-slide paragraphs, then the merged ones."""
    paras = TALK20_NOTES[old_no] + TALK20_MERGED.get(old_no, [])
    assert _talk_paras("".join(paras)) == paras  # the D-112 paragraph rule gives the same paragraphs
    return paras


def build_talk20():
    assert len(prs.slides) == 27 and sorted(TALK20_NOTES) == TALK20_KEEP
    slides = list(prs.slides)
    # renumber the page-number text boxes and replace the notes, by original slide number
    for new_no, old_no in enumerate(TALK20_KEEP, 1):
        if old_no in PAGE_NO:
            runs = PAGE_NO[old_no].text_frame.paragraphs[0].runs
            assert len(runs) == 1 and runs[0].text == str(old_no)
            runs[0].text = str(new_no)
        # one paragraph per sentence or point ("\n" starts a new paragraph in python-pptx; D-112)
        slides[old_no - 1].notes_slide.notes_text_frame.text = "\n".join(_talk20_paras(old_no))
    # drop the other slides (relationship and list entry; their parts are then not written)
    sld_ids = list(prs.slides._sldIdLst)
    for old_no in range(27, 0, -1):
        if old_no not in TALK20_KEEP:
            sld_id = sld_ids[old_no - 1]
            prs.slides._sldIdLst.remove(sld_id)
            prs.part.drop_rel(sld_id.rId)
    assert len(prs.slides) == 20
    # continuous part names (slide1..20.xml, notesSlide1..20.xml); the slide XML itself is not touched
    prs.part.rename_slide_parts([sld_id.rId for sld_id in prs.slides._sldIdLst])
    for i, sl in enumerate(prs.slides, 1):
        sl.notes_slide.part.partname = PackURI(f"/ppt/notesSlides/notesSlide{i}.xml")
    cp.title = "Moto Touring Copilot Final PPT (20-slide talk)"
    prs.save(PPTX20)

    rows = []  # (new, old, original han, kept han, merged han, total han, seconds)
    for new_no, old_no in enumerate(TALK20_KEEP, 1):
        o = _han(NOTES27[old_no - 1])
        k = _han("".join(TALK20_NOTES[old_no]))
        m = _han("".join(TALK20_MERGED.get(old_no, [])))
        rows.append((new_no, old_no, o, k, m, k + m, _sec("".join(_talk20_paras(old_no)))))
    tot_o, tot_k, tot_m = sum(r[2] for r in rows), sum(r[3] for r in rows), sum(r[4] for r in rows)
    total_h, total_s = tot_k + tot_m, sum(r[6] for r in rows)
    out = [
        "# Final PPT 20 頁版講稿（2026-12-16 現場報告用）", "",
        "| 欄位 | 內容 |", "| --- | --- |",
        "| 用途 | 2026-12-16 期末現場報告（約 10 分鐘）：20 頁投影片；講完第 20 頁（結語）後切到系統示範，"
        "示範完回到第 20 頁（D-98）。備忘稿是給講者看的底稿，**保留 27 頁版的八到九成，由講者自己決定念哪些**（D-113）；"
        "全部念完會超過投影片的時間 |",
        "| 來源 | 27 頁版 `docs/final/final-slides.pptx` 的現行備忘稿（已依 D-112 分段，commit `2b1bd46`）。20 頁取自 27 頁版，"
        "順序不變，投影片內容相同，只有頁碼重排。每一頁只刪去重複或次要的句子與片語，不改寫、不新增：保留的每一段都是 27 頁版"
        "該頁某一段的子字串；被拿掉頁面的內容以 D-111 版（commit `d57eef0`）已寫好的精簡句併入，放在該頁最後 |",
        "| 產生方式 | 由 `py -3 docs/final/build_final_slides.py --talk20` 產生，與 `docs/final/final-slides-20.pptx` "
        "的備忘稿逐字相同；27 頁版與它的講稿 `final-slides-script.md` 不變 |",
        "| 字數與秒數 | 字數只計漢字（CJK 統一表意文字），英文詞、阿拉伯數字與標點不計。比例＝保留字數 ÷ 原字數（只算取自 27 頁版"
        "該頁的部分，併入的句子另計）。秒數＝（保留＋併入）÷ 4.5，無條件進位，**僅供參考；沒有實際念讀計時（NOT RUN）** |", "",
        f"**合計：原 {tot_o:,} 字，保留 {tot_k:,} 字（{tot_k / tot_o:.1%}），併入 {tot_m} 字；備忘稿共 {total_h:,} 字，"
        f"全部念完約 {total_s} 秒（{_mmss(total_s)}）**。報告的投影片時間約 7 分 30 秒，講者依此自行取捨。", "",
        "## 1. 新舊頁碼對照與字數", "",
        "| 新頁 | 原頁 | 標題 | 原字數 | 保留字數 | 比例 | 併入字數 | 合計 | 秒數 | 累計 |",
        "| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    cum = 0
    for new_no, old_no, o, k, m, t, sec in rows:
        cum += sec
        out.append(f"| {new_no} | {old_no} | {TITLES[old_no - 1]} | {o} | {k} | {k / o:.1%} | {m or '—'} | {t} | "
                   f"{sec} | {_mmss(cum)} |")
    out.append(f"| | | **合計** | **{tot_o:,}** | **{tot_k:,}** | **{tot_k / tot_o:.1%}** | **{tot_m}** | "
               f"**{total_h:,}** | **{total_s}** | **{_mmss(total_s)}** |")
    out += ["", "拿掉的原頁與其內容的去向：", "", "| 原頁 | 標題 | 去向 |", "| ---: | --- | --- |"]
    out += [f"| {o} | {TITLES[o - 1]} | {where} |" for o, where in TALK20_DROPPED]
    out += ["", "## 2. 逐頁講稿", "",
            "引用區塊與 pptx 的備忘稿逐字相同；每一句或每一個重點一段，分段與備忘稿相同。"
            "標「併入」的段落來自被拿掉的頁。投影片上的細節（表格、公式、出處）留在畫面上。", ""]
    for (new_no, old_no, o, k, m, t, sec) in rows:
        out += [f"### 第 {new_no} 頁（原第 {old_no} 頁）　{TITLES[old_no - 1]}", "",
                f"- 原 {o} 字，保留 {k} 字（{k / o:.1%}）" + (f"，併入 {m} 字" if m else "") + f"；約 {sec} 秒"]
        if old_no in TALK20_MERGED:
            out.append(f"- 最後 {len(TALK20_MERGED[old_no])} 段是併入的句子")
        if old_no in TALK20_SHORT:
            out.append("- 時間不夠時可略過，只念一段（見第 3 節）")
        if old_no == 27:
            out.append("- 念完後切到系統示範；示範完回到這一頁")
        out += [""] + "\n>\n".join(f"> {p}" for p in _talk20_paras(old_no)).split("\n") + [""]
    out += ["## 3. 時間不夠時", "",
            "以下各頁可以略過，只念下面這一段（取自該頁的備忘稿，保留了該頁的限定語），投影片文字留在畫面上。"
            "其他頁帶著限定語或實驗結論，不建議略過。", "",
            "| 新頁 | 原頁 | 只念的一段 | 全頁秒數 | 只念一段 | 省下 |", "| ---: | ---: | --- | ---: | ---: | ---: |"]
    saved = 0
    for (new_no, old_no, o, k, m, t, sec) in rows:
        if old_no in TALK20_SHORT:
            assert TALK20_SHORT[old_no] in TALK20_NOTES[old_no]
            b = _sec(TALK20_SHORT[old_no])
            saved += sec - b
            out.append(f"| {new_no} | {old_no} | {TALK20_SHORT[old_no]} | {sec} | {b} | {sec - b} |")
    out += [f"| | | **全部採用時** | | | **{saved}** |", "",
            f"全部採用時，備忘稿全部念完約 {total_s - saved} 秒（{_mmss(total_s - saved)}）。", ""]
    SCRIPT20.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"slides={len(prs.slides)} -> {PPTX20.name}, {SCRIPT20.name}; notes {total_h} han "
          f"(kept {tot_k}/{tot_o}, merged {tot_m}), ~{total_s} s")


if not ARGS.talk20:
    prs.save(PPTX)
    SCRIPT.write_text(
        "# Final PPT 講稿\n\n由 `docs/final/build_final_slides.py` 產生，與 `final-slides.pptx` 的備忘稿相同。"
        "數字與限定語取自 `DESIGN.md`（2026-12-05 的版本，程式基線 `058b19e`）；介面頁、測試數與限制在 2026-12-13 依 "
        "MVP+（程式基線 `85a5c5a`，`src/` 與 `058b19e` 相同）更新，實驗頁沒有修改。現場示範在第 18 頁之後，"
        "操作見 `docs/final/live-demo-script.md`。\n\n" + "\n".join(SCRIPT_LINES),
        encoding="utf-8", newline="\n")
    print(f"slides={len(prs.slides)} -> {PPTX.name}, {SCRIPT.name}")
else:
    build_talk20()
