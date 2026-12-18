"""Build the submission deck (docs/final/final-slides-submission.pptx) and its script.

Run from the repository root:
    py -3 docs/final/build_submission_slides.py

W-SLIDES-SUBMIT (D-116). The source is the deck as presented on 2026-12-16,
docs/final/final-slides-20.pptx (19 slides, edited by hand in PowerPoint; D-114).
Its slide 18 (the development process) is replaced by three slides on
Spec-Driven Development; the other 18 slides and their speaker notes are kept as
they are, only the page numbers are rewritten. The source is opened read-only.

The colours and drawing helpers come from build_final_slides.py. Importing that
module would build and save the other decks, so only the part before its first
slide (constants and functions, no file output) is executed here.

Every figure on the new slides was counted at commit 837bbd8; the definitions and
sources are in docs/governance/records/worklog/20261218-slides-submission.md.
Needs python-pptx (not a project dependency).
"""
import re
import sys
from copy import deepcopy
from pathlib import Path

from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Inches

OUT_DIR = Path(__file__).resolve().parent
SOURCE = OUT_DIR / "final-slides-20.pptx"
HELPERS = OUT_DIR / "build_final_slides.py"
PPTX = OUT_DIR / "final-slides-submission.pptx"
SCRIPT = OUT_DIR / "final-slides-submission-script.md"

REPLACED = 18  # source slide number of "開發流程：AI 協作與治理"
REPLACED_TITLE = "開發流程：AI 協作與治理"
KICKER = "6 · 開發方法（SDD）"


def load_helpers():
    """Constants and helper functions of build_final_slides.py, without its slides or saves."""
    head, marker, _ = HELPERS.read_text(encoding="utf-8").partition("# ---------- slides ----------")
    assert marker and ".save(" not in head and "write_text(" not in head
    ns = {"__name__": "final_slides_helpers", "__file__": str(HELPERS)}
    argv, sys.argv = sys.argv, [str(HELPERS)]  # the module parses its own arguments
    try:
        exec(compile(head, str(HELPERS), "exec"), ns)
    finally:
        sys.argv = argv
    return ns


H = load_helpers()
text, box, shape_text, circle_num, arrow = (
    H[k] for k in ("text", "box", "shape_text", "circle_num", "arrow"))
ORANGE, DARK_ORANGE, TEAL, INK, MUTED, CARD, WHITE, ASPHALT, PALE_ORANGE, PALE_TEAL, LINE = (
    H[k] for k in ("ORANGE", "DARK_ORANGE", "TEAL", "INK", "MUTED", "CARD", "WHITE", "ASPHALT",
                   "PALE_ORANGE", "PALE_TEAL", "LINE"))


def new_page(title, notes):
    """A light slide like build_final_slides.new_slide, with one notes paragraph per sentence.

    The notes master saved by PowerPoint has no placeholders to clone, so the notes placeholders
    are copies of those of the replaced slide (H["notes_shapes"])."""
    prs, n = H["prs"], H["page"]
    s = prs.slides.add_slide(H["BLANK"])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    text(s, 0.6, 0.28, 12.1, 0.35, [dict(t=KICKER, size=12, bold=True, color=ORANGE)], margin=0)
    text(s, 0.6, 0.6, 12.1, 0.8, [dict(t=title, size=30, bold=True, color=INK)], margin=0, name="Title")
    text(s, 0.6, 7.02, 6.0, 0.3, [dict(t="Moto Touring Copilot · 第 12 組", size=10, color=H["GREY"])], margin=0)
    text(s, 11.73, 7.02, 1.0, 0.3, [dict(t=str(n), size=10, color=H["GREY"], align=H["PP_ALIGN"].RIGHT)],
         margin=0)
    tree = s.notes_slide.shapes._spTree
    for el in H["notes_shapes"]:
        el = deepcopy(el)
        for fld in el.iter(qn("a:fld")):
            fld.find(qn("a:t")).text = str(n)
        tree.append(el)
    assert "\n" not in notes
    s.notes_slide.notes_text_frame.text = "\n".join(H["_talk_paras"](notes))
    return s


# ---------- the three new slides ----------
def sdd_process():
    s = new_page("SDD：先寫 Spec，程式與測試都要對回它", notes=(
        "接下來三頁說明我們怎麼開發。我們用的是 SDD，Spec-Driven Development，先寫規格，再寫程式。"
        "先把需求問清楚，寫成 Spec，拆成 Tickets；Executor 實作並自我驗證，再由獨立的審查者檢查，最後驗收、留下紀錄。"
        "重點是 Spec 是準據：程式和測試都要對回它，不符合就修正。"
        "一次能做完的小工作走 Lightweight，直接指示就是契約；模組實作走 Formal，要有 Spec、Tickets 和獨立審查。"
        "這是一人專題，大量使用 AI 協作，範圍、付費和合併由人決定。"
        "實驗的程式和分析計畫在執行前凍結，沒有執行的就寫 NOT RUN。"))
    steps = [("需求與 Grill", "老師的規範\n逐題問清楚"),
             ("Spec", "規則、例外\n與驗收條件"),
             ("Tickets", "GitHub Issues\n拆成工作單位"),
             ("Executor", "實作\n＋自我驗證"),
             ("獨立審查", "R1 → 修正\n→ R2 複審"),
             ("驗收與紀錄", "引用審查結果\n留下決定")]
    w, gap, y, h = 1.78, 0.284, 1.6, 1.45
    xs = [0.6 + i * (w + gap) for i in range(6)]
    for i, (head, sub) in enumerate(steps):
        spec = i == 1
        b = box(s, xs[i], y, w, h, fill=ORANGE if spec else CARD)
        shape_text(b, [dict(t=head, size=17, bold=True, color=WHITE if spec else INK, after=4)] +
                   [dict(t=t, size=13, color=WHITE if spec else MUTED, after=0) for t in sub.split("\n")],
                   margin=0.04)
        if i < 5:
            arrow(s, xs[i] + w + 0.02, y + h / 2, xs[i + 1] - 0.02, y + h / 2)
    # feedback: implementation, review and acceptance are checked against the Spec
    spec_x, rail = xs[1] + w / 2, 3.5
    for i in (3, 4, 5):
        arrow(s, xs[i] + w / 2, y + h + 0.03, xs[i] + w / 2, rail, color=ORANGE, head=False)
    arrow(s, xs[5] + w / 2, rail, spec_x, rail, color=ORANGE, head=False)
    arrow(s, spec_x, rail, spec_x, y + h + 0.03, color=ORANGE)
    text(s, spec_x + 0.1, rail + 0.06, 8.6, 0.36, [dict(
        t="Spec 是準據：程式、測試、審查都對回它；不符合就修正，語義不清就先裁決", size=15, bold=True,
        color=DARK_ORANGE)], margin=0)

    cards = [("Lightweight lane", "契約清楚、一次做完的小工作",
              ["直接指示就是契約", "自我驗證並留下紀錄，預設不另做獨立審查"], TEAL),
             ("Formal lane（上圖）", "多個工作單位，或新的設計基線",
              ["Spec＋Tickets＋Orchestrator，例如模組實作", "每張 Ticket 都要獨立審查"], ORANGE),
             ("共同原則", "一人專題＋AI 協作",
              ["AI 起草、實作、審查；範圍、付費、合併由人決定", "實驗前凍結程式、題庫與分析計畫；沒執行就寫 NOT\u00a0RUN"], ASPHALT)]
    for i, (head, when, how, color) in enumerate(cards):
        x = 0.6 + i * 4.1
        box(s, x, 4.35, 3.9, 2.35)
        box(s, x, 4.35, 0.09, 2.35, fill=color, shape=H["MSO_SHAPE"].RECTANGLE)
        text(s, x + 0.28, 4.53, 3.45, 2.1, [
            dict(t=head, size=17, bold=True, color=DARK_ORANGE if color == ORANGE else color),
            dict(t=when, size=15, bold=True)] + [dict(t=t, size=15, bullet=True, after=3) for t in how],
             margin=0)


def sdd_example():
    s = new_page("實例：一條油量規則，從設計追到驗收", notes=(
        "用規則二，也就是油量，走一次完整的鏈。"
        "設計寫的是：每個檢查點的剩餘油量，都不能低於安全保留油量。"
        "Spec 把它變成可以檢查的條件：剩 3.96 公升、保留 4.0 公升，取到小數一位都是 4.0，但必須判 FAIL。"
        "這個條件寫進 issue 31，由 fuel.py 和 rule2.py 實作，測試用的就是同一組數字。"
        "獨立審查在這裡真的抓到問題：當時測試全部通過，但是終點油量缺值時，規則二還是回傳 PASS，所以第一輪判 BLOCKING。"
        "修正之後，資料有問題就直接報錯，也補了測試，第二輪才通過。"
        "整份 Spec 再做一次整合審查，才正式驗收。"))
    rows = [("設計", "DESIGN.md §4.2 規則 2", "每個檢查點的剩餘油量 ≥ 安全保留油量"),
            ("Spec", "derivation-spec-val.md §6.2 AC(6)", "剩 3.96、保留 4.0 公升 → FAIL（取位後同為 4.0）"),
            ("Ticket", "GitHub Issue #31（SPEC-VAL：#30–#32）", "VAL-2 油量工具與規則 2"),
            ("實作", "sources/fuel.py、validator/rule2.py", "用沒有取位的數值比較"),
            ("測試", "tests/test_sources_fuel_val2.py", "同一組數字：3.96 對 4.0 必須是 FAIL"),
            ("審查", "audit/issue-31-c1-r1.md → -r2.md", "R1 BLOCKING → 修正 → R2 PASS"),
            ("驗收", "decision-20261121-spec-val-phase-acceptance.md", "整合審查 PASS 後接受（合成資料的範圍）")]
    y0, step, d = 1.55, 0.755, 0.46
    for i, (stage, ref, what) in enumerate(rows):
        y = y0 + i * step
        hot = stage in ("Spec", "審查")
        box(s, 1.25, y, 6.85, 0.66, fill=PALE_ORANGE if hot else CARD)
        if i:
            arrow(s, 0.83, y - step + 0.1 + d + 0.02, 0.83, y + 0.08, width=1.5)
        circle_num(s, 0.6, y + 0.1, d, str(i + 1), fill=ORANGE if hot else TEAL, size=14)
        text(s, 1.4, y, 0.95, 0.66, [dict(t=stage, size=16, bold=True)], margin=0,
             anchor=H["MSO_ANCHOR"].MIDDLE)
        text(s, 2.35, y, 5.7, 0.66, [dict(t=ref, size=12, mono=True, bold=True, color=TEAL, after=1),
                                     dict(t=what, size=14, after=0)], margin=0,
             anchor=H["MSO_ANCHOR"].MIDDLE)
    x, w = 8.5, 4.2
    text(s, x, 1.5, w, 0.4, [dict(t="審查抓到的實際缺陷（R1-31-01）", size=16, bold=True,
                                  color=DARK_ORANGE)], margin=0)
    story = [("R1：BLOCKING", "終點油量缺值或不是數字時，規則 2 仍回傳 PASS。當時 6,411 個測試全部通過", PALE_ORANGE,
              DARK_ORANGE),
             ("修正：commit 2eafb02", "資料對不起來就報錯，不給 PASS；補上迴歸測試", CARD, INK),
             ("R2：PASS", "複審確認 R1-31-01 已解決", PALE_TEAL, TEAL)]
    ys, hs = [1.95, 3.65, 5.05], [1.4, 1.1, 0.8]
    for i, (head, body, fill, color) in enumerate(story):
        box(s, x, ys[i], w, hs[i], fill=fill)
        text(s, x + 0.2, ys[i] + 0.08, w - 0.4, hs[i] - 0.14, [
            dict(t=head, size=15, bold=True, color=color, after=2), dict(t=body, size=14, after=0)], margin=0,
             anchor=H["MSO_ANCHOR"].MIDDLE)
        if i:
            arrow(s, x + w / 2, ys[i - 1] + hs[i - 1] + 0.02, x + w / 2, ys[i] - 0.02)
    text(s, x, 6.0, w, 0.75, [dict(
        t="審查紀錄也寫明：沒有證據顯示正常流程產生過這種資料", size=12, color=MUTED)], margin=0)


def sdd_cost():
    s = new_page("成果與代價：查得到依據，但流程成本高", notes=(
        "成果是可以追溯。"
        "我們有 18 份 Spec 文件、90 張 Ticket、202 份審查紀錄檔，和 95 個測試檔。"
        "202 是檔案數，不等於審查次數；其中 48 份的結論是 BLOCKING，也就是那一份沒有通過，要先處理。"
        "代價也很明顯：治理紀錄大約 12 萬行，產品程式大約 3.4 萬行；一條油量規則也要走完七個步驟，對一人專題來說成本很高。"
        "審查者也是 AI，沒有第三方機構驗證。"
        "我們沒有做對照實驗，所以不說 SDD 比較好；能說的是，可以從規則一路查到程式、測試和審查紀錄。"
        "產品與實驗的 API 支出估計約 6.63 美元，是估計，不是帳單。"))
    text(s, 0.6, 1.5, 6.6, 0.4, [dict(t="成果（清點）", size=18, bold=True, color=TEAL)], margin=0)
    stats = [("18", "份 Spec 文件", "涵蓋 16 份 Spec，含改版"),
             ("90", "張 Ticket（GitHub Issues）", "64 open、26 closed；結案以 repo 紀錄為準"),
             ("202", "份審查紀錄檔", "其中 48 份的結論是 BLOCKING"),
             ("95", "個測試檔", "tests/ 下的 test_*.py")]
    for i, (num, lab, sub) in enumerate(stats):
        x, y = 0.6 + (i % 2) * 3.35, 1.95 + (i // 2) * 1.77
        box(s, x, y, 3.2, 1.65, fill=PALE_TEAL)
        text(s, x + 0.2, y + 0.06, 2.9, 0.75, [dict(t=num, size=38, bold=True, color=TEAL)], margin=0)
        text(s, x + 0.2, y + 0.8, 2.9, 0.85, [dict(t=lab, size=15, bold=True, after=2),
                                              dict(t=sub, size=12, color=MUTED, after=0)], margin=0)
    text(s, 7.5, 1.5, 5.2, 0.4, [dict(t="代價", size=18, bold=True, color=DARK_ORANGE)], margin=0)
    box(s, 7.5, 1.95, 5.2, 3.42, fill=PALE_ORANGE, radius=0.04)
    # line counts as two bars on one scale (50,000 lines per inch)
    for i, (lab, n, shown, color) in enumerate([("治理紀錄", 120515, "約 12.1 萬行", ORANGE),
                                                ("產品程式", 33680, "約 3.4 萬行", TEAL)]):
        y = 2.13 + i * 0.5
        text(s, 7.7, y, 1.0, 0.36, [dict(t=lab, size=14, bold=True)], margin=0,
             anchor=H["MSO_ANCHOR"].MIDDLE)
        box(s, 8.75, y + 0.04, n / 50000, 0.28, fill=color, shape=H["MSO_SHAPE"].RECTANGLE)
        text(s, 8.75 + n / 50000 + 0.1, y, 1.4, 0.36, [dict(t=shown, size=13)], margin=0,
             anchor=H["MSO_ANCHOR"].MIDDLE)
    text(s, 7.7, 3.2, 4.8, 2.1, [
        dict(t="文件量大：紀錄的行數約是產品程式的 3.6 倍", size=15, bullet=True),
        dict(t="流程成本高：一條油量規則也要走完七個步驟", size=15, bullet=True),
        dict(t="一人專題：審查者也是 AI，沒有第三方機構驗證", size=15, bullet=True),
        dict(t="產品與實驗的 API 支出估計 US$6.63（額度 US$30；不是帳單）", size=15, bullet=True)], margin=0)
    b = box(s, 0.6, 5.62, 12.1, 0.72, fill=ASPHALT)
    shape_text(b, [dict(t="能說：規則可以查到程式、測試與審查紀錄。不能說：SDD 比較好，因為沒有做對照實驗",
                        size=17, bold=True, color=WHITE)])
    text(s, 0.6, 6.47, 12.1, 0.35, [dict(
        t="清點：commit 837bbd8，Issues 為 2026-12-18 的狀態；審查檔案數不等於審查次數；"
          "行數＝governance/records 的 .md、src 與 app 的 .py", size=12, color=MUTED)], margin=0)


# ---------- assembly ----------
def page_number_box(slide):
    """The page-number text box (bottom right), or None on the dark slides."""
    for shp in slide.shapes:
        if (shp.has_text_frame and shp.text_frame.text.isdigit()
                and abs(shp.left - Inches(11.73)) < 2000 and abs(shp.top - Inches(7.02)) < 2000):
            return shp
    return None


def title_of(slide):
    return next(shp.text_frame.text for shp in slide.shapes if shp.name == "Title")


def rename_slides(prs):
    """slide1.xml, slide2.xml, ... in the order of the deck."""
    prs.part.rename_slide_parts([s.rId for s in prs.slides._sldIdLst])


def update_app_properties(prs, n):
    """Keep docProps/app.xml in step with the slide count (titles there are PowerPoint's own)."""
    part = next(p for p in prs.part.package.iter_parts() if str(p.partname) == "/docProps/app.xml")
    xml = part.blob.decode("utf-8")
    old = int(re.search(r"<Slides>(\d+)</Slides>", xml).group(1))
    xml = xml.replace(f"<Slides>{old}</Slides>", f"<Slides>{n}</Slides>")
    xml = xml.replace(f"<Notes>{old}</Notes>", f"<Notes>{n}</Notes>")
    xml = xml.replace(f"<vt:lpstr>投影片標題</vt:lpstr></vt:variant><vt:variant><vt:i4>{old}</vt:i4>",
                      f"<vt:lpstr>投影片標題</vt:lpstr></vt:variant><vt:variant><vt:i4>{n}</vt:i4>")
    size = int(re.search(r'<TitlesOfParts><vt:vector size="(\d+)"', xml).group(1))
    xml = xml.replace(f'<TitlesOfParts><vt:vector size="{size}"',
                      f'<TitlesOfParts><vt:vector size="{size + n - old}"')
    xml = xml.replace("</vt:vector></TitlesOfParts>",
                      "<vt:lpstr>PowerPoint 簡報</vt:lpstr>" * (n - old) + "</vt:vector></TitlesOfParts>")
    part._blob = xml.encode("utf-8")


def write_script(prs, origin):
    out = ["# 期末繳交版簡報講稿（21 頁）", "",
           "由 `docs/final/build_submission_slides.py` 產生，與 `final-slides-submission.pptx` 的備忘稿相同（空白段落省略，"
           "段落內的換行寫成 `<br>`）。來源是 `final-slides-20.pptx`（報告當天的版本，19 頁）：拿掉其第 18 頁"
           f"「{REPLACED_TITLE}」，在同一位置放 3 頁 SDD；其他 18 頁的投影片與備忘稿不變，只重排頁碼。"
           "SDD 三頁數字的定義與出處見 `docs/governance/records/worklog/20261218-slides-submission.md`。", "",
           "## 1. 頁碼對照", "", "| 新頁 | 來源頁 | 標題 |", "| ---: | ---: | --- |"]
    slides = list(prs.slides)
    out += [f"| {n} | {origin[n - 1] or '新增'} | {title_of(s)} |" for n, s in enumerate(slides, 1)]
    out += ["", "## 2. 逐頁備忘稿", ""]
    for n, s in enumerate(slides, 1):
        src = f"來源第 {origin[n - 1]} 頁" if origin[n - 1] else "新增"
        paras = [p.replace("\v", "<br>") for p in s.notes_slide.notes_text_frame.text.split("\n") if p.strip()]
        out += [f"### 第 {n} 頁（{src}）　{title_of(s)}", ""] + "\n>\n".join(f"> {p}" for p in paras).split("\n") + [""]
    SCRIPT.write_text("\n".join(out), encoding="utf-8", newline="\n")


def main():
    with SOURCE.open("rb") as f:
        prs = Presentation(f)
    slides = list(prs.slides)
    assert len(slides) == 19 and title_of(slides[REPLACED - 1]) == REPLACED_TITLE
    H["prs"], H["BLANK"] = prs, slides[REPLACED - 1].slide_layout
    H["notes_shapes"] = [shp._element for shp in slides[REPLACED - 1].notes_slide.shapes]

    ids = prs.slides._sldIdLst
    old = ids[REPLACED - 1]
    prs.part.drop_rel(old.rId)  # the slide and its notes are no longer reachable, so not saved
    ids.remove(old)
    rename_slides(prs)  # close the gap, so the part name of a new slide cannot collide

    for k, make in enumerate((sdd_process, sdd_example, sdd_cost)):
        H["page"] = REPLACED + k
        make()
        new = ids[-1]
        ids.remove(new)
        ids.insert(REPLACED - 1 + k, new)
    rename_slides(prs)

    origin = list(range(1, REPLACED)) + [None] * 3 + [19]
    for n, s in enumerate(prs.slides, 1):
        shp = page_number_box(s)
        if shp is not None:
            shp.text_frame.paragraphs[0].runs[0].text = str(n)
    prs.core_properties.title = "Moto Touring Copilot Final PPT (submission, 21 slides)"
    update_app_properties(prs, len(prs.slides))
    prs.save(PPTX)
    write_script(prs, origin)
    print(f"slides={len(prs.slides)} -> {PPTX.name}, {SCRIPT.name}")


if __name__ == "__main__":
    main()
