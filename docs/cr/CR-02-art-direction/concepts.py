"""CR-02 art direction: the three concepts as HTML/SVG, rendered from `scenarios.json`.

Every number and status comes from the view model that `extract_scenarios.py` wrote; the functions
here only lay the values out. Used by `build_comparison.py` (the standalone comparison page) and
by `poc-streamlit/app.py` (the feasibility proof).
"""
from __future__ import annotations

from html import escape as E

# ------------------------------------------------------------------ shared helpers

def mins(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


T0, T1 = mins("06:00"), mins("17:30")          # the axis of the day views


def x_of(hhmm: str, x0: float, x1: float, t0: int = T0, t1: int = T1) -> float:
    return x0 + (mins(hhmm) - t0) / (t1 - t0) * (x1 - x0)


RES_TEXT = {"PASS": "通過", "FAIL": "未通過", "UNKNOWN": "無法判定"}
RES_ICON = {"PASS": "✓", "FAIL": "×", "UNKNOWN": "?"}
STATUS_TEXT = {"FEASIBLE": "可行", "INFEASIBLE": "不可行"}

# Rule glyphs: 24x24 line icons (sun-dusk, fuel pump, rain cloud, road barrier, trace link).
GLYPH = {
    1: '<path d="M3 17h18M6 17a6 6 0 0 1 12 0M12 5v2M5.2 8.2l1.4 1.4M18.8 8.2l-1.4 1.4M2 13h2M20 13h2"/>',
    2: '<path d="M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M4 21h12M7 8h6M15 9l3 3v6a1.5 1.5 0 0 0 3 0V9l-2-2"/>',
    3: '<path d="M7 15a4 4 0 1 1 .9-7.9A5 5 0 0 1 17.5 8 3.5 3.5 0 0 1 17 15H7z"/><path d="M8 18l-1 2M12 18l-1 2M16 18l-1 2"/>',
    4: '<path d="M4 20h16M6 20l3-14h6l3 14M7.5 13h9M8.3 9.5h7.4"/>',
    5: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
}


A_HEX = {"PASS": "#5ED39B", "FAIL": "#FF7F70", "UNKNOWN": "#C7D1D4"}   # = --a-ok / --a-ng / --a-unk


def glyph(rule_id: int, size: int = 22, cls: str = "gl", color: str | None = None) -> str:
    col = f' color="{color}"' if color else ""
    return (f'<svg class="{cls}"{col} viewBox="0 0 24 24" width="{size}" height="{size}" aria-hidden="true" '
            f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round">{GLYPH[rule_id]}</svg>')


def all_rules(vm: dict) -> list[dict]:
    """Rules 1-4 of the shown candidate, plus rule 5 for a recommended plan (the output check)."""
    rules = list(vm["rules"])
    if vm.get("rule5"):
        rules.append({"id": 5, "name": "可追溯", "result": vm["rule5"]["result"],
                      "reason": "最終輸出的驗證。", "evidence": [], "guidance": None})
    return rules


def unknown_count(vm: dict, rule_index: int) -> int:
    return sum(1 for g in vm["grid"] if g["rules"][rule_index] == "UNKNOWN")


def fail_count(vm: dict, rule_index: int) -> int:
    return sum(1 for g in vm["grid"] if g["rules"][rule_index] == "FAIL")


def first_rule1_fail(vm: dict) -> dict | None:
    return next((g for g in vm["grid"] if g["rules"][0] == "FAIL"), None)


def route_line(vm: dict) -> str:
    return " → ".join(vm["stops"])


SIM_NOTE = "示範模式：畫面上的資料全部是合成的，結果只用來展示介面與程式的流程，不是真實行程的建議，也不是實驗結果。"


# ================================================================== concept A — 稜線 Ridgeline

def a_logo() -> str:
    return ('<svg class="a-logo" color="#ECF1F2" viewBox="0 0 48 48" width="44" height="44" aria-hidden="true">'
            '<path d="M4 4h34l6 6v34H4z" fill="none" stroke="currentColor" stroke-width="2"/>'
            '<path d="M9 34l9-14 6 8 5-7 10 13" fill="none" stroke="var(--a-signal)" stroke-width="3" '
            'stroke-linejoin="round"/>'
            '<path d="M9 40h30" stroke="currentColor" stroke-width="2" stroke-dasharray="4 3"/></svg>')


def a_contours(w: int = 1280, h: int = 120) -> str:
    paths = []
    for i in range(9):
        y = 30 + i * 11
        paths.append(f'<path d="M-20 {y+40}C{w*.18} {y-10} {w*.32} {y+46} {w*.5} {y+8}S{w*.82} {y-30} {w+20} {y+18}"/>')
    return (f'<svg class="a-contours" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true">'
            f'<g fill="none" stroke="currentColor" stroke-width="1">{"".join(paths)}</g></svg>')


def a_dial(vm: dict) -> str:
    """Departure Clock: a half dial from 06:00 to 17:30 with the 44 candidates as ticks."""
    import math
    cx, cy, r = 190, 182, 150

    def pt(hhmm, rad):
        a = math.pi * (1 - (mins(hhmm) - T0) / (T1 - T0))
        return cx + rad * math.cos(a), cy - rad * math.sin(a)

    out = [f'<svg class="a-dial" viewBox="0 0 380 205" role="img" aria-label="出發時鐘：06:00 到 17:30 的 '
           f'{vm["n_candidates"]} 個候選出發時間">']
    x0, y0 = pt("06:00", r)
    x1, y1 = pt("17:30", r)
    out.append(f'<path d="M{x0:.1f} {y0:.1f}A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}" class="a-dial-track"/>')
    for g in vm["grid"]:
        p, q = pt(g["dep"], r - 6), pt(g["dep"], r + 9)
        cls = "ok" if g["status"] == "FEASIBLE" else "ng"
        out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" class="a-tick {cls}"/>')
    for hh in ("06:00", "09:00", "12:00", "15:00"):
        p = pt(hh, r - 26)
        out.append(f'<text x="{p[0]:.1f}" y="{p[1]+4:.1f}" class="a-dial-h">{hh[:2]}</text>')
    for hh, cls, lab, rad, dy in ((vm["limit"], "lim", "期限", r - 40, 0), (vm["dusk"], "dusk", "暮光", r + 22, 16)):
        p, q = pt(hh, r - 18), pt(hh, r + 20)
        out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" class="a-mark {cls}"/>')
        t = pt(hh, rad)
        anchor = ' text-anchor="end"' if cls == "dusk" else ""
        out.append(f'<text x="{min(t[0], 376):.1f}" y="{t[1]+dy:.1f}" class="a-dial-m {cls}"{anchor}>{lab} {hh}</text>')
    if vm["status"] == "FEASIBLE":
        n = pt(vm["depart"], r - 30)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{n[0]:.1f}" y2="{n[1]:.1f}" class="a-needle"/>')
    else:
        n = pt(vm["rep_depart"], r - 30)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{n[0]:.1f}" y2="{n[1]:.1f}" class="a-needle ghost"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="7" class="a-hub"/></svg>')
    return "".join(out)


def a_daylight(vm: dict, W: int = 1160) -> str:
    """Daylight Window: the whole day on top, a 16:30-17:30 lens below. `W` is the drawing width
    (1160 for the 1280 px mockup, about 700 for Streamlit's centered layout)."""
    L, R = 40, W - 40
    zt0, zt1 = mins("16:30"), mins("17:30")
    zx = lambda h: x_of(h, L, R, zt0, zt1)  # noqa: E731
    o = [f'<svg class="a-day" viewBox="0 0 {W} 250" role="img" aria-label="日照窗：期限 {vm["limit"]}，'
         f'民用暮光 {vm["dusk"]}">',
         '<defs><linearGradient id="a-sky" x1="0" x2="1"><stop offset="0" stop-color="var(--a-day0)"/>'
         '<stop offset=".82" stop-color="var(--a-day1)"/><stop offset="1" stop-color="var(--a-dusk)"/>'
         '</linearGradient></defs>']
    xd = x_of(vm["dusk"], L, R)
    o.append(f'<rect x="{L}" y="34" width="{xd-L:.1f}" height="14" fill="url(#a-sky)" rx="2"/>')
    o.append(f'<rect x="{xd:.1f}" y="34" width="{R-xd:.1f}" height="14" class="a-night"/>')
    for g in vm["grid"]:
        x = x_of(g["dep"], L, R)
        o.append(f'<rect x="{x-1.5:.1f}" y="20" width="3" height="10" class="a-tick-r '
                 f'{"ok" if g["status"]=="FEASIBLE" else "ng"}"/>')
    for hh in ("06:00", "08:00", "10:00", "12:00", "14:00", "16:00"):
        x = x_of(hh, L, R)
        o.append(f'<text x="{x:.1f}" y="66" class="a-ax">{hh}</text>')
    lx0, lx1 = x_of("16:30", L, R), x_of("17:30", L, R)
    o.append(f'<rect x="{lx0:.1f}" y="14" width="{lx1-lx0:.1f}" height="40" class="a-lens"/>')
    o.append(f'<path d="M{lx0:.1f} 54L{L} 96M{lx1:.1f} 54L{R} 96" class="a-lens-l"/>')
    o.append(f'<rect x="{L}" y="96" width="{R-L}" height="120" class="a-zoom"/>')
    for hh in ("16:30", "16:45", "17:00", "17:15", "17:30"):
        x = zx(hh)
        o.append(f'<line x1="{x:.1f}" y1="96" x2="{x:.1f}" y2="216" class="a-grid"/>'
                 f'<text x="{x:.1f}" y="234" class="a-ax">{hh}</text>')
    xl, xk = zx(vm["limit"]), zx(vm["dusk"])
    o.append(f'<line x1="{xl:.1f}" y1="96" x2="{xl:.1f}" y2="216" class="a-mark lim"/>'
             f'<text x="{xl+6:.1f}" y="112" class="a-lab lim">時間限制 {vm["limit"]}</text>')
    o.append(f'<line x1="{xk:.1f}" y1="96" x2="{xk:.1f}" y2="216" class="a-mark dusk"/>'
             f'<text x="{xk+6:.1f}" y="112" class="a-lab dusk">民用暮光 {vm["dusk"]}</text>')
    if vm["status"] == "FEASIBLE":
        xa, xb = zx(vm["depart"]), zx(vm["safe"])
        o.append(f'<rect x="{xa:.1f}" y="140" width="{xb-xa:.1f}" height="18" class="a-ride"/>')
        o.append(f'<text x="{xa:.1f}" y="132" class="a-lab">出發 {vm["depart"]}</text>')
        o.append(f'<text x="{xb+4:.1f}" y="176" class="a-lab sm">典型 {vm["typ"]}・保守 {vm["safe"]}</text>')
        o.append(f'<path d="M{xb:.1f} 196H{xl:.1f}M{xb:.1f} 190v12M{xl:.1f} 190v12" class="a-brk"/>'
                 f'<text x="{(xb+xl)/2:.1f}" y="210" class="a-lab mid sig">餘裕 {vm["margin"]}</text>')
    else:
        xa, xb = zx(vm["rep_depart"]), zx(vm["rep_safe"])
        o.append(f'<rect x="{xa:.1f}" y="140" width="{xb-xa:.1f}" height="18" class="a-ride ng"/>')
        o.append(f'<text x="{xa:.1f}" y="132" class="a-lab ng">代表性失敗候選 {vm["rep_depart"]}（不是建議）</text>')
        f1 = first_rule1_fail(vm)
        if f1:
            xa2, xb2 = zx(f1["dep"]), zx(f1["safe"])
            o.append(f'<rect x="{xa2:.1f}" y="176" width="{xb2-xa2:.1f}" height="12" class="a-ride ng thin"/>'
                     f'<text x="{xb2+6:.1f}" y="186" class="a-lab sm ng">{f1["dep"]} 出發：保守抵達 {f1["safe"]}，規則 1 未通過</text>')
    o.append("</svg>")
    return "".join(o)


def a_lights(vm: dict) -> str:
    cells = []
    for r in all_rules(vm):
        res = r["result"]
        cells.append(f'<div class="a-light {res.lower()}"><div class="a-hex">{glyph(r["id"], 24, color=A_HEX[res])}</div>'
                     f'<div class="a-light-t"><span class="a-rn">規則 {r["id"]}・{res}</span>{E(r["name"])}</div>'
                     f'<div class="a-chip {res.lower()}">{RES_ICON[res]} {RES_TEXT[res]}</div></div>')
    return f'<div class="a-lights">{"".join(cells)}</div>'


def a_rule_details(vm: dict) -> str:
    items = []
    order = sorted(vm["rules"], key=lambda r: {"FAIL": 0, "UNKNOWN": 1, "PASS": 2}[r["result"]])
    for r in order:
        extra = ""
        if r["guidance"]:
            extra = (f'<div class="a-guide"><b>人工確認指引</b>{E(r["guidance"])}'
                     f'<span>自行確認不會把這條規則改為 PASS。</span></div>')
        ev = "".join(f'<code>{E(e)}</code>' for e in r["evidence"]) or '<code class="none">沒有可用的來源</code>'
        items.append(f'<li class="{r["result"].lower()}"><span class="a-li-h">{RES_ICON[r["result"]]} 規則 {r["id"]} '
                     f'{E(r["name"])}</span><span class="a-li-r">{E(r["reason"])}</span>'
                     f'<span class="a-li-e">{ev}</span>{extra}</li>')
    return f'<ul class="a-rules">{"".join(items)}</ul>'


def a_failbars(vm: dict) -> str:
    n = vm["n_candidates"]
    rows = []
    for i, r in enumerate(vm["rules"]):
        f, u = fail_count(vm, i), unknown_count(vm, i)
        rows.append(f'<div class="a-fb"><span>規則 {r["id"]} {E(r["name"])}</span><div class="a-fb-bar">'
                    f'<i class="f" style="width:{f/n*100:.1f}%"></i><i class="u" style="width:{u/n*100:.1f}%"></i></div>'
                    f'<b>{f} FAIL{f"・{u} UNKNOWN" if u else ""}</b></div>')
    return f'<div class="a-fbs"><div class="a-k">{n} 個候選的規則結果（最後一輪）</div>{"".join(rows)}</div>'


def a_route(vm: dict) -> str:
    stops = vm["stops"]
    if vm["fuel"]:
        f = vm["fuel"]
        nodes = [("起點", stops[0], f"出發 {vm['depart']}", f"{f[0]['pct']}%（{f[0]['l']} 公升）"),
                 ("途經", stops[1], "—", ""),
                 ("目的地・折返點", stops[2], f[1]["window"], f"{f[1]['pct']}%（{f[1]['l']} 公升）"),
                 ("終點", stops[0], f[2]["window"], f"{f[2]['pct']}%（{f[2]['l']} 公升）")]
    else:
        br = vm["breaks"][0]["min"] if vm["breaks"] else None
        nodes = [("起點", stops[0], f"出發油量 {vm['fuel_start']}%", ""),
                 ("途經", stops[1], f"休息 {br} 分鐘（重新規劃加入）" if br else "—", ""),
                 ("目的地・折返點", stops[2], "—", ""),
                 ("終點", stops[0], "—", f"剩餘 {vm['rules'][1]['reason'].split('剩餘油量 ')[1].split('，')[0]}")]
    cells = "".join(f'<li><i></i><small>{E(a)}</small><b>{E(b)}</b><span>{E(c)}</span><em>{E(d)}</em></li>'
                    for a, b, c, d in nodes)
    return (f'<ol class="a-route">{cells}</ol>'
            f'<div class="a-route-meta"><span><b>{vm["km"]}</b> 公里・{vm["trip_type"]}</span>'
            f'<span>{"、".join(E(x) for x in vm["roads"])}</span>'
            f'<span>去回程里程相差約 {vm["leg_diff_pct"]}%</span>'
            f'<span>沒有發現國道路段；這不是道路主管機關的驗證</span></div>')


def a_rider(p: dict, vm: dict) -> str:
    names = {"C1": "低曲率（直路與緩彎）", "C2": "中曲率（一般彎道）", "C3": "高曲率（連續彎道）"}
    mx = max(c["n_segments"] for c in p["categories"])
    bars = "".join(f'<div class="a-cat"><span>{names[c["category"]]}</span><div><i style="width:{c["n_segments"]/mx*100:.0f}%">'
                   f'</i></div><b>{c["n_segments"]} 段・{c["n_trips"]} 趟・{"足夠" if c["sufficient"] else "不足"}</b></div>'
                   for c in p["categories"])
    cov = vm["coverage_pct"]
    import math
    circ = 2 * math.pi * 34
    ring = (f'<svg viewBox="0 0 84 84" class="a-ring" role="img" aria-label="配速資料涵蓋比例 {cov}%">'
            f'<circle cx="42" cy="42" r="34" class="bg"/><circle cx="42" cy="42" r="34" class="fg" '
            f'stroke-dasharray="{circ*cov/100:.1f} {circ:.1f}" transform="rotate(-90 42 42)"/>'
            f'<text x="42" y="48" class="a-ring-t">{cov}%</text></svg>')
    return (f'<div class="a-rider"><div class="a-kpis"><div><b>{p["n_trips"]}</b><span>可用的行程數</span></div>'
            f'<div><b>{p["n_segments"]}</b><span>可用的路段數</span></div><div><b>{p["total_km"]:.1f}</b>'
            f'<span>累計公里</span></div></div>{bars}<div class="a-cov">{ring}<p>這條路線約有 {cov}% 的里程，'
            f'幾何和你的配速資料接近（不分方向）。不保證你實際走過同一條道路。</p></div></div>')


def a_trace(vm: dict) -> str:
    rules = all_rules(vm)[:4]
    ev = [e for e in vm["evidence"]]
    H = max(len(rules), len(ev)) * 38 + 8
    ry = {r["id"]: 22 + i * (H - 44) / max(1, len(rules) - 1) for i, r in enumerate(rules)}
    ey = {e["id"]: 21 + i * 38 for i, e in enumerate(ev)}
    o = [f'<svg class="a-trace" viewBox="0 0 440 {H}" role="img" aria-label="規則與來源證據的對應">']
    for r in rules:
        for e in r["evidence"]:
            if e in ey:
                o.append(f'<path d="M136 {ry[r["id"]]:.0f}C200 {ry[r["id"]]:.0f} 214 {ey[e]} 276 {ey[e]}" '
                         f'class="a-edge {r["result"].lower()}"/>')
    for r in rules:
        y = ry[r["id"]]
        o.append(f'<g class="a-node {r["result"].lower()}"><rect x="2" y="{y-15:.0f}" width="134" height="30" rx="2"/>'
                 f'<text x="10" y="{y+5:.0f}">{RES_ICON[r["result"]]} 規則 {r["id"]} {E(r["name"])}</text></g>')
        if not r["evidence"]:
            o.append(f'<text x="146" y="{y+5:.0f}" class="a-none">沒有可用的來源</text>')
    for e in ev:
        y = ey[e["id"]]
        o.append(f'<g class="a-ev"><rect x="276" y="{y-16}" width="162" height="32" rx="2"/>'
                 f'<text x="284" y="{y-2}">{E(e["id"])}</text><text x="284" y="{y+11}" class="t">模擬・{E(e["type"])}</text></g>')
    o.append("</svg>")
    return "".join(o)


def a_rounds(vm: dict) -> str:
    li = "".join(f'<li class="{x["best"].lower()}"><b>第 {x["round"]} 輪</b><span>{E(x["change"])}</span>'
                 f'<em>{x["evaluated"]} 個候選・{RES_ICON["PASS" if x["best"]=="FEASIBLE" else "FAIL"]} '
                 f'{x["best"]} {STATUS_TEXT[x["best"]]}</em></li>' for x in vm["rounds"])
    return f'<ol class="a-rounds">{li}</ol>'


def concept_a(vm: dict, profile: dict) -> str:
    feas = vm["status"] == "FEASIBLE"
    if feas:
        hero = (f'<div class="a-eyebrow">02 / DEPARTURE CLOCK・最晚的可行出發時間</div>'
                f'<div class="a-big">{vm["depart"]}</div>'
                f'<div class="a-verdict">保守抵達 {vm["safe"]}，在時間限制 {vm["limit"]} 之前，餘裕 {vm["margin"]}。</div>'
                f'<div class="a-metrics"><div><span>典型抵達</span><b>{vm["typ"]}</b></div>'
                f'<div><span>保守抵達</span><b>{vm["safe"]}</b></div><div><span>時間餘裕</span><b>{vm["margin"]}</b></div>'
                f'<div><span>時間限制</span><b>{vm["limit"]}</b></div></div>')
    else:
        hero = (f'<div class="a-eyebrow">02 / DEPARTURE CLOCK・沒有可行的出發時間</div>'
                f'<div class="a-big ng thin">––:––</div><div class="a-verdict">{E(vm["summary"])}</div>'
                f'<div class="a-rep"><span>代表性失敗候選</span><b>{vm["rep_depart"]} 出發</b>'
                f'<em>這不是有效的建議</em></div>'
                f'<div class="a-alt"><b>替代方案</b>{E(vm["alternatives"][0])}<span>替代方案未經驗證，不會自動執行。</span></div>')
    status = (f'<div class="a-status {"ok" if feas else "ng"}"><span>{RES_ICON["PASS" if feas else "FAIL"]}</span>'
              f'{vm["status"]} {STATUS_TEXT[vm["status"]]}</div>')
    inputs = (f'<dl class="a-in"><dt>日期</dt><dd>{vm["date"]}</dd><dt>最早可出發</dt><dd>{vm["earliest"]}</dd>'
              f'<dt>最晚回到出發點</dt><dd>{vm["deadline"]}</dd><dt>出發油量</dt><dd>{vm["fuel_start"]}%</dd>'
              f'<dt>行程型態</dt><dd>{vm["trip_type"]}</dd><dt>路線</dt><dd>{E(route_line(vm))}</dd></dl>')
    return f'''<section class="frame c-a" data-concept="A" data-scn="{vm["id"]}">
<header class="a-mast">{a_contours()}<div class="a-brand">{a_logo()}<div><div class="a-word">MOTO TOURING COPILOT</div>
<div class="a-sub">重機旅遊規劃顧問・RIDGELINE</div></div></div>
<div class="a-mast-r"><span class="a-pill sim">模擬・示範資料全部合成</span><span class="a-pill">資料快照 {vm["snapshot_at"]}</span></div></header>
<div class="a-body">
<aside class="a-side"><div class="a-eyebrow">01 / MISSION INPUT</div><h3>採用的條件</h3>{inputs}
<p class="a-note">實作時沿用原生的 Trip Planner 表單；這裡只示意採用後的條件。</p>
<div class="a-eyebrow" style="margin-top:22px">04 / RIDER INTELLIGENCE・{E(profile["pace_version"])}</div>{a_rider(profile, vm)}</aside>
<main class="a-main">
<section class="a-hero">{status}<div class="a-hero-g"><div>{hero}</div><div class="a-dialbox">{a_dial(vm)}
<div class="a-dial-cap">{vm["n_candidates"]} 個候選・每 {vm["step_min"]} 分鐘一個・{"全部可行" if all(g["status"]=="FEASIBLE" for g in vm["grid"]) else "全部不可行"}</div></div></div></section>
<section class="a-panel"><div class="a-eyebrow">03 / DAYLIGHT WINDOW・日照與期限</div>{a_daylight(vm)}
<p class="a-foot">民用暮光 {vm["dusk"]} 是示範用的合成資料（EV-DUSK），目前的畫面沒有顯示這個值。規則 1 同時比對期限與民用暮光。</p></section>
<div class="a-two"><section class="a-panel"><div class="a-eyebrow">05 / MISSION VALIDATION・{"推薦的候選（" + vm["depart"] + " 出發）" if feas else "代表性失敗候選（" + vm["rep_depart"] + " 出發）"}</div>
{a_lights(vm)}{"" if feas else a_failbars(vm)}{a_rule_details(vm)}</section>
<section class="a-panel"><div class="a-eyebrow">06 / ROUTE BRIEF・示意，不是地圖</div>{a_route(vm)}
<div class="a-eyebrow" style="margin-top:22px">07 / EVIDENCE & TRACEABILITY</div>{a_trace(vm)}
<div class="a-eyebrow" style="margin-top:18px">08 / REPLANNING・只調整休息與加油安排</div>{a_rounds(vm)}</section></div>
</main></div><footer class="a-footer">{SIM_NOTE}</footer></section>'''


# ================================================================== concept B — 山徑誌 Field Journal

def b_seal() -> str:
    return ('<svg class="b-seal" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29" fill="none" '
            'stroke="currentColor" stroke-width="2.2"/><circle cx="32" cy="32" r="24" fill="none" stroke="currentColor" '
            'stroke-width=".8"/><path d="M14 40l10-13 6 7 6-9 14 15" fill="none" stroke="currentColor" stroke-width="2.4" '
            'stroke-linejoin="round"/><text x="32" y="22" text-anchor="middle" font-size="7.5" fill="currentColor" '
            'font-family="Georgia,serif" letter-spacing="1.5">M·T·C</text></svg>')


def b_stamp(r: dict) -> str:
    res = r["result"]
    return (f'<figure class="b-stamp {res.lower()}"><div class="b-stamp-c">{glyph(r["id"], 26)}'
            f'<b>{RES_TEXT[res]}</b><small>{res}</small></div><figcaption>規則 {r["id"]}<br>{E(r["name"])}</figcaption></figure>')


def b_almanac(vm: dict) -> str:
    W, L, R = 900, 20, 880
    o = [f'<svg class="b-alm" viewBox="0 0 {W} 150" role="img" aria-label="一日的出發候選與期限">']
    xs = x_of("06:00", L, R)
    xd = x_of(vm["dusk"], L, R)
    o.append(f'<path d="M{xs:.0f} 96 Q{(xs+xd)/2:.0f} -8 {xd:.0f} 96" class="b-arc"/>')
    o.append(f'<line x1="{L}" y1="96" x2="{R}" y2="96" class="b-base"/>')
    for g in vm["grid"]:
        x = x_of(g["dep"], L, R)
        o.append(f'<line x1="{x:.1f}" y1="100" x2="{x:.1f}" y2="{110 if g["dep"].endswith(":00") else 106}" '
                 f'class="b-t {"ok" if g["status"]=="FEASIBLE" else "ng"}"/>')
    for hh in ("06:00", "09:00", "12:00", "15:00"):
        o.append(f'<text x="{x_of(hh, L, R):.0f}" y="128" class="b-ax">{hh}</text>')
    xl = x_of(vm["limit"], L, R)
    o.append(f'<line x1="{xl:.1f}" y1="60" x2="{xl:.1f}" y2="112" class="b-lim"/>'
             f'<text x="{xl-6:.1f}" y="56" class="b-lab end">期限 {vm["limit"]}</text>')
    o.append(f'<circle cx="{xd:.1f}" cy="96" r="5" class="b-dusk"/><text x="{xd+4:.1f}" y="146" class="b-lab end">暮光 {vm["dusk"]}</text>')
    pick = vm["depart"] if vm["status"] == "FEASIBLE" else vm["rep_depart"]
    xp = x_of(pick, L, R)
    o.append(f'<path d="M{xp:.1f} 70v26" class="b-pick {"ok" if vm["status"]=="FEASIBLE" else "ng"}"/>'
             f'<circle cx="{xp:.1f}" cy="66" r="4" class="b-pick-d {"ok" if vm["status"]=="FEASIBLE" else "ng"}"/>'
             f'<text x="{xp-8:.1f}" y="22" class="b-lab end">{"建議出發 " + pick if vm["status"]=="FEASIBLE" else "代表性失敗候選 " + pick}</text>')
    o.append("</svg>")
    return "".join(o)


def b_itinerary(vm: dict) -> str:
    rows = []
    s = vm["stops"]
    if vm["fuel"]:
        f = vm["fuel"]
        data = [(s[0], "起點", vm["depart"], f"{f[0]['pct']}%・{f[0]['l']} 公升"),
                (s[1], "途經", "", ""), (s[2], "折返點", f[1]["window"].split("–")[0], f"{f[1]['pct']}%・{f[1]['l']} 公升"),
                (s[0], "終點", f[2]["window"].split("–")[0], f"{f[2]['pct']}%・{f[2]['l']} 公升")]
    else:
        br = vm["breaks"][0]["min"] if vm["breaks"] else None
        data = [(s[0], "起點", "", f"出發油量 {vm['fuel_start']}%"), (s[1], "途經", "", f"休息 {br} 分鐘" if br else ""),
                (s[2], "折返點", "", ""), (s[0], "終點", "", "剩餘油量低於安全保留油量")]
    for name, role, t, note in data:
        rows.append(f'<li><span class="b-role">{role}</span><span class="b-name">{E(name)}</span><span class="b-lead"></span>'
                    f'<span class="b-time">{t or "—"}</span><span class="b-note">{E(note)}</span></li>')
    return f'<ol class="b-iti">{"".join(rows)}</ol>'


def concept_b(vm: dict, profile: dict) -> str:
    feas = vm["status"] == "FEASIBLE"
    rules = all_rules(vm)
    ev_index = {e["id"]: i + 1 for i, e in enumerate(vm["evidence"])}
    sup = lambda ids: (f'<sup>{",".join(str(ev_index[i]) for i in ids if i in ev_index)}</sup>'  # noqa: E731
                       if any(i in ev_index for i in ids) else "")
    notes = "".join(f'<li><b>{ev_index[e["id"]]}</b> {E(e["id"])}　{E(e["source"])}　<i>模擬・{E(e["type"])}・{E(e["version"])}</i></li>'
                    for e in vm["evidence"])
    reasons = "".join(f'<p class="b-reason {r["result"].lower()}"><b>規則 {r["id"]}・{E(r["name"])}</b>　{E(r["reason"])}{sup(r["evidence"])}'
                      + (f'<span class="b-guide">人工確認：{E(r["guidance"])}自行確認不會把這條規則改為 PASS。</span>' if r["guidance"] else "")
                      + '</p>' for r in vm["rules"])
    if feas:
        lead = (f'<div class="b-kicker">最晚的可行出發時間</div><div class="b-time-big">{vm["depart"]}</div>'
                f'<p class="b-dek">典型抵達 {vm["typ"]}，保守抵達 {vm["safe"]}；時間限制 {vm["limit"]}，餘裕 {vm["margin"]}。</p>')
    else:
        lead = (f'<div class="b-kicker">沒有可行的出發時間</div><div class="b-time-big ng">––:––</div>'
                f'<p class="b-dek">{E(vm["summary"])}</p><p class="b-rep">代表性失敗候選：{vm["rep_depart"]} 出發。<b>這不是有效的建議。</b></p>'
                f'<p class="b-alt"><b>替代方案</b>　{E(vm["alternatives"][0])}<br><i>替代方案未經驗證，不會自動執行。</i></p>')
    cats = "".join(f'<span>{n}<b>{c["n_segments"]}</b></span>' for n, c in zip(("低曲率", "中曲率", "高曲率"), profile["categories"]))
    return f'''<section class="frame c-b" data-concept="B" data-scn="{vm["id"]}">
<header class="b-mast"><div class="b-mast-l">{b_seal()}<div><div class="b-title">山徑誌</div><div class="b-en">Moto Touring Copilot · Field Journal</div></div></div>
<div class="b-mast-r"><div>{vm["date"]}・{vm["trip_type"]}・{vm["km"]} 公里</div><div class="b-simtag">模擬　示範資料全部合成</div></div></header>
<div class="b-rule2"></div>
<div class="b-grid"><div class="b-rail"><span>FIELD JOURNAL・{vm["id"]}・{vm["date"]}</span></div>
<div class="b-col">
<div class="b-lead-row"><div>{lead}</div><div class="b-status {"ok" if feas else "ng"}"><div>{vm["status"]}</div><b>{STATUS_TEXT[vm["status"]]}</b><small>{vm["n_candidates"]} 個候選・每 {vm["step_min"]} 分鐘</small></div></div>
<h4 class="b-h">§01　一日的時刻</h4>{b_almanac(vm)}
<p class="b-small">暮光 {vm["dusk"]} 取自示範的合成資料（EV-DUSK），目前的畫面沒有顯示。刻度是 {vm["n_candidates"]} 個候選出發時間。</p>
<h4 class="b-h">§02　檢核印記</h4><div class="b-stamps">{"".join(b_stamp(r) for r in rules)}</div>{reasons}
<h4 class="b-h">§03　路程</h4><p class="b-route">{E(route_line(vm))}<br><small>{"、".join(E(x) for x in vm["roads"])}・去回程里程相差約 {vm["leg_diff_pct"]}%・沒有發現國道路段；這不是道路主管機關的驗證</small></p>{b_itinerary(vm)}
<h4 class="b-h">§04　騎士手記</h4><div class="b-rider"><p>配速取自 <b>{profile["n_trips"]}</b> 趟、<b>{profile["n_segments"]}</b> 個路段、<b>{profile["total_km"]:.1f}</b> 公里。這條路線約有 <b>{vm["coverage_pct"]}%</b> 的里程，幾何和你的配速資料接近；不保證你實際走過同一條道路。</p><div class="b-cats">{cats}</div></div>
<ol class="b-notes">{notes}</ol>
</div></div><footer class="b-foot">{SIM_NOTE}</footer></section>'''


# ================================================================== concept C — 管制塔 Ops Board

def c_flap(text: str, cls: str = "") -> str:
    return f'<div class="c-flap {cls}">' + "".join(f'<span>{E(ch)}</span>' for ch in text) + "</div>"


def c_matrix(vm: dict) -> str:
    n = len(vm["grid"])
    cw, ch, L = 17, 22, 120
    W = L + n * cw + 8
    o = [f'<svg class="c-mx" viewBox="0 0 {W} {4*ch+44}" role="img" aria-label="規則與候選出發時間的矩陣">']
    for i, r in enumerate(vm["rules"]):
        y = 8 + i * ch
        o.append(f'<text x="0" y="{y+15}" class="c-mx-l">規則 {r["id"]} {E(r["name"])}</text>')
        for j, g in enumerate(vm["grid"]):
            res = g["rules"][i]
            o.append(f'<rect x="{L+j*cw}" y="{y}" width="{cw-2}" height="{ch-3}" class="c-cell {res.lower()}">'
                     f'<title>{g["dep"]} 規則 {r["id"]} {res}</title></rect>')
    pick = vm["depart"] if vm["status"] == "FEASIBLE" else vm["rep_depart"]
    for j, g in enumerate(vm["grid"]):
        if g["dep"] == pick:
            o.append(f'<rect x="{L+j*cw-2}" y="4" width="{cw+2}" height="{4*ch+4}" class="c-pick"/>')
        if g["dep"].endswith(":00") and int(g["dep"][:2]) % 2 == 0:
            o.append(f'<text x="{L+j*cw}" y="{4*ch+30}" class="c-mx-x">{g["dep"]}</text>')
    o.append("</svg>")
    return "".join(o)


def c_board(vm: dict) -> str:
    rows = vm["grid"][-6:]
    pick = vm["depart"] if vm["status"] == "FEASIBLE" else vm["rep_depart"]
    tr = "".join(f'<tr class="{"pick " if g["dep"]==pick else ""}{g["status"].lower()}"><td>{g["dep"]}</td><td>{g["safe"]}</td>'
                 f'<td>{E(g["margin"])}</td><td>{"".join(f"<i class={x.lower()}>{RES_ICON[x]}</i>" for x in g["rules"])}</td>'
                 f'<td>{g["status"]}</td></tr>' for g in rows)
    return (f'<table class="c-tab"><thead><tr><th>出發</th><th>保守抵達</th><th>餘裕</th><th>規則 1–4</th><th>狀態</th></tr></thead>'
            f'<tbody>{tr}</tbody></table><div class="c-cap">最後 6 個候選（共 {vm["n_candidates"]} 個）・全部候選在「全部候選」表格</div>')


def concept_c(vm: dict, profile: dict) -> str:
    feas = vm["status"] == "FEASIBLE"
    n = vm["n_candidates"]
    n_ok = sum(1 for g in vm["grid"] if g["status"] == "FEASIBLE")
    flap = c_flap(vm["depart"]) if feas else c_flap("--:--", "ng")
    kp = [("候選", f"{n}"), ("可行", f"{n_ok}/{n}"), ("重新規劃", f"{len(vm['rounds'])-1} 次"),
          ("涵蓋", f"{vm['coverage_pct']}%"), ("配速行程", f"{profile['n_trips']} 趟"), ("里程", f"{vm['km']} km")]
    kpis = "".join(f'<div><span>{a}</span><b>{b}</b></div>' for a, b in kp)
    rules = "".join(f'<li class="{r["result"].lower()}"><span class="c-ic">{glyph(r["id"], 18)}</span><b>規則 {r["id"]} {E(r["name"])}</b>'
                    f'<em>{RES_ICON[r["result"]]} {r["result"]}</em><p>{E(r["reason"])}</p>'
                    + (f'<p class="c-guide">人工確認：{E(r["guidance"])}自行確認不會把這條規則改為 PASS。</p>' if r["guidance"] else "")
                    + f'<code>{" ".join(E(e) for e in r["evidence"]) or "沒有可用的來源"}</code></li>' for r in all_rules(vm))
    ev = "".join(f'<tr><td>{E(e["id"])}</td><td>{E(e["source"])}<br><span class="c-evt">模擬・{E(e["type"])}・{E(e["version"])}</span></td></tr>'
                 for e in vm["evidence"])
    rounds = "".join(f'<tr><td>{x["round"]}</td><td>{E(x["change"])}</td><td>{x["evaluated"]}</td><td class="{x["best"].lower()}">{x["best"]}</td></tr>'
                     for x in vm["rounds"])
    if feas:
        times = (f'<div class="c-times"><div><span>典型抵達</span><b>{vm["typ"]}</b></div><div><span>保守抵達</span><b>{vm["safe"]}</b></div>'
                 f'<div><span>時間限制</span><b>{vm["limit"]}</b></div><div><span>餘裕</span><b class="sig">{vm["margin"]}</b></div></div>')
        sub = "最晚的可行出發時間"
    else:
        times = (f'<div class="c-times"><div><span>代表性失敗候選</span><b>{vm["rep_depart"]}</b></div><div><span>保守抵達</span><b>{vm["rep_safe"]}</b></div>'
                 f'<div><span>時間限制</span><b>{vm["limit"]}</b></div><div><span>狀態</span><b class="ng">不是建議</b></div></div>'
                 f'<p class="c-sum">{E(vm["summary"])}</p><p class="c-alt">替代方案：{E(vm["alternatives"][0])}<i>替代方案未經驗證，不會自動執行。</i></p>')
        sub = "沒有可行的出發時間"
    return f'''<section class="frame c-c" data-concept="C" data-scn="{vm["id"]}">
<header class="c-top"><div class="c-brand"><svg viewBox="0 0 32 32" aria-hidden="true"><rect x="1" y="1" width="30" height="30" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="22" r="3" fill="currentColor"/><circle cx="23" cy="10" r="3" fill="currentColor"/><path d="M9 22L16 16 23 10" stroke="currentColor" stroke-width="2" stroke-dasharray="3 2"/></svg>
<b>MTC</b><span>OPS BOARD・重機旅遊規劃顧問</span></div>
<div class="c-band {"ok" if feas else "ng"}">{RES_ICON["PASS" if feas else "FAIL"]} {vm["status"]} {STATUS_TEXT[vm["status"]]}</div>
<div class="c-meta"><span>SIM</span>示範資料全部合成・快照 {vm["snapshot_at"]}</div></header>
<div class="c-kpis">{kpis}</div>
<div class="c-g">
<section class="c-p c-dep"><h5>DEPARTURE・{sub}</h5>{flap}{times}</section>
<section class="c-p c-mxp"><h5>VALIDATION MATRIX・{n} 個候選 × 規則 1–4（最後一輪）</h5>{c_matrix(vm)}
<div class="c-legend"><span class="pass">✓ PASS 通過</span><span class="fail">× FAIL 未通過</span><span class="unknown">? UNKNOWN 無法判定</span><span class="pk">框線＝{"推薦" if feas else "代表性失敗"}候選</span></div></section>
<section class="c-p c-brd"><h5>DEPARTURES BOARD</h5>{c_board(vm)}</section>
<section class="c-p c-rl"><h5>RULES・{"推薦的候選" if feas else "代表性失敗候選"}</h5><ol class="c-rules">{rules}</ol></section>
<section class="c-p c-ev"><h5>EVIDENCE・來源證據</h5><table class="c-tab sm"><tbody>{ev}</tbody></table>
<h5 style="margin-top:14px">REPLANNING・重新規劃紀錄</h5><table class="c-tab sm"><thead><tr><th>輪</th><th>變更</th><th>候選</th><th>最佳</th></tr></thead><tbody>{rounds}</tbody></table>
<p class="c-cap">{E(route_line(vm))}・{"、".join(E(x) for x in vm["roads"])}・{vm["trip_type"]}</p></section>
</div><footer class="c-foot">{SIM_NOTE}</footer></section>'''


CONCEPTS = {"A": concept_a, "B": concept_b, "C": concept_c}
