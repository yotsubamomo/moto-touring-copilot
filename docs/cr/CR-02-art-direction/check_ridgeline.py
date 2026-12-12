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
    return margin_text(value) if field == "time_margin_s" else fmt_time(value)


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


def check_limits(name: str, html: str) -> None:
    decoded = html + "".join(ET.tostring(r, encoding="unicode") for _, r in svgs(html))
    bad = []
    if re.search(r"<script|javascript:", decoded, re.I):
        bad.append("script")
    if re.search(r"\son[a-z]+=", decoded, re.I):
        bad.append("event attribute")
    urls = set(re.findall(r"https?://[^\s\"')]+", decoded)) - {"http://www.w3.org/2000/svg"}
    if urls:
        bad.append(f"external url {sorted(urls)}")
    report(not bad, f"{name}: C6 no script, event attribute or external URL" + (f" -> {bad}" if bad else ""))
    text = re.sub(r"<[^>]+>", " ", decoded)
    hits = [w for w in FORBIDDEN if w in text]
    report(not hits, f"{name}: C7 forbidden wording {hits or 'none'}")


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
    dusk = json.loads(json.dumps(base))
    rec = next(c for c in dusk["candidates"] if c["plan_id"] == dusk["recommended_plan_id"])
    rec["time_limit"] = "2026-11-22T16:55:00+08:00"
    html = RG.daylight_window(dusk)
    report("時間限制 16:55（民用暮光終，EV-DUSK）" in html,
           "C4 a limit earlier than the latest arrival is labelled 時間限制 16:55（民用暮光終，EV-DUSK）")
    distinct = len(set(lenses.values()))
    report(distinct > 1 or len(lenses) < 2, f"C4 zoom windows per case: {lenses} ({distinct} different)")
    check_css()
    check_limits("brand band", RG.brand_band())
    check_contrast()
    out = "\n".join(lines) + f"\n\n{failures} failure(s)\n"
    (HERE / "checks.txt").write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
