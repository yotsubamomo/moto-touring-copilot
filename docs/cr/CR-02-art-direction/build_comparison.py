"""CR-02 art direction: build the standalone comparison page `index.html`.

Inputs: `scenarios.json` (from `extract_scenarios.py`), `concepts.py`, `concepts.css` and, when
present, the feasibility screenshots `screens/poc-*.png` (embedded as data URIs so the page needs
no other file). Output: `index.html` next to this file. Open it directly in a browser; add
`?solo=A-S-01` (A/B/C, S-01/S-06) to show one frame alone at 1280 px, as used for the screenshots.

    .venv/Scripts/python.exe -X utf8 docs/cr/CR-02-art-direction/build_comparison.py
"""
from __future__ import annotations

import base64
import json
import re
from html import escape as E
from pathlib import Path

from concepts import CONCEPTS

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))
CSS = (HERE / "concepts.css").read_text(encoding="utf-8")


# ------------------------------------------------------------------ WCAG contrast

def _lum(hex_: str) -> float:
    h = hex_.lstrip("#")[:6]
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def tokens_of(prefix: str) -> dict:
    """The `--x-name:#hex` colour tokens of one concept, read from concepts.css."""
    return dict(re.findall(rf"--{prefix}-([a-z0-9]+):(#[0-9A-Fa-f]{{6}})", CSS))


TOKEN_TABLE = {
    "A": ("a", "bg", [("text", "bg", "本文"), ("muted", "bg", "次要文字"), ("signal", "bg", "訊號橘（出發時間、期限）"),
                     ("ok", "panel", "PASS／FEASIBLE"), ("ng", "panel", "FAIL／INFEASIBLE"), ("unk", "panel", "UNKNOWN"),
                     ("muted", "panel", "面板上的次要文字")]),
    "B": ("b", "paper", [("ink", "paper", "本文（墨）"), ("muted", "paper", "次要文字"), ("forest", "paper", "PASS／FEASIBLE（森綠）"),
                        ("seal", "paper", "FAIL／INFEASIBLE（印章紅）"), ("unk", "paper", "UNKNOWN（石板灰）"),
                        ("ochre", "paper", "章節與註腳（赭）"), ("muted", "paper2", "替代方案底色上的文字")]),
    "C": ("c", "bg", [("text", "panel", "本文"), ("muted", "panel", "次要文字"), ("cyan", "panel", "區塊標題（青）"),
                     ("amber", "panel", "選中的候選（琥珀）"), ("ok", "panel", "PASS／FEASIBLE"), ("ng", "panel", "FAIL／INFEASIBLE"),
                     ("unk", "panel", "UNKNOWN")]),
}


def token_rows(concept: str) -> str:
    prefix, _, pairs = TOKEN_TABLE[concept]
    t = tokens_of(prefix)
    rows = []
    for fg, bg, use in pairs:
        r = ratio(t[fg], t[bg])
        grade = "AAA" if r >= 7 else "AA" if r >= 4.5 else "AA 大字" if r >= 3 else "不合格"
        rows.append(f'<tr><td><span class="sw" style="background:{t[fg]}"></span><code>--{prefix}-{fg}</code> {t[fg]}</td>'
                    f'<td><span class="sw" style="background:{t[bg]}"></span>{t[bg]}</td><td>{use}</td>'
                    f'<td class="num">{r:.2f}</td><td>{grade}</td></tr>')
    return "".join(rows)


def min_ratio(concept: str) -> float:
    prefix, _, pairs = TOKEN_TABLE[concept]
    t = tokens_of(prefix)
    return min(ratio(t[f], t[b]) for f, b, _ in pairs)


# ------------------------------------------------------------------ frames

FRAMES = {(c, s): fn(DATA[s], DATA["profile"]) for c, fn in CONCEPTS.items() for s in ("S-01", "S-06")}


def concept_images() -> str:
    """The rendered screenshots of the six frames, embedded (they are also in screens/)."""
    names = {"a": "A 稜線 Ridgeline", "b": "B 山徑誌 Field Journal", "c": "C 管制塔 Ops Board"}
    figs = []
    for p in sorted((HERE / "screens").glob("[abc]-s-0*.png")) if (HERE / "screens").exists() else []:
        cap = f'{names[p.name[0]]}・{"S-01 可行" if "s-01" in p.name else "S-06 不可行"}（Chrome 實際渲染，1280 px）'
        b64 = base64.b64encode(p.read_bytes()).decode()
        figs.append(f'<figure class="shot"><img loading="lazy" alt="{E(cap)}" src="data:image/png;base64,{b64}">'
                    f'<figcaption>{E(cap)}</figcaption></figure>')
    if not figs:
        return ""
    return (f'<details class="card"><summary><b>實際渲染的截圖（{len(figs)} 張）</b>：與上面的即時畫面相同，'
            f'檔案也在 <code>screens/</code></summary>{"".join(figs)}</details>')


def poc_images() -> str:
    shots = sorted((HERE / "screens").glob("poc-*.png")) if (HERE / "screens").exists() else []
    if not shots:
        return '<p class="muted">（尚未加入 Streamlit 可行性證明的截圖。）</p>'
    figs = []
    for p in shots:
        b64 = base64.b64encode(p.read_bytes()).decode()
        cap = {"poc-s01.png": "S-01：A 的三個招牌元件以 st.html 放在 centered 版面（約 704 px 寬）",
               "poc-s06.png": "S-06：同一組元件的不可行狀態；下方仍是原生的分頁與表格"}.get(p.name, p.name)
        figs.append(f'<figure class="shot"><img alt="{E(cap)}" src="data:image/png;base64,{b64}"><figcaption>{E(cap)}</figcaption></figure>')
    return "".join(figs)


MVP_SHOTS = (("mvp-initial.png", "Initial Page：品牌帶＋原生標題、示範橫幅、Profile、Trip Planner，全部由 theme 帶入同一套色彩與字型"),
             ("mvp-s01-trip.png", "S-01 Trip Result：Departure Clock＋2×2 卡片（內容與順序不變）、Daylight Window（放大 16:30–17:15，由資料計算）"),
             ("mvp-s01-validation.png", "S-01 Validation & Replanning：Mission Validation（規則 1–5）＋Validation Matrix，下方是原有的逐條規則"),
             ("mvp-s06-trip.png", "S-06 Trip Result：不可行；指針虛線指向代表候選，Daylight Window 另畫規則 1 未通過的 16:45 候選"),
             ("mvp-s06-validation.png", "S-06 Validation & Replanning：矩陣取代「各規則的 FAIL 統計」表（FAIL 1／44／0／0＝fail_counts）"))


def mvp_images() -> str:
    d = HERE / "screens"
    figs, low = [], []
    for name, cap in MVP_SHOTS:
        p = d / name
        if not p.exists():
            continue
        b64 = base64.b64encode(p.read_bytes()).decode()
        figs.append(f'<figure class="shot"><img loading="lazy" alt="{E(cap)}" src="data:image/png;base64,{b64}">'
                    f'<figcaption>{E(cap)}</figcaption></figure>')
        q = d / name.replace(".png", "-low.png")
        if q.exists():
            b64 = base64.b64encode(q.read_bytes()).decode()
            c2 = cap.split("：")[0] + "（低對比模擬：contrast 0.6、brightness 1.15）"
            low.append(f'<figure class="shot"><img loading="lazy" alt="{E(c2)}" src="data:image/png;base64,{b64}">'
                       f'<figcaption>{E(c2)}</figcaption></figure>')
    if not figs:
        return '<p class="muted">（尚未加入 MVP+ 的截圖。）</p>'
    return ("".join(figs) + f'<details class="shots"><summary>低對比環境的模擬截圖（D7，{len(low)} 張）</summary>'
            + "".join(low) + "</details>")


def checks_text() -> str:
    p = HERE / "checks.txt"
    return E(p.read_text(encoding="utf-8")) if p.exists() else "（尚未執行 check_ridgeline.py）"


# ------------------------------------------------------------------ the page

S01, S06, PRO = DATA["S-01"], DATA["S-06"], DATA["profile"]

PAGE_CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:#F4F2EE;color:#1E2428;font:16px/1.7 "Microsoft JhengHei UI","Microsoft JhengHei","PingFang TC","Noto Sans TC",sans-serif}
a{color:#9A3B12}code{font:13px Consolas,monospace;background:#0000000d;padding:1px 5px;border-radius:3px}
.top{background:#0D1417;color:#ECF1F2;padding:44px 0 34px}
.wrap{max-width:1180px;margin:0 auto;padding:0 32px}
.top .eyebrow{font:600 12.5px "Bahnschrift",sans-serif;letter-spacing:2.5px;color:#FFB547}
.top h1{font:700 38px/1.25 "Microsoft JhengHei UI",sans-serif;margin:10px 0 8px}
.top p{color:#A3B4B9;max-width:860px;margin:6px 0}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.badges span{font-size:13px;padding:4px 10px;border:1px solid #2B3B41;color:#C9D6D9}
.badges span.warn{border-color:#FFB547;color:#FFB547}
nav.toc{position:sticky;top:0;z-index:5;background:#F4F2EEf2;border-bottom:1px solid #DDD7CC;backdrop-filter:blur(4px)}
nav.toc .wrap{display:flex;gap:4px;overflow-x:auto;padding-top:8px;padding-bottom:8px}
nav.toc a{white-space:nowrap;font-size:14px;color:#3A4348;text-decoration:none;padding:4px 10px;border-radius:4px}
nav.toc a:hover{background:#0000000d}
section.doc{padding:38px 0 8px}
h2{font-size:27px;line-height:1.3;margin:0 0 14px}h2 small{font-size:14px;color:#6A7276;font-weight:400;margin-left:8px}
h3{font-size:19px;margin:24px 0 8px}
p{margin:8px 0}.muted{color:#5E676B}
.card{background:#fff;border:1px solid #E1DCD2;border-radius:8px;padding:18px 22px;margin:14px 0}
.card.rec{border-left:5px solid #C2410C}
table.t{width:100%;border-collapse:collapse;font-size:14.5px;background:#fff;margin:10px 0}
table.t th,table.t td{border:1px solid #E1DCD2;padding:8px 10px;text-align:left;vertical-align:top}
table.t th{background:#F0ECE4;font-weight:700}
table.t td.num{text-align:right;font-family:Bahnschrift,Consolas,monospace}
.sw{display:inline-block;width:14px;height:14px;border:1px solid #0003;vertical-align:-2px;margin-right:6px}
.switch{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:14px 0}
.switch button{font:600 14px "Microsoft JhengHei UI",sans-serif;padding:9px 14px;border:1px solid #C9C2B4;background:#fff;color:#2A3034;border-radius:6px;cursor:pointer}
.switch button[aria-pressed=true]{background:#1E2428;color:#fff;border-color:#1E2428}
.switch .sep{width:1px;height:26px;background:#C9C2B4;margin:0 6px}
.stage{background:#2A2E31;border-radius:10px;padding:16px;overflow:hidden}
.stage .scaler{transform-origin:top left}
.stage .frame{display:none}.stage .frame.on{display:block}
.shot{margin:14px 0;background:#fff;border:1px solid #E1DCD2;border-radius:8px;padding:10px}
.shot img{display:block;max-width:100%;height:auto;margin:0 auto;border:1px solid #E1DCD2}
.shot figcaption{font-size:13.5px;color:#5E676B;margin-top:6px;text-align:center}
#mvp .shot img{max-width:560px}
pre.checks{white-space:pre-wrap;font:12.5px/1.5 Consolas,monospace;background:#fff;border:1px solid #E1DCD2;border-radius:8px;padding:12px;max-height:420px;overflow:auto}
.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.grid3 .card h3{margin-top:0}
.tag{display:inline-block;font-size:12.5px;padding:1px 8px;border-radius:10px;background:#EFE9DD;margin-right:4px}
.tag.ok{background:#E3F3EA;color:#165E3A}.tag.ng{background:#FBE7E4;color:#8E2A1F}.tag.mid{background:#FDF1DC;color:#7A4E07}
ol.steps li{margin:6px 0}
footer.end{margin-top:40px;padding:24px 0 40px;border-top:1px solid #DDD7CC;color:#5E676B;font-size:14px}
body.solo{background:#000;overflow-x:hidden}body.solo>*:not(#solo){display:none!important}
@media (max-width:900px){.grid3{grid-template-columns:1fr}.top h1{font-size:28px}.wrap{padding:0 16px}}
"""

PAGE_JS = """
(function(){
  var q=new URLSearchParams(location.search).get('solo');
  if(q){var m=q.match(/^([ABC])-(S-0[16])$/);if(m){var f=document.querySelector('.frame[data-concept="'+m[1]+'"][data-scn="'+m[2]+'"]');
    if(f){var s=document.createElement('div');s.id='solo';s.appendChild(f.cloneNode(true));s.firstChild.style.display='block';
      document.body.appendChild(s);document.body.classList.add('solo');return;}}}
  var concept='A',scn='S-01';
  function show(){document.querySelectorAll('.stage .frame').forEach(function(f){
      f.classList.toggle('on',f.dataset.concept===concept&&f.dataset.scn===scn);});
    document.querySelectorAll('[data-c]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.c===concept);});
    document.querySelectorAll('[data-s]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.s===scn);});
    fit();}
  function fit(){var st=document.querySelector('.stage'),sc=st.querySelector('.scaler'),on=sc.querySelector('.frame.on');
    var w=st.clientWidth-32,k=Math.min(1,w/1280);sc.style.transform='scale('+k+')';sc.style.width='1280px';
    st.style.height=(on?on.offsetHeight*k+32:0)+'px';}
  document.querySelectorAll('[data-c]').forEach(function(b){b.onclick=function(){concept=b.dataset.c;show();};});
  document.querySelectorAll('[data-s]').forEach(function(b){b.onclick=function(){scn=b.dataset.s;show();};});
  window.addEventListener('resize',fit);show();
})();
"""


def build() -> str:
    frames = "".join(FRAMES.values())
    a_min, b_min, c_min = (min_ratio(x) for x in "ABC")
    return f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CR-02 視覺識別與 Art Direction 探索（Moto Touring Copilot）</title>
<meta name="claude:search" content="Moto Touring Copilot CR-02 art direction 視覺識別 三個設計方向 Ridgeline Field Journal Ops Board">
<style>{PAGE_CSS}{CSS}</style></head><body>
<header class="top"><div class="wrap"><div class="eyebrow">CR-02 / VISUAL IDENTITY & ART DIRECTION / DESIGN EXPLORATION</div>
<h1>不只換主題：替 Moto Touring Copilot 找一個自己的長相</h1>
<p>三個視覺方向，用同一份 S-01（可行）與 S-06（不可行）的示範資料畫出來。每一個數字與狀態都由示範後端實際算出，再用產品自己的格式化函式輸出；版面只重新排列這些值。</p>
<div class="badges"><span class="warn">Design Exploration：不是 Production Implementation</span><span>不解除 B4 Freeze</span><span>沒有修改 src/、app/、tests/</span><span>資料全部是示範的合成資料</span><span>2026-12-12</span></div></div></header>
<nav class="toc"><div class="wrap"><a href="#mvp">★ MVP+ 提案</a><a href="#s0">0 結論</a><a href="#s1">1 參考附件的讀法</a><a href="#s2">2 三個方向</a><a href="#s3">3 差異對照</a><a href="#s4">4 設計理由</a><a href="#s5">5 Design Tokens</a><a href="#s6">6 招牌元件規格</a><a href="#s7">7 Streamlit 可行性</a><a href="#s8">8 成本與影響</a><a href="#s9">9 推薦範圍</a><a href="#s10">10 限制</a></div></nav>
<main>
<section class="doc" id="mvp"><div class="wrap"><h2>★　MVP+ 提案 <small>2026-12-12，Project Owner 裁決 D4–D8 之後；第二輪：Conditional Acceptance</small></h2>
<div class="card rec"><p><b>第二輪（同日）</b>：Project Owner 接受 Ridgeline、招牌元件與 Presentation Module 的隔離（Conditional Acceptance）。D9 改為：時間限制等於最晚抵達時間時，不宣稱唯一來源。D13 允許探索版面；Centered 與 Wide 在 1920×1080、1366×768 的完整截圖與量測、Wide 的最小 Spec Delta、補強後的 AC（含新的 AC-13）與 Rollback Procedure，都在 <code>mvp-plus.html</code>（本資料夾）與 <code>docs/cr/CR-02-mvp-plus.md</code>。Project Owner 已選定 Wide（D13）：決策資訊在兩種視窗的首屏內；Centered 要捲動 1,700 px 以上。之後 Final Approval：ACCEPTED，已批准 Production Implementation。下方是第一版的內容，「維持 centered 版面」一句已由 D13 取代。</p></div>
<div class="card rec"><p><b>裁決</b>：D4 採用 A Ridgeline，整合 C 的 Validation Matrix；B 保留為未來行程報告的參考。D5 只有指定的 Presentation Module 可用 <code>st.html</code> 與 SVG data URI（不執行 JavaScript、不載入外部資源、不依賴 Streamlit 內部 selector）。D6 顯示的值直接取自 PlanResult 與 Evidence。D7 確認低對比環境的可讀性。D8 先調整範圍，接受後才實作。</p>
<p><b>MVP+ 範圍</b>：Ridgeline Theme、Brand Header 與 Topographic Identity、Departure Clock、Daylight Window、Mission Validation、Validation Matrix；Rider Intelligence、Route Brief 等原生元件只由 theme 帶入同一套設計語言。<s>維持 centered 版面，不做寬版重構。</s>（由 D13 取代）完整的 Spec Delta、Impact Analysis、Acceptance Criteria 與 Implementation Plan 在 <code>docs/cr/CR-02-mvp-plus.md</code>。</p></div>
<h3>這次發現並更正的事</h3>
<table class="t"><tr><th>#</th><th>發現</th><th>處理</th></tr>
<tr><td>F-1</td><td><b>民用暮光的時間不在 PlanResult 裡。</b>EV-DUSK 只有來源、版本與涵蓋範圍；結果只帶 <code>time_limit</code>＝min(民用暮光, 最晚抵達)。本頁第 0、6、10 節原本寫「暮光已在計畫結果裡」是錯的：探索稿的 {S01["dusk"]} 取自示範 fixture，不是 PlanResult</td><td>不顯示暮光時間；以 <code>time_limit</code> 和 <code>latest_arrival</code> 的比較標示限制來自哪一個界線（待 D9）</td></tr>
<tr><td>F-2</td><td><b>顯示精度</b>：時間捨去秒數，餘裕以秒計算再取整分鐘。S-01 保守抵達其實是 16:51:57、餘裕 483 秒顯示「8 分」，但 17:00−16:51 看起來是 9 分</td><td>不改後端；圖形用秒定位、標籤用產品的格式，並加一行說明（待 D10）</td></tr>
<tr><td>F-3／F-4</td><td>探索稿的 Departure Clock 寫死 06:00–17:30、<code>aria-label</code> 與實際候選範圍不一致；Daylight Window 寫死 16:30–17:30</td><td>兩者都改由資料計算；<code>alt</code> 與說明文字來自同一組值（S-01 放大 16:30–17:15，S-06 16:15–17:30）</td></tr>
<tr><td>F-5</td><td>原色票在亮室投影下有 11 組文字低於 4.5:1</td><td>調整紅色、次要文字與主色；暗室全部 ≥4.5:1，亮室全部 ≥3:1，狀態另有形狀與文字</td></tr></table>
<h3>完整頁面的 PoC 截圖 <small>實際示範頁（app/demo.py 的同一流程），寬 1100 px</small></h3>
<p><code>poc-streamlit/app_mvp.py</code> 呼叫產品自己的 <code>page.render</code> 與示範後端，只在執行時替換三個結果函式；<code>app/</code> 沒有修改。</p>
{mvp_images()}
<h3>一致性與限制的檢查 <small>check_ridgeline.py 的輸出</small></h3>
<pre class="checks">{checks_text()}</pre>
</div></section>

<section class="doc" id="s0"><div class="wrap"><h2>0　結論與要決定的事</h2>
<div class="card rec"><p><b>推薦 A「稜線 Ridgeline」作為品牌方向</b>：深石墨底、訊號橘、等高線與切角幾何，把「最晚出發時間」做成儀表。它最接近你偏好的 Adventure Mission Control，也最能和一般的 Streamlit 儀表板區分開來。另外從 C 借「規則 × 候選」矩陣，用在不可行的情境。</p>
<p><b>最小可行實作（MVP，估計 2–3 天）</b>：深色主題（只改設定檔）＋一個新模組用 <code>st.html</code> 畫三個招牌元件：Departure Clock、Daylight Window、Mission Validation。元件只<b>加在</b>結果的最上方，現有的原生元件與文字全部保留，所以現有的文字測試大多不用改。版面維持 <code>layout="centered"</code>；可行性證明在第 7 節。</p>
<p><b>不建議在 12/24 前做</b>：A 的完整版面（左側欄、寬版、用自訂元件取代原生區塊），估計 6–9 天，會重寫大部分的介面測試與操作稿。</p></div>
<table class="t"><tr><th>#</th><th>要 Project Owner 決定的事</th><th>建議</th></tr>
<tr><td>D4</td><td>採用哪一個方向：A、B 或 C</td><td>A（加 C 的矩陣）</td></tr>
<tr><td>D5</td><td>是否修改 SPEC-APP 的 PG-2，讓<b>一個</b>受限的模組可以用 <code>st.html</code>：不執行 JavaScript、不載入外部資源、不放使用者輸入的原文。現行 PG-2 禁止自訂的 HTML、CSS 與 JavaScript</td><td>同意，但限定一個模組與三個元件</td></tr>
<tr><td>D6</td><td>是否新增兩個顯示欄位：民用暮光（EV-DUSK，示範值 {S01["dusk"]}）與 {S01["n_candidates"]} 個候選的狀態列。<s>兩者都已經在計畫結果裡</s>〔更正：候選狀態在計畫結果裡；暮光時間不在，見 ★ 節 F-1〕</td><td>同意；寫進 UI_CR01_DELTA</td></tr>
<tr><td>D7</td><td>現場是用投影機還是筆電螢幕？深色介面在部分投影機上會發灰</td><td>先在實際的投影機上看一次 A 的截圖再定</td></tr>
<tr><td>D8</td><td>B4 Freeze 例外的範圍：只做 MVP，或連 CR-02 的 A／B-lite 一起做</td><td>只做 MVP；它已經包含 A 主題的效果</td></tr></table>
</div></section>

<section class="doc" id="s1"><div class="wrap"><h2>1　參考附件的讀法 <small>MTC_Art_Direction.html</small></h2>
<p>附件的四個方向（Adventure Mission Control、Adventure Cockpit、Expedition Atlas、Mission Control）我都在瀏覽器裡切換看過。它是方向參考，不是規格；以下是保留與改掉的地方。</p>
<table class="t"><tr><th>附件的做法</th><th>這份提案的處理</th><th>理由</th></tr>
<tr><td>出發時間當主視覺、驗證與時間軸並列、等高線識別</td><td>保留，並做成資料驅動的元件</td><td>這是本產品真正的決策：幾點出發、為什麼可以</td></tr>
<tr><td>數值 06:30、15:50、16:45、45 min、17:30</td><td>改用示範的實際結果：S-01 出發 {S01["depart"]}、典型 {S01["typ"]}、保守 {S01["safe"]}、期限 {S01["limit"]}、餘裕 {S01["margin"]}</td><td>附件自己也註明不是 S-01／S-06 的真值</td></tr>
<tr><td>「P50 回程／P90 回程」</td><td>改為「典型抵達／保守抵達」</td><td>本專案的用語規則：保守抵達不是任何百分位數；現有測試的禁用詞也包含這個字</td></tr>
<tr><td>「279 GPX 歷史行程」</td><td>改為示範 Profile：{PRO["n_trips"]} 趟、{PRO["n_segments"]} 個路段、{PRO["total_km"]:.1f} 公里（合成）</td><td>279 是 Proposal 階段的規模，已經縮減；畫面只能顯示系統實際有的值</td></tr>
<tr><td>4 條規則（日照、續航、天氣、路況）</td><td>規則 1–4 逐候選判定，另有規則 5（最終輸出的可追溯）</td><td>和驗證器一致</td></tr>
<tr><td>來源寫 CWA、TDX、stations</td><td>用證據代號 EV-ETA、EV-DUSK 等，標明「模擬」</td><td>示範模式的每一列證據都是合成的</td></tr>
<tr><td>台南、台 20 線、南橫</td><td>示範地名：{E(" → ".join(S01["stops"]))}</td><td>示範資料只有這些合成地名</td></tr></table>
</div></section>

<section class="doc" id="s2"><div class="wrap"><h2>2　三個方向 <small>同一份資料，切換方向與情境</small></h2>
<div class="switch"><button data-c="A">A 稜線 Ridgeline ★</button><button data-c="B">B 山徑誌 Field Journal</button><button data-c="C">C 管制塔 Ops Board</button><span class="sep"></span><button data-s="S-01">S-01 可行</button><button data-s="S-06">S-06 不可行</button></div>
<div class="stage"><div class="scaler">{frames}</div></div>
<p class="muted">每個畫面的設計寬度是 1280 px，這裡依視窗寬度縮放。網址加 <code>?solo=A-S-01</code>（A／B／C、S-01／S-06）可以單獨看原尺寸。字型用 Windows 內建的 Bahnschrift、Cambria、Consolas 與微軟正黑體；其他系統會換成相近的字型。</p>
{concept_images()}
</div></section>

<section class="doc" id="s3"><div class="wrap"><h2>3　差異對照</h2>
<table class="t"><tr><th>層面</th><th>A 稜線 Ridgeline</th><th>B 山徑誌 Field Journal</th><th>C 管制塔 Ops Board</th></tr>
<tr><td>Color System</td><td>深石墨 #0D1417，訊號橘 #FFB547 只給出發時間與期限；暮光紫只給暮光</td><td>紙色 #F5F0E5，墨綠與印章紅；赭色只給章節與註腳</td><td>深海軍藍 #06101C，青色標題，琥珀標出選中的候選</td></tr>
<tr><td>Typography</td><td>Bahnschrift 窄體數字（儀表感）＋微軟正黑體</td><td>Georgia／明體標題、Cambria 大數字，編輯排版</td><td>Cascadia Mono／Consolas 等寬數字，小字級高密度</td></tr>
<tr><td>Layout</td><td>左側任務欄＋右側儀表區，兩欄卡片</td><td>單欄長文，左邊是 §01–§04 的頁邊標記</td><td>六格 KPI 列＋三欄格線看板</td></tr>
<tr><td>Component Geometry</td><td>右上切角、六角形指示燈、菱形節點</td><td>直角、雙線、圓形印章、點線引導</td><td>2 px 圓角、格線、翻牌數字</td></tr>
<tr><td>Iconography</td><td>1.8 px 線條圖示放在六角形裡</td><td>同一組圖示放在印章裡</td><td>小尺寸圖示，搭配符號 ✓ × ?</td></tr>
<tr><td>Information Density</td><td>中</td><td>低（適合簡報與列印）</td><td>高（一次看到 {S01["n_candidates"]} 個候選）</td></tr>
<tr><td>Data Visualization</td><td>半圓出發時鐘、整日軌道＋16:30–17:30 放大鏡、規則與證據連線</td><td>日弧年曆刻度、行程表的點線引導</td><td>規則 × 候選矩陣、出發看板表格</td></tr>
<tr><td>Brand Identity</td><td>切角方框裡的稜線與道路</td><td>「山徑誌」圓形印章</td><td>路線節點的方形圖章</td></tr>
<tr><td>最低對比（本頁計算）</td><td>{a_min:.2f}:1</td><td>{b_min:.2f}:1</td><td>{c_min:.2f}:1</td></tr></table>
</div></section>

<section class="doc" id="s4"><div class="wrap"><h2>4　設計理由</h2><div class="grid3">
<div class="card"><h3>A 稜線 Ridgeline ★</h3><p><b>主張</b>：出門前的決策工具應該像儀表，一眼看到「幾點前出發」。</p><p><b>為什麼適合</b>：重機騎士熟悉儀表語彙；橘色只出現在需要行動的值上，所以畫面雖暗，重點很清楚。等高線與切角給它品牌感，又不碰地理資料。</p><p><b>何時不適合</b>：投影機對比差時暗底會發灰；長篇說明文字在暗底上較累。</p></div>
<div class="card"><h3>B 山徑誌 Field Journal</h3><p><b>主張</b>：把規劃結果當成一頁旅行手記，可以印出來帶走。</p><p><b>為什麼適合</b>：說明性最強，證據用註腳編號，最像報告；投影與列印都清楚。印章讓 PASS／FAIL／UNKNOWN 有記憶點。</p><p><b>何時不適合</b>：資訊密度低，要往下捲很多；Streamlit 的表單與分頁很難變成編輯排版。</p></div>
<div class="card"><h3>C 管制塔 Ops Board</h3><p><b>主張</b>：把 {S01["n_candidates"]} 個候選與 4 條規則全部攤開，像塔台看板。</p><p><b>為什麼適合</b>：最能說明「系統真的逐一驗證每個出發時間」，是 Analytics 的證據。S-06 的矩陣一眼就看出是油量擋住所有候選。</p><p><b>何時不適合</b>：字小、密度高，第一次看的人不知道先看哪裡；品牌感最弱。</p></div>
</div></div></section>

<section class="doc" id="s5"><div class="wrap"><h2>5　Design Tokens <small>顏色由 concepts.css 讀出，對比由本頁計算</small></h2>
<h3>A 稜線 Ridgeline</h3><table class="t"><tr><th>前景</th><th>背景</th><th>用途</th><th>對比</th><th>WCAG</th></tr>{token_rows("A")}</table>
<p class="muted">字級：數字 112／28／26 px（Bahnschrift 600）；本文 15 px；標籤 12–13 px（全頁最小 11.5 px，只用在證據代號）。間距 8 的倍數；切角 22 px；線寬 1／1.8／3 px；不使用動畫。</p>
<h3>B 山徑誌 Field Journal</h3><table class="t"><tr><th>前景</th><th>背景</th><th>用途</th><th>對比</th><th>WCAG</th></tr>{token_rows("B")}</table>
<p class="muted">字級：大數字 140 px（Cambria）；標題 20–34 px（Georgia／明體）；本文 16 px，行高 1.75；直角；雙線 3 px；印章 96 px。</p>
<h3>C 管制塔 Ops Board</h3><table class="t"><tr><th>前景</th><th>背景</th><th>用途</th><th>對比</th><th>WCAG</th></tr>{token_rows("C")}</table>
<p class="muted">字級：翻牌 56 px；KPI 20 px（等寬）；本文 13.5 px；圓角 2–3 px；格線 1 px。</p>
<p>三個方向的狀態都同時用<b>顏色、符號（✓ × ?）與文字</b>表示，UNKNOWN 另外用虛線；色盲或黑白列印也分得出來。</p>
</div></section>

<section class="doc" id="s6"><div class="wrap"><h2>6　招牌元件規格 <small>以 A 為準；資料欄位是計畫結果（PlanResult）的路徑</small></h2>
<table class="t"><tr><th>元件</th><th>目的</th><th>資料來源</th><th>狀態與規則</th><th>Streamlit 做法</th></tr>
<tr><td><b>Departure Clock</b></td><td>回答「最晚幾點出發」</td><td><code>candidates[].departure_time</code>、<code>plan_status</code>、<code>recommended_plan_id</code>、<code>evaluation.step_min</code></td><td>FEASIBLE：大字顯示推薦的出發時間，指針指向它。INFEASIBLE：大字顯示「—」，虛線指針指向代表性失敗候選，旁邊寫「這不是有效的建議」。刻度顏色＝各候選的狀態</td><td><code>st.html</code>（內嵌 SVG）</td></tr>
<tr><td><b>Daylight Window</b></td><td>把出發、抵達、期限、暮光放在同一條時間軸</td><td><code>eta_typ_end</code>、<code>eta_safe_end</code>、<code>time_limit</code>、<code>time_margin_s</code>、<s><code>dusk.civil_dusk</code>（新顯示）</s>〔更正：PlanResult 沒有這個欄位，見 ★ 節 F-1〕</td><td>整日軌道＋16:30–17:30 放大鏡。餘裕用括號標出並寫數字。S-06 另外標出唯一的規則 1 失敗候選（{E(DATA["S-06"]["grid"][-1]["dep"])} 出發，保守抵達 {E(DATA["S-06"]["grid"][-1]["safe"])}）。不使用「P50／P90」</td><td><code>st.html</code>（內嵌 SVG）</td></tr>
<tr><td><b>Mission Validation</b></td><td>一列看完規則 1–5 的結果</td><td><code>rule_results[]</code>、<code>explanation.rule5</code>、<code>infeasibility_report.fail_counts</code></td><td>FAIL 與 UNKNOWN 排在前面；UNKNOWN 一定附人工確認指引與「自行確認不會把這條規則改為 PASS。」；不可行時加上 {S06["n_candidates"]} 個候選的 FAIL／UNKNOWN 長條</td><td>指示燈用 <code>st.html</code>；理由文字可留原生</td></tr>
<tr><td><b>Rider Intelligence</b></td><td>讓人看到「配速來自你自己的紀錄」</td><td>Profile 摘要（行程數、路段數、公里、三個曲率類別）、<code>route.ridden_share_pct</code></td><td>涵蓋比例環形圖，旁邊一定附「不保證你實際走過同一條道路」</td><td>原生 <code>st.metric</code>＋<code>st.progress</code> 即可</td></tr>
<tr><td><b>Route Brief</b></td><td>行程的骨架：節點、時間、油量</td><td><code>route_request</code> 的起點／途經／目的地、<code>fuel_plan.checkpoints</code>、<code>breaks</code>、<code>route.distance_m</code>、<code>road_names</code></td><td>標明「示意，不是地圖」；國道檢查附「這不是道路主管機關的驗證」</td><td><code>st.html</code> 或原生表格</td></tr>
<tr><td><b>Topographic Identity</b></td><td>品牌識別</td><td>無（裝飾）</td><td>等高線是抽象圖形，<code>aria-hidden</code>，不代表任何地點</td><td>主題設定＋頁首一段 <code>st.html</code></td></tr>
<tr><td><b>Evidence & Traceability</b></td><td>每條規則用了哪些證據</td><td><code>rule_results[].evidence_ids</code> ↔ <code>evidence[]</code></td><td>沒有來源的規則畫成虛線並寫「沒有可用的來源」；每一列都標「模擬」</td><td>連線圖用 <code>st.html</code>；表格留原生</td></tr></table>
<p class="muted">可及性：每個 SVG 都有 <code>role="img"</code> 與文字的 <code>aria-label</code>；所有數字也以文字出現在圖旁邊，不只在圖裡。</p>
</div></section>

<section class="doc" id="s7"><div class="wrap"><h2>7　Streamlit 實作可行性 <small>Streamlit 1.67.0（本機 .venv）</small></h2>
<table class="t"><tr><th>做法</th><th>能做到</th><th>限制</th><th>現行規格</th></tr>
<tr><td>主題設定（config.toml）</td><td>底色、主色、字型、圓角、狀態色</td><td>無法改元件的形狀與版面</td><td><span class="tag ok">允許</span></td></tr>
<tr><td>原生元件</td><td>表單、分頁、表格、metric、badge、progress</td><td>做不出儀表、時間軸放大鏡、連線圖</td><td><span class="tag ok">允許</span></td></tr>
<tr><td><code>st.html</code></td><td>HTML 與 &lt;style&gt;，不是 iframe；用 DOMPurify 清理；預設不執行 JavaScript</td><td><b>內嵌的 &lt;svg&gt; 會被整段移除</b>（PoC 實測），圖形要改成 SVG data URI 的 &lt;img&gt;；&lt;style&gt; 會影響整頁，所以 class 一律加前綴；不能互動</td><td><span class="tag ng">PG-2 禁止</span>；測試的禁用名稱含 <code>html</code></td></tr>
<tr><td><code>st.components.v2.component</code></td><td>樣式隔離（Shadow DOM）、可執行 JavaScript、可回傳值</td><td>較新的 API，測試與維護成本高；這次不需要互動</td><td><span class="tag ng">PG-2 禁止</span>；測試的禁用名稱含 <code>components</code></td></tr>
<tr><td>注入 CSS 改原生元件</td><td>任意外觀</td><td>依賴 Streamlit 的內部 class，升版就壞</td><td><span class="tag ng">不建議</span></td></tr></table>
<h3>可行性證明</h3>
<p><code>poc-streamlit/app.py</code> 是一個獨立的 Streamlit 程式：直接呼叫示範後端算出 S-01／S-06，透過 <code>view_model()</code> 轉成元件需要的值，再用 <code>st.html</code> 畫 A 的三個招牌元件；下方保留原生的分頁與表格。它使用 <code>layout="centered"</code>，證明元件在現行的版面寬度裡放得下。它不在 <code>app/</code> 下，也不改任何產品程式。</p>
<div class="card"><p><b>實測發現</b>：第一版直接把 SVG 放進 <code>st.html</code>，結果文字與樣式都在，但出發時鐘、時間軸與圖示全部消失。檢查 DOM 確認 &lt;svg&gt; 被清理器移除。改成把每張圖轉成自帶樣式的 <code>&lt;img src="data:image/svg+xml;base64,…"&gt;</code> 之後就正常顯示（下面的截圖）。代價：圖裡的文字不能被選取，也不在 AppTest 的文字裡；所以每個數字都要另外以 HTML 文字出現在圖旁邊（現在的設計已經這樣做），圖片也要有 <code>alt</code>。</p></div>
{poc_images()}
</div></section>

<section class="doc" id="s8"><div class="wrap"><h2>8　成本、回歸風險、測試影響與 Spec Delta <small>人天都是估計</small></h2>
<table class="t"><tr><th>範圍</th><th>成本（估計）</th><th>回歸風險</th><th>測試影響</th><th>Spec Delta</th></tr>
<tr><td><b>MVP</b>：A 主題＋三個招牌元件（只新增）</td><td>2–3 天</td><td><span class="tag mid">中</span>：新模組只讀計畫結果；原生元件不動</td><td>改 <code>test_streamlit_theme</code> 的主色；<code>test_app_page.py</code> 與 <code>test_app_results.py</code> 的禁用名稱要為新模組開例外；新增測試：HTML 跳脫、數字與結構化欄位一致、禁用詞掃描 <code>at.html</code>、沒有 script 與外部 URL；AppTest 的頁面順序測試要確認</td><td>SPEC-APP PG-2（允許一個模組用 <code>st.html</code>）；UI_CR01_DELTA 新增一節（三個元件、暮光、候選列）；DESIGN.md 的介面說明與截圖</td></tr>
<tr><td>A 完整版面</td><td>6–9 天</td><td><span class="tag ng">高</span>：取代原生區塊、改成寬版與側欄</td><td>大部分 AppTest 斷言要改（61 處，分在 11 個檔案）</td><td>PG-2 的 centered 版面、UI_CR01_DELTA §2 與 §3.1 的區塊位置</td></tr>
<tr><td>B 完整</td><td>7–10 天</td><td><span class="tag ng">高</span>：編輯排版和原生表單衝突</td><td>同上，另加列印樣式</td><td>同上</td></tr>
<tr><td>C 完整</td><td>5–7 天</td><td><span class="tag mid">中高</span>：密度高，小螢幕要另做</td><td>矩陣與看板的新測試</td><td>新增候選矩陣的顯示；PG-2</td></tr></table>
<p>每一個範圍都還要：重拍 P16 介面指南的截圖、重新演練 P15 的現場操作，以及跑完整的 gate。</p>
</div></section>

<section class="doc" id="s9"><div class="wrap"><h2>9　推薦與最小可行範圍</h2>
<ol class="steps"><li><b>主題</b>：把 A 的顏色與字型放進 <code>.streamlit/config.toml</code>（深色底、訊號橘只當 accent，主按鈕仍需過 4.5:1）。</li>
<li><b>一個新模組</b>（例如 <code>app/mtc_app/visual.py</code>）：只接收計畫結果與 Profile 摘要，輸出三段 HTML 字串；所有文字先跳脫，不放使用者輸入的原文，不含 script 與外部 URL；圖形一律用 SVG data URI 的 &lt;img&gt;（第 7 節的實測）。</li>
<li><b>三個元件</b>放在「規劃結束」之後、分頁之前：Departure Clock＋Daylight Window（同一段）、Mission Validation 指示燈；S-06 加上規則 × 候選矩陣。</li>
<li><b>其他全部沿用原生</b>：表單、分頁、逐條規則、加油安排、來源證據、重新規劃紀錄。</li>
<li><b>規格與測試先行</b>：PG-2 與 UI_CR01_DELTA 的修訂經過接受之後才動程式；測試依第 8 節。</li></ol>
<p>做完 MVP，畫面一打開就能看到品牌與決策；文字與既有的驗收證據幾乎不受影響。Rider Intelligence、Route Brief 與證據連線圖可以留到提交之後。</p>
</div></section>

<section class="doc" id="s10"><div class="wrap"><h2>10　限制</h2>
<ul><li>所有畫面用的是示範的合成資料（S-01＝<code>feasible-attached</code>，S-06＝<code>replan-infeasible</code>），由 <code>extract_scenarios.py</code> 重現；不是實驗結果，也不是真實行程的建議。</li>
<li>這些是設計稿，不是實作；沒有修改 <code>src/</code>、<code>app/</code>、<code>tests/</code>，也沒有解除 B4 Freeze。</li>
<li>人天是估計，沒有實作驗證。對比只算了表格中的顏色組合。</li>
<li>字型依賴 Windows 內建字型；沒有在 macOS 或投影機上看過。</li>
<li>沒有做使用者測試；「哪個比較好看」是設計判斷。</li>
<li>暮光 {S01["dusk"]} 與候選格目前不在產品畫面上；顯示它們需要 D6 的決定。〔更正：{S01["dusk"]} 取自示範 fixture，PlanResult 沒有暮光時間；MVP+ 只標示時間限制的來源界線，見 ★ 節 F-1。三個方向的設計稿仍畫著這個值，只作探索用〕</li></ul>
</div></section>
</main>
<footer class="end"><div class="wrap">CR-02 Art Direction Exploration・Moto Touring Copilot（NCHU AIoT 期末專題）・本頁不需要其他檔案即可開啟；圖片以內嵌方式提供。</div></footer>
<script>{PAGE_JS}</script></body></html>"""


if __name__ == "__main__":
    out = HERE / "index.html"
    out.write_text(build(), encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes; min contrast A/B/C:",
          ", ".join(f"{min_ratio(c):.2f}" for c in "ABC"))
