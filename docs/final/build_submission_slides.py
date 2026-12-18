"""Build the submission deck (docs/final/final-slides-submission.pptx) and its script.

Run from the repository root:
    py -3 docs/final/build_submission_slides.py

W-SLIDES-SUBMIT (D-116). The source is the deck as presented on 2026-12-16,
docs/final/final-slides-20.pptx (19 slides, edited by hand in PowerPoint; D-114).
Its slide 18 (the development process) is replaced by three slides on
Spec-Driven Development and the page numbers are rewritten. The source is opened
read-only.

The deck is for the hand-in only, not for another talk (D-118): NOTE_EDITS removes
the live-demo sentences and pasted leftovers from the kept speaker notes, and
edit_slides changes slides 17 and 21. W-FINAL-DOCS (D-120) adds the eighth module to the notes of
slide 5 and the demo site address to slide 21. Everything else of the 18 kept slides is as in
the source. Each edit names the exact old text, so a changed source stops the build.

The colours and drawing helpers come from build_final_slides.py. Importing that
module would build and save the other decks, so only the part before its first
slide (constants and functions, no file output) is executed here.

Every figure on the new slides was counted at commit 837bbd8; the definitions and
sources are in docs/governance/records/worklog/20261218-slides-submission.md. The state of the issues on slide 20 is the
one after their closure (D-121, docs/governance/records/worklog/20261218-issue-closure.md).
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
             ("90", "張 Ticket（GitHub Issues）", "已全部關閉（2026-12-18）"),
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


# ---------- edits of the kept slides (D-118) ----------
# submission page -> [(old paragraph, replacement paragraphs)]; an empty list deletes the paragraph.
# The old text is the whole paragraph, "\v" is a line break inside it. Blank paragraphs at the end of
# the notes are dropped.
P5_OLD = (
    "這邊的 LLM 比較像是 workflow，加上部分 Agent 的自動流程。\v"
    "自動流程是：騎士送出需求後，Planner 先理解需求，主程式依固定順序取得路線、天氣、日照、加油與路況，"
    "再由確定性工具計算時間與油量，交給 Validator 判定可不可行；\v"
    "不可行時，模型會依 Validator 的結果自己決定怎麼調整休息與加油，再重新驗證，最多兩次；\v"
    "最後由模型寫出附依據的說明。\v"
    "整個過程不用人介入，只有缺條件時會追問騎士。\v"
    "其中「依驗證結果自己調整、再重新驗證」這一段是 Agent 的行為；\v"
    "要呼叫哪些工具、什麼時候停，則由程式決定，這是 workflow。\v"
    "我們刻意這樣設計，因為行程規劃攸關安全，數字由工具計算，可不可行由不含 LLM 的 Validator 判定；\v"
    "讓模型自己決定要取哪些資料，是原本設計的第 08 行，列在 Future Work。")
H2_OLD = "A3 的有效計畫產出率高於 A2 和 A1，"
NOTE_EDITS = {
    1: [("報告最後，我會用正式入口實際操作一次系統。", [])],
    # the eighth module is the sentence of the 27-slide deck (its slide 8)
    5: [("七，決策與建議；",
         ["七，決策與建議；",
          "八，輸出與互動：寬版頁面右側的 Trip Result 區，其中的圖由 Presentation Module 畫出，"
          "它只呈現 Validator 已經算出的結果，不另外做判定。"]),
        (P5_OLD, ["系統中 LLM 的用法以 workflow 為主，加上部分 Agent 的自動流程。"] + P5_OLD.split("\v")[1:])],
    10: [("這三個都是 E1 Lite 實驗裡的代號：", []),
         ("C1、C2、C3：路段依彎曲程度分成的三類", []),
         ("C1：低曲率，比較直的路", []),
         ("C2：中曲率", []),
         ("C3：高曲率，最彎的路", [])],
    13: [("正式入口以設定檔啟動，金鑰存在時建立 Planner，就可以實際規劃；",
          ["正式入口以設定檔啟動，金鑰存在時建立 Planner，就可以實際規劃。"]),
         ("報告最後，我會用正式入口實際操作一次。", [])],
    14: [("但有幾個限定必須一起說：第一，這是開發的數字，不是事前預測，同一批行程先前預覽過；",
          ["但有幾個限定：第一，這是開發的數字，不是事前預測，同一批行程先前預覽過；"]),
         ("這三個都是 E1 Lite 實驗裡的代號：", []),
         ("B0：基準方法。整個騎士只用一個速度，也就是所有可計時路段速度的中位數，不分路段類別（第 838 行）。",
          ["B0：基準方法。整個騎士只用一個速度，也就是所有可計時路段速度的中位數，不分路段類別。"]),
         ("實驗", []),
         ("驗證什麼", []),
         ("結果", []),
         ("H1E1 Lite分類配速表比單一速度準supported（只在 C2＋C3、開發數字）",
          ["H1 由 E1 Lite 驗證：分類配速表比單一速度準。結果是 supported（只在 C2＋C3、開發數字）。"]),
         ("H2E2完整系統（A3）比只用工具（A2）更好不支持（A3 與 A2 相同）", [])],
    15: [("這些是 E2 實驗裡的代號：", []),
         ("A1、A2、A3：三個對照組\v三組用同一個模型 claude-sonnet-5-5，差別只在給它多少輔助：",
          ["A1、A2、A3：三個對照組。三組用同一個模型 claude-sonnet-5-5，差別只在給它多少輔助："]),
         ("A1 只有語言模型-------讓 LLM 自己規劃，時間也是它自己寫",
          ["A1 只有語言模型：讓 LLM 自己規劃，時間也是它自己寫。"]),
         ("A2 語言模型＋工具，由 LLM 自己決策------LLM 可以用工具，但計畫還是它自己決定",
          ["A2 語言模型＋工具，由 LLM 自己決策：LLM 可以用工具，但計畫還是它自己決定。"]),
         ("A3 完整的 MVP-----數字由工具計算，可不可行由獨立的 Validator 判定，也就是我們的系統",
          ["A3 完整的 MVP：數字由工具計算，可不可行由獨立的 Validator 判定，也就是我們的系統。"]),
         ("H2：E2 要驗證的假設（DESIGN.md 第 963 行）\v" + H2_OLD + "Oracle 違規率低於 A2 和 A1，而且「不該拒絕卻拒絕」"
          "的比例沒有明顯升高。結果 A3 和 A2 一樣，不是「高於」，所以判讀是不支持 H2。",
          ["H2：E2 要驗證的假設。" + H2_OLD + "Oracle 違規率低於 A2 和 A1，而且「不該拒絕卻拒絕」"
           "的比例沒有明顯升高。結果 A3 和 A2 一樣，不是「高於」，所以判讀是不支持 H2。"]),
         ("Oracle：評分用的腳本\v另外寫的一支程式，檢查每份計畫有沒有違反限制，例如時間、日照、油量。"
          "「獨立」只是指程式碼和系統分開寫，不是第三方機構。它只用計畫自己寫的時間來檢查，所以「有效計畫」不代表實際騎得到。",
          ["Oracle：評分用的腳本。另外寫的一支程式，檢查每份計畫有沒有違反限制，例如時間、日照、油量。"
           "「獨立」只是指程式碼和系統分開寫，不是第三方機構。它只用計畫自己寫的時間來檢查，所以「有效計畫」不代表實際騎得到。"]),
         ("實驗-----驗證什麼-----結果", []),
         ("H1  E1 Lite-----分類配速表比單一速度準 -----supported（只在 C2＋C3、開發數字）", []),
         ("H2  E2 -----完整系統（A3）比只用工具（A2）更好-----不支持（A3 與 A2 相同）",
          ["H2 由 E2 驗證：完整系統（A3）比只用工具（A2）更好。結果是不支持（A3 與 A2 相同）。"])],
    # the second halves are from the 27-slide deck (its slides 24 and 25)
    16: [("介面方面，MVP+ 的深色畫面在投影機上是否看得清楚，還沒有在實際的投影機上確認；",
          ["介面方面，MVP+ 的深色畫面在投影機上是否看得清楚，還沒有在實際的投影機上確認；",
           "手機寬度的 375 px 只做過 smoke test。"])],
    17: [("Future Work 包括補齊道路管制、休息與續航的知識、讓理解與重新規劃也使用知識庫、規則三支援跨縣市路線，"
          "以及把說明中的內部欄位名稱換成使用者的用語；",
          ["Future Work 包括補齊道路管制、休息與續航的知識、讓理解與重新規劃也使用知識庫、規則三支援跨縣市路線，"
           "以及把說明中的內部欄位名稱換成使用者的用語；",
           "另外一項是由 Planner 自行規劃工具呼叫，也就是原本設計的第 08 行，目前沒有實作；",
           "更長期的是本次列為 Won't 的分位數模型、多 Agent 分工與騎乘中的即時提醒。"])],
    21: [("接下來實際操作一次系統；示範完回到這一頁。", []),
         ("謝謝大家，歡迎提問。", [])],
}


def set_paragraph(p, new):
    """Give paragraph p one run with the text new, in the format of its first run."""
    first = p.runs[0]._r
    for el in list(p._p):
        if el is not first and el.tag in (qn("a:r"), qn("a:br"), qn("a:fld")):
            p._p.remove(el)
    p.runs[0].text = new


def edit_notes(slide, edits):
    tf = slide.notes_slide.notes_text_frame
    for old, new in edits:
        found = [p for p in tf.paragraphs if p.text == old]
        assert len(found) == 1, old
        p = found[0]
        for extra in reversed(new[1:]):
            el = deepcopy(p._p)
            p._p.addnext(el)
            set_paragraph(next(q for q in tf.paragraphs if q._p is el), extra)
        if not new:
            p._p.getparent().remove(p._p)
        elif new[0] != old:
            set_paragraph(p, new[0])
    while not tf.paragraphs[-1].text:
        tf.paragraphs[-1]._p.getparent().remove(tf.paragraphs[-1]._p)


def edit_slides(slides):
    """Slide 17: one more Future Work item. Slide 21: the file names only once, and the demo site."""
    item = next(p for shp in slides[16].shapes if shp.has_text_frame for p in shp.text_frame.paragraphs
                if p.text == "規則 3 支援跨縣市路線")
    el = deepcopy(item._p)
    item._p.addnext(el)
    el.find(qn("a:r")).find(qn("a:t")).text = "由 Planner 自行規劃工具呼叫（第 08 行，目前沒有實作）"
    repo = next(p for shp in slides[20].shapes if shp.has_text_frame for p in shp.text_frame.paragraphs
                if p.text == "github.com/yotsubamomo/moto-touring-copilot · README.md · DESIGN.md")
    set_paragraph(repo, "github.com/yotsubamomo/moto-touring-copilot")
    docs = next(shp for shp in slides[20].shapes if shp.has_text_frame
                and shp.text_frame.text == "執行方式與限制：README.md、DESIGN.md")
    el = deepcopy(docs._element)
    docs._element.addprevious(el)
    site = next(shp for shp in slides[20].shapes if shp._element is el)
    el.nvSpPr.cNvPr.set("id", str(max(shp.shape_id for shp in slides[20].shapes) + 1))
    site.name, site.top = "Demo site", Inches(5.82)
    set_paragraph(site.text_frame.paragraphs[0], "Demo site（模擬）：moto-touring-copilot.streamlit.app")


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
           f"「{REPLACED_TITLE}」，在同一位置放 3 頁 SDD；並重排頁碼。"
           "繳交版只為繳交使用（D-118）：刪除備忘稿中只適用於現場的句子與貼上的殘留（第 "
           f"{'、'.join(str(n) for n in NOTE_EDITS)} 頁），投影片只改第 17、21 頁；其他內容與來源相同。"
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
    final = list(prs.slides)
    for n, edits in NOTE_EDITS.items():
        edit_notes(final[n - 1], edits)
    edit_slides(final)
    prs.core_properties.title = "Moto Touring Copilot Final PPT (submission, 21 slides)"
    update_app_properties(prs, len(prs.slides))
    prs.save(PPTX)
    write_script(prs, origin)
    print(f"slides={len(prs.slides)} -> {PPTX.name}, {SCRIPT.name}")


if __name__ == "__main__":
    main()
