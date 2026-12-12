"""CR-02 MVP+ (Ridgeline): prototype of the proposed presentation module `app/mtc_app/visual.py`.

PoC only; not product code. Every function takes the PlanResult dict exactly as `render_plan_result`
receives it and returns an HTML string for `st.html`. Rules this prototype keeps (the proposed D5 and
D6 limits):

- Values come only from fields of the PlanResult, formatted with the product's own functions
  (`fmt_time`, `margin_text`) and labelled with the product's own texts (`T.RULE_NAMES`,
  `T.STATUS_LABELS`). Nothing is computed that the backend does not already state; the drawing only
  places values on a time axis (positions use the exact seconds, labels use the product's minutes).
- Drawings are SVG data-URI images (st.html removes inline <svg>); no JavaScript, no external
  resource, no user free text, and the CSS selects only this module's own `rg-` classes.
- Every data label and mark inside a drawing carries `data-src` (the result field) so that
  `check_ridgeline.py` can recompute it; each image's `alt` is built from the same values.
- The civil dusk time is not in the PlanResult or its Evidence (EV-DUSK has source and version only),
  so it is never drawn; the time limit is drawn with the field that states which bound it is.
"""
from __future__ import annotations

import base64
import math
from datetime import datetime, timedelta
from html import escape as E

from moto_copilot.plan import fmt_time
from mtc_app import texts as T
from mtc_app.results import last_round, margin_text, recommended

# ------------------------------------------------------------------ tokens (CR-02 §5, concept A)
C = {"bg": "#0D1417", "panel": "#141E22", "panel2": "#18252A", "line": "#2B3B41", "text": "#ECF1F2",
     "muted": "#B2C1C5", "signal": "#FFB547", "ok": "#5ED39B", "ng": "#FF8577", "unk": "#C7D1D4",
     "warn": "#FFC96B", "day0": "#2F5B66", "day1": "#C98A3C", "contour": "#22343A"}
NUM = "Bahnschrift, 'DIN Alternate', 'Arial Narrow', sans-serif"
CJK = "'Microsoft JhengHei UI', 'Microsoft JhengHei', 'PingFang TC', 'Noto Sans TC', sans-serif"
W = 704                                   # the content width of layout="centered"
RES_ICON = {"PASS": "✓", "FAIL": "✕", "UNKNOWN": "?"}
STATUS_CLS = {"FEASIBLE": "ok", "CONDITIONAL": "warn", "INFEASIBLE": "ng", "PASS": "ok", "FAIL": "ng",
              "UNKNOWN": "unk"}

STYLE = f"""<style>
.rg{{font-family:{CJK};color:{C['text']};line-height:1.5}}
.rg img{{display:block;max-width:100%;height:auto}}
.rg img.rg-clock{{width:100%;max-width:380px;margin:0 auto}}
.rg-k{{font:600 12px/1.4 {NUM};letter-spacing:.12em;color:{C['muted']};margin:0 0 8px}}
.rg-k b{{color:{C['text']};letter-spacing:0;font-family:{CJK}}}
.rg-panel{{background:{C['panel']};border:1px solid {C['line']};padding:14px 16px 12px;
  clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,0 100%)}}
.rg-panel+.rg-panel{{margin-top:12px}}
.rg-cap{{font-size:13px;color:{C['muted']};margin:8px 0 0}}
.rg-band{{position:relative;height:64px;border-bottom:1px solid {C['line']};overflow:hidden}}
.rg-band .rg-topo{{position:absolute;inset:0;width:100%;height:100%}}
.rg-band .rg-logo{{position:absolute;left:0;top:10px;width:44px;height:44px}}
.rg-mark img{{width:56px;height:56px}}
.rg-stripbox{{height:46px;overflow:hidden;margin:-4px 0 4px}}
.rg-stripbox img.rg-strip{{width:100%;max-width:none;height:46px;object-fit:cover;object-position:left center}}
.rg-idle img.rg-idleart{{width:100%;max-width:560px;margin:8px auto 0}}
.rg img.rg-day{{width:100%}}
.rg-lights{{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:8px}}
.rg-light{{background:{C['panel2']};border:1px solid {C['line']};padding:10px 8px;text-align:center}}
.rg-light.ng{{border-color:{C['ng']}}}.rg-light.unk{{border-style:dashed}}
.rg-light img{{margin:0 auto 6px;width:40px;height:40px}}
.rg-light .n{{font:600 12px/1.3 {NUM};letter-spacing:.08em;color:{C['muted']}}}
.rg-light .t{{font-size:15px;font-weight:700}}
.rg-light .s{{font-size:13px;font-weight:700;margin-top:4px}}
.rg-light.ok .s{{color:{C['ok']}}}.rg-light.ng .s{{color:{C['ng']}}}.rg-light.unk .s{{color:{C['unk']}}}
.rg-mx{{display:grid;grid-template-columns:112px minmax(0,1fr) 132px;gap:4px 10px;align-items:center}}
.rg-mx .r{{font-size:13px;font-weight:700;white-space:nowrap}}
.rg-mx .cells{{display:grid;gap:2px;height:18px;align-items:end}}
.rg-mx .c{{height:100%}}
.rg-mx .c.ok{{height:45%;background:{C['ok']}}}
.rg-mx .c.ng{{background:{C['ng']}}}
.rg-mx .c.unk{{background:repeating-linear-gradient(135deg,{C['unk']} 0 2px,transparent 2px 5px);
  outline:1px solid {C['unk']};outline-offset:-1px}}
.rg-mx .c.sel{{box-shadow:0 0 0 2px {C['signal']}}}
.rg-mx .tot{{font:700 13px/1.2 {NUM};text-align:right;white-space:nowrap}}
.rg-mx .axis{{display:grid;gap:2px;font:12px/1 {NUM};color:{C['muted']}}}
.rg-legend{{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:{C['muted']};margin-top:10px}}
.rg-legend i{{display:inline-block;width:12px;height:12px;margin-right:5px;vertical-align:-1px}}
.rg-legend i.ok{{background:{C['ok']};height:6px;vertical-align:1px}}.rg-legend i.ng{{background:{C['ng']}}}
.rg-legend i.unk{{background:repeating-linear-gradient(135deg,{C['unk']} 0 2px,transparent 2px 5px);outline:1px solid {C['unk']}}}
.rg-legend i.sel{{box-shadow:0 0 0 2px {C['signal']};background:transparent}}
</style>"""

SVG_CSS = (f"text{{font-family:{CJK};fill:{C['text']}}}.ax{{font:12px {NUM};fill:{C['muted']}}}"
           f".lab{{font-size:13px}}.sig{{fill:{C['signal']};font-weight:700}}.ngt{{fill:{C['ng']}}}"
           f".mut{{fill:{C['muted']}}}")


# ------------------------------------------------------------------ helpers
def _dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _floor(t: datetime, step: int) -> datetime:
    m = (t.hour * 60 + t.minute) // step * step
    return t.replace(hour=m // 60, minute=m % 60, second=0, microsecond=0)


def _ceil(t: datetime, step: int) -> datetime:
    f = _floor(t, step)
    return f if f == t else f + timedelta(minutes=step)


def _img(body: str, w: int, h: int, alt: str, cls: str, axis: tuple | None = None) -> str:
    ax = "" if axis is None else (f' data-axis="{axis[0].isoformat()},{axis[1].isoformat()},'
                                  f'{axis[2]:.2f},{axis[3]:.2f}"')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{ax}>'
           f'<style>{SVG_CSS}</style>{body}</svg>')
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{cls}" alt="{E(alt)}" src="data:image/svg+xml;base64,{data}">'


def _txt(x, y, text, cls="lab", src="", anchor="start") -> str:
    s = f' data-src="{src}"' if src else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{s}>{E(text)}</text>'


def shown_candidate(result: dict):
    """The candidate the result area talks about: the recommended one, else the representative."""
    if result["recommended_plan_id"] is not None:
        return recommended(result), "recommended"
    rep = (result.get("infeasibility_report") or {}).get("representative")
    if rep is None:
        return None, None
    return next(c for c in result["candidates"] if c["plan_id"] == rep["plan_id"]), "representative"


def limit_source(result: dict, cand: dict) -> str:
    """What the two fields say about `time_limit` (SPEC-VAL R1-2: min(civil dusk, latest arrival)).
    The dusk time itself is not in the result, so:
    - earlier than the latest arrival: only the civil dusk bound can make it earlier ("dusk");
    - equal: the latest arrival is reached, but the dusk may be the same time; no single source is
      claimed ("equal");
    - later, or a field missing: outside R1-2; the limit is shown with no source ("plain")."""
    latest = result["adopted_conditions"].get("latest_arrival")
    if not latest or not cand.get("time_limit"):
        return "plain"
    lim, latest = _dt(cand["time_limit"]), _dt(latest)
    return "dusk" if lim < latest else "equal" if lim == latest else "plain"


LIMIT_TEXT = {"equal": "時間限制 {t}（等於最晚抵達時間）",
              "dusk": "時間限制 {t}（早於最晚抵達時間：民用暮光終，EV-DUSK）",
              "plain": "時間限制 {t}"}


def day_axis(result: dict, cand: dict) -> tuple[datetime, datetime]:
    """The whole-day axis: from the first candidate's hour to the half hour after the latest of the
    last candidate, the time limit and the latest arrival."""
    rows = last_round(result)
    first = min(_dt(c["departure_time"]) for c in rows)
    ends = [_dt(c["departure_time"]) for c in rows]
    if result["adopted_conditions"].get("latest_arrival"):
        ends.append(_dt(result["adopted_conditions"]["latest_arrival"]))
    if cand is not None and cand.get("time_limit"):
        ends.append(_dt(cand["time_limit"]))
    return _floor(first, 60), _ceil(max(ends) + timedelta(minutes=1), 30)


def clock_facts(result: dict) -> dict:
    rows = sorted(last_round(result), key=lambda c: c["departure_time"])
    cand, role = shown_candidate(result)
    counts = {}
    for c in rows:
        counts[c["plan_status"]] = counts.get(c["plan_status"], 0) + 1
    return {"rows": rows, "cand": cand, "role": role, "first": fmt_time(rows[0]["departure_time"]),
            "last": fmt_time(rows[-1]["departure_time"]), "n": len(rows),
            "step": result["evaluation"]["step_min"], "counts": counts,
            "limit": None if cand is None or not cand.get("time_limit") else fmt_time(cand["time_limit"])}


# ------------------------------------------------------------------ Brand Header / Topographic Identity
def brand_band() -> str:
    """Decorative band above the native title (the title text stays native: no duplicate words)."""
    lines = "".join(f'<path d="M-20 {28+i*9}C140 {6+i*9} 260 {52+i*9} 380 {20+i*9}S600 {-6+i*9} 740 {26+i*9}"/>'
                    for i in range(6))
    topo = _img(f'<g fill="none" stroke="{C["contour"]}" stroke-width="1.2">{lines}</g>', W, 64, "", "rg-topo")
    logo = _img(f'<path d="M3 3h32l6 6v32H3z" fill="none" stroke="{C["text"]}" stroke-width="2"/>'
                f'<path d="M8 31l8-13 6 8 5-7 9 12" fill="none" stroke="{C["signal"]}" stroke-width="3" '
                f'stroke-linejoin="round"/><path d="M8 37h28" stroke="{C["text"]}" stroke-width="2" '
                f'stroke-dasharray="4 3"/>', 44, 44, "", "rg-logo")
    return f'<div class="rg rg-band" aria-hidden="true">{topo}{logo}</div>'


# Wide layout (D13): the same identity, spread over a wider page. All decorative, no text.
def _logo(size: int, cls: str) -> str:
    return _img(f'<path d="M3 3h32l6 6v32H3z" fill="none" stroke="{C["text"]}" stroke-width="2"/>'
                f'<path d="M8 31l8-13 6 8 5-7 9 12" fill="none" stroke="{C["signal"]}" stroke-width="3" '
                f'stroke-linejoin="round"/><path d="M8 37h28" stroke="{C["text"]}" stroke-width="2" '
                f'stroke-dasharray="4 3"/>', 44, 44, "", cls).replace('width="44" height="44"',
                                                                      f'width="{size}" height="{size}"', 1)


def brand_logo() -> str:
    """The logo beside the native title in the wide header row."""
    return f'<div class="rg rg-mark" aria-hidden="true">{_logo(56, "rg-logo")}</div>'


def brand_strip() -> str:
    """Full-width contour strip under the wide header row (a divider; the ridge line in signal colour)."""
    w, h = 1600, 46
    lines = "".join(f'<path d="M-20 {14+i*7}C300 {-2+i*7} 520 {34+i*7} 820 {12+i*7}S1300 {-4+i*7} 1620 {18+i*7}"/>'
                    for i in range(5))
    ridge = (f'<path d="M0 40L180 30 260 36 420 14 520 26 640 8 760 28 900 18 1040 32 1200 12 1340 30 1480 22 1600 34" '
             f'fill="none" stroke="{C["signal"]}" stroke-width="2" stroke-linejoin="round"/>')
    svg = _img(f'<g fill="none" stroke="{C["contour"]}" stroke-width="1.2">{lines}</g>{ridge}', w, h, "", "rg-strip")
    return f'<div class="rg rg-stripbox" aria-hidden="true">{svg}</div>'


def idle_art() -> str:
    """Trip Result before any plan: an empty dial over contour lines (decorative; the native idle text
    TX-APP-IDLE stays the only words)."""
    w, h, cx, cy, r = 640, 220, 320, 200, 150
    lines = "".join(f'<path d="M-20 {40+i*24}C160 {10+i*24} 300 {70+i*24} 460 {30+i*24}S600 {0+i*24} 660 {36+i*24}"/>'
                    for i in range(8))
    ticks = "".join(
        f'<line x1="{cx+(r-10)*math.cos(math.pi*(1-k/44)):.1f}" y1="{cy-(r-10)*math.sin(math.pi*(1-k/44)):.1f}" '
        f'x2="{cx+(r+6)*math.cos(math.pi*(1-k/44)):.1f}" y2="{cy-(r+6)*math.sin(math.pi*(1-k/44)):.1f}"/>'
        for k in range(45))
    body = (f'<g fill="none" stroke="{C["contour"]}" stroke-width="1.2">{lines}</g>'
            f'<path d="M{cx-r} {cy}A{r} {r} 0 0 1 {cx+r} {cy}" fill="none" stroke="{C["line"]}" stroke-width="2"/>'
            f'<g stroke="{C["line"]}" stroke-width="2">{ticks}</g>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-r+40}" stroke="{C["signal"]}" stroke-width="3" '
            f'stroke-dasharray="6 5"/><circle cx="{cx}" cy="{cy}" r="7" fill="{C["bg"]}" stroke="{C["text"]}" stroke-width="2"/>')
    return f'<div class="rg rg-idle" aria-hidden="true">{_img(body, w, h, "", "rg-idleart")}</div>'


# ------------------------------------------------------------------ Departure Clock
def departure_clock(result: dict) -> str:
    if not last_round(result):                      # AC-13: no candidate, nothing to draw
        return ""
    f = clock_facts(result)
    cand, role = f["cand"], f["role"]
    t0, t1 = day_axis(result, cand)
    w, h, cx, cy, r = 340, 188, 170, 168, 140
    span = (t1 - t0).total_seconds()

    def ang(iso):
        return math.pi * (1 - (_dt(iso) - t0).total_seconds() / span)

    def pt(iso, rad):
        a = ang(iso)
        return cx + rad * math.cos(a), cy - rad * math.sin(a)

    o = [f'<path d="M{cx-r} {cy}A{r} {r} 0 0 1 {cx+r} {cy}" fill="none" stroke="{C["line"]}" stroke-width="2"/>']
    for c in f["rows"]:
        cls = STATUS_CLS[c["plan_status"]]
        long = cls == "ok"
        p, q = pt(c["departure_time"], r - (14 if long else 8)), pt(c["departure_time"], r + 6)
        o.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{C[cls]}" '
                 f'stroke-width="{2.4 if long else 1.6}" data-src="candidates[{c["plan_id"]}].departure_time"/>')
    hour = t0
    while hour <= t1:
        if hour.minute == 0 and (hour.hour - t0.hour) % 3 == 0:
            p = pt(hour.isoformat(), r - 30)
            o.append(_txt(p[0], p[1] + 4, f"{hour.hour:02d}", "ax", anchor="middle"))
        hour += timedelta(minutes=30)
    if cand is not None:
        if f["limit"] is not None:
            p, q = pt(cand["time_limit"], r - 20), pt(cand["time_limit"], r + 14)
            o.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{C["signal"]}" '
                     f'stroke-width="2.5" stroke-dasharray="4 3" data-src="cand.time_limit"/>')
            o.append(_txt(w - 2, cy + 16, f'限制 {f["limit"]}', "lab sig", "cand.time_limit", "end"))
        n = pt(cand["departure_time"], r - 36)
        dash = ' stroke-dasharray="6 5"' if role == "representative" else ""
        col = C["signal"] if role == "recommended" else C["ng"]
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{n[0]:.1f}" y2="{n[1]:.1f}" stroke="{col}" stroke-width="3"{dash} '
                 f'data-src="cand.departure_time"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{C["bg"]}" stroke="{C["text"]}" stroke-width="2"/>')
    parts = "、".join(f'{T.STATUS_LABELS[s][0].split()[1]} {k} 個' for s, k in f["counts"].items())
    alt = (f'出發時鐘：候選出發時間 {f["first"]} 到 {f["last"]}，每 {f["step"]} 分鐘，共 {f["n"]} 個；{parts}')
    if cand is not None:
        who = T.TX_TAG_RECOMMENDED if role == "recommended" else T.TX_REPRESENTATIVE
        alt += f'；{who} {fmt_time(cand["departure_time"])}'
        if f["limit"] is not None:
            alt += f'；時間限制 {f["limit"]}'
    img = _img("".join(o), w, h, alt + "。", "rg-clock", (t0, t1, 0, span))
    cap = f'候選 {f["first"]}–{f["last"]}・每 {f["step"]} 分鐘・共 {f["n"]} 個（{parts}）'
    return (f'<div class="rg rg-panel"><p class="rg-k">DEPARTURE CLOCK</p>{img}'
            f'<p class="rg-cap">{E(cap)}</p></div>')


# ------------------------------------------------------------------ Daylight Window
def lens_range(result: dict, cand: dict, extra: list[dict]) -> tuple[datetime, datetime]:
    """Data-driven zoom: 15 minutes before the earliest departure drawn, to 15 minutes after the latest
    of the arrivals drawn, the time limit and the latest arrival, on the 15-minute grid."""
    starts = [_dt(c["departure_time"]) for c in [cand] + extra]
    ends = [_dt(c[k]) for c in [cand] + extra for k in ("eta_typ_end", "eta_safe_end") if c.get(k)]
    ends += [_dt(v) for v in (cand.get("time_limit"), result["adopted_conditions"].get("latest_arrival")) if v]
    ends = ends or starts
    return _floor(min(starts), 15) - timedelta(minutes=15), _ceil(max(ends), 15) + timedelta(minutes=15)


def _tn(value) -> str:
    """The product's time text, or 「—」 (LABEL_NONE) for a missing optional value."""
    return T.LABEL_NONE if value is None else fmt_time(value)


def daylight_window(result: dict) -> str:
    cand, role = shown_candidate(result)
    if cand is None:
        return ""
    rows = sorted(last_round(result), key=lambda c: c["departure_time"])
    # The other candidates drawn: rule-1 failures (the reason the limit matters), never more than 3,
    # and only those with a conservative arrival to draw.
    extra = [c for c in rows if c is not cand and c.get("eta_safe_end") and any(
        r["rule_id"] == 1 and r["result"] == "FAIL" for r in c["rule_results"])][:3]
    d0, d1 = day_axis(result, cand)
    z0, z1 = lens_range(result, cand, extra)
    L, R = 24, W - 24
    dx = lambda t: L + (_dt(t) - d0).total_seconds() / (d1 - d0).total_seconds() * (R - L)   # noqa: E731
    zx = lambda t: L + (_dt(t) - z0).total_seconds() / (z1 - z0).total_seconds() * (R - L)   # noqa: E731
    o = [f'<defs><linearGradient id="sky" x1="0" x2="1"><stop offset="0" stop-color="{C["day0"]}"/>'
         f'<stop offset="1" stop-color="{C["day1"]}"/></linearGradient></defs>',
         f'<rect x="{L}" y="24" width="{R-L}" height="10" fill="url(#sky)"/>']
    for c in rows:
        x = dx(c["departure_time"])
        o.append(f'<rect x="{x-1.2:.1f}" y="10" width="2.4" height="10" fill="{C[STATUS_CLS[c["plan_status"]]]}" '
                 f'data-src="candidates[{c["plan_id"]}].departure_time"/>')
    hour = d0
    while hour <= d1:
        if hour.minute == 0 and (hour.hour - d0.hour) % 2 == 0:
            o.append(_txt(dx(hour.isoformat()), 50, f"{hour.hour:02d}:00", "ax", anchor="middle"))
        hour += timedelta(minutes=30)
    lx0, lx1 = dx(z0.isoformat()), dx(z1.isoformat())
    o.append(f'<rect x="{lx0:.1f}" y="4" width="{lx1-lx0:.1f}" height="36" fill="none" stroke="{C["signal"]}" stroke-width="1.5"/>'
             f'<path d="M{lx0:.1f} 40L{L} 70M{lx1:.1f} 40L{R} 70" stroke="{C["signal"]}" stroke-opacity=".5" fill="none"/>')
    top = 70
    ybar = top + 48
    bot = ybar + 44 + 34 * len(extra)
    o.append(f'<rect x="{L}" y="{top}" width="{R-L}" height="{bot-top}" fill="{C["panel2"]}" stroke="{C["line"]}"/>')
    t = z0
    while t <= z1:
        x = zx(t.isoformat())
        o.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bot}" stroke="{C["line"]}"/>'
                 + _txt(x, bot + 16, fmt_time(t), "ax", anchor="middle"))
        t += timedelta(minutes=15)
    has_limit = bool(cand.get("time_limit"))
    xl = zx(cand["time_limit"]) if has_limit else None
    lim_label = (LIMIT_TEXT[limit_source(result, cand)].format(t=fmt_time(cand["time_limit"]))
                 if has_limit else f"時間限制 {T.LABEL_NONE}")
    if has_limit:
        o.append(f'<line x1="{xl:.1f}" y1="{top}" x2="{xl:.1f}" y2="{bot}" stroke="{C["signal"]}" stroke-width="2.5" '
                 f'stroke-dasharray="5 4" data-src="cand.time_limit"/>')
        o.append(_txt(xl - 6 if xl > W * .6 else xl + 6, top + 18, lim_label, "lab sig", "cand.time_limit",
                      "end" if xl > W * .6 else "start"))

    def ride(c, y, kind):
        xa = zx(c["departure_time"])
        col = C["signal"] if kind == "rec" else C["ng"]
        dash = "" if kind == "rec" else ' stroke-dasharray="5 3"'
        src = "cand" if c is cand else f'candidates[{c["plan_id"]}]'
        out = ""
        if c.get("eta_typ_end"):
            out += (f'<rect x="{xa:.1f}" y="{y}" width="{zx(c["eta_typ_end"])-xa:.1f}" height="12" fill="{col}" '
                    f'fill-opacity=".9" data-src="{src}.eta_typ_end"/>')
        if c.get("eta_safe_end"):
            out += (f'<rect x="{xa:.1f}" y="{y}" width="{zx(c["eta_safe_end"])-xa:.1f}" height="12" fill="none" '
                    f'stroke="{col}" stroke-width="1.5"{dash} data-src="{src}.eta_safe_end"/>')
        if not out:                                  # AC-13: no arrival to draw, mark the departure only
            out = f'<rect x="{xa-2:.1f}" y="{y-2}" width="4" height="16" fill="{col}" data-src="{src}.departure_time"/>'
        return out

    y = ybar
    dep, typ, safe = fmt_time(cand["departure_time"]), _tn(cand.get("eta_typ_end")), _tn(cand.get("eta_safe_end"))
    xa = zx(cand["departure_time"])
    if role == "recommended":
        o.append(ride(cand, y, "rec"))
        o.append(_txt(xa, y - 7, f"出發 {dep}", "lab", "cand.departure_time"))
        o.append(_txt(xa, y + 30, f"典型 {typ}・保守 {safe}", "lab mut", "cand.eta_safe_end"))
        mtxt = margin_text(cand.get("time_margin_s"))
        if has_limit and cand.get("eta_safe_end") and cand.get("time_margin_s") is not None:
            xs = zx(cand["eta_safe_end"])
            o.append(f'<path d="M{xs:.1f} {y+6}H{xl:.1f}M{xs:.1f} {y+1}v10M{xl:.1f} {y+1}v10" stroke="{C["signal"]}" '
                     f'fill="none" data-src="cand.time_margin_s"/>')
            o.append(_txt(max((xs + xl) / 2, xa + 92), y - 7, f"餘裕 {mtxt}", "lab sig", "cand.time_margin_s", "middle"))
    else:
        o.append(ride(cand, y, "rep"))
        o.append(_txt(xa, y - 7, f"{T.TX_REPRESENTATIVE} {dep}（不是建議）・保守 {safe}",
                      "lab ngt", "cand.departure_time"))
    for i, c in enumerate(extra, start=1):
        yy = y + 34 * i
        o.append(ride(c, yy, "fail"))
        txt = f'{fmt_time(c["departure_time"])} 出發・保守 {fmt_time(c["eta_safe_end"])}・{T.RULE_NAMES[1]} FAIL'
        o.append(_txt(zx(c["departure_time"]), yy - 7, txt, "lab ngt", f'candidates[{c["plan_id"]}].eta_safe_end'))
    h = bot + 26
    alt = f'日照窗：{lim_label}；'
    alt += (f'出發 {dep}，典型抵達 {typ}，保守抵達 {safe}，餘裕 {margin_text(cand.get("time_margin_s"))}'
            if role == "recommended" else f'{T.TX_REPRESENTATIVE} {dep}，保守抵達 {safe}')
    alt += "".join(f'；{fmt_time(c["departure_time"])} 出發保守抵達 {fmt_time(c["eta_safe_end"])}，'
                   f'{T.RULE_NAMES[1]} FAIL' for c in extra)
    img = _img("".join(o), W, h, alt + "。", "rg-day", (z0, z1, L, R))
    cap = ("時間顯示到分鐘，秒數捨去；時間餘裕以秒計算後取整分鐘，所以可能和兩個顯示的時間相減差 1 分鐘。"
           "時間限制取最晚抵達時間與民用暮光終之中較早的一個。")
    return (f'<div class="rg rg-panel"><p class="rg-k">DAYLIGHT WINDOW・放大 {fmt_time(z0)}–{fmt_time(z1)}</p>'
            f'{img}<p class="rg-cap">{E(cap)}</p></div>')


# ------------------------------------------------------------------ Mission Validation
GLYPH = {
    1: '<path d="M3 17h18M6 17a6 6 0 0 1 12 0M12 5v2M5.2 8.2l1.4 1.4M18.8 8.2l-1.4 1.4M2 13h2M20 13h2"/>',
    2: '<path d="M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M4 21h12M7 8h6M15 9l3 3v6a1.5 1.5 0 0 0 3 0V9l-2-2"/>',
    3: '<path d="M7 15a4 4 0 1 1 .9-7.9A5 5 0 0 1 17.5 8 3.5 3.5 0 0 1 17 15H7z"/><path d="M8 18l-1 2M12 18l-1 2M16 18l-1 2"/>',
    4: '<path d="M4 20h16M6 20l3-14h6l3 14M7.5 13h9M8.3 9.5h7.4"/>',
    5: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
}


def _hex(rule_id: int, res: str) -> str:
    col = C[STATUS_CLS[res]]
    pts = " ".join(f"{20+18*math.cos(math.pi/6+i*math.pi/3):.1f},{20+18*math.sin(math.pi/6+i*math.pi/3):.1f}"
                   for i in range(6))
    dash = ' stroke-dasharray="3 2"' if res == "UNKNOWN" else ""
    return _img(f'<polygon points="{pts}" fill="{C["panel"]}" stroke="{col}" stroke-width="1.6"{dash}/>'
                f'<g transform="translate(8 8)" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" '
                f'stroke-linejoin="round">{GLYPH[rule_id]}</g>', 40, 40, "", "")


def mission_validation(result: dict) -> str:
    cand, role = shown_candidate(result)
    if cand is None:
        return ""
    rules = [(r["rule_id"], r["result"]) for r in sorted(cand["rule_results"], key=lambda r: r["rule_id"])]
    rule5 = ((result.get("explanation") or {}).get("rule5") or {}).get("result")
    if role == "recommended" and rule5 is not None:       # AC-13: no rule-5 result, no rule-5 light
        rules.append((5, rule5))
    cells = []
    for rid, res in rules:
        num, name = T.RULE_NAMES[rid].split(" ", 2)[1], T.RULE_NAMES[rid].split(" ", 2)[2]
        label = T.STATUS_LABELS[res][0]
        cells.append(f'<div class="rg-light {STATUS_CLS[res]}">{_hex(rid, res)}<div class="n">規則 {num}</div>'
                     f'<div class="t">{E(name)}</div><div class="s">{RES_ICON[res]} {E(label)}</div></div>')
    who = T.TX_TAG_RECOMMENDED if role == "recommended" else T.TX_REPRESENTATIVE
    return (f'<div class="rg rg-panel"><p class="rg-k">MISSION VALIDATION・<b>{E(who)}（'
            f'{fmt_time(cand["departure_time"])} 出發）</b></p><div class="rg-lights">{"".join(cells)}</div></div>')


# ------------------------------------------------------------------ Validation Matrix (from concept C)
def matrix_counts(result: dict) -> dict:
    out = {rid: {"PASS": 0, "FAIL": 0, "UNKNOWN": 0} for rid in (1, 2, 3, 4)}
    for c in last_round(result):
        for rid in (1, 2, 3, 4):
            out[rid][rule_result(c, rid)] += 1
    return out


def rule_result(cand: dict, rule_id: int) -> str:
    """The candidate's result of one rule; a missing or repeated rule fails closed (no guessed cell)."""
    found = [r["result"] for r in cand["rule_results"] if r["rule_id"] == rule_id]
    if len(found) != 1 or found[0] not in RES_ICON:
        raise ValueError("a candidate does not have exactly one known result for a rule")
    return found[0]


def validation_matrix(result: dict) -> str:
    rows = sorted(last_round(result), key=lambda c: c["departure_time"])
    n = len(rows)
    if n == 0:                                       # AC-13: no candidate, no matrix
        return ""
    cand, _ = shown_candidate(result)
    sel = None if cand is None else cand["plan_id"]
    grid = f"grid-template-columns:repeat({n},minmax(0,1fr))"
    counts = matrix_counts(result)
    body = []
    for rid in (1, 2, 3, 4):
        cells = []
        for col, c in enumerate(rows):
            res = rule_result(c, rid)
            # AC-5: every cell names its candidate, departure, rule, result and column, so the check
            # can compare each cell with the PlanResult (not only the row totals).
            cells.append(f'<i class="c {STATUS_CLS[res]}{" sel" if c["plan_id"] == sel else ""}" '
                         f'data-plan="{E(str(c["plan_id"]))}" data-dep="{fmt_time(c["departure_time"])}" '
                         f'data-rule="{rid}" data-res="{res}" data-col="{col}" '
                         f'title="{fmt_time(c["departure_time"])} {res}"></i>')
        k = counts[rid]
        tot = f'FAIL {k["FAIL"]}' + (f'・UNKNOWN {k["UNKNOWN"]}' if k["UNKNOWN"] else "")
        body.append(f'<span class="r">{E(T.RULE_NAMES[rid])}</span><div class="cells" style="{grid}">'
                    f'{"".join(cells)}</div><span class="tot">{tot}</span>')
    axis = "".join(f'<span>{fmt_time(c["departure_time"])[:2] if c["departure_time"][14:16] == "00" and int(c["departure_time"][11:13]) % 2 == 0 else ""}</span>'
                   for c in rows)
    body.append(f'<span></span><div class="axis" style="{grid}">{axis}</div><span></span>')
    legend = ('<div class="rg-legend"><span><i class="ok"></i>PASS（短格）</span><span><i class="ng"></i>FAIL（整格）</span>'
              '<span><i class="unk"></i>UNKNOWN（斜線）</span>'
              + ('<span><i class="sel"></i>' + E(T.TX_TAG_RECOMMENDED if result["recommended_plan_id"] else T.TX_REPRESENTATIVE)
                 + '</span>' if sel else "") + '</div>')
    return (f'<div class="rg rg-panel"><p class="rg-k">VALIDATION MATRIX・<b>{E(T.TX_FAIL_COUNTS_CAPTION.format(n=n))}</b></p>'
            f'<div class="rg-mx">{"".join(body)}</div>{legend}</div>')
