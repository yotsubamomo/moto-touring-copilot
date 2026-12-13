"""CR-02 MVP+: the Presentation Module `app/mtc_app/visual.py` (SPEC-APP v1.1, derivation-spec-app §14).

AC-1 to AC-10 and AC-13 of `docs/cr/CR-02-mvp-plus.md` §6, and V-4, V-5 of
`docs/governance/records/decisions/derivation-mvp-plus-impl.md` §5.1, on the module's functions
directly (commit A). The checks follow the accepted PoC check (`docs/cr/CR-02-art-direction/
check_ridgeline.py`, C1 to C8), made stricter where noted. Everything is synthetic: the PlanResult
dicts come from the demo backend (`test_app_results.demo_result`) and render-only variants of them;
no real API, no LLM, no network and no private data is used (the network guard of
`tests/app_support.py` is on for every test).
"""
from __future__ import annotations

import ast
import base64
import copy
import json
import math
import re
import tomllib
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from html import unescape

import pytest

from app_support import APP_DIR, RESULTS, ROOT, apptest_socketpair, assert_committed_lf, no_network_no_llm
from moto_copilot.plan import fmt_time

import mtc_app.results as R
import mtc_app.texts as T
import mtc_app.visual as V
import mtc_demo.backend as DB
import test_app_results as TR

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

VISUAL_PY = APP_DIR / "mtc_app" / "visual.py"
CONFIG_FILE = ROOT / ".streamlit" / "config.toml"
RECORD = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-app.md"
NS = "{http://www.w3.org/2000/svg}"
TOLERANCE_PX = 0.6                                                      # AC-2
# The demo cases whose result is `plan` or `infeasible` (checked against DEMO_PLAN_CASES below).
PLAN_CASES = ["feasible-attached", "conditional-rejected", "round-trip-break-direction", "replan-found",
              "replan-infeasible", "target-gpx", "default-margin", "coverage-zero"]
DRAWN_STATE = {"PASS": "ok", "FAIL": "ng", "UNKNOWN": "unk"}


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for every test: `no_network_no_llm` with the loopback-only socketpair; the demo clock is
    fixed (as `test_app_results.guard`)."""
    monkeypatch.setattr(DB, "_default_clock", lambda: TR.NOW)
    RESULTS.clear()
    yield
    RESULTS.clear()


# ================================================================ helpers

def result_of(case_id: str) -> dict:
    return TR.demo_result(case_id)[0]


def s01() -> dict:
    return result_of("feasible-attached")


def s06() -> dict:
    return result_of("replan-infeasible")


def dt(value) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(value)


def components(result: dict) -> dict[str, str]:
    return {"clock": V.departure_clock(result), "day": V.daylight_window(result),
            "mission": V.mission_validation(result), "matrix": V.validation_matrix(result)}


def all_html(result: dict) -> str:
    return "".join(components(result).values())


IMG = re.compile(r'<img class="([^"]*)" alt="([^"]*)" src="data:image/svg\+xml;base64,([^"]+)">')


def images(html: str) -> list[tuple[str, str, ET.Element]]:
    """(class, alt, decoded SVG root) of every image of an output."""
    return [(cls, unescape(alt), ET.fromstring(base64.b64decode(data).decode("utf-8")))
            for cls, alt, data in IMG.findall(html)]


def image(html: str, cls: str) -> tuple[str, ET.Element]:
    found = [(alt, root) for c, alt, root in images(html) if c == cls]
    assert len(found) == 1, (cls, len(found))
    return found[0]


def decoded(html: str) -> str:
    """The outer HTML plus the text of every decoded SVG (for wording checks)."""
    return html + "".join(ET.tostring(root, encoding="unicode") for _, _, root in images(html))


def svg_text(root: ET.Element) -> list[str]:
    return ["".join(t.itertext()) for t in root.iter(NS + "text")]


def shown(result: dict):
    """The recommended or representative candidate, found here without `visual`."""
    if result["recommended_plan_id"] is not None:
        plan_id = result["recommended_plan_id"]
    else:
        report = result.get("infeasibility_report")
        if report is None or report["representative"] is None:
            return None
        plan_id = report["representative"]["plan_id"]
    (found,) = [c for c in result["candidates"] if c["plan_id"] == plan_id]
    return found


def last_round(result: dict) -> list[dict]:
    if not result["candidates"]:
        return []
    top = max(c["round_index"] for c in result["candidates"])
    return sorted((c for c in result["candidates"] if c["round_index"] == top), key=lambda c: c["departure_time"])


def resolve(result: dict, src: str):
    """(field, value) of a `data-src`: `cand.<field>` or `candidates[<plan_id>].<field>`."""
    m = re.fullmatch(r"(cand|candidates\[([^\]]+)\])\.(\w+)", src)
    assert m, src
    if m.group(1) == "cand":
        obj = shown(result)
    else:
        (obj,) = [c for c in result["candidates"] if str(c["plan_id"]) == m.group(2)]
    return m.group(3), obj[m.group(3)], obj


def expected_text(field: str, value) -> str:
    if field == "time_margin_s":
        return R.margin_text(value)
    return T.LABEL_NONE if value is None else fmt_time(value)


def rule_of(candidate: dict, rule_id: int) -> str:
    (found,) = [r["result"] for r in candidate["rule_results"] if r["rule_id"] == rule_id]
    return found


def floor15(t: datetime) -> datetime:
    m = (t.hour * 60 + t.minute) // 15 * 15
    return t.replace(hour=m // 60, minute=m % 60, second=0, microsecond=0)


def ceil15(t: datetime) -> datetime:
    f = floor15(t)
    return f if f == t else f + timedelta(minutes=15)


def set_time(iso: str, hhmm: str) -> str:
    return iso[:11] + hhmm + ":00" + iso[19:]


def with_n_candidates(base: dict, n: int) -> dict:
    """S-01 with `n` last-round candidates: the recommended one and n-1 copies of it every 5 minutes
    from 06:00 (render-only; no planner semantics are claimed)."""
    r = copy.deepcopy(base)
    rec = shown(r)
    top = max(c["round_index"] for c in r["candidates"])
    others = []
    start = dt(rec["departure_time"]).replace(hour=6, minute=0)
    for i in range(n - 1):
        x = copy.deepcopy(rec)
        x["plan_id"] = f"v{i:03d}"
        x["departure_time"] = (start + timedelta(minutes=5 * i)).isoformat()
        others.append(x)
    rec["round_index"] = top
    for x in others:
        x["round_index"] = top
    r["candidates"] = [rec] + others
    r["evaluation"]["step_min"] = 5
    return r


# ================================================================ the cases

def test_the_cases_are_every_plan_and_infeasible_demo_case():
    kinds = {case_id: result_of(case_id)["result_kind"] for case_id in TR.DEMO_PLAN_CASES}
    assert sorted(PLAN_CASES) == sorted(c for c, k in kinds.items() if k in ("plan", "infeasible"))
    assert kinds["feasible-attached"] == "plan" and kinds["replan-infeasible"] == "infeasible"
    assert len(last_round(s01())) == 44 and len(last_round(s06())) == 44


# ================================================================ AC-1 (C1): data labels

def check_labels(result: dict) -> int:
    """Every `tspan` names its field and shows the product's formatting of it; outside its tspans a
    drawing's label has no digit (no value is written without its `data-src`; stricter than C1)."""
    n = 0
    for _, html in components(result).items():
        for _, _, root in images(html):
            for text in root.iter(NS + "text"):
                spans = list(text.iter(NS + "tspan"))
                for span in spans:
                    field, value, _ = resolve(result, span.get("data-src"))
                    assert span.text == expected_text(field, value), (span.get("data-src"), span.text)
                    n += 1
                if text.get("class") == "ax":
                    continue
                rest = (text.text or "") + "".join(s.tail or "" for s in spans)
                for name in T.RULE_NAMES.values():
                    rest = rest.replace(name, "")
                assert not re.search(r"\d", rest), rest
    return n


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac1_every_data_label_shows_its_field(case_id):
    assert check_labels(result_of(case_id)) >= 3


# ================================================================ AC-2 (C2): data marks on their time

def check_marks(result: dict) -> int:
    n = 0
    html = V.departure_clock(result)
    if html:
        _, root = image(html, "rg-clock")
        t0, t1 = (dt(v) for v in root.get("data-axis").split(","))
        cx, cy = (float(v) for v in root.get("data-dial").split(","))
        for el in root.iter(NS + "line"):
            if not el.get("data-src"):
                continue
            _, value, _ = resolve(result, el.get("data-src"))
            want = math.pi * (1 - (dt(value) - t0).total_seconds() / (t1 - t0).total_seconds())
            for x, y in ((float(el.get("x1")), float(el.get("y1"))), (float(el.get("x2")), float(el.get("y2")))):
                radius = math.hypot(x - cx, cy - y)
                if radius < 1:                                     # the pointer starts at the centre
                    continue
                assert abs(math.atan2(cy - y, x - cx) - want) * radius <= TOLERANCE_PX, el.get("data-src")
            n += 1
    html = V.daylight_window(result)
    if html:
        _, root = image(html, "rg-day")
        z0, z1, left, right = root.get("data-axis").split(",")
        d0, d1, _, _ = root.get("data-day-axis").split(",")
        left, right = float(left), float(right)

        def at(t, a0, a1) -> float:
            return left + (dt(t) - dt(a0)).total_seconds() / (dt(a1) - dt(a0)).total_seconds() * (right - left)

        for el in root.iter():
            tag = el.tag.split("}")[-1]
            if not el.get("data-src") or tag == "tspan":
                continue
            field, value, obj = resolve(result, el.get("data-src"))
            if tag == "line":
                assert float(el.get("x1")) == float(el.get("x2"))
                assert abs(float(el.get("x1")) - at(value, z0, z1)) <= TOLERANCE_PX
            else:
                x, w, y = float(el.get("x")), float(el.get("width")), float(el.get("y"))
                if y < 24:                                         # a tick on the whole-day axis
                    assert field == "departure_time" and abs(x + w / 2 - at(value, d0, d1)) <= TOLERANCE_PX
                elif field == "departure_time":                    # a departure without arrivals
                    assert abs(x + w / 2 - at(value, z0, z1)) <= TOLERANCE_PX
                else:                                              # a ride: departure to arrival
                    assert abs(x - at(obj["departure_time"], z0, z1)) <= TOLERANCE_PX
                    assert abs(x + w - at(value, z0, z1)) <= TOLERANCE_PX
            n += 1
    return n


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac2_every_data_mark_sits_on_its_time(case_id):
    result = result_of(case_id)
    assert check_marks(result) >= 2 * len(last_round(result))


# ================================================================ AC-3 (C3): the Departure Clock

def expected_counts(rows: list[dict]) -> str:
    words = {"FEASIBLE": "可行", "CONDITIONAL": "有條件可行", "INFEASIBLE": "不可行"}
    k = {s: sum(c["plan_status"] == s for c in rows) for s in words}
    return "、".join(f"{words[s]} {k[s]} 個" for s in words if k[s])


def expected_clock_alt(result: dict) -> str:
    rows = last_round(result)
    first, last = fmt_time(rows[0]["departure_time"]), fmt_time(rows[-1]["departure_time"])
    alt = (f'出發時鐘：候選出發時間 {first} 到 {last}，每 {result["evaluation"]["step_min"]} 分鐘，'
           f'共 {len(rows)} 個；{expected_counts(rows)}')
    cand = shown(result)
    if cand is not None:
        who = "推薦" if result["recommended_plan_id"] is not None else "代表性失敗候選"
        alt += f'；{who} {fmt_time(cand["departure_time"])}'
        if cand.get("time_limit"):
            alt += f'；時間限制 {fmt_time(cand["time_limit"])}'
    return alt + "。"


def ticks(root: ET.Element, cx: float, cy: float) -> list[ET.Element]:
    return [e for e in root.iter(NS + "line") if (e.get("data-src") or "").endswith(".departure_time")
            and not (float(e.get("x1")) == cx and float(e.get("y1")) == cy)]


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac3_the_clock_has_one_tick_per_candidate_and_states_them(case_id):
    result = result_of(case_id)
    rows = last_round(result)
    html = V.departure_clock(result)
    alt, root = image(html, "rg-clock")
    cx, cy = (float(v) for v in root.get("data-dial").split(","))
    found = ticks(root, cx, cy)
    assert len(found) == len(rows)
    assert sorted(str(resolve(result, e.get("data-src"))[2]["plan_id"]) for e in found) == \
        sorted(str(c["plan_id"]) for c in rows)
    t0, t1 = (dt(v) for v in root.get("data-axis").split(","))
    assert all(t0 <= dt(c["departure_time"]) <= t1 for c in rows)
    assert alt == expected_clock_alt(result)
    first, last = fmt_time(rows[0]["departure_time"]), fmt_time(rows[-1]["departure_time"])
    caption = (f'候選 {first}–{last}・每 {result["evaluation"]["step_min"]} 分鐘・共 {len(rows)} 個'
               f'（{expected_counts(rows)}）')
    assert f'<p class="rg-cap">{caption}</p>' in html
    assert '<p class="rg-k">DEPARTURE CLOCK</p>' in html


def test_ac3_the_s01_alt_is_the_record_example_form():
    alt, _ = image(V.departure_clock(s01()), "rg-clock")
    assert alt.startswith("出發時鐘：候選出發時間 ") and "，每 15 分鐘，共 44 個；" in alt and alt.endswith("。")


# ================================================================ AC-4 (C4): the zoom and the limit's source

def drawn_extra(result: dict) -> list[dict]:
    cand = shown(result)
    return [c for c in last_round(result) if c is not cand and c.get("eta_safe_end")
            and rule_of(c, 1) == "FAIL"][:3]


def expected_lens(result: dict) -> tuple[datetime, datetime]:
    cand = shown(result)
    drawn = [cand] + drawn_extra(result)
    starts = [dt(c["departure_time"]) for c in drawn]
    ends = [dt(c[k]) for c in drawn for k in ("eta_typ_end", "eta_safe_end") if c.get(k)]
    ends += [dt(v) for v in (cand.get("time_limit"), result["adopted_conditions"].get("latest_arrival")) if v]
    ends = ends or starts
    return floor15(min(starts)) - timedelta(minutes=15), ceil15(max(ends)) + timedelta(minutes=15)


def lens(html: str) -> tuple[datetime, datetime]:
    _, root = image(html, "rg-day")
    z0, z1, _, _ = root.get("data-axis").split(",")
    return dt(z0), dt(z1)


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac4_the_zoom_comes_from_the_data_and_holds_every_time_it_draws(case_id):
    result = result_of(case_id)
    html = V.daylight_window(result)
    z0, z1 = lens(html)
    assert (z0, z1) == expected_lens(result)
    assert z0.minute % 15 == 0 and z1.minute % 15 == 0 and z0.second == z1.second == 0
    cand = shown(result)
    for c in [cand] + drawn_extra(result):
        for key in ("departure_time", "eta_typ_end", "eta_safe_end", "time_limit"):
            if c.get(key) and (key != "time_limit" or c is cand):
                assert z0 <= dt(c[key]) <= z1, key
    assert f'<p class="rg-k">DAYLIGHT WINDOW・放大 {fmt_time(z0)}–{fmt_time(z1)}</p>' in html


def test_ac4_the_zoom_moves_with_the_data():
    base = s01()
    shift = lambda m: (dt(m.group(0)) - timedelta(hours=2)).isoformat()  # noqa: E731
    pattern = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+08:00"
    shifted = json.loads(re.sub(pattern, shift, json.dumps(base)))
    (a0, a1), (b0, b1) = lens(V.daylight_window(base)), lens(V.daylight_window(shifted))
    assert (b0, b1) == (a0 - timedelta(hours=2), a1 - timedelta(hours=2))
    assert check_labels(shifted) and check_marks(shifted)
    lenses = {case_id: lens(V.daylight_window(result_of(case_id))) for case_id in PLAN_CASES}
    assert len({(fmt_time(a), fmt_time(b)) for a, b in lenses.values()}) > 1        # no fixed window


def limit_label(html: str) -> str:
    _, root = image(html, "rg-day")
    (found,) = [t for t in svg_text(root) if t.startswith("時間限制 ")]
    return found


@pytest.mark.parametrize("change, want", [
    ("equal", "時間限制 {latest}（等於最晚抵達時間）"),
    ("earlier", "時間限制 {limit}（早於最晚抵達時間：民用暮光終，EV-DUSK）"),
    ("later", "時間限制 {limit}"),
    ("no latest arrival", "時間限制 {limit}"),
])
def test_ac4_d9_the_time_limit_is_labelled_by_its_comparison_with_the_latest_arrival(change, want):
    r = s01()
    cand = shown(r)
    latest = r["adopted_conditions"]["latest_arrival"]
    assert latest
    if change == "equal":
        cand["time_limit"] = latest
    elif change == "earlier":
        cand["time_limit"] = (dt(latest) - timedelta(minutes=5)).isoformat()
    elif change == "later":
        cand["time_limit"] = (dt(latest) + timedelta(minutes=10)).isoformat()
    else:
        r["adopted_conditions"]["latest_arrival"] = None
    label = want.format(latest=fmt_time(latest), limit=fmt_time(cand["time_limit"]))
    html = V.daylight_window(r)
    assert limit_label(html) == label
    alt, _ = image(html, "rg-day")
    assert alt.startswith(f"日照窗：{label}；")
    assert check_labels(r) and check_marks(r)


# ================================================================ AC-5 (C5): the matrix, cell by cell

ROW = re.compile(r'<span class="rg-r">([^<]*)</span><div class="rg-cells" style="([^"]*)">(.*?)</div>'
                 r'<span class="rg-tot">([^<]*)</span>')
CELL = re.compile(r'<i class="rg-c (\w+)( sel)?" data-plan="([^"]*)" data-dep="([^"]*)" data-rule="(\d)" '
                  r'data-res="(\w+)" data-col="(\d+)"></i>')


def check_matrix(result: dict) -> int:
    """AC-5: rows are rules 1 to 4 with the product's names; one cell per last-round candidate in
    departure order, the same order in every row; each cell's candidate, departure, rule, result,
    column and drawn state equal the source; only the shown candidate's column is marked; each row's
    counts add up to the candidates and, for `infeasible`, its FAIL count is `fail_counts`."""
    html = V.validation_matrix(result)
    rows = last_round(result)
    cand = shown(result)
    found = ROW.findall(html)
    assert [unescape(name) for name, *_ in found] == [T.RULE_NAMES[i] for i in (1, 2, 3, 4)]
    orders, cells_seen = [], 0
    for rule_id, (_, style, body, total) in zip((1, 2, 3, 4), found):
        assert style == f"grid-template-columns:repeat({len(rows)},minmax(0,1fr))"
        cells = CELL.findall(body)
        assert len(cells) == len(rows) and body == "".join(m.group(0) for m in CELL.finditer(body))
        orders.append([unescape(c[2]) for c in cells])
        k = {"PASS": 0, "FAIL": 0, "UNKNOWN": 0}
        for col, (state, mark, plan_id, dep, rule, res, col_s) in enumerate(cells):
            src = rows[col]
            want = rule_of(src, rule_id)
            assert unescape(plan_id) == str(src["plan_id"]) and dep == fmt_time(src["departure_time"])
            assert int(rule) == rule_id and res == want and state == DRAWN_STATE[want] and int(col_s) == col
            assert bool(mark) == (src is cand)
            k[want] += 1
            cells_seen += 1
        assert sum(k.values()) == len(rows)
        assert total == f"FAIL {k['FAIL']}" + (f"・UNKNOWN {k['UNKNOWN']}" if k["UNKNOWN"] else "")
        report = result.get("infeasibility_report")
        if result["result_kind"] == "infeasible" and report is not None:
            assert k["FAIL"] == report["fail_counts"][f"rule_{rule_id}"]
    assert all(o == [str(c["plan_id"]) for c in rows] for o in orders)
    assert f'VALIDATION MATRIX・<b>各規則的 FAIL 統計（共 {len(rows)} 個候選）</b>' in html
    return cells_seen


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac5_every_matrix_cell_is_its_rule_result(case_id):
    result = result_of(case_id)
    assert check_matrix(result) == 4 * len(last_round(result))


def test_ac5_s01_and_s06_have_176_cells_and_s06_counts_are_fail_counts():
    assert check_matrix(s01()) == 176 and check_matrix(s06()) == 176
    counts = V.matrix_counts(s06())
    assert {f"rule_{i}": counts[i]["FAIL"] for i in (1, 2, 3, 4)} == \
        {k: v for k, v in s06()["infeasibility_report"]["fail_counts"].items() if k in
         ("rule_1", "rule_2", "rule_3", "rule_4")}


# ================================================================ AC-6 (C6): no script, no resource, rg- CSS

ALLOWED_TAGS = {"div", "p", "b", "span", "i", "img", "style"}
SVG_BAD_TAGS = {"script", "foreignObject", "image", "use", "a", "iframe", "object", "embed", "animate", "set",
                "title"}


def security_problems(html: str) -> list[str]:
    """AC-6 on the outer HTML, the Base64-decoded SVG and both CSS: no script, event attribute or
    javascript:; no external or other resource reference (href, src, url(), @import, image, use,
    foreignObject); every image an SVG data URI; only the PG-2 (a) outer tags; and (CL-MVP-5) no
    title attribute or SVG title element."""
    bad = []
    css_blocks = re.findall(r"<style>(.*?)</style>", html, re.S)
    outer = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
    tags = set(re.findall(r"<([a-zA-Z][\w:-]*)", outer))
    if tags - ALLOWED_TAGS:
        bad.append(f"outer tags {sorted(tags - ALLOWED_TAGS)}")
    for attr, val in re.findall(r'\s([\w:-]+)="([^"]*)"', outer):
        a = attr.lower()
        if a.startswith("on"):
            bad.append(f"outer event attribute {attr}")
        if a in ("href", "xlink:href", "action", "formaction", "srcset", "background", "poster", "title"):
            bad.append(f"outer {attr}")
        if a == "src" and not val.startswith("data:image/svg+xml;base64,"):
            bad.append(f"outer src {val[:40]}")
        if a == "style" and re.search(r"url\(|expression|@import|javascript:", val, re.I):
            bad.append("outer inline style reference")
    if re.search(r"\son\w+\s*=", outer, re.I):
        bad.append("outer event attribute")
    for data in re.findall(r'src="data:image/svg\+xml;base64,([^"]+)"', outer):
        svg = base64.b64decode(data).decode("utf-8")
        if re.search(r"<script|javascript:|<!ENTITY|<!DOCTYPE", svg, re.I):
            bad.append("svg script/entity")
            continue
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
                if a == "title":
                    bad.append("svg title attribute")
                if re.search(r"url\((?!#)", val):
                    bad.append(f"svg url() in {a}")
        css_blocks += [s.text or "" for s in root.iter(NS + "style")]
        urls = set(re.findall(r"https?://[^\s\"')<]+", svg)) - {"http://www.w3.org/2000/svg"}
        if urls:
            bad.append(f"svg url {sorted(urls)}")
    for css in css_blocks:
        if re.search(r"url\((?!#)|@import|expression\(|javascript:|behavior:", css, re.I):
            bad.append("css resource or script")
    if re.search(r"javascript:|<script", outer, re.I):
        bad.append("outer script")
    if re.findall(r"https?://", outer):
        bad.append("outer url")
    return bad


def bad_svg(body: str) -> str:
    raw = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">{body}</svg>'
    return f'<div class="rg"><img class="x" alt="" src="data:image/svg+xml;base64,{base64.b64encode(raw.encode()).decode()}"></div>'


BAD_SAMPLES = {
    "svg <script>": bad_svg("<script>1</script>"),
    "svg onload": bad_svg('<rect onload="x()"/>'),
    "svg external image": bad_svg('<image href="https://example.invalid/a.png"/>'),
    "svg xlink:href": bad_svg('<use xlink:href="https://example.invalid/s.svg#a"/>'),
    "svg foreignObject": bad_svg("<foreignObject><p>x</p></foreignObject>"),
    "svg css url()": bad_svg("<style>rect{fill:url(https://example.invalid/p)}</style>"),
    "svg attribute url()": bad_svg('<rect fill="url(https://example.invalid/p)"/>'),
    "outer <a>": '<div class="rg"><a href="https://example.invalid">x</a></div>',
    "outer onclick": '<div class="rg" onclick="x()"></div>',
    "outer external img": '<div class="rg"><img src="https://example.invalid/a.png"></div>',
    "outer css @import": '<style>@import "https://example.invalid/a.css";</style><div class="rg"></div>',
    # beyond the 11 of the CR
    "outer javascript: link": '<div class="rg"><span style="x" data-x="javascript:alert(1)"></span></div>',
    "outer inline style url()": '<div class="rg" style="background:url(https://example.invalid/p)"></div>',
    "outer non-svg data image": '<div class="rg"><img src="data:image/png;base64,AAAA"></div>',
    "outer title attribute": '<div class="rg"><i class="rg-c ok" title="06:00 PASS"></i></div>',
    "svg title element": bad_svg("<title>06:00 PASS</title>"),
    "svg <a>": bad_svg('<a href="#x"><rect/></a>'),
    "outer iframe": '<div class="rg"><iframe></iframe></div>',
}


def test_ac6_the_check_rejects_every_bad_sample():
    missed = [name for name, html in BAD_SAMPLES.items() if not security_problems(html)]
    assert not missed and len(BAD_SAMPLES) >= 11


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac6_the_components_have_no_script_no_resource_and_only_their_tags(case_id):
    html = V.STYLE + all_html(result_of(case_id))
    assert security_problems(html) == []
    assert len(images(html)) >= 3 and len(IMG.findall(html)) == html.count("<img ")


def test_ac6_the_brand_elements_have_no_script_no_resource_and_no_words():
    for html in (V.brand_band(), V.brand_logo(), V.brand_strip(), V.idle_art()):
        assert security_problems(V.STYLE + html) == []
        assert 'aria-hidden="true"' in html.split(">", 1)[0]
        assert all(alt == "" for _, alt, _ in images(html))
        assert all(not svg_text(root) for _, _, root in images(html))
        assert re.sub(r"<[^>]+>", "", html) == ""


def test_ac6_the_style_selects_only_rg_classes():
    css = V.STYLE.removeprefix("<style>").removesuffix("</style>")
    css = re.sub(r"\{[^{}]*\}", "{}", css)
    selectors = [s.strip() for block in css.split("{}") for s in block.split(",") if s.strip()]
    assert selectors and all(s.startswith(".rg") for s in selectors), [s for s in selectors if not s.startswith(".rg")]
    for selector in selectors:
        for word in re.findall(r"[.#\[]?[\w-]+", selector):
            assert not word.startswith(("#", "[", ".st", ".stApp")) and "testid" not in word, selector
            if word.startswith("."):
                assert word.startswith(".rg") or word in (".ok", ".ng", ".unk", ".sel"), selector
    assert "data-testid" not in V.STYLE and "url(" not in V.STYLE and "@import" not in V.STYLE


def test_ac6_st_html_is_called_once_with_the_body_only():
    tree = ast.parse(VISUAL_PY.read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "html"]
    assert len(calls) == 1
    (call,) = calls
    assert isinstance(call.func.value, ast.Name) and call.func.value.id == "st"
    assert len(call.args) == 1 and call.keywords == []
    source = VISUAL_PY.read_text(encoding="utf-8")
    for word in ("unsafe_allow_javascript", "unsafe_allow_html", "<script", "javascript:", "session_state",
                 "st.markdown", "st.write", "components.v1"):
        assert word not in source, word


# ================================================================ AC-7, V-5: st.html only in visual.py

V5_FILES = ([APP_DIR / "main.py", APP_DIR / "demo.py"] + sorted((APP_DIR / "mtc_app").glob("*.py"))
            + sorted((APP_DIR / "mtc_demo").glob("*.py")))
V5_NAMES = {"html", "components", "unsafe_allow_html", "unsafe_allow_javascript"}
VISUAL_FORBIDDEN_NAMES = (TR.FORBIDDEN_NAMES - {"html"}) | {"components", "unsafe_allow_javascript"}


def test_v5_no_other_app_file_names_html_components_or_unsafe_allow():
    others = [p for p in V5_FILES if p != VISUAL_PY]
    assert len(others) == len(V5_FILES) - 1 and APP_DIR / "mtc_app" / "page.py" in others
    for path in others:
        source = path.read_text(encoding="utf-8")
        found = set(TR._names(ast.parse(source))) & V5_NAMES
        assert not found, (path.name, found)
        for word in ("st.html", "unsafe_allow", "components.v1"):
            assert word not in source, (path.name, word)


def test_v5_the_visual_module_has_its_own_forbidden_names_and_imports():
    assert "html" not in VISUAL_FORBIDDEN_NAMES and {"components", "unsafe_allow_javascript"} <= VISUAL_FORBIDDEN_NAMES
    assert VISUAL_FORBIDDEN_NAMES == (TR.FORBIDDEN_NAMES - {"html"}) | {"components", "unsafe_allow_javascript"}
    tree = ast.parse(VISUAL_PY.read_text(encoding="utf-8"))
    found = set(TR._names(tree)) & VISUAL_FORBIDDEN_NAMES
    assert not found, found
    assert not [n for n in ast.walk(tree) if isinstance(n, (ast.ExceptHandler, ast.Try))]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [("." * node.level) + (node.module or "")]
        else:
            continue
        for module in modules:
            assert (module == "__future__" or module.split(".")[0] in TR.STDLIB or module == "streamlit"
                    or module == "." or module == "moto_copilot.plan"), module


# The fields `visual.py` reads: those of §14.5 and the keys that lead to them (F: only the result).
VISUAL_FIELDS = {"result_kind", "recommended_plan_id", "infeasibility_report", "representative", "plan_id",
                 "candidates", "departure_time", "eta_typ_end", "eta_safe_end", "time_limit", "time_margin_s",
                 "plan_status", "rule_results", "rule_id", "result", "adopted_conditions", "latest_arrival",
                 "evaluation", "step_min", "explanation", "rule5"}


def test_pg2_f_the_module_reads_only_the_fields_of_14_5():
    reads = {r for r in TR._field_reads(ast.parse(VISUAL_PY.read_text(encoding="utf-8"))) if isinstance(r, str)}
    reads -= set(V.C) | {"PASS", "FAIL", "UNKNOWN"}            # its colour tokens and its own count table
    assert reads <= VISUAL_FIELDS, reads - VISUAL_FIELDS
    assert not [r for r in reads if "dusk" in r or "twilight" in r or "sun" in r]


# ================================================================ AC-8 (C7): wording

WORDING = TR.FORBIDDEN_WORDING + ("P50",)


def wording_problems(text: str) -> list[str]:
    hits = [w for w in WORDING if w != "警特報" and w in text]
    if "警特報" in re.sub(r"不是[^。]*警特報", "", text):
        hits.append("警特報")
    return hits


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac8_no_forbidden_wording_in_the_output_its_svg_text_or_alt(case_id):
    html = all_html(result_of(case_id))
    text = decoded(html) + "".join(alt for _, alt, _ in images(html))
    assert wording_problems(text) == []


def test_ac8_no_forbidden_wording_in_the_module_or_the_tx_vis_texts():
    for text in TR._module_strings(VISUAL_PY):
        assert wording_problems(text) == [], text
    for name in dir(T):
        if name.startswith("TX_VIS_"):
            value = getattr(T, name)
            values = value.values() if hasattr(value, "values") else value if isinstance(value, tuple) else [value]
            for text in values:
                assert wording_problems(text) == [], name


# ================================================================ AC-9 (C8): contrast, from the real colours

def luminance(hex_: str) -> float:
    rgb = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a: str, b: str, flare: float = 0.0) -> float:
    la, lb = luminance(a) + flare, luminance(b) + flare
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def text_pairs() -> list[tuple[str, str, str]]:
    c = V.C
    theme = tomllib.loads(CONFIG_FILE.read_text(encoding="utf-8"))["theme"]
    pairs = [(f"{a}/{b}", c[a], c[b]) for a, b in (
        ("text", "bg"), ("text", "panel"), ("text", "panel2"), ("muted", "bg"), ("muted", "panel"),
        ("muted", "panel2"), ("signal", "panel"), ("signal", "panel2"), ("ok", "panel"), ("ng", "panel"),
        ("unk", "panel"), ("warn", "panel"), ("ok", "panel2"), ("ng", "panel2"), ("unk", "panel2"))]
    pairs += [(f"{name}Text/{name}Background", theme[f"{name}TextColor"], theme[f"{name}BackgroundColor"])
              for name in ("green", "red", "yellow", "blue", "gray", "orange")]
    pairs += [("textColor/backgroundColor", theme["textColor"], theme["backgroundColor"]),
              ("textColor/secondaryBackgroundColor", theme["textColor"], theme["secondaryBackgroundColor"]),
              ("white/primaryColor", "#FFFFFF", theme["primaryColor"]),
              ("linkColor/backgroundColor", theme["linkColor"], theme["backgroundColor"])]
    return pairs


@pytest.mark.parametrize("flare, need", [(0.0, 4.5), (0.04, 4.5), (0.10, 3.0)])
def test_ac9_the_text_pairs_meet_the_contrast_targets(flare, need):
    """Screen and the dim-room projector model (+0.04): every pair ≥ 4.5; the lit-room model (+0.10):
    every pair ≥ 3.0. An approximation only; the real projection is not judged here (D11)."""
    low = [(name, round(ratio(a, b, flare), 2)) for name, a, b in text_pairs() if ratio(a, b, flare) < need]
    assert not low, low
    marks = [(V.C[a], V.C[b]) for a, b in (("ok", "panel"), ("ng", "panel"), ("unk", "panel"), ("signal", "panel2"),
                                           ("warn", "panel"))]
    assert min(ratio(a, b, flare) for a, b in marks) >= 3.0


def test_ac9_v4_a_status_is_never_colour_only_and_green_is_only_pass_and_feasible():
    assert dict(V.RESULT_CLS) == {"PASS": "ok", "FAIL": "ng", "UNKNOWN": "unk"}
    assert dict(V.PLAN_CLS) == {"FEASIBLE": "ok", "CONDITIONAL": "warn", "INFEASIBLE": "ng"}
    assert len(set(V.TICK_LENGTH.values())) == 3 and len(set(V.TICK_HEIGHT.values())) == 3   # shapes
    green = V.C["ok"]
    assert [k for k, v in V.C.items() if v == green] == ["ok"]
    css = V.STYLE.removeprefix("<style>")
    for rule in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if green in rule[1]:
            assert ".ok" in rule[0], rule[0]
    # Lights: the status word and icon beside the colour; cells: a short, full or hatched shape.
    for rule_result, word in (("PASS", "PASS 通過"), ("FAIL", "FAIL 未通過"), ("UNKNOWN", "UNKNOWN 無法判定")):
        assert T.STATUS_LABELS[rule_result][0] == word
    assert ".rg-mx .rg-c.ok{height:45%" in V.STYLE and "repeating-linear-gradient" in V.STYLE


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_v4_each_tick_colour_and_shape_is_its_plan_status(case_id):
    result = result_of(case_id)
    _, root = image(V.departure_clock(result), "rg-clock")
    cx, cy = (float(v) for v in root.get("data-dial").split(","))
    for el in ticks(root, cx, cy):
        status = resolve(result, el.get("data-src"))[2]["plan_status"]
        cls = {"FEASIBLE": "ok", "CONDITIONAL": "warn", "INFEASIBLE": "ng"}[status]
        assert el.get("stroke") == V.C[cls]
        length = math.hypot(float(el.get("x2")) - float(el.get("x1")), float(el.get("y2")) - float(el.get("y1")))
        assert abs(length - (6 + V.TICK_LENGTH[cls])) < 0.05
    _, root = image(V.daylight_window(result), "rg-day")
    for el in root.iter(NS + "rect"):
        if el.get("data-src") and float(el.get("y")) < 24:
            status = resolve(result, el.get("data-src"))[2]["plan_status"]
            cls = {"FEASIBLE": "ok", "CONDITIONAL": "warn", "INFEASIBLE": "ng"}[status]
            assert el.get("fill") == V.C[cls] and float(el.get("height")) == V.TICK_HEIGHT[cls]


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_v4_each_light_is_its_rule_result_with_its_word(case_id):
    result = result_of(case_id)
    cand = shown(result)
    html = V.mission_validation(result)
    lights = re.findall(r'<div class="rg-light (\w+)">.*?<div class="rg-n">規則 (\d)</div>'
                        r'<div class="rg-t">([^<]*)</div><div class="rg-s">(\S) ([^<]*)</div></div>', html)
    want = [(i, rule_of(cand, i)) for i in (1, 2, 3, 4)]
    rule5 = (result.get("explanation") or {}).get("rule5")
    if result["recommended_plan_id"] is not None and rule5 and rule5.get("result"):
        want.append((5, rule5["result"]))
    assert [(int(n), state, name, icon, word) for state, n, name, icon, word in lights] == [
        (i, DRAWN_STATE[r], T.RULE_NAMES[i].split(" ", 2)[2], {"PASS": "✓", "FAIL": "✕", "UNKNOWN": "?"}[r],
         T.STATUS_LABELS[r][0]) for i, r in want]
    who = "推薦的候選" if result["recommended_plan_id"] is not None else "代表性失敗候選"
    assert f'MISSION VALIDATION・<b>{who}（{fmt_time(cand["departure_time"])} 出發）</b>' in html


@pytest.mark.parametrize("kind", ["route_error", "evaluation_failed", "output_validation_error", "other"])
def test_v4_cl_mvp_4_only_plan_and_infeasible_have_visual_components(kind):
    r = s01()
    r["result_kind"] = kind
    for draw in (V.departure_clock, V.daylight_window, V.mission_validation, V.validation_matrix):
        with pytest.raises(ValueError):
            draw(r)


# ================================================================ AC-10: no civil dusk time

@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_ac10_every_time_shown_is_a_field_of_the_result_or_an_axis_and_no_dusk_time(case_id):
    result = result_of(case_id)
    fields = set()
    for c in result["candidates"]:
        for key in ("departure_time", "eta_typ_end", "eta_safe_end", "time_limit"):
            if c.get(key):
                fields.add(fmt_time(c[key]))
    html = all_html(result)
    z0, z1 = lens(V.daylight_window(result))
    fields |= {fmt_time(z0), fmt_time(z1)}
    texts = [re.sub(r"<[^>]+>", " ", html)] + [alt for _, alt, _ in images(html)]
    for _, _, root in images(html):
        texts += ["".join(t.itertext()) for t in root.iter(NS + "text") if t.get("class") != "ax"]
    for text in texts:
        for hhmm in re.findall(r"(?<!\d)\d\d:\d\d(?!\d)", text):
            assert hhmm in fields, hhmm
        rest = text.replace(T.TX_VIS_PRECISION, "").replace("早於最晚抵達時間：民用暮光終，EV-DUSK", "")
        assert "暮光" not in rest and "日落" not in rest


# ================================================================ AC-13: boundaries

def test_ac13_empty_results_draw_nothing():
    r = s06()
    r["candidates"], r["recommended_plan_id"] = [], None
    r["infeasibility_report"]["representative"] = None
    assert components(r) == {"clock": "", "day": "", "mission": "", "matrix": ""}


def test_ac13_cl_mvp_3_infeasible_without_a_representative_draws_only_the_ticks():
    r = s06()
    r["infeasibility_report"]["representative"] = None
    parts = components(r)
    assert parts["day"] == parts["mission"] == parts["matrix"] == ""
    alt, root = image(parts["clock"], "rg-clock")
    cx, cy = (float(v) for v in root.get("data-dial").split(","))
    lines = [e for e in root.iter(NS + "line") if e.get("data-src")]
    assert len(lines) == len(ticks(root, cx, cy)) == len(last_round(r))             # no pointer, no limit
    assert all(e.get("data-src").startswith("candidates[") for e in lines)
    assert not [t for t in svg_text(root) if t.startswith("限制")] and "時間限制" not in alt and "；推薦" not in alt
    assert alt == expected_clock_alt(r)


def test_ac13_missing_arrivals_and_margin_are_dashes_and_no_bracket():
    r = s01()
    c = shown(r)
    c["eta_typ_end"] = c["eta_safe_end"] = c["time_margin_s"] = None
    html = V.daylight_window(r)
    alt, root = image(html, "rg-day")
    assert "典型 —・保守 —" in svg_text(root)
    assert not [t for t in svg_text(root) if t.startswith("餘裕")]
    assert not [e for e in root.iter(NS + "path") if "H" in (e.get("d") or "") and e.get("stroke") == V.C["signal"]
                and "v10" in e.get("d")]
    assert [e.get("data-src") for e in root.iter(NS + "rect") if (e.get("data-src") or "").startswith("cand.")] == \
        ["cand.departure_time", "cand.departure_time"]                       # its day tick and its departure mark
    assert "典型抵達 —，保守抵達 —，餘裕 —" in alt
    assert check_labels(r) and check_marks(r)


def test_ac13_a_missing_time_limit_has_no_mark():
    r = s01()
    shown(r)["time_limit"] = None
    html = V.daylight_window(r) + V.departure_clock(r)
    for _, alt, root in images(html):
        assert not [e for e in root.iter(NS + "line") if e.get("data-src") == "cand.time_limit"]
    assert limit_label(V.daylight_window(r)) == "時間限制 —"
    _, clock = image(V.departure_clock(r), "rg-clock")
    assert not [t for t in svg_text(clock) if t.startswith("限制")]
    assert check_labels(r) and check_marks(r)


def test_ac13_a_missing_rule_5_result_has_no_light():
    r = s01()
    r["explanation"].pop("rule5", None)
    assert V.mission_validation(r).count('<div class="rg-light ') == 4
    r = s01()
    if r["explanation"].get("rule5") is not None:
        r["explanation"]["rule5"]["result"] = None
        assert V.mission_validation(r).count('<div class="rg-light ') == 4


@pytest.mark.parametrize("n", [1, 96])
def test_ac13_variable_candidate_counts(n):
    r = with_n_candidates(s01(), n)
    html = all_html(r)
    alt, root = image(V.departure_clock(r), "rg-clock")
    cx, cy = (float(v) for v in root.get("data-dial").split(","))
    assert len(ticks(root, cx, cy)) == n and f"共 {n} 個" in alt and f"共 {n} 個（" in html
    assert len(re.findall(r'data-rule="1"', html)) == n
    assert check_matrix(r) == 4 * n and check_labels(r) and check_marks(r)


def test_ac13_conditional_with_an_unknown_rule():
    r = s01()
    rec = shown(r)
    rec["plan_status"] = "CONDITIONAL"
    next(x for x in rec["rule_results"] if x["rule_id"] == 4)["result"] = "UNKNOWN"
    html = all_html(r)
    assert '<div class="rg-light unk">' in html and 'data-rule="4" data-res="UNKNOWN"' in html
    assert re.search(r'<i class="rg-c unk sel" data-plan="[^"]*" data-dep="[^"]*" data-rule="4"', html)
    assert "有條件可行 1 個" in html and "UNKNOWN 1" in html
    assert check_matrix(r) == 176


def test_ac13_unknown_results_are_hatched_and_dashed():
    r = s01()
    rec = shown(r)
    next(x for x in rec["rule_results"] if x["rule_id"] == 3)["result"] = "UNKNOWN"
    if r["explanation"].get("rule5") is not None:
        r["explanation"]["rule5"]["result"] = "UNKNOWN"
    html = V.mission_validation(r)
    assert html.count('<div class="rg-light unk">') == (2 if r["explanation"].get("rule5") else 1)
    (svg,) = [root for _, _, root in images(html.split('<div class="rg-light unk">')[1])][:1]
    assert [p.get("stroke-dasharray") for p in svg.iter(NS + "polygon")] == ["3 2"]
    assert "・UNKNOWN 1" in V.validation_matrix(r)


def test_ac13_infeasible_shows_the_representative_as_not_a_recommendation():
    r = s06()
    rep = shown(r)
    html = all_html(r)
    _, root = image(V.departure_clock(r), "rg-clock")
    cx, cy = (float(v) for v in root.get("data-dial").split(","))
    (pointer,) = [e for e in root.iter(NS + "line") if float(e.get("x1")) == cx and float(e.get("y1")) == cy]
    assert pointer.get("stroke-dasharray") == "6 5" and pointer.get("stroke") == V.C["ng"]
    _, day = image(html, "rg-day")
    assert f"代表性失敗候選 {fmt_time(rep['departure_time'])}（不是建議）・保守 " in "".join(svg_text(day))
    assert "推薦" not in "".join(svg_text(day)) and "MISSION VALIDATION・<b>代表性失敗候選（" in html
    assert re.search(r'<span><i class="sel"></i>代表性失敗候選</span>', html)


def test_ac13_cl_mvp_2_a_missing_repeated_or_unknown_rule_result_fails_closed():
    def broken(change):
        r = s01()
        change(shown(r)["rule_results"])
        return r

    missing = broken(lambda rr: rr.remove(next(x for x in rr if x["rule_id"] == 2)))
    repeated = broken(lambda rr: rr.append(dict(next(x for x in rr if x["rule_id"] == 3))))
    unknown = broken(lambda rr: next(x for x in rr if x["rule_id"] == 1).update(result="MAYBE"))
    for r in (missing, repeated, unknown):
        for draw in (V.validation_matrix, V.mission_validation):
            with pytest.raises(ValueError):
                draw(r)
    r = s06()
    rep = shown(r)
    rep["rule_results"] = [x for x in rep["rule_results"] if x["rule_id"] != 4]
    for draw in (V.validation_matrix, V.mission_validation):
        with pytest.raises(ValueError):
            draw(r)


def test_ac13_cl_mvp_2_an_unknown_plan_status_or_rule_5_value_fails_closed():
    r = s01()
    last_round(r)[0]["plan_status"] = "MAYBE"
    for draw in (V.departure_clock, V.daylight_window):
        with pytest.raises(ValueError):
            draw(r)
    r = s01()
    r["explanation"]["rule5"] = {"result": "MAYBE"}
    with pytest.raises(ValueError):
        V.mission_validation(r)


# ================================================================ CL-MVP-6: the texts, word for word §14.6

def section_14_6() -> str:
    text = RECORD.read_text(encoding="utf-8")
    return text[text.index("### 14.6 文字"):text.index("### 14.7")]


def test_cl_mvp_6_the_tx_vis_texts_are_word_for_word_section_14_6():
    record = section_14_6()
    for text in T.TX_VIS_LIMIT.values():
        assert f"「{text}」" in record, text
    assert list(T.TX_VIS_LIMIT) == ["equal", "dusk", "plain"]
    assert f"「{T.TX_VIS_PRECISION}」" in record
    assert f"「{T.TX_VIS_CLOCK}」" in record and f"「{T.TX_VIS_DAY}」" in record
    assert "「" + T.TX_VIS_CLOCK_CAPTION.replace("{counts}", "{狀態} {k} 個、…") + "」" in record
    assert "「" + T.TX_VIS_MISSION.replace("{who}", "{推薦的候選／代表性失敗候選}") + "」" in record
    assert (T.TX_RECOMMENDED_CANDIDATE, T.TX_REPRESENTATIVE) == ("推薦的候選", "代表性失敗候選")
    assert f"「{T.TX_VIS_MATRIX}」＋現有的 TX-FAIL-COUNTS-CAPTION" in record
    assert "圖例" + "".join(f"「{x}」" for x in T.TX_VIS_LEGEND) in record
    example = (T.TX_VIS_ALT_CLOCK.format(first="06:00", last="16:45", step=15, n=44, counts="可行 44 個")
               + T.TX_VIS_ALT_WHO.format(who=T.TX_TAG_RECOMMENDED, t="16:45")
               + T.TX_VIS_ALT_LIMIT.format(t="17:00") + T.TX_VIS_ALT_END)
    assert f"（例：「{example}」）" in record


def test_the_new_files_use_lf():
    for path in (VISUAL_PY, ROOT / "tests" / "test_app_visual.py"):
        assert_committed_lf(path)


# ================================================================ (B) the components on the page: AppTest

import mtc_app.page as P  # noqa: E402
import mtc_app.session as S  # noqa: E402
from app_support import app_test, page_strings, walk  # noqa: E402

PAGE_VISUALS = ("render_brand_band", "render_brand_logo", "render_brand_strip", "render_idle_art")
RESULT_VISUALS = ("render_departure_clock", "render_daylight_window", "render_mission_validation",
                  "render_validation_matrix")


def html_nodes(node) -> list[str]:
    return [n.value for n in walk(node) if TR.kind(n) == "Html"]


def component_of(body: str) -> str:
    for name, marker in (("clock", 'class="rg-clock"'), ("day", 'class="rg-day"'),
                         ("mission", "MISSION VALIDATION・"), ("matrix", "VALIDATION MATRIX・"),
                         ("band", 'class="rg rg-band"'), ("logo", 'class="rg rg-mark"'),
                         ("strip", 'class="rg rg-stripbox"'), ("idle", 'class="rg rg-idle"')):
        if marker in body:
            return name
    return "?"


def test_ac11_rs4_plan_trip_result_has_the_clock_the_four_cards_and_the_daylight_window_in_order():
    at, result, _ = TR.show_case("feasible-attached")
    items = TR.leaves(TR.tab(at, 0))
    kinds = [(k, component_of(v) if k == "Html" else v) for k, v in items]
    clock = kinds.index(("Html", "clock"))
    metrics = [i for i, (k, _) in enumerate(items) if k == "Metric"]
    assert [v[0] for k, v in items if k == "Metric"] == [T.TX_APP_CARD_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE,
                                                          T.LABEL_CARD_MARGIN]
    day = kinds.index(("Html", "day"))
    eta = items.index(("Caption", R.TX_ETA_NOTE))
    summary = items.index(("Markdown", R.route_summary(result)))
    assert clock < metrics[0] and metrics[-1] < eta < day < summary
    assert [component_of(v) for v in html_nodes(TR.tab(at, 0))] == ["clock", "day"]
    assert V.STYLE + V.departure_clock(result) in html_nodes(TR.tab(at, 0))


def test_ac11_rs15_plan_validation_has_the_lights_and_the_matrix_before_the_rules():
    at, result, _ = TR.show_case("feasible-attached")
    items = TR.leaves(TR.tab(at, 1))
    names = [component_of(v) if k == "Html" else v for k, v in items]
    heading = T.TX_RULES_HEADING.format(which=T.TX_RECOMMENDED_CANDIDATE,
                                        time=fmt_time(shown(result)["departure_time"]))
    assert names.index("mission") == 0 and names.index("matrix") == 1 and names.index(heading) == 2
    assert html_nodes(TR.tab(at, 1)) == [V.STYLE + V.mission_validation(result), V.STYLE + V.validation_matrix(result)]


def test_ac11_rs7_infeasible_places_the_clock_and_window_after_the_summary_and_the_matrix_and_lights():
    at, result, _ = TR.show_case("replan-infeasible")
    report = result["infeasibility_report"]
    trip = [component_of(v) if k == "Html" else (k, v) for k, v in TR.leaves(TR.tab(at, 0))]
    assert trip[1:5] == [("Error", report["summary"]), "clock", "day", ("Caption", T.TX_APP_INF_POINTER)]
    validation = [component_of(v) if k == "Html" else v for k, v in TR.leaves(TR.tab(at, 1))]
    assert validation[1] == "matrix"
    rules_heading = T.TX_RULES_HEADING.format(which=T.TX_REPRESENTATIVE,
                                              time=fmt_time(shown(result)["departure_time"]))
    assert validation[validation.index(rules_heading) - 1] == "mission"
    assert validation.index(T.TX_APP_ALT_NOTE) < validation.index("mission")
    # D12: no FAIL counts' caption and no two-column table any more
    strings = TR.area_strings(at)
    assert T.LABEL_FAIL_COUNT not in [c for f in TR.tables_in(at, 1) for c in TR.table_columns(f)]
    assert not [v for k, v in TR.leaves(TR.tab(at, 1)) if k == "Caption" and v.startswith("各規則的 FAIL 統計")]
    assert "VALIDATION MATRIX・" in strings


def test_cl_mvp_3_infeasible_without_a_representative_shows_only_the_ticks():
    result, meta = TR.demo_result("replan-infeasible")
    result["infeasibility_report"]["representative"] = None
    at = TR.show(result, meta)
    assert [component_of(v) for v in html_nodes(TR.tab(at, 0))] == ["clock"]
    assert html_nodes(TR.tab(at, 1)) == []


@pytest.mark.parametrize("case_id", ["not-in-gazetteer", "evaluation-failed"])
def test_v4_cl_mvp_4_no_visual_component_without_a_plan_or_infeasible(case_id):
    at, result, _ = TR.show_case(case_id)
    assert result["result_kind"] in ("route_error", "evaluation_failed")
    assert html_nodes(at._tree) == []


def test_v4_cl_mvp_4_no_visual_component_for_an_output_validation_error():
    at = TR.show(TR.output_validation_error_result())
    assert html_nodes(at._tree) == []


@pytest.mark.parametrize("case_id", PLAN_CASES)
def test_v4_the_page_draws_what_visual_draws_for_each_plan_and_infeasible(case_id):
    at, result, _ = TR.show_case(case_id)
    want = [V.STYLE + h for h in components(result).values() if h]
    assert sorted(html_nodes(at._tree)) == sorted(want)


@pytest.mark.parametrize("name", RESULT_VISUALS)
def test_v3_a_er1_an_exception_in_a_result_visual_clears_the_result(monkeypatch, name):
    def boom(*args, **kwargs):
        raise KeyError(TR.SECRET)

    monkeypatch.setattr(V, name, boom)
    at = TR.demo_plan("feasible-attached")
    assert [TR.plain(e.value) for e in at.error] == [T.TX_APP_INTERNAL]
    strings = TR.everything(at)
    assert "ZQX-APP3-SECRET" not in strings and "Traceback" not in strings and "KeyError" not in strings
    for key in S.RESULT_KEYS:
        assert TR.stored(at, key) is None
    assert TR.in_tabs(at) == [T.TX_APP_IDLE, T.TX_APP_IDLE]
    TR.assert_no_plan_display(TR.area_strings(at), at)
    assert not [b for b in html_nodes(at._tree) if component_of(b) in ("clock", "day", "mission", "matrix")]
    assert not [b for b in html_nodes(at._tree) if component_of(b) == "idle"]       # CL-MVP-1


def test_v3_b_pg5_an_exception_in_a_page_level_visual_shows_only_the_internal_text(monkeypatch):
    def boom(*args, **kwargs):
        raise KeyError(TR.SECRET)

    for name in PAGE_VISUALS:
        monkeypatch.setattr(V, name, boom)
    at = app_test("demo.py").run()
    assert not at.exception
    assert [TR.plain(e.value) for e in at.error] == [T.TX_APP_INTERNAL]
    strings = page_strings(at)
    assert "ZQX-APP3-SECRET" not in strings and "Traceback" not in strings and "KeyError" not in strings


def test_v3_c_cl_mvp_2_a_missing_rule_result_fails_closed_through_er1(monkeypatch):
    original = P.render_plan_result

    def without_rule_2(result, *args, **kwargs):
        rec = R.recommended(result)
        rec["rule_results"] = [r for r in rec["rule_results"] if r["rule_id"] != 2]
        return original(result, *args, **kwargs)

    monkeypatch.setattr(P, "render_plan_result", without_rule_2)
    at = TR.demo_plan("feasible-attached")
    assert [TR.plain(e.value) for e in at.error] == [T.TX_APP_INTERNAL]
    for key in S.RESULT_KEYS:
        assert TR.stored(at, key) is None
    assert TR.in_tabs(at) == [T.TX_APP_IDLE, T.TX_APP_IDLE]
    assert not [b for b in html_nodes(at._tree) if component_of(b) in ("clock", "day", "mission", "matrix")]


def test_h2_the_drawings_have_no_coordinate_and_no_place_text():
    for case_id in PLAN_CASES:
        at, result, _ = TR.show_case(case_id)
        for body in html_nodes(at._tree):
            text = decoded(body)
            for line in text.splitlines():
                assert not TR.plan.has_coordinate_pair(line), line[:60]
                assert not TR.plan.has_gpx_name(line), line[:60]
            assert result["adopted_conditions"].get("free_text") in (None, "") or \
                result["adopted_conditions"]["free_text"] not in text
