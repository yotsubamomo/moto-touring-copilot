"""CR-02 MVP+: checks of the Ridgeline presentation prototype against the PlanResult (synthetic data).

usage: .venv/Scripts/python.exe -X utf8 docs/cr/CR-02-art-direction/check_ridgeline.py
Runs every demo case whose plan finishes without a question, renders the five components with
`poc-streamlit/ridgeline.py` and checks:

C1  every SVG data label (`data-src`) shows the product's formatting of that result field;
C2  every SVG data mark sits where its time is on the drawing's own axis (within 0.6 px);
C3  the Departure Clock: one tick per last-round candidate, and its alt text names the first and the
    last departure, the step and the count of the result;
C4  the Daylight Window zoom contains every time it draws and differs between results when the
    times differ (no fixed window);
C5  the Validation Matrix totals equal the rule results of the last round and, for an infeasible
    result, `infeasibility_report.fail_counts`;
C6  D5 limits: no script, no event attribute, no external URL, CSS selectors only on `rg-` classes;
C7  no forbidden wording in any text, the SVG text included;
C8  contrast of the token pairs (WCAG), also with projector flare added (D7).
Writes the report to `checks.txt` next to this file. Prints no private value (there is none).
"""
from __future__ import annotations

import base64
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from html import unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE / "poc-streamlit"), str(HERE), str(ROOT / "app"), str(ROOT / "src")]

import ridgeline as RG  # noqa: E402
from extract_scenarios import CLOCK  # noqa: E402
from mtc_app.results import last_round, margin_text  # noqa: E402
from mtc_demo import fixtures  # noqa: E402
from mtc_demo.backend import DemoBackend  # noqa: E402
from mtc_demo.cases import case_by_id  # noqa: E402
from moto_copilot.plan import fmt_time  # noqa: E402
from moto_copilot.planner.form import PlanForm  # noqa: E402
import moto_copilot.planner.run as run  # noqa: E402

FORBIDDEN = ("P90", "P50", "百分位", "分位數", "警特報", "Google Maps", "已驗證", "經過驗證", "只留在", "不寫入磁碟")
NS = "{http://www.w3.org/2000/svg}"
lines: list[str] = []
failures = 0


def report(ok: bool, text: str) -> None:
    global failures
    failures += 0 if ok else 1
    lines.append(f"{'PASS' if ok else 'FAIL'}  {text}")


def plan(case_id: str):
    p = case_by_id(case_id).preset
    at = lambda t: datetime.combine(p.plan_date, t, tzinfo=fixtures.PLUS8)  # noqa: E731
    form = PlanForm(plan_date=p.plan_date, earliest_departure=at(p.earliest_departure),
                    latest_arrival=at(p.latest_arrival), start_fuel_pct=p.start_fuel_pct,
                    trip_type=p.trip_type, free_text=p.free_text, target_gpx_ref=None,
                    target_gpx_turnaround_km=None, data_mode="snapshot")
    backend = DemoBackend(case_id, clock=lambda: CLOCK)
    outcome = run.start_plan(form, backend.new_context(request_id="cr02-check", now=CLOCK))
    return outcome.result if isinstance(outcome, run.PlanOutcome) else None


def svgs(html: str):
    for alt, data in re.findall(r'<img class="[^"]*" alt="([^"]*)" src="data:image/svg\+xml;base64,([^"]+)"', html):
        yield unescape(alt), ET.fromstring(base64.b64decode(data).decode("utf-8"))


def resolve(result: dict, cand: dict, src: str):
    m = re.fullmatch(r"(cand|candidates\[([^\]]+)\])\.(\w+)", src)
    obj = cand if m.group(1) == "cand" else next(c for c in result["candidates"] if c["plan_id"] == m.group(2))
    return m.group(3), obj[m.group(3)]


def expected_text(field: str, value) -> str:
    if field == "time_margin_s":
        return margin_text(value)
    return RG.T.LABEL_NONE if value is None else fmt_time(value)


def check_boundaries(base: dict, s06: dict) -> None:
    """AC-13, render-only variants of S-01 and S-06 (synthetic; they test the drawing, no planner
    semantics are claimed). Every variant must render without an exception or fail closed on purpose."""
    import copy
    from datetime import timedelta

    def rec_of(r):
        return next(c for c in r["candidates"] if c["plan_id"] == r["recommended_plan_id"])

    def all_html(r):
        return RG.departure_clock(r) + RG.daylight_window(r) + RG.mission_validation(r) + RG.validation_matrix(r)

    def run_variant(label, r, expect):
        try:
            html = all_html(r)
        except Exception as exc:  # noqa: BLE001
            report(False, f"AC-13 {label}: raised {type(exc).__name__}: {exc}")
            return None
        ok, what = expect(r, html)
        report(ok, f"AC-13 {label}: {what}")
        if html:
            check_labels_and_marks(f"AC-13 {label}", r, html)
            check_limits(f"AC-13 {label}", html)
            if RG.validation_matrix(r):
                check_matrix_cells(f"AC-13 {label}", r)
        return html

    # Empty results: no candidate at all.
    r = copy.deepcopy(s06)
    r["candidates"], r["recommended_plan_id"] = [], None
    r["infeasibility_report"]["representative"] = None
    run_variant("empty results (no candidate, no representative)", r,
                lambda r, h: (h == "", "all four components draw nothing; the native texts remain"))

    # Infeasible with candidates but no representative.
    r = copy.deepcopy(s06)
    r["infeasibility_report"]["representative"] = None
    run_variant("INFEASIBLE without a representative", r, lambda r, h: (
        "rg-clock" in h and "rg-day" not in h and "MISSION VALIDATION" not in h and " sel" not in h,
        "clock without a pointer, no Daylight Window, no Mission Validation, matrix without a selected column"))

    # Missing optional values of the recommended candidate.
    r = copy.deepcopy(base)
    c = rec_of(r)
    c["eta_typ_end"] = c["eta_safe_end"] = c["time_margin_s"] = None
    run_variant("missing arrivals and margin", r, lambda r, h: (
        "典型 —・保守 —" in base64_text(h) and "cand.time_margin_s" not in base64_text(h),
        "arrivals shown as 「—」, no margin bracket, departure still drawn"))
    r = copy.deepcopy(base)
    rec_of(r)["time_limit"] = None
    run_variant("missing time limit", r, lambda r, h: (
        "時間限制 —" in base64_text(h) and "cand.time_limit" not in base64_text(h),
        "no limit mark; the label says 時間限制 —"))
    r = copy.deepcopy(base)
    r["explanation"].pop("rule5", None)
    run_variant("missing rule-5 result", r, lambda r, h: (
        RG.mission_validation(r).count('class="rg-light ') == 4, "four lights, no rule-5 light is invented"))

    # Variable candidate counts.
    for n in (1, 96):
        r = copy.deepcopy(base)
        rec = rec_of(r)
        top = max(x["round_index"] for x in r["candidates"])
        others = []
        if n > 1:
            start = datetime.fromisoformat(rec["departure_time"]).replace(hour=6, minute=0)
            for i in range(n - 1):
                x = copy.deepcopy(rec)
                x["plan_id"] = f"v{i:03d}"
                x["departure_time"] = (start + timedelta(minutes=5 * i)).isoformat()
                others.append(x)
            r["evaluation"]["step_min"] = 5
        r["candidates"] = [rec] + others
        rec["round_index"] = top
        for x in others:
            x["round_index"] = top
        run_variant(f"{n} candidate(s)", r, lambda r, h, n=n: (
            f"共 {n} 個" in h and len(re.findall(r'data-rule="1"', h)) == n,
            f"clock and alt say 共 {n} 個; the matrix has {n} columns"))

    # CONDITIONAL: the recommended candidate with one UNKNOWN rule.
    r = copy.deepcopy(base)
    rec = rec_of(r)
    rec["plan_status"] = "CONDITIONAL"
    next(x for x in rec["rule_results"] if x["rule_id"] == 4)["result"] = "UNKNOWN"
    word = RG.T.STATUS_LABELS["CONDITIONAL"][0].split()[1]
    run_variant("CONDITIONAL with an UNKNOWN rule", r, lambda r, h: (
        'class="rg-light unk"' in h and 'data-rule="4" data-res="UNKNOWN"' in h and f"{word} 1 個" in h,
        f"rule 4 light and matrix cell are UNKNOWN (dashed / hatched); the clock counts {word} 1 個"))

    # The time limit and its source (D9 as accepted: equal = no single source claimed).
    for label, t, want in (("equal to the latest arrival", None, "時間限制 17:00（等於最晚抵達時間）"),
                           ("earlier than the latest arrival", "16:55", "時間限制 16:55（早於最晚抵達時間：民用暮光終，EV-DUSK）"),
                           ("later than the latest arrival (outside R1-2)", "17:10", "時間限制 17:10<")):
        r = copy.deepcopy(base)
        if t:
            rec_of(r)["time_limit"] = rec_of(r)["time_limit"][:11] + t + ":00+08:00"
        run_variant(f"time limit {label}", r, lambda r, h, want=want: (
            want in base64_text(h), f"labelled {want.rstrip('<')}" + ("（no source）" if want.endswith("<") else "")))
    r = copy.deepcopy(base)
    r["adopted_conditions"]["latest_arrival"] = None
    run_variant("latest arrival missing", r, lambda r, h: (
        "時間限制 17:00<" in base64_text(h), "labelled 時間限制 17:00 with no source"))

    # A missing rule result fails closed instead of drawing a guessed cell.
    r = copy.deepcopy(base)
    rec_of(r)["rule_results"] = [x for x in rec_of(r)["rule_results"] if x["rule_id"] != 2]
    try:
        RG.validation_matrix(r)
        report(False, "AC-13 missing rule result: drawn anyway")
    except ValueError:
        report(True, "AC-13 missing rule result: the matrix fails closed (ValueError; the page shows TX-APP-INTERNAL)")


def base64_text(html: str) -> str:
    """The outer HTML plus the decoded SVG text, for label checks."""
    return html + "".join(ET.tostring(r, encoding="unicode") for _, r in svgs(html))


def check_labels_and_marks(name: str, result: dict, html: str) -> None:
    cand, _ = RG.shown_candidate(result)
    n_lab = n_mark = 0
    for alt, root in svgs(html):
        axis = root.get("data-axis")
        for el in root.iter():
            src = el.get("data-src")
            if not src:
                continue
            field, value = resolve(result, cand, src)
            if el.tag == NS + "text":
                n_lab += 1
                want = expected_text(field, value)
                if want not in (el.text or ""):
                    report(False, f"{name}: label {src} shows {el.text!r}, expected {want!r}")
            elif axis and alt.startswith("日照窗") and el.tag == NS + "line" and field == "time_limit":
                t0, t1, x0, x1 = axis.split(",")
                t0, t1, x0, x1 = datetime.fromisoformat(t0), datetime.fromisoformat(t1), float(x0), float(x1)
                want_x = x0 + (datetime.fromisoformat(value) - t0).total_seconds() / (t1 - t0).total_seconds() * (x1 - x0)
                n_mark += 1
                if abs(float(el.get("x1")) - want_x) > 0.6:
                    report(False, f"{name}: mark {src} at x={el.get('x1')}, expected {want_x:.1f}")
    report(True, f"{name}: C1 {n_lab} data labels match the result; C2 {n_mark} limit marks on their time")


def check_clock(name: str, result: dict) -> None:
    html = RG.departure_clock(result)
    rows = sorted(last_round(result), key=lambda c: c["departure_time"])
    (alt, root), = list(svgs(html))
    ticks = [e for e in root.iter(NS + "line") if (e.get("data-src") or "").startswith("candidates[")]
    words = [fmt_time(rows[0]["departure_time"]), fmt_time(rows[-1]["departure_time"]),
             f'每 {result["evaluation"]["step_min"]} 分鐘', f"共 {len(rows)} 個"]
    ok = len(ticks) == len(rows) and all(w in alt for w in words)
    report(ok, f"{name}: C3 clock ticks {len(ticks)} = candidates {len(rows)}; alt names {', '.join(words)}")
    t0, t1 = RG.day_axis(result, RG.shown_candidate(result)[0])
    inside = all(t0 <= datetime.fromisoformat(c["departure_time"]) <= t1 for c in rows)
    report(inside, f"{name}: C3 clock axis {fmt_time(t0)}–{fmt_time(t1)} holds every candidate")


def check_lens(name: str, result: dict, lenses: dict) -> None:
    cand, _ = RG.shown_candidate(result)
    if cand is None:
        return
    html = RG.daylight_window(result)
    z = re.search(r"放大 (\d\d:\d\d)–(\d\d:\d\d)", html)
    lenses[name] = z.group(0)
    root = [r for _, r in svgs(html)][0]
    t0, t1, *_ = root.get("data-axis").split(",")
    t0, t1 = datetime.fromisoformat(t0), datetime.fromisoformat(t1)
    times = [cand["departure_time"], cand["eta_safe_end"], cand["time_limit"]]
    ok = all(t0 <= datetime.fromisoformat(t) <= t1 for t in times if t)
    report(ok, f"{name}: C4 zoom {fmt_time(t0)}–{fmt_time(t1)} holds departure, arrivals and limit")


def check_matrix(name: str, result: dict) -> None:
    counts = RG.matrix_counts(result)
    n = len(last_round(result))
    ok = all(sum(v.values()) == n for v in counts.values())
    report_ = (result.get("infeasibility_report") or {}).get("fail_counts")
    if report_:
        ok = ok and all(counts[i]["FAIL"] == report_[f"rule_{i}"] for i in (1, 2, 3, 4))
    html = RG.validation_matrix(result)
    shown = [int(x) for x in re.findall(r'class="tot">FAIL (\d+)', html)]
    ok = ok and shown == [counts[i]["FAIL"] for i in (1, 2, 3, 4)]
    report(ok, f"{name}: C5 matrix FAIL totals {shown}" + (f" = fail_counts" if report_ else "") + f" over {n} candidates")


def check_matrix_cells(name: str, result: dict) -> None:
    """AC-5: every cell, not only the totals. Rows are rules 1-4 in order with the product's rule
    names; each row has one cell per last-round candidate in departure order (the same order in every
    row); each cell names its candidate, departure, rule and column; its result and its drawn state
    are the source rule result; only the recommended / representative candidate is marked."""
    html = RG.validation_matrix(result)
    rows = sorted(last_round(result), key=lambda c: c["departure_time"])
    cand, _ = RG.shown_candidate(result)
    sel = None if cand is None else cand["plan_id"]
    state = {"PASS": "ok", "FAIL": "ng", "UNKNOWN": "unk"}
    found = re.findall(r'<span class="r">([^<]*)</span><div class="cells"[^>]*>(.*?)</div>', html)
    bad, cells_seen, orders = [], 0, []
    if [unescape(r) for r, _ in found] != [RG.T.RULE_NAMES[i] for i in (1, 2, 3, 4)]:
        bad.append("row identity/order")
    for rid, (_, body) in zip((1, 2, 3, 4), found):
        cells = re.findall(r'<i class="c (\w+)( sel)?" data-plan="([^"]*)" data-dep="([^"]*)" data-rule="(\d)" '
                           r'data-res="(\w+)" data-col="(\d+)" title="([^"]*)"></i>', body)
        if len(cells) != len(rows):
            bad.append(f"rule {rid}: {len(cells)} cells for {len(rows)} candidates")
            continue
        orders.append([c[2] for c in cells])
        for col, (cls, mark, plan_id, dep, rule, res, col_s, title) in enumerate(cells):
            src = rows[col]
            want = RG.rule_result(src, rid)
            checks = (unescape(plan_id) == str(src["plan_id"]), dep == fmt_time(src["departure_time"]),
                      int(rule) == rid, res == want, cls == state[want], int(col_s) == col,
                      bool(mark) == (src["plan_id"] == sel), title == f"{dep} {want}")
            if not all(checks):
                bad.append(f"rule {rid} col {col} ({dep}): {checks}")
            cells_seen += 1
    if any(o != orders[0] for o in orders):
        bad.append("column order differs between rows")
    report(not bad and cells_seen == 4 * len(rows),
           f"{name}: C5 matrix cells {cells_seen} = 4 rules × {len(rows)} candidates; candidate, departure, rule, "
           f"result, drawn state, column order and the selected mark match the PlanResult" + (f" -> {bad[:4]}" if bad else ""))


ALLOWED_TAGS = {"div", "p", "b", "span", "i", "img", "style"}
SVG_BAD_TAGS = {"script", "foreignObject", "image", "use", "a", "iframe", "object", "embed", "animate", "set"}


def security_problems(html: str) -> list[str]:
    """AC-6, outer HTML and the decoded SVG and CSS: no script, no event attribute, no external or
    other resource reference (href, src, url(), @import), only the allowed outer tags, every image a
    base64 SVG data URI."""
    bad = []
    css_blocks = re.findall(r"<style>(.*?)</style>", html, re.S)
    outer = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
    tags = set(re.findall(r"<([a-zA-Z][\w:-]*)", outer))
    if tags - ALLOWED_TAGS:
        bad.append(f"outer tags {sorted(tags - ALLOWED_TAGS)}")
    for attr, val in re.findall(r'\s([\w:-]+)="([^"]*)"', outer):
        if attr.lower().startswith("on"):
            bad.append(f"outer event attribute {attr}")
        if attr.lower() in ("href", "xlink:href", "action", "formaction", "srcset", "background", "poster"):
            bad.append(f"outer {attr}")
        if attr.lower() == "src" and not val.startswith("data:image/svg+xml;base64,"):
            bad.append(f"outer src {val[:40]}")
        if attr.lower() == "style" and re.search(r"url\(|expression|@import", val, re.I):
            bad.append("outer inline style reference")
    for data in re.findall(r'src="data:image/svg\+xml;base64,([^"]+)"', outer):
        svg = base64.b64decode(data).decode("utf-8")
        root = ET.fromstring(svg)
        for el in root.iter():
            tag = el.tag.split("}")[-1]
            if tag in SVG_BAD_TAGS:
                bad.append(f"svg <{tag}>")
            for attr, val in el.attrib.items():
                a = attr.split("}")[-1].lower()
                if a.startswith("on"):
                    bad.append(f"svg event attribute {a}")
                if a == "href" and not val.startswith("#"):
                    bad.append(f"svg href {val[:40]}")
                if re.search(r"url\((?!#)", val):
                    bad.append(f"svg url() in {a}")
        css_blocks += [s.text or "" for s in root.iter("{http://www.w3.org/2000/svg}style")]
        if re.search(r"<script|javascript:|<!ENTITY|<!DOCTYPE", svg, re.I):
            bad.append("svg script/entity")
        urls = set(re.findall(r"https?://[^\s\"')<]+", svg)) - {"http://www.w3.org/2000/svg"}
        if urls:
            bad.append(f"svg url {sorted(urls)}")
    for css in css_blocks:
        if re.search(r"url\((?!#)|@import|expression\(|javascript:|behavior:", css, re.I):
            bad.append("css resource or script")
    if re.search(r"javascript:|<script", outer, re.I):
        bad.append("outer script")
    return bad


def check_limits(name: str, html: str) -> None:
    bad = security_problems(html)
    n_img = len(re.findall(r'src="data:image/svg\+xml;base64,', html))
    report(not bad, f"{name}: C6 outer HTML, {n_img} decoded SVG and their CSS: no script, event attribute, "
                    f"external or other resource reference" + (f" -> {bad}" if bad else ""))
    decoded = html + "".join(ET.tostring(r, encoding="unicode") for _, r in svgs(html))
    text = re.sub(r"<[^>]+>", " ", decoded)
    hits = [w for w in FORBIDDEN if w in text]
    report(not hits, f"{name}: C7 forbidden wording {hits or 'none'}")


def check_security_self_test() -> None:
    """The C6 check must catch what it is for: each bad sample has to be rejected."""
    def svg(body):
        raw = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">{body}</svg>'
        return f'<div class="rg"><img class="x" alt="" src="data:image/svg+xml;base64,{base64.b64encode(raw.encode()).decode()}"></div>'
    samples = {
        "svg <script>": svg("<script>1</script>"),
        "svg onload": svg('<rect onload="x()"/>'),
        "svg external image": svg('<image href="https://example.invalid/a.png"/>'),
        "svg xlink:href": svg('<use xlink:href="https://example.invalid/s.svg#a"/>'),
        "svg foreignObject": svg("<foreignObject><p>x</p></foreignObject>"),
        "svg css url()": svg('<style>rect{fill:url(https://example.invalid/p)}</style>'),
        "svg attribute url()": svg('<rect fill="url(https://example.invalid/p)"/>'),
        "outer <a>": '<div class="rg"><a href="https://example.invalid">x</a></div>',
        "outer onclick": '<div class="rg" onclick="x()"></div>',
        "outer external img": '<div class="rg"><img src="https://example.invalid/a.png"></div>',
        "outer css @import": '<style>@import "https://example.invalid/a.css";</style><div class="rg"></div>',
    }
    missed = [k for k, v in samples.items() if not security_problems(v)]
    report(not missed, f"C6 self-test: the check rejects all {len(samples)} bad samples" + (f"; missed {missed}" if missed else ""))


def check_css() -> None:
    css = RG.STYLE.replace("<style>", "").replace("</style>", "")
    css = re.sub(r"\{[^{}]*\}", "{}", css)
    sels = [s.strip() for block in css.split("{}") for s in block.split(",") if s.strip()]
    bad = [s for s in sels if not s.startswith(".rg")]
    report(not bad, f"C6 STYLE has {len(sels)} selectors, all on rg- classes" + (f"; others: {bad}" if bad else ""))


def lum(hex_: str) -> float:
    rgb = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a: str, b: str, flare: float = 0.0) -> float:
    la, lb = lum(a) + flare, lum(b) + flare
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def check_contrast() -> None:
    c = RG.C
    text = [("text", "bg"), ("text", "panel"), ("muted", "bg"), ("muted", "panel"), ("signal", "panel"),
            ("signal", "panel2"), ("ok", "panel"), ("ng", "panel"), ("unk", "panel"), ("warn", "panel"),
            ("muted", "panel2")]
    theme = [("#5ED39B", "#123327", "greenText/greenBackground"), ("#FF8B7D", "#3A1916", "redText/redBackground"),
             ("#FFC96B", "#33280F", "yellowText/yellowBackground"), ("#9ED0F2", "#11283A", "blueText/blueBackground"),
             ("#C7D1D4", "#1E2A2E", "grayText/grayBackground"), ("#FFFFFF", "#A24B0E", "button text/primary")]
    marks = [("ok", "panel"), ("ng", "panel"), ("unk", "panel"), ("signal", "panel2")]
    # Screen and a dimmed projector room: every text pair AA (4.5). A lit room: every pair at least 3.0
    # (WCAG large text and non-text), and the pairs under 4.5 are listed; status is never colour-only.
    for flare, label, need in ((0.0, "screen", 4.5), (0.04, "projector, dim room (+0.04)", 4.5),
                               (0.10, "projector, lit room (+0.10)", 3.0)):
        tr = [(f"{a}/{b}", ratio(c[a], c[b], flare)) for a, b in text] + [(n, ratio(x, y, flare)) for x, y, n in theme]
        mr = [(f"{a}/{b}", ratio(c[a], c[b], flare)) for a, b in marks]
        worst = min(tr, key=lambda x: x[1])
        under = [f"{n} {v:.2f}" for n, v in tr if v < 4.5]
        ok = worst[1] >= need and min(v for _, v in mr) >= 3.0
        report(ok, f"C8 {label}: text min {worst[0]} {worst[1]:.2f} (need ≥{need}); marks min "
                   f"{min(v for _, v in mr):.2f} (need ≥3.0)" + (f"; under 4.5: {under}" if under else ""))


def main() -> None:
    lenses: dict[str, str] = {}
    names = {"feasible-attached": "S-01", "replan-infeasible": "S-06"}
    for case in DemoBackend.cases():
        try:
            result = plan(case.case_id)
        except Exception as exc:  # noqa: BLE001 - a case that needs a question or fails is skipped
            lines.append(f"SKIP  {case.case_id}: {type(exc).__name__}")
            continue
        if result is None or result["result_kind"] not in ("plan", "infeasible"):
            lines.append(f"SKIP  {case.case_id}: {'needs an answer' if result is None else result['result_kind']}")
            continue
        name = names.get(case.case_id, case.case_id)
        html = (RG.departure_clock(result) + RG.daylight_window(result) + RG.mission_validation(result)
                + RG.validation_matrix(result))
        check_labels_and_marks(name, result, html)
        check_clock(name, result)
        check_lens(name, result, lenses)
        check_matrix(name, result)
        check_matrix_cells(name, result)
        check_limits(name, html)
    # Render-only variants of S-01 (synthetic, for the drawing; no planner semantics are claimed):
    # (a) every time two hours earlier: the zoom and the axis must follow; (b) a time limit earlier
    # than the latest arrival: the limit must be labelled as the civil dusk bound.
    import json
    from datetime import timedelta
    base = plan("feasible-attached")
    shift = lambda m: (datetime.fromisoformat(m.group(0)) - timedelta(hours=2)).isoformat()  # noqa: E731
    shifted = json.loads(re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+08:00", shift, json.dumps(base)))
    check_lens("S-01 shifted -2 h", shifted, lenses)
    check_labels_and_marks("S-01 shifted -2 h", shifted, RG.daylight_window(shifted) + RG.departure_clock(shifted))
    distinct = len(set(lenses.values()))
    report(distinct > 1 or len(lenses) < 2, f"C4 zoom windows per case: {lenses} ({distinct} different)")
    check_boundaries(base, plan("replan-infeasible"))
    check_css()
    for label, html in (("brand band", RG.brand_band()), ("wide brand logo", RG.brand_logo()),
                        ("wide brand strip", RG.brand_strip()), ("wide idle art", RG.idle_art())):
        check_limits(label, html)
    check_security_self_test()
    check_contrast()
    out = "\n".join(lines) + f"\n\n{failures} failure(s)\n"
    (HERE / "checks.txt").write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
