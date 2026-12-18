"""Build the DIC3 deliverables in docs/final/dic3/.

Run from the repository root (Windows, needs python-docx, python-pptx and Microsoft Office):
    py -3 docs/final/dic3/build_dic3.py

Outputs:
  project-analysis.docx / .pdf   from project-analysis.md (Word exports the PDF)
  infographic-a4.pptx / .png / .pdf   one A4 landscape page, 15 zones (PowerPoint exports)

Every figure comes from DESIGN.md (baseline 058b19e) section 11 and the records named in
docs/governance/records/worklog/20261206-final-dic3.md. The status line, the architecture box
of module 8 and the test count were brought to the MVP+ baseline 85a5c5a (src/ equal to
058b19e) by W-MVP-HANDOVER (docs/governance/records/worklog/20261213-mvp-handover.md);
the experiment numbers are unchanged. In its second round (D-78) the video line of the report and
of zone 15 was changed to the video re-shot on 85a5c5a, and the demo entry in zone 1 is now
labelled as simulated (TI-HO-1). W-FR4-WORDING (D-88) reworded FR4 in zone 5 and re-ran only
build_infographic(); the report was not rebuilt. W-FINAL-DOCS (D-120) brought the handover lines (zones 1
and 15, the status line) and the report to 2026-12-18: the deployed demo site, the 21-slide submission
deck and the presentation held on 2026-12-16; the test count gained the 3614645 run.
"""
import re
from pathlib import Path

import win32com.client
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn as dqn
from docx.shared import Cm, Pt, RGBColor as DRGB
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt as PPt

HERE = Path(__file__).resolve().parent
FONT = "Microsoft JhengHei"
MONO = "Consolas"


# ====================================================================== report
def _ea(run, mono=False):
    run.font.name = MONO if mono else FONT
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(dqn("w:rFonts"))
    if fonts is None:
        fonts = etree.SubElement(rpr, dqn("w:rFonts"))
    fonts.set(dqn("w:eastAsia"), FONT)


def _inline(par, text, size=10.5):
    for tok in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not tok:
            continue
        if tok.startswith("**"):
            r = par.add_run(tok[2:-2]); r.bold = True; _ea(r)
        elif tok.startswith("`"):
            r = par.add_run(tok[1:-1]); _ea(r, mono=True)
        else:
            r = par.add_run(tok); _ea(r)
        r.font.size = Pt(size)


def build_report():
    md = (HERE / "project-analysis.md").read_text(encoding="utf-8").splitlines()
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.0))
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    for name in ("Normal", "List Bullet", "List Bullet 2", "List Number", "Title", "Heading 1",
                 "Heading 2"):
        st = doc.styles[name]
        st.font.name = FONT
        st.element.get_or_add_rPr()
        rf = st.element.rPr.find(dqn("w:rFonts"))
        if rf is None:
            rf = etree.SubElement(st.element.rPr, dqn("w:rFonts"))
        rf.set(dqn("w:eastAsia"), FONT)
    doc.styles["Normal"].font.size = Pt(10.5)
    doc.styles["Normal"].paragraph_format.space_after = Pt(4)
    doc.styles["Normal"].paragraph_format.line_spacing = 1.15
    for name, size in (("Title", 15.5), ("Heading 1", 13.5), ("Heading 2", 11.5)):
        doc.styles[name].font.size = Pt(size)
        doc.styles[name].font.color.rgb = DRGB(0x1F, 0x2A, 0x30)
    for line in md:
        if not line.strip():
            continue
        if line.startswith("# "):
            p = doc.add_paragraph(style="Title"); _inline(p, line[2:], 15.5)
        elif line.startswith("## "):
            p = doc.add_paragraph(style="Heading 1"); _inline(p, line[3:], 13.5)
        elif line.startswith("### "):
            p = doc.add_paragraph(style="Heading 2"); _inline(p, line[4:], 11.5)
        elif re.match(r"^\s{2,}- ", line):
            p = doc.add_paragraph(style="List Bullet 2"); _inline(p, line.strip()[2:])
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet"); _inline(p, line[2:])
        elif re.match(r"^\d+\. ", line):
            p = doc.add_paragraph(style="List Number"); _inline(p, re.sub(r"^\d+\. ", "", line))
        else:
            p = doc.add_paragraph(); _inline(p, line)
        p.paragraph_format.space_after = Pt(3)
    docx = HERE / "project-analysis.docx"
    doc.core_properties.author = doc.core_properties.last_modified_by = ""  # no local names in the file
    doc.core_properties.title = "Moto Touring Copilot DIC3 project analysis"
    doc.save(docx)
    word = win32com.client.DispatchEx("Word.Application")
    try:
        d = word.Documents.Open(str(docx), ReadOnly=True)
        d.SaveAs2(str(HERE / "project-analysis.pdf"), FileFormat=17)
        pages = d.ComputeStatistics(2)
        d.Close(False)
    finally:
        word.Quit()
    print("report pages:", pages)


# ================================================================= infographic
ASPHALT = RGBColor(0x1F, 0x2A, 0x30)
INK = RGBColor(0x22, 0x31, 0x3A)
MUTED = RGBColor(0x55, 0x62, 0x6A)
CARD = RGBColor(0xF4, 0xF6, 0xF7)
ORANGE = RGBColor(0xE8, 0x76, 0x2C)
DARK_ORANGE = RGBColor(0xB8, 0x55, 0x14)
TEAL = RGBColor(0x3F, 0x7F, 0x86)
PALE_ORANGE = RGBColor(0xFC, 0xEB, 0xDF)
PALE_TEAL = RGBColor(0xE2, 0xEF, 0xF0)
GREY = RGBColor(0xA9, 0xB4, 0xBA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ARROW = RGBColor(0x6B, 0x7A, 0x84)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(11.69), Inches(8.27)
S = prs.slides.add_slide(prs.slide_layouts[6])
BODY = 7.0


def _font(run, size, bold=False, color=INK, mono=False):
    run.font.size = PPt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = MONO if mono else FONT
    rpr = run._r.get_or_add_rPr()
    rpr.set("lang", "zh-TW")
    rpr.set("altLang", "en-US")
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", FONT if tag == "a:ea" else (MONO if mono else FONT))


def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None, radius=None):
    s = S.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = PPt(0.75)
    s.shadow.inherit = False
    if radius is not None:
        s.adjustments[0] = radius
    return s


def text(x, y, w, h, paras, size=BODY, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         margin=0.03, spacing=1.5):
    """paras: str, or list of runs [(text, dict)], or dict(runs=..., bullet=True)."""
    tb = S.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    for i, item in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = PPt(spacing)
        if isinstance(item, str):
            item = {"runs": [(item, {})]}
        elif isinstance(item, list):
            item = {"runs": item}
        if item.get("bullet"):
            ppr = p._p.get_or_add_pPr()
            ppr.set("marL", str(int(Inches(0.11))))
            ppr.set("indent", str(int(-Inches(0.09))))
            bf = etree.SubElement(ppr, qn("a:buFont")); bf.set("typeface", "Arial")
            bc = etree.SubElement(ppr, qn("a:buChar")); bc.set("char", "•")
        for t, o in item["runs"]:
            r = p.add_run()
            r.text = t
            _font(r, o.get("size", size), o.get("bold", False), o.get("color", color),
                  o.get("mono", False))
    return tb


def L(label, body, lc=DARK_ORANGE):
    return [(label + "　", {"bold": True, "color": lc}), (body, {})]


def B(body, label=None):
    runs = ([(label + "：", {"bold": True})] if label else []) + [(body, {})]
    return {"runs": runs, "bullet": True}


def arrow(x1, y1, x2, y2, w=1.0):
    c = S.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = ARROW
    c.line.width = PPt(w)
    tail = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
    tail.set("type", "triangle"); tail.set("w", "sm"); tail.set("len", "sm")


def zone(x, y, w, h, n, title, en):
    rect(x, y, w, h, CARD, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.035)
    rect(x, y, w, 0.27, ASPHALT, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
    rect(x, y + 0.14, w, 0.13, ASPHALT)
    c = rect(x + 0.05, y + 0.035, 0.2, 0.2, ORANGE, MSO_SHAPE.OVAL)
    tf = c.text_frame
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(n); _font(r, 8, True, WHITE)
    text(x + 0.3, y + 0.01, w - 0.35, 0.26,
         [[(title, {"bold": True, "color": WHITE, "size": 9.5}),
           ("  " + en, {"color": GREY, "size": 7})]], anchor=MSO_ANCHOR.MIDDLE, margin=0)
    return x + 0.08, y + 0.33, w - 0.16, h - 0.38


def build_infographic():
    # header band
    rect(0, 0, 11.69, 0.82, ASPHALT)
    text(0.18, 0.06, 7.6, 0.45, [[("重機旅遊規劃顧問（Moto Touring Copilot）", {"bold": True, "color": WHITE, "size": 19})]], margin=0)
    text(0.18, 0.5, 7.6, 0.28, [[("單一 Planner LLM ＋ 確定性工具 ＋ 獨立 Validator 的重機一日行程規劃 Agent", {"color": WHITE, "size": 9.5}),
                                 ("　｜ AIoT 期末專題 · 第 12 組", {"color": ORANGE, "size": 9.5, "bold": True})]], margin=0)
    text(8.0, 0.08, 3.55, 0.7, [
        [("狀態　", {"bold": True, "color": ORANGE, "size": 7.5}), ("期末，2026-12-18（程式基線 MVP+ 85a5c5a；src 同 B4）", {"color": WHITE, "size": 7.5})],
        [("依據　", {"bold": True, "color": ORANGE, "size": 7.5}), ("DESIGN.md；數字取自 §11 的彙總表", {"color": WHITE, "size": 7.5})],
        [("定位　", {"bold": True, "color": ORANGE, "size": 7.5}), ("個人化出發前決策輔助（不做事故預測）", {"color": WHITE, "size": 7.5})],
    ], spacing=1)

    g = 0.08
    r1, r2, r3, r4 = 0.9, 2.4, 4.53, 6.29
    h1, h2, h3, h4 = 1.42, 2.05, 1.68, 1.9
    w4 = (11.39 - 3 * g) / 4
    xs4 = [0.15 + i * (w4 + g) for i in range(4)]

    # 1 overview
    x, y, w, h = zone(xs4[0], r1, w4, h1, 1, "專題概覽", "Overview")
    text(x, y, w, h, [L("名稱", "重機旅遊規劃顧問"), L("主旨", "依騎士自己的 GPX 配速、天氣、日照與加油規劃一日行程，並說明依據"),
                      L("輸出", "計畫狀態、出發時間、典型／保守抵達時間、UNKNOWN 項目"),
                      L("入口", "正式入口（需設定與金鑰）；示範入口 demo site（模擬，合成資料與腳本化的 Planner，網址見第 15 區）")])
    # 2 problem
    x, y, w, h = zone(xs4[1], r1, w4, h1, 2, "問題與動機", "Problem")
    text(x, y, w, h, [[("「照我的騎法，幾點出發才能在天黑前回家？中途哪裡加油？哪一段可能下雨？」", {"bold": True})],
                      B("導航時間是群體平均，不是個人騎法"), B("天氣、日照、加油站分散，要自己換算"),
                      B("LLM 單獨規劃不可靠（TravelPlanner 0.6%、RETAIL 1.0%）")])
    # 3 contributions
    x, y, w, h = zone(xs4[2], r1, w4, h1, 3, "貢獻", "Contributions")
    text(x, y, w, h, [B("確定性工具＋獨立 Validator，LLM 不碰數字"), B("個人 GPX 配速表與保守估計"),
                      B("獨立 Oracle 評分的消融實驗（E2）"), B("附出處的說明（規則 5 通過才附加）"),
                      B("可接續的歷史 GPX 保存區")])
    # 4 scope
    x, y, w, h = zone(xs4[3], r1, w4, h1, 4, "範圍與等級", "Scope & Level")
    text(x, y, w, h, [L("L1", "讀 GPX、開放資料、Python 分析與圖表　完成"),
                      L("L2", "知識庫、多步推理、驗證與重新規劃　承諾；第 08 行「Planner 規劃工具呼叫」依 D-61 放掉"),
                      L("L3", "騎乘中即時串流與語音　不做"),
                      [("Scope Reduction：多 Agent、分位數模型、Google Maps 比較、E3／E4 不做", {"color": MUTED})]])

    # 5 requirements
    x, y, w, h = zone(0.15, r2, 2.6, h2, 5, "需求", "Requirements")
    text(x, y, w, h, [L("FR1", "行程描述＋表單；路線引擎產生路線；缺條件追問"), L("FR2", "上傳 GPX、去重複、重建配速表"),
                      L("FR3", "典型與保守抵達時間（不是 P90）"), L("FR4", "依各段抵達時間查降雨機率與天黑時間（民用暮光終）"),
                      L("FR5", "加油站、逐段油量、封路情境"), L("FR6", "規則 1–5；無解時重新規劃"),
                      L("FR7", "Streamlit：Profile＋三個畫面"), L("NFR", "數字可追溯；GPX 不進版控、不送第三方；資料缺漏標 UNKNOWN", TEAL)])
    # 6 architecture
    ax0, aw = 0.15 + 2.6 + g, 5.9
    x, y, w, h = zone(ax0, r2, aw, h2, 6, "系統架構 ①–⑧", "Architecture")

    def mod(mx, my, mw, mh, n, t, b, fill=WHITE):
        rect(mx, my, mw, mh, fill, MSO_SHAPE.ROUNDED_RECTANGLE, line=GREY, radius=0.08)
        text(mx, my + 0.01, mw, mh - 0.02, [[(n + " " + t, {"bold": True, "size": 7.2})], [(b, {"size": 6.4, "color": MUTED})]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margin=0.02, spacing=0.5)
    mod(x, y + 0.05, 0.82, 0.62, "①", "使用者", "台灣重機騎士")
    mod(x, y + 0.82, 0.82, 0.62, "②", "問題輸入", "行程描述＋表單\nGPX 上傳")
    arrow(x + 0.41, y + 0.67, x + 0.41, y + 0.82)
    px, pw = x + 0.98, 3.0
    rect(px, y + 0.02, pw, 0.95, PALE_ORANGE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(px + 0.05, y + 0.03, pw - 0.1, 0.2, [[("③ Planner & Reasoning", {"bold": True, "size": 7.2})]], margin=0)
    for i, (t, b) in enumerate([("Planner（LLM）", "UNDERSTAND\nREPLAN · EXPLAIN"), ("主程式", "路線、固定順序\n工具呼叫、填數字"),
                                ("Validator", "無 LLM；規則 1–5\nPASS／FAIL／\nUNKNOWN")]):
        bx = px + 0.07 + i * 0.98
        rect(bx, y + 0.25, 0.88, 0.62, WHITE if i else RGBColor(0xFF, 0xF7, 0xF1), MSO_SHAPE.ROUNDED_RECTANGLE, line=GREY, radius=0.08)
        text(bx, y + 0.26, 0.88, 0.6, [[(t, {"bold": True, "size": 6.8})], [(b, {"size": 6.0, "color": MUTED})]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margin=0.01, spacing=0.3)
        if i:
            arrow(bx - 0.1, y + 0.56, bx, y + 0.56)
    arrow(x + 0.82, y + 1.13, px + 0.25, y + 0.97)
    rx = px + pw + 0.12
    mod(rx, y + 0.05, 1.3, 0.62, "⑦", "決策與建議", "狀態、出發時間\n典型／保守 ETA")
    mod(rx, y + 0.82, 1.3, 0.62, "⑧", "輸出與互動", "Trip Result 區兩分頁\n圖只呈現結果")
    arrow(px + pw, y + 0.36, rx, y + 0.36)
    arrow(rx + 0.65, y + 0.67, rx + 0.65, y + 0.82)
    for i, (n, t, b) in enumerate([("④", "資料取得", "GPX、路線快照、氣象署、加油站"), ("⑤", "Analytics", "路線、配速 ETA、天氣、日照、油量"),
                                   ("⑥", "領域知識", "KB-v1 10 筆、詞彙表")]):
        mod(px + i * 1.0, y + 1.1, 0.96, 0.55, n, t, b, fill=PALE_TEAL)
    arrow(px + pw / 2, y + 0.97, px + pw / 2, y + 1.1)
    text(rx - 0.05, y + 1.5, 1.6, 0.2, [[("無可用計畫 → 重新規劃 ≤ 2 次", {"size": 6.0, "color": DARK_ORANGE, "bold": True})]], margin=0)
    # 7 components
    x, y, w, h = zone(ax0 + aw + g, r2, 11.54 - (ax0 + aw + g), h2, 7, "元件分工", "Components")
    text(x, y, w, h, [L("UNDERSTAND", "行程文字 → 路線請求、休息、加油策略"), L("ASK", "缺起點、入口、來回／單向時追問一次"),
                      L("REPLAN", "只調整休息與加油，不改路線與時間限制"), L("EXPLAIN", "說明附出處；規則 5 通過才附加"),
                      L("工具", "路線、配速與 ETA、天氣、日照、加油站與油量、路況事件、知識庫檢索", TEAL),
                      L("Validator", "不含 LLM，在 Planner 之外執行，結果不能被略過或改寫", TEAL)])

    xs3 = xs4
    # 8 rules
    x, y, w, h = zone(xs3[0], r3, w4, h3, 8, "驗證規則與計畫狀態", "Rules")
    text(x, y, w, h, [L("1 日照", "ETA_safe ≤ min(暮光終, 期限)"), L("2 油量", "逐段剩餘 ≥ 安全保留；營業中"),
                      L("3 天氣", "範圍內無降雨機率 ≥70% 路段（高降雨機率提醒；自訂、未驗證）"),
                      L("4 路況", "無封閉事件；沒有來源 = UNKNOWN"), L("5 可追溯", "數字都來自工具輸出"),
                      [("FEASIBLE", {"bold": True, "color": TEAL}), ("：全 PASS　", {}), ("CONDITIONAL", {"bold": True, "color": DARK_ORANGE}),
                       ("：有 UNKNOWN、無 FAIL　", {}), ("INFEASIBLE", {"bold": True}), ("：有 FAIL", {})]])
    # 9 data
    x, y, w, h = zone(xs3[1], r3, w4, h3, 9, "資料", "Data")
    text(x, y, w, h, [L("GPX", "21 趟：配速 16、保留 4、排除 1；不進版控、不送第三方"),
                      L("路線", "公開 Valhalla（OSM）；只送公開地標"), L("氣象署", "鄉鎮預報、日出日沒（快照）"),
                      L("加油站", "中油靜態快照（2024-05-24 版）"), L("路況", "情境檔，標示 simulated／real"),
                      L("隱私", "送給 LLM 的內容不含座標與軌跡點", TEAL)])
    # 10 analytics
    x, y, w, h = zone(xs3[2], r3, w4, h3, 10, "AI / Analytics", "Pace & ETA")
    text(x, y, w, h, [L("配速表", "依曲率分 C1／C2／C3：中位數速度＋停等比例"),
                      [("ETA_typ = 出發 + RIDE + BREAK", {"mono": True, "size": 6.6})],
                      [("ETA_safe = ETA_typ + m × RIDE", {"mono": True, "size": 6.6})],
                      L("m", "留一趟決定的安全餘裕（本次 0.20）"),
                      [("ETA_safe 是保守估計，不是 P90，也不是任何百分位數", {"bold": True, "color": DARK_ORANGE})],
                      L("LLM", "claude-sonnet-5-5；只負責語言", TEAL)])
    # 11 knowledge
    x, y, w, h = zone(xs3[3], r3, w4, h3, 11, "領域知識", "Domain Knowledge")
    text(x, y, w, h, [L("KB-v1", "10 筆氣象署與政府開放資料的公開說明"), L("VOCAB-v1", "8 條公路、11 個地標的詞彙表"),
                      L("檢索", "關鍵字完全比對，最多 3 筆；不用向量"), L("出處", "引用不在檢索結果中 → 說明不合格"),
                      L("缺口", "公路管制、休息、續航知識未取得（G-1～G-3）"),
                      [("只有 EXPLAIN 使用知識庫", {"color": MUTED})]])

    # 12 algorithm
    x, y, w, h = zone(0.15, r4, 3.1, h4, 12, "演算法 Algorithm 1", "Pseudocode")
    lines = ["01 ctx ← UNDERSTAND(Q,U,KB)      ▷ LLM", "02 if ambiguous: ASK_RIDER", "03 route ← RESOLVE_ROUTE   ▷ no LLM",
             "05 D ← departures every 15 min", "08 data ← fixed-order acquire (D-61)", "09 for d in D: ETA → FILL → VALIDATE",
             "17 if best or replans=2: exit", "18 ctx ← REPLAN               ▷ LLM", "23 note ← EXPLAIN(best,KB)    ▷ LLM",
             "24 attach note if TRACEABLE   ▷ rule 5"]
    text(x, y, w, h, [[(l, {"mono": True, "size": 6.4})] for l in lines], spacing=0.6)
    # 13 E1
    x, y, w, h = zone(0.15 + 3.1 + g, r4, 2.9, h4, 13, "E1 Lite 結果", "RQ1")
    text(x, y, w, 0.2, [[("移動時間 MAPE（%），16 趟留一趟", {"size": 6.6, "color": MUTED})]], margin=0)
    for i, (grp, m1, b0) in enumerate([("all", 8.31, 17.75), ("C1", 20.28, 25.87), ("C2+C3", 9.97, 14.56)]):
        yy = y + 0.24 + i * 0.32
        text(x, yy, 0.45, 0.24, [[(grp, {"bold": True, "size": 6.6})]], anchor=MSO_ANCHOR.MIDDLE, margin=0)
        for j, (v, col) in enumerate([(m1, ORANGE), (b0, GREY)]):
            bw = 1.55 * v / 26.0
            rect(x + 0.48, yy + 0.02 + j * 0.11, bw, 0.09, col)
            text(x + 0.5 + bw, yy - 0.025 + j * 0.11, 0.5, 0.15, [[(f"{v:.2f}", {"size": 6.0})]], margin=0)
    text(x, y + 1.24, w, 0.2, [[("■ M1 個人配速表", {"size": 6.2, "color": ORANGE, "bold": True}), ("　■ B0 單一速度", {"size": 6.2, "color": MUTED, "bold": True})]], margin=0)
    text(x, y + 1.4, w, 0.0, [[("H1 supported（開發數字，不是事前預測；B0 不是導航服務）", {"size": 6.2, "bold": True, "color": DARK_ORANGE})]], margin=0)
    # 14 E2
    x, y, w, h = zone(0.15 + 3.1 + 2.9 + 2 * g, r4, 2.6, h4, 14, "E2 結果", "RQ2")
    rows = [("真實預報 13 題", "A1", "A2", "A3"), ("有效計畫", "0/8", "8/8", "8/8"), ("Oracle 違規", "8/8", "0/8", "0/8"),
            ("過度拒答", "2/8", "0/8", "0/8"), ("正確拒答", "3/5", "5/5", "5/5")]
    for i, row in enumerate(rows):
        yy = y + 0.02 + i * 0.2
        for j, cell in enumerate(row):
            cx = x + (0 if j == 0 else 0.95 + (j - 1) * 0.52)
            cw = 0.95 if j == 0 else 0.52
            text(cx, yy, cw, 0.17, [[(cell, {"size": 6.6, "bold": i == 0 or j == 0})]],
                 align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(x, y + 1.08, w, 0.3, [[("不支持 H2", {"bold": True, "size": 8, "color": DARK_ORANGE}), ("：A3 與 A2 相同", {"size": 6.6})],
                               [("Oracle 只查計畫自己宣告的時間（有利 A1、A2）；A1 只有 LLM、A2 加工具、A3 再加 Validator", {"size": 5.9, "color": MUTED})]], margin=0, spacing=0.5)
    # 15 limitations
    x, y, w, h = zone(11.54 - 2.55, r4, 2.55, h4, 15, "限制與交付現況", "Limits & Handover")
    text(x, y, w, h, [B("n=1、21 趟、E2 15 題；結果是描述性的"), B("沒有即時路況：真實日期最多 CONDITIONAL"),
                      B("門檻（70%、20%）是自訂啟發式"), B("測試 17,558 passed（本機 checkout；B4 全新 checkout 17,382）"),
                      B("Demo site（模擬）：https://moto-touring-copilot.streamlit.app/"),
                      B("影片：https://youtu.be/HSCrkiSuj-M"),
                      B("繳交版簡報 21 頁、論文初稿、log 匯出完成；12-16 已現場報告，投影可讀性（AC-9）尚未確認")], size=6.6, spacing=1)

    out = HERE / "infographic-a4.pptx"
    prs.core_properties.author = prs.core_properties.last_modified_by = ""  # replace the template's names
    prs.core_properties.title = "Moto Touring Copilot DIC3 infographic"
    prs.save(out)
    app = win32com.client.DispatchEx("PowerPoint.Application")
    try:
        pres = app.Presentations.Open(str(out), ReadOnly=True, Untitled=False, WithWindow=False)
        pres.Slides(1).Export(str(HERE / "infographic-a4.png"), "PNG", 3508, 2480)
        pres.SaveAs(str(HERE / "infographic-a4.pdf"), 32)
        pres.Close()
    finally:
        app.Quit()
    print("infographic written")


if __name__ == "__main__":
    build_report()
    build_infographic()
