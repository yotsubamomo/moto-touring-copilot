"""The Presentation Module of CR-02 MVP+ (SPEC-APP v1.1, derivation-spec-app §14; CR-02 §4).

The only module of `app/` that calls `st.html` (PG-2 as revised by §14.2). It draws the four
components of the result area (Departure Clock, Daylight Window, Mission Validation, Validation
Matrix; RS-4 and RS-7 as revised by §14.3 and §14.4) and the decorative brand elements (Wide:
`render_brand_logo`, `render_brand_strip`, `render_idle_art`; Centered: `render_brand_band`). Each
`render_*` function draws what the function of the same name without the prefix returns; an empty
string draws nothing. Ported from the accepted PoC (`docs/cr/CR-02-art-direction/poc-streamlit/
ridgeline.py`). The conditions of PG-2:

(a) only these components and their `<style>`; the outer tags are div, p, b, span, i, img and style.
(b) no JavaScript: no script element, no event attribute, no JavaScript link; `st.html` is called
    with its defaults only.
(c) no external resource: every drawing is a `data:image/svg+xml;base64` image; the decoded SVG has
    no script, foreignObject, image, use or a element, no href, and no url() other than `url(#id)`;
    the CSS has no url() and no @import; the only URL is the SVG namespace.
(d) the CSS selects only this module's own `rg-` classes.
(e) no text the rider typed (trip description, place input) is drawn; every text is escaped.
(f) it reads only the PlanResult passed in: no backend, no session state, no file.
(g) no information only on hover (CL-MVP-5): no SVG title element and no title attribute; each data
    drawing's information is in its `alt` text (TX-VIS-ALT-*) or in the native elements (the cards,
    the rule texts, the candidate table); the decorative images are aria-hidden with an empty `alt`.

Values come only from the fields of §14.5, formatted with the product's own functions (`fmt_time`,
`results.margin_text`) and labelled with `mtc_app.texts` (TX-VIS-*, RULE_NAMES, STATUS_LABELS).
Nothing about the plan is decided here: the drawing only places the stated times on a time axis
(positions use the exact seconds, labels the product's minutes, TX-VIS-PRECISION). The civil dusk
time is not in the result and is never shown; the time limit is labelled only by its comparison with
the latest arrival (TX-VIS-LIMIT, D9).

Fail closed (CL-MVP-2, CL-MVP-4): a result whose `result_kind` is not `plan` or `infeasible`, a drawn
candidate whose rules 1 to 4 do not each have exactly one PASS, FAIL or UNKNOWN result, a plan status
other than FEASIBLE, CONDITIONAL or INFEASIBLE, or a rule 5 result other than PASS, FAIL or UNKNOWN
raises ValueError; the page then shows TX-APP-INTERNAL only (ER-1). A missing arrival, margin, time
limit or rule 5 result is not an error: it is shown as 「—」 or not drawn, never filled in. Without a
candidate the four components draw nothing (AC-13); an infeasible result without a representative
draws only the candidate ticks of the Departure Clock (CL-MVP-3).

For the checks (AC-1, AC-2): every data value written in a drawing is a `tspan` whose `data-src` names
its result field (`cand.<field>` for the recommended or representative candidate,
`candidates[<plan_id>].<field>` for another), every data mark carries the `data-src` of its time,
and each data drawing states its axes (`data-axis`, `data-day-axis`, `data-dial`).
"""
from __future__ import annotations

import base64
import math
from datetime import datetime, timedelta
from html import escape
from types import MappingProxyType

import streamlit as st

from moto_copilot.plan import fmt_time

from . import results as R
from . import texts as T

# ================================================================ tokens (CR-02 §3, concept A)

C = MappingProxyType({
    "bg": "#0D1417", "panel": "#141E22", "panel2": "#18252A", "line": "#2B3B41", "text": "#ECF1F2",
    "muted": "#B2C1C5", "signal": "#FFB547", "ok": "#5ED39B", "ng": "#FF8577", "unk": "#C7D1D4",
    "warn": "#FFC96B", "day0": "#2F5B66", "day1": "#C98A3C", "contour": "#22343A",
})
NUM = "Bahnschrift, 'DIN Alternate', 'Arial Narrow', sans-serif"
CJK = "'Microsoft JhengHei UI', 'Microsoft JhengHei', 'PingFang TC', 'Noto Sans TC', sans-serif"
SVG_NS = "http://www.w3.org/2000/svg"
W = 704                                        # the drawing width of the Daylight Window (viewBox units)
RULE_IDS = (1, 2, 3, 4)
# Green only for PASS and FEASIBLE (PG-2): `ok` is the green token, and only these two map to it.
PLAN_CLS = MappingProxyType({"FEASIBLE": "ok", "CONDITIONAL": "warn", "INFEASIBLE": "ng"})
RESULT_CLS = MappingProxyType({"PASS": "ok", "FAIL": "ng", "UNKNOWN": "unk"})
RESULT_ICON = MappingProxyType({"PASS": "✓", "FAIL": "✕", "UNKNOWN": "?"})
# A candidate tick's shape by plan status (a status is never colour only, AC-9): its length on the
# dial and its height on the whole-day axis.
TICK_LENGTH = MappingProxyType({"ok": 14, "warn": 10, "ng": 6})
TICK_HEIGHT = MappingProxyType({"ok": 10, "warn": 7, "ng": 4})

STYLE = f"""<style>
.rg{{font-family:{CJK};color:{C['text']};line-height:1.5}}
.rg img{{display:block;max-width:100%;height:auto}}
.rg img.rg-clock{{width:100%;max-width:380px;margin:0 auto}}
.rg-k{{font:600 12px/1.4 {NUM};letter-spacing:.12em;color:{C['muted']};margin:0 0 8px}}
.rg-k b{{color:{C['text']};letter-spacing:0;font-family:{CJK}}}
.rg-panel{{background:{C['panel']};border:1px solid {C['line']};padding:14px 16px 12px;
  clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,0 100%)}}
.rg-cap{{font-size:13px;color:{C['muted']};margin:8px 0 0}}
.rg-band{{position:relative;height:64px;border-bottom:1px solid {C['line']};overflow:hidden}}
.rg-band img.rg-topo{{position:absolute;inset:0;width:100%;max-width:none;height:100%}}
.rg-band img.rg-logo{{position:absolute;left:0;top:10px;width:44px;height:44px}}
.rg-mark img{{width:56px;height:56px}}
.rg-stripbox{{height:46px;overflow:hidden;margin:-4px 0 4px}}
.rg-stripbox img.rg-strip{{width:100%;max-width:none;height:46px;object-fit:cover;object-position:left center}}
.rg-idle img.rg-idleart{{width:100%;max-width:560px;margin:8px auto 0}}
.rg img.rg-day{{width:100%}}
.rg-lights{{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:8px}}
.rg-light{{background:{C['panel2']};border:1px solid {C['line']};padding:10px 8px;text-align:center}}
.rg-light.ng{{border-color:{C['ng']}}}
.rg-light.unk{{border-style:dashed}}
.rg-light img{{margin:0 auto 6px;width:40px;height:40px}}
.rg-light .rg-n{{font:600 12px/1.3 {NUM};letter-spacing:.08em;color:{C['muted']}}}
.rg-light .rg-t{{font-size:15px;font-weight:700}}
.rg-light .rg-s{{font-size:13px;font-weight:700;margin-top:4px}}
.rg-light.ok .rg-s{{color:{C['ok']}}}
.rg-light.ng .rg-s{{color:{C['ng']}}}
.rg-light.unk .rg-s{{color:{C['unk']}}}
.rg-mx{{display:grid;grid-template-columns:112px minmax(0,1fr) 132px;gap:4px 10px;align-items:center}}
.rg-mx .rg-r{{font-size:13px;font-weight:700;white-space:nowrap}}
.rg-mx .rg-cells{{display:grid;gap:2px;height:18px;align-items:end}}
.rg-mx .rg-c{{height:100%}}
.rg-mx .rg-c.ok{{height:45%;background:{C['ok']}}}
.rg-mx .rg-c.ng{{background:{C['ng']}}}
.rg-mx .rg-c.unk{{background:repeating-linear-gradient(135deg,{C['unk']} 0 2px,transparent 2px 5px);
  outline:1px solid {C['unk']};outline-offset:-1px}}
.rg-mx .rg-c.sel{{box-shadow:0 0 0 2px {C['signal']}}}
.rg-mx .rg-tot{{font:700 13px/1.2 {NUM};text-align:right;white-space:nowrap}}
.rg-mx .rg-axis{{display:grid;gap:2px;font:12px/1 {NUM};color:{C['muted']}}}
.rg-legend{{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:{C['muted']};margin-top:10px}}
.rg-legend i{{display:inline-block;width:12px;height:12px;margin-right:5px;vertical-align:-1px}}
.rg-legend i.ok{{background:{C['ok']};height:6px;vertical-align:1px}}
.rg-legend i.ng{{background:{C['ng']}}}
.rg-legend i.unk{{background:repeating-linear-gradient(135deg,{C['unk']} 0 2px,transparent 2px 5px);
  outline:1px solid {C['unk']}}}
.rg-legend i.sel{{box-shadow:0 0 0 2px {C['signal']};background:transparent}}
</style>"""

SVG_CSS = (f"text{{font-family:{CJK};fill:{C['text']}}}.ax{{font:12px {NUM};fill:{C['muted']}}}"
           f".lab{{font-size:13px}}.sig{{fill:{C['signal']};font-weight:700}}.ngt{{fill:{C['ng']}}}"
           f".mut{{fill:{C['muted']}}}")


# ================================================================ reading the result (§14.5 only)

def _dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


def check_kind(result: dict) -> None:
    """CL-MVP-4: only a `plan` or an `infeasible` result has visual components."""
    if result["result_kind"] not in ("plan", "infeasible"):
        raise ValueError("only a plan or an infeasible result has visual components")


def plan_class(candidate: dict) -> str:
    """CL-MVP-2: the drawn state of a candidate's plan status; any other status fails closed."""
    status = candidate["plan_status"]
    if status not in PLAN_CLS:
        raise ValueError("a candidate's plan status is not FEASIBLE, CONDITIONAL or INFEASIBLE")
    return PLAN_CLS[status]


def rule_result(candidate: dict, rule_id: int) -> str:
    """CL-MVP-2: the candidate's one result of a rule; a missing, repeated or unknown result fails
    closed (no guessed cell or light)."""
    found = [r["result"] for r in candidate["rule_results"] if r["rule_id"] == rule_id]
    if len(found) != 1 or found[0] not in RESULT_CLS:
        raise ValueError("a candidate does not have exactly one known result for a rule")
    return found[0]


def shown_candidate(result: dict):
    """The candidate the result area talks about: (the recommended one, "recommended"), else (the
    representative failed one, "representative"), else (None, None)."""
    if result["recommended_plan_id"] is not None:
        return R.recommended(result), "recommended"
    report = result.get("infeasibility_report")
    representative = None if report is None else report["representative"]
    if representative is None:
        return None, None
    return R._candidate(result, representative["plan_id"]), "representative"


def limit_kind(result: dict, candidate: dict) -> str:
    """TX-VIS-LIMIT (D9; SPEC-VAL R1-2: `time_limit` = min(civil dusk, latest arrival)). The dusk time
    is not in the result, so: earlier than the latest arrival → "dusk" (only the civil dusk bound can
    make it earlier); equal → "equal" (no single source is claimed: the dusk may be the same time or
    later); later, or either value missing (outside R1-2) → "plain" (the time only)."""
    latest = result["adopted_conditions"].get("latest_arrival")
    limit = candidate.get("time_limit")
    if not latest or not limit:
        return "plain"
    limit, latest = _dt(limit), _dt(latest)
    if limit < latest:
        return "dusk"
    return "equal" if limit == latest else "plain"


def _time_or_none(value) -> str:
    """The product's time text, or 「—」 (LABEL_NONE) for a missing value."""
    return T.LABEL_NONE if value is None else fmt_time(value)


def status_word(status: str) -> str:
    """The Chinese word of a plan status label (「可行」 of 「FEASIBLE 可行」)."""
    return T.STATUS_LABELS[status][0].split(" ", 1)[1]


def status_counts(rows: list[dict]) -> str:
    """「{status} {k} 個」 for each plan status present, in the order FEASIBLE, CONDITIONAL, INFEASIBLE."""
    counts = {status: 0 for status in PLAN_CLS}
    for c in rows:
        plan_class(c)
        counts[c["plan_status"]] += 1
    return T.TX_LIST_SEPARATOR.join(T.TX_VIS_COUNT.format(status=status_word(s), k=k)
                                    for s, k in counts.items() if k)


# ================================================================ drawing helpers

def _floor(t: datetime, step: int) -> datetime:
    m = (t.hour * 60 + t.minute) // step * step
    return t.replace(hour=m // 60, minute=m % 60, second=0, microsecond=0)


def _ceil(t: datetime, step: int) -> datetime:
    f = _floor(t, step)
    return f if f == t else f + timedelta(minutes=step)


def _attr(value) -> str:
    return escape(str(value), quote=True)


def _img(body: str, w: int, h: int, alt: str, cls: str, axes: str = "") -> str:
    """An SVG data-URI image (`st.html` removes an inline svg). `alt` is empty for a decorative image."""
    svg = (f'<svg xmlns="{SVG_NS}" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{axes}>'
           f'<style>{SVG_CSS}</style>{body}</svg>')
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{cls}" alt="{_attr(alt)}" src="data:image/svg+xml;base64,{data}">'


def _label(x: float, y: float, template: str, cls: str = "lab", anchor: str = "start", **values) -> str:
    """An SVG text from a TX-VIS template. A value given as (src, text) is a data value: a `tspan`
    whose `data-src` names its result field (AC-1); a plain string is a fixed word."""
    parts = {}
    for key, value in values.items():
        if isinstance(value, tuple):
            src, text = value
            parts[key] = f'<tspan data-src="{_attr(src)}">{escape(text)}</tspan>'
        else:
            parts[key] = escape(value)
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">'
            f'{escape(template).format(**parts)}</text>')


def _axis_text(x: float, y: float, text: str) -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" class="ax" text-anchor="middle">{escape(text)}</text>'


def _src(candidate: dict, shown, field: str) -> str:
    if shown is not None and candidate is shown:
        return f"cand.{field}"
    return f'candidates[{candidate["plan_id"]}].{field}'


def day_axis(result: dict, candidate) -> tuple[datetime, datetime]:
    """The whole-day axis: from the hour of the first candidate to the half hour after the latest of
    the last candidate, the time limit and the latest arrival."""
    rows = R.last_round(result)
    first = min(_dt(c["departure_time"]) for c in rows)
    ends = [_dt(c["departure_time"]) for c in rows]
    if result["adopted_conditions"].get("latest_arrival"):
        ends.append(_dt(result["adopted_conditions"]["latest_arrival"]))
    if candidate is not None and candidate.get("time_limit"):
        ends.append(_dt(candidate["time_limit"]))
    return _floor(first, 60), _ceil(max(ends) + timedelta(minutes=1), 30)


# ================================================================ brand elements (decorative, no text)

LOGO = (f'<path d="M3 3h32l6 6v32H3z" fill="none" stroke="{C["text"]}" stroke-width="2"/>'
        f'<path d="M8 31l8-13 6 8 5-7 9 12" fill="none" stroke="{C["signal"]}" stroke-width="3" '
        f'stroke-linejoin="round"/><path d="M8 37h28" stroke="{C["text"]}" stroke-width="2" '
        f'stroke-dasharray="4 3"/>')


def _contours(paths: list[str]) -> str:
    return f'<g fill="none" stroke="{C["contour"]}" stroke-width="1.2">{"".join(paths)}</g>'


def brand_band() -> str:
    """Centered (§14.9): the decorative band above the native title (no words: the title stays native)."""
    lines = [f'<path d="M-20 {28 + i * 9}C140 {6 + i * 9} 260 {52 + i * 9} 380 {20 + i * 9}'
             f'S600 {-6 + i * 9} 740 {26 + i * 9}"/>' for i in range(6)]
    topo = _img(_contours(lines), W, 64, "", "rg-topo")
    logo = _img(LOGO, 44, 44, "", "rg-logo")
    return f'<div class="rg rg-band" aria-hidden="true">{topo}{logo}</div>'


def brand_logo() -> str:
    """Wide (§14.1): the logo beside the native title in the header row."""
    return f'<div class="rg rg-mark" aria-hidden="true">{_img(LOGO, 44, 44, "", "rg-logo")}</div>'


def brand_strip() -> str:
    """Wide (§14.1): the contour strip under the header row, its ridge line in the signal colour."""
    w, h = 1600, 46
    lines = [f'<path d="M-20 {14 + i * 7}C300 {-2 + i * 7} 520 {34 + i * 7} 820 {12 + i * 7}'
             f'S1300 {-4 + i * 7} 1620 {18 + i * 7}"/>' for i in range(5)]
    ridge = (f'<path d="M0 40L180 30 260 36 420 14 520 26 640 8 760 28 900 18 1040 32 1200 12 1340 30 1480 22 '
             f'1600 34" fill="none" stroke="{C["signal"]}" stroke-width="2" stroke-linejoin="round"/>')
    return (f'<div class="rg rg-stripbox" aria-hidden="true">'
            f'{_img(_contours(lines) + ridge, w, h, "", "rg-strip")}</div>')


def idle_art() -> str:
    """Wide (§14.1, CL-MVP-1): an empty dial over contour lines in Trip Result before any plan; the
    native TX-APP-IDLE after it stays the only words."""
    w, h, cx, cy, r = 640, 220, 320, 200, 150
    lines = [f'<path d="M-20 {40 + i * 24}C160 {10 + i * 24} 300 {70 + i * 24} 460 {30 + i * 24}'
             f'S600 {i * 24} 660 {36 + i * 24}"/>' for i in range(8)]

    def at(k: int, radius: float) -> str:
        a = math.pi * (1 - k / 44)
        return f"{cx + radius * math.cos(a):.1f}", f"{cy - radius * math.sin(a):.1f}"

    ticks = "".join('<line x1="{}" y1="{}" x2="{}" y2="{}"/>'.format(*at(k, r - 10), *at(k, r + 6)) for k in range(45))
    body = (_contours(lines)
            + f'<path d="M{cx - r} {cy}A{r} {r} 0 0 1 {cx + r} {cy}" fill="none" stroke="{C["line"]}" '
              f'stroke-width="2"/><g stroke="{C["line"]}" stroke-width="2">{ticks}</g>'
              f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r + 40}" stroke="{C["signal"]}" stroke-width="3" '
              f'stroke-dasharray="6 5"/><circle cx="{cx}" cy="{cy}" r="7" fill="{C["bg"]}" stroke="{C["text"]}" '
              f'stroke-width="2"/>')
    return f'<div class="rg rg-idle" aria-hidden="true">{_img(body, w, h, "", "rg-idleart")}</div>'


# ================================================================ Departure Clock (RS-4, RS-7)

CLOCK = MappingProxyType({"w": 340, "h": 188, "cx": 170, "cy": 168, "r": 140})


def departure_clock(result: dict) -> str:
    """One tick per last-round candidate (colour and length by plan status), the time limit and the
    pointer of the recommended (solid) or representative (dashed) candidate. Without a candidate:
    nothing; without a recommended or representative candidate: the ticks only (CL-MVP-3)."""
    check_kind(result)
    rows = R.last_round(result)
    if not rows:
        return ""
    candidate, role = shown_candidate(result)
    t0, t1 = day_axis(result, candidate)
    w, h, cx, cy, r = (CLOCK[k] for k in ("w", "h", "cx", "cy", "r"))
    span = (t1 - t0).total_seconds()

    def point(iso: str, radius: float) -> tuple[float, float]:
        a = math.pi * (1 - (_dt(iso) - t0).total_seconds() / span)
        return cx + radius * math.cos(a), cy - radius * math.sin(a)

    o = [f'<path d="M{cx - r} {cy}A{r} {r} 0 0 1 {cx + r} {cy}" fill="none" stroke="{C["line"]}" stroke-width="2"/>']
    for c in rows:
        cls = plan_class(c)
        p, q = point(c["departure_time"], r - TICK_LENGTH[cls]), point(c["departure_time"], r + 6)
        o.append(f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" stroke="{C[cls]}" '
                 f'stroke-width="{2.4 if cls == "ok" else 1.8}" '
                 f'data-src="{_attr(_src(c, candidate, "departure_time"))}"/>')
    hour = t0
    while hour <= t1:
        if hour.minute == 0 and (hour.hour - t0.hour) % 3 == 0:
            p = point(hour.isoformat(), r - 30)
            o.append(_axis_text(p[0], p[1] + 4, f"{hour.hour:02d}"))
        hour += timedelta(minutes=30)
    limit = None
    if candidate is not None:
        if candidate.get("time_limit"):
            limit = fmt_time(candidate["time_limit"])
            p, q = point(candidate["time_limit"], r - 20), point(candidate["time_limit"], r + 14)
            o.append(f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" stroke="{C["signal"]}" '
                     f'stroke-width="2.5" stroke-dasharray="4 3" data-src="cand.time_limit"/>')
            o.append(_label(w - 2, cy + 16, T.TX_VIS_CLOCK_LIMIT, "lab sig", "end", t=("cand.time_limit", limit)))
        n = point(candidate["departure_time"], r - 36)
        dash = ' stroke-dasharray="6 5"' if role == "representative" else ""
        colour = C["signal"] if role == "recommended" else C["ng"]
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{n[0]:.2f}" y2="{n[1]:.2f}" stroke="{colour}" stroke-width="3"{dash} '
                 f'data-src="cand.departure_time"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{C["bg"]}" stroke="{C["text"]}" stroke-width="2"/>')
    facts = {"first": fmt_time(rows[0]["departure_time"]), "last": fmt_time(rows[-1]["departure_time"]),
             "step": result["evaluation"]["step_min"], "n": len(rows), "counts": status_counts(rows)}
    alt = T.TX_VIS_ALT_CLOCK.format(**facts)
    if candidate is not None:
        who = T.TX_TAG_RECOMMENDED if role == "recommended" else T.TX_REPRESENTATIVE
        alt += T.TX_VIS_ALT_WHO.format(who=who, t=fmt_time(candidate["departure_time"]))
        if limit is not None:
            alt += T.TX_VIS_ALT_LIMIT.format(t=limit)
    axes = f' data-axis="{t0.isoformat()},{t1.isoformat()}" data-dial="{cx},{cy}"'
    img = _img("".join(o), w, h, alt + T.TX_VIS_ALT_END, "rg-clock", axes)
    caption = T.TX_VIS_CLOCK_CAPTION.format(**facts)
    return (f'<div class="rg rg-panel"><p class="rg-k">{escape(T.TX_VIS_CLOCK)}</p>{img}'
            f'<p class="rg-cap">{escape(caption)}</p></div>')


# ================================================================ Daylight Window (RS-4, RS-7)

def lens_range(result: dict, candidate: dict, extra: list[dict]) -> tuple[datetime, datetime]:
    """The zoom from the data (AC-4): 15 minutes before the earliest departure drawn, to 15 minutes
    after the latest of the arrivals drawn, the time limit and the latest arrival, on the 15-minute
    grid."""
    starts = [_dt(c["departure_time"]) for c in [candidate] + extra]
    ends = [_dt(c[k]) for c in [candidate] + extra for k in ("eta_typ_end", "eta_safe_end") if c.get(k)]
    ends += [_dt(v) for v in (candidate.get("time_limit"), result["adopted_conditions"].get("latest_arrival")) if v]
    ends = ends or starts
    return _floor(min(starts), 15) - timedelta(minutes=15), _ceil(max(ends), 15) + timedelta(minutes=15)


def daylight_window(result: dict) -> str:
    """The whole-day axis with the candidates, and the zoom of the shown candidate: departure, typical
    and conservative arrival, the time limit and the margin. Besides the shown candidate (recommended
    or representative alike), it also draws up to three other candidates of the last round that have
    a conservative arrival and fail rule 1. Nothing without a recommended or representative
    candidate (CL-MVP-3)."""
    check_kind(result)
    candidate, role = shown_candidate(result)
    if candidate is None:
        return ""
    rows = R.last_round(result)
    extra = [c for c in rows if c is not candidate and c.get("eta_safe_end") and rule_result(c, 1) == "FAIL"][:3]
    d0, d1 = day_axis(result, candidate)
    z0, z1 = lens_range(result, candidate, extra)
    left, right = 24, W - 24

    def dx(t: str) -> float:
        return left + (_dt(t) - d0).total_seconds() / (d1 - d0).total_seconds() * (right - left)

    def zx(t: str) -> float:
        return left + (_dt(t) - z0).total_seconds() / (z1 - z0).total_seconds() * (right - left)

    o = [f'<defs><linearGradient id="rg-sky" x1="0" x2="1"><stop offset="0" stop-color="{C["day0"]}"/>'
         f'<stop offset="1" stop-color="{C["day1"]}"/></linearGradient></defs>',
         f'<rect x="{left}" y="24" width="{right - left}" height="10" fill="url(#rg-sky)"/>']
    for c in rows:
        cls = plan_class(c)
        x, height = dx(c["departure_time"]), TICK_HEIGHT[cls]
        o.append(f'<rect x="{x - 1.2:.2f}" y="{20 - height}" width="2.4" height="{height}" fill="{C[cls]}" '
                 f'data-src="{_attr(_src(c, candidate, "departure_time"))}"/>')
    hour = d0
    while hour <= d1:
        if hour.minute == 0 and (hour.hour - d0.hour) % 2 == 0:
            o.append(_axis_text(dx(hour.isoformat()), 50, f"{hour.hour:02d}:00"))
        hour += timedelta(minutes=30)
    lx0, lx1 = dx(z0.isoformat()), dx(z1.isoformat())
    o.append(f'<rect x="{lx0:.1f}" y="4" width="{lx1 - lx0:.1f}" height="36" fill="none" stroke="{C["signal"]}" '
             f'stroke-width="1.5"/><path d="M{lx0:.1f} 40L{left} 70M{lx1:.1f} 40L{right} 70" '
             f'stroke="{C["signal"]}" stroke-opacity=".5" fill="none"/>')
    top = 70
    ybar = top + 48
    bottom = ybar + 44 + 34 * len(extra)
    o.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" fill="{C["panel2"]}" '
             f'stroke="{C["line"]}"/>')
    t = z0
    while t <= z1:
        x = zx(t.isoformat())
        o.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bottom}" stroke="{C["line"]}"/>'
                 + _axis_text(x, bottom + 16, fmt_time(t)))
        t += timedelta(minutes=15)
    has_limit = bool(candidate.get("time_limit"))
    limit_template = T.TX_VIS_LIMIT[limit_kind(result, candidate)]
    limit_value = ("cand.time_limit", _time_or_none(candidate.get("time_limit")))
    if has_limit:
        xl = zx(candidate["time_limit"])
        o.append(f'<line x1="{xl:.2f}" y1="{top}" x2="{xl:.2f}" y2="{bottom}" stroke="{C["signal"]}" '
                 f'stroke-width="2.5" stroke-dasharray="5 4" data-src="cand.time_limit"/>')
        far = xl > W * .6
        o.append(_label(xl - 6 if far else xl + 6, top + 18, limit_template, "lab sig", "end" if far else "start",
                        t=limit_value))
    else:                                            # no limit mark; the label says 「時間限制 —」
        o.append(_label(right - 6, top + 18, limit_template, "lab sig", "end", t=limit_value))

    def ride(c: dict, y: float, kind: str) -> str:
        xa = zx(c["departure_time"])
        colour = C["signal"] if kind == "recommended" else C["ng"]
        dash = "" if kind == "recommended" else ' stroke-dasharray="5 3"'
        out = ""
        if c.get("eta_typ_end"):
            out += (f'<rect x="{xa:.2f}" y="{y}" width="{zx(c["eta_typ_end"]) - xa:.2f}" height="12" '
                    f'fill="{colour}" fill-opacity=".9" data-src="{_attr(_src(c, candidate, "eta_typ_end"))}"/>')
        if c.get("eta_safe_end"):
            out += (f'<rect x="{xa:.2f}" y="{y}" width="{zx(c["eta_safe_end"]) - xa:.2f}" height="12" fill="none" '
                    f'stroke="{colour}" stroke-width="1.5"{dash} '
                    f'data-src="{_attr(_src(c, candidate, "eta_safe_end"))}"/>')
        if not out:                                  # no arrival to draw: the departure only
            out = (f'<rect x="{xa - 2:.2f}" y="{y - 2}" width="4" height="16" fill="{colour}" '
                   f'data-src="{_attr(_src(c, candidate, "departure_time"))}"/>')
        return out

    dep = fmt_time(candidate["departure_time"])
    typ, safe = _time_or_none(candidate.get("eta_typ_end")), _time_or_none(candidate.get("eta_safe_end"))
    xa = zx(candidate["departure_time"])
    limit_alt = limit_template.format(t=limit_value[1])
    if role == "recommended":
        margin = R.margin_text(candidate.get("time_margin_s"))
        o.append(ride(candidate, ybar, "recommended"))
        o.append(_label(xa, ybar - 7, T.TX_VIS_DAY_DEPART, t=("cand.departure_time", dep)))
        o.append(_label(xa, ybar + 30, T.TX_VIS_DAY_ARRIVALS, "lab mut",
                        typ=("cand.eta_typ_end", typ), safe=("cand.eta_safe_end", safe)))
        if has_limit and candidate.get("eta_safe_end") and candidate.get("time_margin_s") is not None:
            xs, xl = zx(candidate["eta_safe_end"]), zx(candidate["time_limit"])
            o.append(f'<path d="M{xs:.2f} {ybar + 6}H{xl:.2f}M{xs:.2f} {ybar + 1}v10M{xl:.2f} {ybar + 1}v10" '
                     f'stroke="{C["signal"]}" fill="none"/>')
            o.append(_label(max((xs + xl) / 2, xa + 92), ybar - 7, T.TX_VIS_DAY_MARGIN, "lab sig", "middle",
                            margin=("cand.time_margin_s", margin)))
        alt = T.TX_VIS_ALT_DAY.format(limit=limit_alt, dep=dep, typ=typ, safe=safe, margin=margin)
    else:
        o.append(ride(candidate, ybar, "representative"))
        o.append(_label(xa, ybar - 7, T.TX_VIS_DAY_REPRESENTATIVE, "lab ngt", who=T.TX_REPRESENTATIVE,
                        dep=("cand.departure_time", dep), safe=("cand.eta_safe_end", safe)))
        alt = T.TX_VIS_ALT_DAY_REPRESENTATIVE.format(limit=limit_alt, who=T.TX_REPRESENTATIVE, dep=dep, safe=safe)
    for i, c in enumerate(extra, start=1):
        y = ybar + 34 * i
        c_dep, c_safe = fmt_time(c["departure_time"]), fmt_time(c["eta_safe_end"])
        o.append(ride(c, y, "fail"))
        o.append(_label(zx(c["departure_time"]), y - 7, T.TX_VIS_DAY_FAIL, "lab ngt", rule=T.RULE_NAMES[1],
                        dep=(_src(c, candidate, "departure_time"), c_dep),
                        safe=(_src(c, candidate, "eta_safe_end"), c_safe)))
        alt += T.TX_VIS_ALT_DAY_FAIL.format(dep=c_dep, safe=c_safe, rule=T.RULE_NAMES[1])
    axes = (f' data-axis="{z0.isoformat()},{z1.isoformat()},{left},{right}"'
            f' data-day-axis="{d0.isoformat()},{d1.isoformat()},{left},{right}"')
    img = _img("".join(o), W, bottom + 26, alt + T.TX_VIS_ALT_END, "rg-day", axes)
    title = T.TX_VIS_DAY.format(**{"from": fmt_time(z0), "to": fmt_time(z1)})
    return (f'<div class="rg rg-panel"><p class="rg-k">{escape(title)}</p>{img}'
            f'<p class="rg-cap">{escape(T.TX_VIS_PRECISION)}</p></div>')


# ================================================================ Mission Validation (Validation & Replanning)

GLYPH = MappingProxyType({
    1: '<path d="M3 17h18M6 17a6 6 0 0 1 12 0M12 5v2M5.2 8.2l1.4 1.4M18.8 8.2l-1.4 1.4M2 13h2M20 13h2"/>',
    2: '<path d="M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M4 21h12M7 8h6M15 9l3 3v6a1.5 1.5 0 0 0 3 0V9l-2-2"/>',
    3: ('<path d="M7 15a4 4 0 1 1 .9-7.9A5 5 0 0 1 17.5 8 3.5 3.5 0 0 1 17 15H7z"/>'
        '<path d="M8 18l-1 2M12 18l-1 2M16 18l-1 2"/>'),
    4: '<path d="M4 20h16M6 20l3-14h6l3 14M7.5 13h9M8.3 9.5h7.4"/>',
    5: ('<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/>'
        '<path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>'),
})


def _hexagon(rule_id: int, res: str) -> str:
    colour = C[RESULT_CLS[res]]
    points = " ".join(f"{20 + 18 * math.cos(math.pi / 6 + i * math.pi / 3):.1f},"
                      f"{20 + 18 * math.sin(math.pi / 6 + i * math.pi / 3):.1f}" for i in range(6))
    dash = ' stroke-dasharray="3 2"' if res == "UNKNOWN" else ""
    return _img(f'<polygon points="{points}" fill="{C["panel"]}" stroke="{colour}" stroke-width="1.6"{dash}></polygon>'
                f'<g transform="translate(8 8)" fill="none" stroke="{colour}" stroke-width="1.8" '
                f'stroke-linecap="round" stroke-linejoin="round">{GLYPH[rule_id]}</g>', 40, 40, "", "rg-glyph")


def mission_lights(result: dict) -> list[tuple[int, str]]:
    """(rule id, result) of the lights: rules 1 to 4 of the shown candidate, then rule 5 of a plan
    when the result states it (CL-MVP-2: a missing rule 5 is not drawn; an unknown value fails)."""
    candidate, role = shown_candidate(result)
    lights = [(rule_id, rule_result(candidate, rule_id)) for rule_id in RULE_IDS]
    if role == "recommended":
        rule5 = (result.get("explanation") or {}).get("rule5")
        value = None if rule5 is None else rule5.get("result")
        if value is not None:
            if value not in RESULT_CLS:
                raise ValueError("the rule 5 result is not PASS, FAIL or UNKNOWN")
            lights.append((5, value))
    return lights


def mission_validation(result: dict) -> str:
    """The lights of rules 1 to 4 (and 5 for a plan) of the recommended or representative candidate,
    each with its rule name and its status word, never colour only. Nothing without that candidate."""
    check_kind(result)
    candidate, role = shown_candidate(result)
    if candidate is None:
        return ""
    cells = []
    for rule_id, res in mission_lights(result):
        number, name = T.RULE_NAMES[rule_id].rsplit(" ", 1)          # 「規則 n」, the rule's name
        cells.append(f'<div class="rg-light {RESULT_CLS[res]}">{_hexagon(rule_id, res)}'
                     f'<div class="rg-n">{escape(number)}</div>'
                     f'<div class="rg-t">{escape(name)}</div>'
                     f'<div class="rg-s">{RESULT_ICON[res]} {escape(T.STATUS_LABELS[res][0])}</div></div>')
    who = T.TX_RECOMMENDED_CANDIDATE if role == "recommended" else T.TX_REPRESENTATIVE
    head, _, rest = T.TX_VIS_MISSION.partition("{who}")
    named = ("{who}" + rest).format(who=who, t=fmt_time(candidate["departure_time"]))
    return (f'<div class="rg rg-panel"><p class="rg-k">{escape(head)}<b>{escape(named)}</b></p>'
            f'<div class="rg-lights">{"".join(cells)}</div></div>')


# ================================================================ Validation Matrix (Validation & Replanning)

def matrix_counts(result: dict) -> dict:
    """Rule id → {PASS, FAIL, UNKNOWN: count} over the last round (every cell fails closed)."""
    out = {rule_id: {"PASS": 0, "FAIL": 0, "UNKNOWN": 0} for rule_id in RULE_IDS}
    for c in R.last_round(result):
        for rule_id in RULE_IDS:
            out[rule_id][rule_result(c, rule_id)] += 1
    return out


def validation_matrix(result: dict) -> str:
    """Rules 1 to 4 × the last round's candidates by departure time. A cell's drawn state is its rule
    result (PASS a short cell, FAIL a full cell, UNKNOWN hatched); only the recommended or
    representative candidate's column is marked; each row ends with its FAIL (and UNKNOWN) count.
    Nothing without a candidate, and nothing without a recommended or representative candidate
    (CL-MVP-3, as RS-7 shows no counts then)."""
    check_kind(result)
    rows = R.last_round(result)
    n = len(rows)
    candidate, role = shown_candidate(result)
    if n == 0 or candidate is None:
        return ""
    selected = candidate["plan_id"]
    grid = f"grid-template-columns:repeat({n},minmax(0,1fr))"
    counts = matrix_counts(result)
    body = []
    for rule_id in RULE_IDS:
        cells = []
        for col, c in enumerate(rows):
            res = rule_result(c, rule_id)
            mark = " sel" if c["plan_id"] == selected else ""
            cells.append(f'<i class="rg-c {RESULT_CLS[res]}{mark}" data-plan="{_attr(c["plan_id"])}" '
                         f'data-dep="{fmt_time(c["departure_time"])}" data-rule="{rule_id}" data-res="{res}" '
                         f'data-col="{col}"></i>')
        k = counts[rule_id]
        total = T.TX_VIS_FAIL_COUNT.format(k=k["FAIL"])
        if k["UNKNOWN"]:
            total += T.TX_VIS_UNKNOWN_COUNT.format(k=k["UNKNOWN"])
        body.append(f'<span class="rg-r">{escape(T.RULE_NAMES[rule_id])}</span>'
                    f'<div class="rg-cells" style="{grid}">{"".join(cells)}</div>'
                    f'<span class="rg-tot">{escape(total)}</span>')
    axis = []
    for c in rows:
        t = fmt_time(c["departure_time"])
        axis.append(f'<span>{t[:2] if t[3:] == "00" and int(t[:2]) % 2 == 0 else ""}</span>')
    body.append(f'<span></span><div class="rg-axis" style="{grid}">{"".join(axis)}</div><span></span>')
    legend = "".join(f'<span><i class="{cls}"></i>{escape(text)}</span>'
                     for cls, text in zip(("ok", "ng", "unk"), T.TX_VIS_LEGEND))
    who = T.TX_TAG_RECOMMENDED if role == "recommended" else T.TX_REPRESENTATIVE
    legend += f'<span><i class="sel"></i>{escape(who)}</span>'
    title = escape(T.TX_VIS_MATRIX) + "<b>" + escape(T.TX_FAIL_COUNTS_CAPTION.format(n=n)) + "</b>"
    return (f'<div class="rg rg-panel"><p class="rg-k">{title}</p><div class="rg-mx">{"".join(body)}</div>'
            f'<div class="rg-legend">{legend}</div></div>')


# ================================================================ st.html (the only place in app/)

def _show(body: str) -> None:
    if body:
        st.html(STYLE + body)


def render_departure_clock(result: dict) -> None:
    _show(departure_clock(result))


def render_daylight_window(result: dict) -> None:
    _show(daylight_window(result))


def render_mission_validation(result: dict) -> None:
    _show(mission_validation(result))


def render_validation_matrix(result: dict) -> None:
    _show(validation_matrix(result))


def render_brand_band() -> None:
    _show(brand_band())


def render_brand_logo() -> None:
    _show(brand_logo())


def render_brand_strip() -> None:
    _show(brand_strip())


def render_idle_art() -> None:
    _show(idle_art())
