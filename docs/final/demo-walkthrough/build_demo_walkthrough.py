"""Build the live-demo walkthrough deck and its script.

Run from the repository root:
    py -3 docs/final/demo-walkthrough/build_demo_walkthrough.py

Outputs (next to this file):
    demo-walkthrough.pptx        16:9, 12 slides; each slide's notes are the words to say
    demo-walkthrough-script.md   the same notes, page by page, with the operations and seconds

Needs python-pptx (not a project dependency). Work item W-DEMO-WALKTHROUGH (Lightweight,
D-81); worklog docs/governance/records/worklog/20261213-demo-walkthrough.md.

Sources:
- Words, numbers and operations: docs/final/live-demo-script.md, sections 2.2 (before going
  on stage), 3 (steps 0-5), 3.1 (optional follow-up questions), 4 (wording), 6 (when something
  goes wrong) and 7 (walkthrough of 2026-12-13). The lines are split across slides; their
  meaning and numbers are unchanged.
- Screenshots: docs/final/ui-guide/img/ (MVP+ demo entry app/demo.py, captured 2026-12-13;
  synthetic data, scripted Planner). No new screenshots.
- Fonts, colours and helpers follow docs/final/build_final_slides.py.

Baseline: MVP+ 85a5c5a (this deck changes no code). Only the demo entry app/demo.py is shown;
its results are a simulation, not experiment results.
"""
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

OUT_DIR = Path(__file__).resolve().parent
IMG = OUT_DIR.parent / "ui-guide" / "img"
PPTX = OUT_DIR / "demo-walkthrough.pptx"
SCRIPT = OUT_DIR / "demo-walkthrough-script.md"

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
DARK_ORANGE = RGBColor(0xB8, 0x55, 0x14)
SIM = RGBColor(0x5B, 0x3A, 0x73)      # the "模擬" badge
RED = RGBColor(0xB0, 0x3A, 0x2E)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
PAGES = []          # (number, title, operations, seconds, notes) for the script
_count = [0]


# ---------- helpers (same style as build_final_slides.py) ----------
def _font(run, size, bold=False, color=INK, mono=False):
    run.font.size = Pt(size)
    run.font.bold = bold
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


def _bullet(p, level=0, char="•"):
    ppr = p._p.get_or_add_pPr()
    ppr.set("marL", str(int(Inches(0.28 + 0.28 * level))))
    ppr.set("indent", str(int(-Inches(0.24))))
    bf = etree.SubElement(ppr, qn("a:buFont"))
    bf.set("typeface", "Arial")
    bc = etree.SubElement(ppr, qn("a:buChar"))
    bc.set("char", char)


def _numbered(p, start=1):
    ppr = p._p.get_or_add_pPr()
    ppr.set("marL", str(int(Inches(0.34))))
    ppr.set("indent", str(int(-Inches(0.34))))
    an = etree.SubElement(ppr, qn("a:buAutoNum"))
    an.set("type", "arabicPeriod")
    if start != 1:
        an.set("startAt", str(start))


def text(slide, x, y, w, h, paras, size=16, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margin=0.05, name=None):
    """paras: list of str or dict(t=, size=, bold=, color=, bullet=, num=, mono=, runs=[...])."""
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
        if item.get("num"):
            _numbered(p, item.get("start", 1))
        runs = item.get("runs") or [dict(t=item["t"])]
        for r in runs:
            run = p.add_run()
            run.text = r["t"]
            _font(run, r.get("size", item.get("size", size)),
                  r.get("bold", item.get("bold", False)),
                  r.get("color", item.get("color", color)),
                  r.get("mono", item.get("mono", False)))
    return tb


def box(slide, x, y, w, h, fill=CARD, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        radius=0.08):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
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


def table(slide, x, y, w, col_w, rows, size=12, row_h=0.42):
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
            cell.fill.fore_color.rgb = ASPHALT if r == 0 else (CARD if r % 2 else WHITE)
            run = cell.text_frame.paragraphs[0].add_run()
            run.text = rows[r][c]
            _font(run, size, bold=(r == 0 or c == 0), color=WHITE if r == 0 else INK)
    return tbl


def sim_badge(slide):
    b = box(slide, 11.03, 0.24, 1.7, 0.38, fill=SIM, radius=0.2)
    shape_text(b, [dict(t="模擬・合成資料", size=12, bold=True, color=WHITE)], margin=0.02)


def picture(slide, name, x, y, w=None, h=None, crop=None):
    """Place docs/final/ui-guide/img/<name>, keeping its aspect ratio.

    crop = (top_px, bottom_px) keeps only that band of the screenshot. Returns (w, h) in inches.
    """
    p = slide.shapes.add_picture(str(IMG / name), Inches(x), Inches(y))
    W, H = p.image.size
    top, bottom = crop or (0, H)
    aspect = W / (bottom - top)
    if w is None:
        w = h * aspect
    elif h is None:
        h = w / aspect
    p.crop_top = top / H
    p.crop_bottom = (H - bottom) / H
    p.width = Inches(w)
    p.height = Inches(h)
    p.line.color.rgb = LINE
    p.line.width = Pt(0.75)
    return w, h


def caption(slide, x, y, w, t):
    text(slide, x, y, w, 0.3, [dict(t=t, size=10, color=MUTED)], margin=0)


def new_slide(title, notes, ops="—", secs="—", kicker="示範操作流程", dark=False):
    _count[0] += 1
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = ASPHALT if dark else WHITE
    if not dark:
        text(s, 0.6, 0.28, 10.2, 0.35, [dict(t=kicker, size=12, bold=True, color=ORANGE)],
             margin=0)
        text(s, 0.6, 0.6, 12.1, 0.8, [dict(t=title, size=28, bold=True, color=INK)],
             margin=0, name="Title")
        text(s, 0.6, 7.02, 8.0, 0.3, [dict(t="Moto Touring Copilot · 現場示範的操作流程（示範入口，模擬）",
                                            size=10, color=GREY)], margin=0)
        text(s, 11.73, 7.02, 1.0, 0.3, [dict(t=str(_count[0]), size=10, color=GREY,
                                              align=PP_ALIGN.RIGHT)], margin=0)
    sim_badge(s)
    s.notes_slide.notes_text_frame.text = notes
    PAGES.append((_count[0], title, ops, secs, notes))
    return s


def panel(slide, x, w, secs, ops, points, tip=None, y=1.5, bottom=6.85, size=14):
    """Right-hand panel: time badge, numbered operations, what to point at, optional tip."""
    b = box(slide, x, y, w, 0.5, fill=ORANGE)
    shape_text(b, [dict(t=secs, size=15, bold=True, color=WHITE)])
    paras = [dict(t="操作", size=size + 1, bold=True, color=TEAL, after=3)]
    paras += [dict(t=o, size=size, num=True, after=3) for o in ops]
    paras += [dict(t="指給聽眾看", size=size + 1, bold=True, color=TEAL, after=3)]
    paras += [dict(t=p, size=size, bullet=True, after=3) for p in points]
    text(slide, x, y + 0.65, w, bottom - y - 0.65 - (0.9 if tip else 0), paras, margin=0)
    if tip:
        t = box(slide, x, bottom - 0.8, w, 0.8, fill=PALE_TEAL)
        text(slide, x + 0.15, bottom - 0.74, w - 0.3, 0.7,
             [dict(t=tip, size=12, color=INK)], margin=0, anchor=MSO_ANCHOR.MIDDLE)


def arrow_ops(ops):
    return " → ".join(ops)


# ---------- the spoken lines (live-demo-script.md section 3 / 3.1) ----------
L0 = ("接下來示範介面。左邊輸入、右邊看結果。這是示範入口，頁面上標了『模擬』：資料全部是合成的，"
      "Planner 的回覆是寫好的腳本，不呼叫任何 API，所以畫面上的結果不是實驗結果，只是讓大家看流程。")
L1 = ("這趟是來回，從示範出發點經示範山莊到示範山頂，最晚五點回到出發點。按規劃之後是 FEASIBLE。"
      "這個時鐘每一格是一個候選出發時間，從早上六點到四點四十五分，每十五分鐘一個，共 44 個都可行；"
      "指針指的是最晚可以出發的四點四十五分。典型抵達和保守抵達都是四點五十一分，離限制還有 8 分鐘。"
      "下面的日照時間軸把這一段放大，看得出出發、抵達和限制的關係。")
L2 = ("Validation 分頁是獨立的 Validator 逐條檢查的結果：日照與期限、油量、天氣、路況，"
      "最後一條檢查輸出的每個數字都能追到來源，五條都通過。下面這張矩陣是 44 個候選在每條規則的結果，"
      "這次沒有任何 FAIL。這些圖只是把 Validator 的結果畫出來，不另外做判斷；同樣的結果下面也有逐條的文字。")
L3 = "換一個情境：一樣經示範山莊到示範山頂來回，但這次從示範車站出發，出發油量只有 21%。"
L4A = "系統評估了 44 個出發時間，全部不可行：矩陣上油量這一排整排都是 FAIL。"
L4B = ("它挑出最接近可行的 16:30 出發，明確標示這不是有效的建議：回到終點只剩 2.3 公升，"
       "低於安全保留的 2.4 公升。路況這條是 UNKNOWN，因為沒有路況資料來源，系統請騎士出發前自己查，"
       "而且自己查了也不會改成通過。")
L4C = "最下面是重新規劃的紀錄：系統兩次調整休息，還是不可行，到第二次就停；替代方案也標明沒有驗證、不會自動執行。"
L31 = ("行程描述沒寫起點，休息的地點也對不到清單，Planner 會在同一輪一次問完，回答之後才規劃。"
       "這次是有條件可行，條件是出發前自己確認路況。")
L5 = "示範就到這裡，接下來是實驗。"
assert "".join([L4A, L4B, L4C]).startswith("系統評估了 44 個出發時間")

# ---------- slides ----------
# 1 Cover
s = new_slide("現場示範的操作流程", dark=True, notes=(
    "（本頁不念。）這份投影片是現場示範的演練稿，也是備案：瀏覽器正常時，照每一頁的操作在示範入口上做，"
    "念備忘稿的台詞；示範入口出狀況時，直接投影這份投影片的第 3 到第 10 頁與第 12 頁，照同樣的台詞講。"))
text(s, 0.9, 1.35, 11.5, 0.4, [dict(t="期末報告 · 現場示範的演練稿與備案", size=16, bold=True,
                                    color=ORANGE)], margin=0)
text(s, 0.9, 1.9, 11.5, 1.1, [dict(t="現場示範的操作流程", size=48, bold=True, color=WHITE)],
     margin=0, name="Title")
text(s, 0.9, 3.0, 11.5, 0.6, [dict(t="示範入口 app/demo.py · 放在期末簡報第 18 頁之後，示範完切回第 19 頁",
                                   size=20, color=GREY)], margin=0)
for i, (h, d) in enumerate([("主流程 約 2 分 30 秒", "步驟 0～5"),
                            ("可選 約 40 秒", "同一輪的追問（時間多出來時）"),
                            ("時間是估計", "台詞以每秒 4～5 個字估計，含操作時間；沒有實際念過計時")]):
    b = box(s, 0.9 + i * 3.9, 3.95, 3.65, 1.15, fill=RGBColor(0x2C, 0x3A, 0x42))
    text(s, 1.1 + i * 3.9, 4.05, 3.25, 1.0, [dict(t=h, size=17, bold=True, color=WHITE),
                                              dict(t=d, size=12, color=GREY)], margin=0)
b = box(s, 0.9, 5.45, 11.5, 1.2, fill=SIM)
text(s, 1.1, 5.55, 11.1, 1.0, [
    dict(t="模擬：示範入口不是實際執行，也不是實驗結果", size=17, bold=True, color=WHITE),
    dict(t="畫面全部是合成資料，Planner 的回覆是預先寫好的腳本，不呼叫任何 API；示範只展示介面與流程，"
           "不是 E1 Lite 或 E2 的結果。正式入口 app/main.py --config 不在現場開。", size=13, color=WHITE)],
     margin=0)

# 2 Before going on stage (2.2)
s = new_slide("上台前 5 分鐘", kicker="準備（live-demo-script 第 2.2 節）", secs="上台前",
              ops=arrow_ops(["啟動示範入口", "瀏覽器開 localhost:8501 並等頁面完全出現", "視窗放到最大",
                             "情境維持預設，還不要按「載入情境」", "關掉通知與其他分頁"]),
              notes=("（本頁不念，上台前自己照著做。）在 repo 根目錄開 PowerShell 啟動示範入口；瀏覽器開 "
                     "localhost 8501，等右側出現「尚未規劃」與示意圖，新開的頁面第一次載入要十幾秒，"
                     "所以要事先開好，示範中不要重新整理。瀏覽器視窗放到最大。示範情境維持預設的"
                     "「示範：可行的計畫」，還不要按「載入情境」。關掉通知與其他分頁；PowerShell 視窗留著但不要投影。"))
text(s, 0.6, 1.5, 7.4, 5.3, [
    dict(t="在 repo 根目錄開 PowerShell，啟動示範入口：", size=15, num=True, after=4),
    dict(t='$env:PYTHONPATH = "src"; .venv\\Scripts\\python.exe -m streamlit run app/demo.py',
         size=12, mono=True, color=DARK_ORANGE, after=10),
    dict(t="瀏覽器開 http://localhost:8501，等頁面完全出現（右側出現「尚未規劃」與示意圖）。"
           "第一次載入約十幾秒（2026-12-13 走查約 12 秒），要事先開好；示範中不要重新整理。", size=15, num=True,
         start=2),
    dict(t="瀏覽器視窗放到最大（寬版介面是為 1366 px 左右的寬度設計的）。", size=15, num=True, start=2),
    dict(t="「示範情境（模擬）」預設就是「示範：可行的計畫（附上 Planner 的補充說明）」，還不要按「載入情境」。",
         size=15, num=True, start=2),
    dict(t="關掉通知與其他分頁；PowerShell 視窗留著但不要投影（它顯示的是本機路徑）。", size=15, num=True,
         start=2)],
     margin=0)
b = box(s, 8.4, 1.5, 4.33, 0.5, fill=ORANGE)
shape_text(b, [dict(t="不計入示範時間", size=15, bold=True, color=WHITE)])
w, h = picture(s, "f02-scenario.png", 8.4, 2.2, w=4.33)
caption(s, 8.4, 2.25 + h, 4.33, "左側最上方：說明框、示範情境選單、「載入情境」按鈕")

# 3 Step 0
OPS0 = ["切到瀏覽器（頁面已事先開好）"]
s = new_slide("步驟 0　頁面分左右兩區", kicker="步驟 0 · 15 秒", secs="15 秒", ops=arrow_ops(OPS0), notes=L0)
w, h = picture(s, "f00-initial.png", 0.6, 1.5, w=7.6, crop=(70, 900))
caption(s, 0.6, 1.55 + h, 7.6, "剛開啟的頁面（上半部）：左側 Mission Input 是操作，右側 Trip Result 區是結果")
panel(s, 8.55, 4.18, "15 秒｜累計 0:15", OPS0,
      ["頁首的「模擬」標籤", "左側的藍色說明框", "右側的「尚未規劃」"],
      tip="「規劃」按鈕在左側表單的最下方，要往下捲才按得到；按下之後按 Home 回到頁面最上方。")

# 4 Step 1
OPS1 = ["按「載入情境」", "左側往下捲到表單最下方", "按「規劃」（不到 1 秒出結果）", "按 Home 回到最上方"]
s = new_slide("步驟 1　可行的計畫：FEASIBLE", kicker="步驟 1 · 40 秒", secs="40 秒", ops=arrow_ops(OPS1), notes=L1)
w1, h1 = picture(s, "s01-r2-clock.png", 0.6, 1.5, w=4.75)
w2, h2 = picture(s, "s01-r3-daylight.png", 0.6, 1.6 + h1, w=4.75)
caption(s, 0.6, 1.65 + h1 + h2, 4.75, "Trip Result：狀態、Departure Clock、四個時間；Daylight Window")
panel(s, 5.7, 7.03, "40 秒｜累計 0:55", OPS1,
      ["FEASIBLE 狀態標籤",
       "Departure Clock 的指針與「限制 17:00」：候選 06:00–16:45，每 15 分鐘，共 44 個（可行 44 個）",
       "四個時間：最晚出發 16:45、典型抵達 16:51、保守抵達 16:51、時間餘裕 8 分",
       "Daylight Window 的放大區：出發、抵達與限制"],
      tip="「行程型態」不需要手動選：示範的 Planner 從行程描述讀出「來回」。")

# 5 Step 2
OPS2 = ["點右側的「Validation & Replanning」分頁"]
s = new_slide("步驟 2　Validation 分頁：五條都通過", kicker="步驟 2 · 25 秒", secs="25 秒",
              ops=arrow_ops(OPS2), notes=L2)
w1, h1 = picture(s, "s01-v1-mission.png", 0.6, 1.5, w=7.3)
w2, h2 = picture(s, "s01-v2-matrix.png", 0.6, 1.62 + h1, w=7.3)
caption(s, 0.6, 1.67 + h1 + h2, 7.3, "Mission Validation（推薦的候選 16:45 出發）；Validation Matrix（44 個候選）")
panel(s, 8.25, 4.48, "25 秒｜累計 1:20", OPS2,
      ["Mission Validation 的五個 PASS：日照與期限、油量、天氣、路況、可追溯",
       "Validation Matrix：規則 1–4 都沒有 FAIL"],
      tip="這些圖只呈現 Validator 的結果，不另外做判斷；同樣的結果下面也有逐條的文字。")

# 6 Step 3
OPS3 = ["左側選「示範：重新規劃兩次之後仍然不可行」", "按「載入情境」", "往下捲", "按「規劃」", "按 Home"]
s = new_slide("步驟 3　換情境：出發油量 21%", kicker="步驟 3 · 15 秒", secs="15 秒", ops=arrow_ops(OPS3), notes=L3)
w, h = picture(s, "s06-a-input.png", 0.6, 1.5, h=5.05, crop=(0, 1240))
caption(s, 0.6, 1.55 + h, 5.0, "載入情境後的左側（Trip Planner）")
panel(s, 4.25, 8.48, "15 秒｜累計 1:35", OPS3,
      ["左側的行程描述", "出發油量 21%"],
      tip="載入情境後右側回到「尚未規劃」；分頁會停在上一次的位置（Validation & Replanning）。")

# 7 Step 4a
OPS4A = ["結果直接出現在 Validation 分頁（分頁停在上一次的位置）", "畫面停在中段時，按 Home 回到原因摘要"]
s = new_slide("步驟 4　不可行：44 個出發時間全部不可行", kicker="步驟 4 · 50 秒（之 1）", secs="15 秒",
              ops=arrow_ops(OPS4A), notes=L4A)
w1, h1 = picture(s, "s06-v1-reason.png", 0.6, 1.5, w=7.3)
w2, h2 = picture(s, "s06-v2-matrix.png", 0.6, 1.62 + h1, w=7.3)
caption(s, 0.6, 1.67 + h1 + h2, 7.3, "原因摘要；不可行的 Validation Matrix（框出的是代表性失敗候選）")
panel(s, 8.25, 4.48, "15 秒｜累計 1:50", OPS4A,
      ["原因摘要：44 個出發時間都不可行（規則 1 不通過 1 個、規則 2 不通過 44 個）",
       "Validation Matrix：規則 2（油量）整排 FAIL"])

# 8 Step 4b
OPS4B = ["往下捲到代表性失敗候選與它的 Mission Validation"]
s = new_slide("步驟 4　代表性失敗候選：16:30 出發", kicker="步驟 4 · 50 秒（之 2）", secs="25 秒",
              ops=arrow_ops(OPS4B), notes=L4B)
w1, h1 = picture(s, "s06-v3-failcand.png", 0.6, 1.5, w=5.9)
w2, h2 = picture(s, "s06-v4-mission.png", 0.6, 1.6 + h1, w=5.9)
caption(s, 0.6, 1.65 + h1 + h2, 5.9, "代表性失敗候選與替代方案；它的 Mission Validation")
panel(s, 6.85, 5.88, "25 秒｜累計 2:15", OPS4B,
      ["「代表性失敗候選：16:30 出發」，標明「這不是有效的建議」",
       "規則 2 FAIL：回到終點只剩 2.3 公升，低於安全保留的 2.4 公升",
       "規則 4 UNKNOWN：沒有路況資料來源，請騎士出發前自己查；自己查了也不會改成通過",
       "替代方案：標明未經驗證，不會自動執行"])

# 9 Step 4c
OPS4C = ["捲到最下面的「重新規劃紀錄」"]
s = new_slide("步驟 4　重新規劃紀錄：兩次之後停止", kicker="步驟 4 · 50 秒（之 3）", secs="10 秒",
              ops=arrow_ops(OPS4C), notes=L4C)
w, h = picture(s, "s06-v5-replan.png", 0.6, 1.5, w=7.3)
caption(s, 0.6, 1.55 + h, 7.3, "重新規劃紀錄：初次評估加上最多 2 次重新規劃")
panel(s, 8.25, 4.48, "10 秒｜累計 2:25", OPS4C,
      ["重新規劃 3 輪（0–2），每輪都是 INFEASIBLE",
       "只調整休息，到第二次就停"],
      tip="接著做第 10 頁（可選），或直接到第 12 頁切回簡報。")

# 10 Optional 3.1
OPS31 = ["左側選「示範：同一輪追問起點、行程型態與休息地點」", "按「載入情境」", "往下捲，按「規劃」",
         "回答四個追問：起點「示範出發點」、行程型態「來回」、休息地點「示範山莊」、方向「去程」",
         "按「回覆並繼續規劃」", "按 Home"]
s = new_slide("可選　同一輪的追問：CONDITIONAL", kicker="時間多出來時 · 約 40 秒（第 3.1 節）",
              secs="約 40 秒（可選）", ops=arrow_ops(OPS31), notes=L31)
w1, h1 = picture(s, "s04-b-questions.png", 0.6, 1.5, h=5.05)
w2, h2 = picture(s, "s04-c-result.png", 0.75 + w1, 1.5, w=4.3, crop=(80, 700))
caption(s, 0.6, 1.55 + 5.05, 4.0, "左側：同一輪的四個追問")
caption(s, 0.75 + w1, 1.55 + h2, 4.3, "回答後的右側：CONDITIONAL，最晚 16:30 出發")
px = 0.75 + w1 + 4.3 + 0.3
panel(s, px, 12.73 - px, "+40 秒（可選）", OPS31,
      ["左側「規劃結束」下方的四個追問", "CONDITIONAL（有條件可行），最晚 16:30 出發",
       "規則 4 UNKNOWN：出發前要確認路況"], size=12)

# 11 When something goes wrong (section 6)
s = new_slide("出狀況時與備案", kicker="備用（live-demo-script 第 6 節）", secs="—",
              ops="不在主流程；沒有狀況時跳過本頁",
              notes=("（本頁不念，備用。）頁面一直是灰色的骨架，再等 10 秒，仍然不行就切到備案。"
                     "按了沒有反應或出現錯誤，不要現場除錯，切到備案，照同樣的台詞講。按了「規劃」看不到結果，"
                     "按 Home 回到最上方。選錯情境，重新選、按「載入情境」，不要重新整理。伺服器關掉了，"
                     "在 PowerShell 重新執行第 2 頁的指令，再等十幾秒。投影看不清楚，調整瀏覽器縮放，或改用備案。"))
table(s, 0.6, 1.5, 7.0, [2.6, 4.4], [
    ["狀況", "處理"],
    ["頁面一直是灰色的骨架", "再等 10 秒；仍然不行就切到備案截圖。"],
    ["按了沒有反應、出現錯誤", "不要現場除錯。切到備案截圖，照台詞講。"],
    ["按了「規劃」看不到結果", "結果在右側、頁面上方：按 Home 回到最上方。"],
    ["選錯情境", "重新選情境、按「載入情境」，不要重新整理頁面。"],
    ["伺服器關掉了", "重新執行第 2 頁的指令，再等頁面載入（十幾秒）。"],
    ["投影看不清楚", "調整瀏覽器縮放，或改用備案截圖。"]], size=12, row_h=0.62)
text(s, 7.95, 1.45, 4.78, 0.4, [dict(t="備案：本投影片就是備案截圖", size=15, bold=True, color=TEAL)],
     margin=0)
table(s, 7.95, 1.9, 4.78, [0.95, 1.1, 2.73], [
    ["步驟", "本投影片", "截圖（ui-guide/img）"],
    ["0", "第 3 頁", "f00-initial"],
    ["1", "第 4 頁", "s01-r2-clock、s01-r3-daylight"],
    ["2", "第 5 頁", "s01-v1-mission、s01-v2-matrix"],
    ["3", "第 6 頁", "s06-a-input"],
    ["4", "第 7–9 頁", "s06-v1～v5"],
    ["3.1", "第 10 頁", "s04-b-questions、s04-c-result"]], size=11, row_h=0.5)
text(s, 7.95, 5.6, 4.78, 1.2, [dict(
    t="截圖是 2026-12-13 以 MVP+ 的示範入口擷取的（合成資料）。現場的備案以這些截圖為準。",
    size=12, color=MUTED)], margin=0)

# 12 End (step 5)
OPS5 = ["切回簡報第 19 頁"]
s = new_slide("步驟 5　結束示範，切回簡報", kicker="步驟 5 · 5 秒", secs="5 秒", ops=arrow_ops(OPS5), notes=L5)
for i, (st, d, f) in enumerate([("FEASIBLE", "可行的計畫：最晚 16:45 出發，典型與保守抵達 16:51，餘裕 8 分", TEAL),
                                ("INFEASIBLE", "出發油量 21%：44 個候選全部不可行；代表性失敗候選 16:30；重新規劃 3 輪（0–2）", RED),
                                ("CONDITIONAL", "（可選）同一輪追問之後：最晚 16:30 出發，規則 4 UNKNOWN", DARK_ORANGE)]):
    x = 0.6 + i * 4.1
    box(s, x, 1.55, 3.8, 1.55, fill=f)
    text(s, x + 0.2, 1.68, 3.4, 1.35, [dict(t=st, size=18, bold=True, color=WHITE, after=4),
                                       dict(t=d, size=14, color=WHITE)], margin=0)
b = box(s, 0.6, 3.4, 3.8, 0.5, fill=ORANGE)
shape_text(b, [dict(t="5 秒｜合計約 2:30", size=15, bold=True, color=WHITE)])
text(s, 0.6, 4.05, 3.8, 2.4, [dict(t="操作", size=15, bold=True, color=TEAL, after=3),
                              dict(t="切回簡報第 19 頁（E1 Lite）", size=14, num=True)], margin=0)
box(s, 4.7, 3.4, 8.03, 2.75, fill=PALE_ORANGE)
text(s, 4.95, 3.55, 7.55, 2.55, [
    dict(t="講的時候注意（第 4 節的用語）", size=16, bold=True, color=ORANGE, after=6),
    dict(t="「保守抵達」就叫保守抵達，不說成 P90 或任何百分位數。", size=14, bullet=True, after=4),
    dict(t="規則 3 的高降雨機率是本專題的規則，不是官方的警特報。", size=14, bullet=True, after=4),
    dict(t="不說個人配速比 Google Maps 準。", size=14, bullet=True, after=4),
    dict(t="示範入口的結果是腳本化的，不說成「AI 算出來的」或「實驗結果」。", size=14, bullet=True, after=4),
    dict(t="圖（Departure Clock、Validation Matrix 等）只呈現 Validator 的結果，不說成「圖在判斷」或新的分析。",
         size=14, bullet=True, after=4)], margin=0)

cp = prs.core_properties  # no local names in the file
cp.author = cp.last_modified_by = ""
cp.title = "Moto Touring Copilot live demo walkthrough"
prs.save(PPTX)

# ---------- script ----------
lines = [
    "# 現場示範的操作流程：簡報與逐字稿",
    "",
    "由 `docs/final/demo-walkthrough/build_demo_walkthrough.py` 產生，與 `demo-walkthrough.pptx` 的備忘稿逐字相同。"
    "要修改時改腳本再重新產生，不要直接改本檔或投影片。",
    "",
    "| 欄位 | 內容 |",
    "| --- | --- |",
    "| 用途 | 2026-12-16 期末現場報告前的演練；現場示範出狀況時，直接投影 `demo-walkthrough.pptx` 當備案 |",
    "| 示範入口 | 只有示範入口 `app/demo.py`（合成資料、腳本化的 Planner，不呼叫任何 API）；正式入口 `app/main.py --config` 不出現 |",
    "| 依據 | `docs/final/live-demo-script.md` 第 2.2、3、3.1、4、6、7 節；台詞分到各頁，意思與數字不變。擷圖是 `docs/final/ui-guide/img/` 的 MVP+ 擷圖（2026-12-13） |",
    "| 基線 | MVP+ `85a5c5a`（本工作不改程式） |",
    "| 合計時間 | 主流程約 2 分 30 秒（步驟 0～5，第 3～9 頁與第 12 頁）；可選的追問約 40 秒（第 10 頁）。台詞以每秒 4～5 個字估計，含操作時間；台詞沒有實際念過計時 |",
    "| 放的位置 | 期末簡報第 18 頁之後；示範完切回第 19 頁 |",
    "",
    "**示範入口是模擬，不是實驗結果。** 畫面全部是合成資料，Planner 的回覆是預先寫好的腳本，頁面標「模擬」；"
    "示範只展示介面與流程，不是實際執行，也不是 E1 Lite 或 E2 的結果。",
    "",
    "每一頁的「逐字稿」就是該頁的備忘稿。標「（本頁不念…）」的頁面是給報告者自己看的。",
    "",
]
for n, title, ops, secs, notes in PAGES:
    lines += [f"## {n}. {title}", "", f"- 操作：{ops}", f"- 秒數：{secs}", "", "逐字稿：", "", notes, ""]
SCRIPT.write_text("\n".join(lines), encoding="utf-8", newline="\n")
print(f"wrote {PPTX.name} ({len(prs.slides)} slides) and {SCRIPT.name}")
