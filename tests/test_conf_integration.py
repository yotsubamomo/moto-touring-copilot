"""CONF-8 (SPEC-CONF v1 section 24.1, CL-CONF-21; Issue #95): the SCONF-AC2 integration test, read as
CL-CONF-22 (a) to (g).

One synthetic round trip is planned through the formal entry itself: a headless Streamlit AppTest
(no server is started) of `app/main.py` with `sys.argv` = `["main.py", "--config", <file>]`, in
Snapshot Mode, which the test switches on before pressing 「規劃」 once (CONF-7 left
`ConfiguredBackend.live_routing` True; it is not patched here). `moto_copilot.product.backend
.ENTRY_ENV_FILE` is a `.env` under `tmp_path` with the fake key only, and `load_backend` is the
recording wrapper `via_main` of tests/test_app_product_entry.py, which only adds the scripted
`client_factory` and the synthetic clock: the repository's own `.env` is never opened. A second test
plans the same round trip without AppTest (`load_backend` -> `new_context` -> `run.start_plan`) and
runs the same data checks, so that a review environment that cannot run AppTest can re-run it and
its mutations; it is not the SCONF-AC2 evidence.

What these results are and are not (H-3):

- The Planner's replies are scripted (an injected fake client answers each step with a fixed
  text). The results only show what the program does with those replies; they are not the
  language model's behaviour.
- This is not an AB-1 run, not a W-LIVE-2 result and not an E2 result, and AB-1 is not recorded
  as PASS because of this test.
- The route is synthetic: its geometry is invented and is not a real road between the places it
  names.
- The knowledge base entry is synthetic; it is not a summary of a public source.
- The plan is made in Snapshot Mode: its inputs are a fixed data snapshot. It is not called a live
  or real run.

Everything is synthetic (section 6.0, CL-CONF-3): the CONF-5 world of tests/product_synthetic.py,
tests/test_product_route_tools.py and tests/test_app_product_entry.py, written under each test's
`tmp_path` (no GPX file is written), and the fake key. The network guard and the
`anthropic.Anthropic` counter of tests/app_support.py are on for every test; no API, LLM or network
is used and nothing is spent.
"""
from __future__ import annotations

import json
import re
import socket
import sys
from datetime import datetime, time
from pathlib import Path

import pytest

import product_synthetic as P
import test_app_product_entry as APE
import test_app_results as TAR
import test_product_route_tools as RTT
from app_support import (
    ROOT,
    STUB,
    NetworkUsed,
    apptest_socketpair,
    assert_committed_lf,
    loopback_socketpair,
    no_network_no_llm,
    page_strings,
    walk,
)
from test_app_product_entry import via_main
from moto_copilot.plan import fmt_km, fmt_pct, fmt_time, validate_plan_response
from moto_copilot.plan.texts import TX_OPT_OUTBOUND
from moto_copilot.planner import run as RUN
from moto_copilot.planner.form import PlanForm
from moto_copilot.planner.llm import budget, explain_kb, prompts
from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem
from moto_copilot.product import backend as B
from moto_copilot.product.components import stations_snapshot_path
from moto_copilot.product.keys import API_KEY_NAME
from moto_copilot.routes.segmenting import segment_route

import mtc_app.form as F
import mtc_app.results as R
import mtc_app.session as S
import mtc_app.texts as T

assert no_network_no_llm and apptest_socketpair and via_main   # fixtures used below

KEY = API_KEY_NAME
KB_ENTRY = P.kb_doc()["entries"][0]
KB_ID = KB_ENTRY["doc_id"]
PLANNER_TEXT = "計畫狀態：CONDITIONAL。"
EXPLAIN_KB_REPLY = {"text": PLANNER_TEXT, "cited_doc_ids": ["KB-SYN-RAIN"]}
# SG-3: cutting a leg into segments does not depend on the category thresholds (SG-4 only classifies),
# so any valid scheme gives the planner's segment boundaries.
SCHEME = "curv-tercile-0-0"
RULE_EVIDENCE = {"EV-DUSK", "EV-STATION", "EV-ROAD", "EV-FORECAST", "EV-AREA"}
CARD_LABELS = (T.TX_APP_CARD_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE, T.LABEL_CARD_MARGIN)
WX_COLUMNS = [T.LABEL_WX_SEGMENT, T.LABEL_WX_ARRIVAL, T.LABEL_WX_PERIOD, T.LABEL_WX_LENGTH, T.LABEL_WX_POP,
              T.LABEL_WX_CLASS]
WX_SAME = ("forecast_period_start", "forecast_period_end", "forecast_resolution_h", "pop_pct", "pop_class")
# AC(6): the tokens of fixed text constants that are shown word for word and are not formatted from
# the PlanResult, by constant name, with the number of times each constant appears in the result area.
FIXED_TOKEN_CONSTANTS: dict[str, tuple[str, int]] = {}


# ================================================================ AC(10): isolation

@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """AC(10): the network guard and the client counter of tests/app_support.py for every test; no
    key or endpoint value of the developer's environment; an empty STUB before and after."""
    for name in (KEY, "ANTHROPIC_BASE_URL"):
        monkeypatch.setenv(name, "unset-by-the-test")
        monkeypatch.delenv(name)
    STUB.clear()
    yield apptest_socketpair
    STUB.clear()
    assert apptest_socketpair == []


_RECORDERS: list[list] = []          # the path lists of the `Opens` blocks that are open (nested blocks too)


def _audit(event, args):
    if event == "open" and _RECORDERS:
        for paths in list(_RECORDERS):
            paths.append(args[0])


sys.addaudithook(_audit)


class Opens:
    """The files opened inside the block (the interpreter's `open` audit event, every thread; nothing
    is read here). Blocks may be nested."""

    def __enter__(self):
        self.paths: list = []
        _RECORDERS.append(self.paths)
        return self

    def __exit__(self, *exc):
        _RECORDERS[:] = [p for p in _RECORDERS if p is not self.paths]
        return False


def _path_of(item) -> Path | None:
    if isinstance(item, int):
        return None                                        # an open file descriptor, no path
    if isinstance(item, bytes):
        item = item.decode("utf-8", "replace")
    return Path(item).absolute()


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder.absolute())
    except ValueError:
        return False
    return True


MODULE_SUFFIXES = (".py", ".pyc", ".pyd", ".dll", ".so")


def check_opens(paths, tmp_path: Path) -> list[Path]:
    """AC(10): no path is the repository's `.env` or under its `data/`; returns every opened path
    that is neither under `tmp_path` nor a module file."""
    others = []
    for item in paths:
        path = _path_of(item)
        if path is None:
            continue
        assert path.name != ".env" or _inside(path, tmp_path), "a .env outside tmp_path was opened"
        assert path != (ROOT / ".env").absolute(), "the repository's .env was opened"
        assert not _inside(path, ROOT / "data"), "a file under data/ was opened"
        if _inside(path, tmp_path) or path.suffix in MODULE_SUFFIXES:
            continue
        others.append(path)
    return others


def test_ac10_the_network_guard_and_the_client_counter_are_in_effect(no_network_no_llm):
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(NetworkUsed):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()
    if sys.platform == "win32":
        assert socket.socketpair is loopback_socketpair
    import anthropic
    anthropic.Anthropic()
    assert no_network_no_llm == [1]
    no_network_no_llm.clear()
    import os
    assert KEY not in os.environ and "ANTHROPIC_BASE_URL" not in os.environ


def test_ac10_the_open_record_sees_a_file_and_refuses_the_env_name(tmp_path):
    target = tmp_path / "seen.txt"
    target.write_text("x", encoding="utf-8")
    with Opens() as seen:
        target.read_text(encoding="utf-8")
    assert target.absolute() in [_path_of(p) for p in seen.paths]
    assert check_opens(seen.paths, tmp_path) == []
    with pytest.raises(AssertionError):
        check_opens([str(ROOT / ".env")], tmp_path)          # a path only; nothing is opened
    with pytest.raises(AssertionError):
        check_opens([str(ROOT / "data" / "x")], tmp_path)


# ================================================================ the world and the scripted client

class ScriptedClient:
    """The injected client (AC(2)): UNDERSTAND gets the round trip, EXPLAIN_KB the reply citing
    KB-SYN-RAIN, REPLAN no change; any other system prompt (EXPLAIN_SYSTEM included) is recorded as
    unexpected and fails the test. Every request is recorded."""

    def __init__(self, log: list, unexpected: list) -> None:
        self.log, self.unexpected = log, unexpected
        self.base_url = APE._URL()
        self.messages = self

    def create(self, **kwargs):
        self.log.append(kwargs)
        system = kwargs["system"]
        if system == prompts.UNDERSTAND_SYSTEM:
            reply = APE.understand("round_trip")
        elif system == explain_kb.EXPLAIN_KB_SYSTEM:
            reply = json.dumps(EXPLAIN_KB_REPLY, ensure_ascii=False)
        elif system == prompts.REPLAN_SYSTEM:
            reply = json.dumps({"changes": []})
        else:
            self.unexpected.append(system)
            raise AssertionError("a system prompt this test does not script")
        usage = APE._Obj(input_tokens=1000, output_tokens=100, cache_creation_input_tokens=None,
                         cache_read_input_tokens=None)
        return APE._Obj(model=budget.MODEL, stop_reason="end_turn", content=[APE._Obj(type="text", text=reply)],
                        usage=usage)


class World:
    """AC(1): the CONF-5 world under `tmp_path` (CL-CONF-22 (a)) with the round trip stored by
    `store_round_trip`, no road event scenario, the synthetic planner setting and a `.env` with the
    fake key only. `env` and `factory` are what `via_main` takes."""

    def __init__(self, tmp_path: Path, tmp_path_factory):
        self.tmp_path = tmp_path
        self.world = RTT.World(tmp_path / "conf", P.store_template(tmp_path_factory))
        self.route = APE.store_round_trip(self.world.store)
        self.world.set(scenario=None)
        self.world.files.write_config(planner={"cap_usd": 3.0, "reference": P.REFERENCE})
        assert self.world.files.config["road_events"] is None
        self.env = tmp_path / "synthetic.env"
        self.env.write_text(f"{KEY}={P.FAKE_KEY}\n", encoding="utf-8")
        self.log: list = []
        self.unexpected: list = []
        self.factory_calls: list = []

    @property
    def config_path(self) -> Path:
        return self.world.files.config_path

    def factory(self, **options):
        self.factory_calls.append(options)
        return ScriptedClient(self.log, self.unexpected)

    def systems(self) -> list:
        return [request["system"] for request in self.log]

    def payloads(self, system: str) -> list[dict]:
        return [json.loads(r["messages"][0]["content"]) for r in self.log if r["system"] == system]

    def user_texts(self) -> list[str]:
        return [request["messages"][0]["content"] for request in self.log]


@pytest.fixture
def world(tmp_path, tmp_path_factory):
    return World(tmp_path, tmp_path_factory)


def plan_form() -> PlanForm:
    """AC(8): the PlanForm the page composes (FI-4, `mtc_app.form.compose`) from the fields that
    `test_app_product_entry.fill` sets with TEXT_ROUND and the Snapshot Mode switch on."""
    def at(clock: time) -> datetime:
        return datetime.combine(P.PLAN_DATE, clock, tzinfo=P.TAIPEI)

    return PlanForm(plan_date=P.PLAN_DATE, earliest_departure=at(time(6, 0)), latest_arrival=at(time(17, 0)),
                    start_fuel_pct=80.0, trip_type=None, free_text=APE.TEXT_ROUND, target_gpx_ref=None,
                    target_gpx_turnaround_km=None, data_mode="snapshot")


@pytest.fixture
def start_plans(monkeypatch):
    """`run.start_plan` with its arguments; the files opened inside each call are recorded."""
    seen: list = []
    start = RUN.start_plan

    def start_plan(form, ctx):
        with Opens() as opened:
            outcome = start(form, ctx)
        seen.append((form, ctx, opened.paths))
        return outcome

    monkeypatch.setattr(RUN, "start_plan", start_plan)
    yield seen


# ================================================================ the data checks (AC(2), (3), (4), (5)(a), (7))

def recommended(result: dict) -> dict:
    found = [c for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"]]
    assert len(found) == 1
    return found[0]


def check_ac2_the_plan(result: dict) -> dict:
    assert result["result_kind"] == "plan"
    assert result["route"]["trip_type"] == "round_trip" and result["route"]["route_source"] == "routing"
    assert result["adopted_conditions"]["data_mode"] == "snapshot"
    candidate = recommended(result)
    assert candidate["plan_status"] == "CONDITIONAL"
    return candidate


def check_ac3_the_schema(result: dict) -> None:
    assert validate_plan_response(result) == []


def check_ac4_the_evidence(result: dict) -> None:
    ids = [row["evidence_id"] for row in result["evidence"]]
    assert len(ids) == len(set(ids))
    assert "EV-ROAD" not in ids
    assert [i for i in ids if i in RULE_EVIDENCE] == ["EV-DUSK", "EV-STATION", "EV-FORECAST", "EV-AREA"]
    for candidate in result["candidates"]:
        for rule in candidate["rule_results"]:
            assert all(e in ids for e in rule["evidence_ids"]), (rule["rule_id"], rule["evidence_ids"])
    rules = {r["rule_id"]: r for r in recommended(result)["rule_results"]}
    assert "EV-DUSK" in rules[1]["evidence_ids"]
    assert rules[4]["result"] == "UNKNOWN" and rules[4]["evidence_ids"] == []


def legs_of(world: World, result: dict) -> tuple[list[int], list[int]]:
    """AC(5)(a): the outbound and the return segments (`seg_index`) of the stored round trip, from
    `routes.segment_route` on the route `store_round_trip` adopted and stored (SG-1, SG-6: the outbound
    leg is `seg_index` 0 .. n_out - 1, the return leg n_out .. n - 1). Neither `in_rule3_range` nor
    `mtc_app.results` is used."""
    route = world.route
    assert result["route"]["route_id"] == route.route_id
    assert result["route"]["snapshot_id"] == route.snapshot_id
    cut = segment_route(route, SCHEME)
    assert [leg.direction for leg in cut.legs] == ["outbound", "return"]
    out, back = cut.legs
    outbound = list(range(out.first_seg_index, out.first_seg_index + out.n_segments))
    returning = list(range(back.first_seg_index, back.first_seg_index + back.n_segments))
    assert outbound and returning and outbound[0] == 0 and returning[0] == outbound[-1] + 1
    return outbound, returning


def check_ac5a_the_return_is_rule3s_range(world: World, result: dict) -> tuple[list[int], list[int]]:
    weather = recommended(result)["weather"]
    assert weather
    assert [seg["seg_index"] for seg in weather] == list(range(len(weather)))
    outbound, returning = legs_of(world, result)
    assert outbound + returning == list(range(len(weather)))
    for seg in weather:
        assert seg["in_rule3_range"] is (seg["seg_index"] in returning), seg["seg_index"]
    assert [s["seg_index"] for s in weather if s["in_rule3_range"] is True] == returning
    assert [s["seg_index"] for s in weather if s["in_rule3_range"] is False] == outbound
    return outbound, returning


def expected_citation() -> dict:
    return {"doc_id": KB_ENTRY["doc_id"], "title": KB_ENTRY["title"], "locator": KB_ENTRY["locator"]}


def check_ac7_the_knowledge_source(world: World, result: dict) -> None:
    payloads = world.payloads(explain_kb.EXPLAIN_KB_SYSTEM)
    assert len(payloads) >= 1
    for payload in payloads:
        excerpts = payload["kb_excerpts"]
        assert [x["doc_id"] for x in excerpts] == ["KB-SYN-RAIN"]
        assert all(sorted(x) == ["doc_id", "excerpt"] for x in excerpts)
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "attached"
    assert explanation["planner_text"] == PLANNER_TEXT
    assert explanation["citations"] == [{"doc_id": "KB-SYN-RAIN", "title": "合成降雨機率說明", "locator": "合成章節"}]
    assert explanation["citations"] == [expected_citation()]
    sent = {x["doc_id"] for p in payloads for x in p["kb_excerpts"]}
    assert all(c["doc_id"] in sent for c in explanation["citations"])          # CL-CONF-22 (f)
    for text in world.user_texts():
        assert not serialized_problem(text) and not outgoing_problem(json.loads(text))
        assert KB_ENTRY["source"]["url"] not in text


def check_the_requests(world: World) -> None:
    assert world.unexpected == []
    systems = world.systems()
    assert set(systems) <= {prompts.UNDERSTAND_SYSTEM, prompts.REPLAN_SYSTEM, explain_kb.EXPLAIN_KB_SYSTEM}
    assert systems.count(prompts.UNDERSTAND_SYSTEM) == 1
    assert prompts.EXPLAIN_SYSTEM not in systems
    assert world.factory_calls == [{"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}]


def check_data(world: World, result: dict) -> tuple[list[int], list[int]]:
    """The data checks shared by the AppTest test and the control (AC(8))."""
    check_ac2_the_plan(result)
    check_ac3_the_schema(result)
    check_ac4_the_evidence(result)
    legs = check_ac5a_the_return_is_rule3s_range(world, result)
    check_ac7_the_knowledge_source(world, result)
    check_the_requests(world)
    return legs


# ================================================================ the screen checks (AC(5)(b), (6), (7), (9))

def kind(node) -> str:
    return type(node).__name__


def text_value(node):
    try:
        found = node.value
    except Exception:  # noqa: BLE001 - a node without a value
        return None
    return found if isinstance(found, str) else None


def runs_of(weather: list[dict]) -> list[list[dict]]:
    """DD-CONF-12 (2), D-42: adjacent segments with the same `in_rule3_range`, forecast period, period
    length, rain probability and class form one run (written here, not taken from `mtc_app.results`)."""
    runs: list[list[dict]] = []
    for seg in weather:
        last = runs[-1][-1] if runs else None
        if (last is not None and seg["seg_index"] == last["seg_index"] + 1
                and seg["in_rule3_range"] is last["in_rule3_range"]
                and all(seg[f] == last[f] for f in WX_SAME)):
            runs[-1].append(seg)
        else:
            runs.append([seg])
    return runs


def expected_cells(run: list[dict]) -> list[str]:
    """DD-CONF-12 (2): the six cells of a run, formatted with `plan`'s functions and the fixed
    templates of `mtc_app.texts` from the WeatherSegment fields."""
    first, last = run[0], run[-1]
    a, b = first["seg_index"] + 1, last["seg_index"] + 1
    typ, safe = first["arrival_typ"], last["arrival_safe"]
    start, end, hours = first["forecast_period_start"], first["forecast_period_end"], first["forecast_resolution_h"]
    pct, cls = first["pop_pct"], first["pop_class"]
    return [
        T.TX_WX_SEGMENT_ONE.format(a=a) if a == b else T.TX_WX_SEGMENT_RANGE.format(a=a, b=b),
        T.LABEL_NONE if typ is None or safe is None else T.TX_WX_RANGE.format(start=fmt_time(typ), end=fmt_time(safe)),
        T.TX_WX_UNKNOWN if start is None or end is None else T.TX_WX_RANGE.format(start=fmt_time(start),
                                                                                end=fmt_time(end)),
        T.LABEL_NONE if hours is None else T.TX_WX_HOURS.format(h=hours),
        T.TX_WX_UNKNOWN if pct is None else T.TX_PCT.format(pct=fmt_pct(pct)),
        T.TX_WX_UNKNOWN if cls is None else T.TX_WX_CLASSES[cls],
    ]


def frame_rows(frame) -> list[list[str]]:
    return [[str(v) for v in row] for row in frame.values.tolist()]


def frame_columns(frame) -> list[str]:
    return [str(c) for c in frame.columns]


def weather_section(at) -> list:
    """The leaves of Trip Result from the weather heading to the next heading."""
    leaves = TAR.leaves(at.tabs[0])
    start = [i for i, (k, v) in enumerate(leaves) if k == "Subheader" and v == T.TITLE_WEATHER]
    assert len(start) == 1
    section = []
    for k, v in leaves[start[0] + 1:]:
        if k == "Subheader":
            break
        section.append((k, v))
    return section


def check_ac5b_the_weather_tables(at, result: dict, outbound: list[int], returning: list[int]) -> list:
    weather = recommended(result)["weather"]
    section = weather_section(at)
    headings = [(i, v) for i, (k, v) in enumerate(section) if k == "Markdown" and v.startswith("**")]
    assert [v for _, v in headings] == [f"**{TX_OPT_OUTBOUND}**", f"**{T.TX_WX_GROUP_RETURN}**"]
    frames = []
    for i, _ in headings:
        k, frame = section[i + 1]
        assert k == "Dataframe"
        frames.append(frame)
    assert len([k for k, _ in section if k == "Dataframe"]) == 2
    covered = []
    for frame in frames:
        assert frame_columns(frame) == WX_COLUMNS
        shown = set()
        for cell in frame[T.LABEL_WX_SEGMENT]:
            numbers = [int(n) for n in re.findall(r"\d+", str(cell))]
            shown |= set(range(numbers[0], numbers[-1] + 1))
        covered.append(shown)
    assert covered == [{i + 1 for i in outbound}, {i + 1 for i in returning}]
    runs = runs_of(weather)
    by_group = [[r for r in runs if r[0]["in_rule3_range"] is False], [r for r in runs if r[0]["in_rule3_range"] is True]]
    for frame, group in zip(frames, by_group):
        assert frame_rows(frame) == [expected_cells(run) for run in group]
    return frames


def result_area(at) -> tuple[list, list]:
    """AC(6): the nodes of the result area (after the 「規劃」 button in `walk` order, plus the PG-3
    label and U-9 caption before it) and the nodes outside it."""
    found = list(walk(at._tree))
    button = [i for i, n in enumerate(found) if kind(n) == "Button" and getattr(n, "key", None) == F.K_PLAN]
    assert len(button) == 1
    before, after = found[:button[0]], found[button[0] + 1:]
    labels = {f":{color}-badge[{label}]" for label, color in (T.LABEL_SNAPSHOT, T.LABEL_LIVE, T.LABEL_SIMULATED)}
    pg3 = [n for n in before if kind(n) == "Markdown" and text_value(n) in labels]
    u9 = [n for n in before if kind(n) == "Caption" and text_value(n) == T.TX_U9]
    assert [text_value(n) for n in pg3] == [f":{T.LABEL_SNAPSHOT[1]}-badge[{T.LABEL_SNAPSHOT[0]}]"]
    assert u9 == []                                   # the origin is a landmark, not the start anchor
    inside = pg3 + u9 + after
    outside = [n for n in before if all(n is not m for m in pg3 + u9)]
    return inside, outside


def area_strings(nodes) -> str:
    """`tests/test_app_results.py`'s `area_strings` on the given nodes only."""
    found = []
    for n in nodes:
        k = kind(n)
        if k in ("Table", "Dataframe"):
            found += [TAR.plain(str(c)) for c in n.value.columns]
            found += [" ".join(row) for row in TAR.table_rows(n.value)]
        elif k == "Metric":
            found += [n.label, n.value]
        elif k == "Expander":
            found.append(n.label)
        else:
            value = TAR.text_of(n)
            if value is not None:
                found.append(value)
    return "\n".join(found)


def check_ac6_every_number_traces_to_the_result(at, result: dict, weather_frames: list) -> int:
    inside, outside = result_area(at)
    metrics = [n for n in inside if kind(n) == "Metric"]
    assert sorted(m.label for m in metrics) == sorted((T.LABEL_DISTANCE,) + CARD_LABELS)
    assert any(kind(n) == "Caption" and text_value(n) == T.TX_CONF_OSM for n in inside)
    for number in (0, 1):
        for n in walk(at.tabs[number]):
            if kind(n) in ("Table", "Dataframe"):
                assert any(n is m for m in inside)
    assert len([n for n in inside if kind(n) == "Tab"]) == 2
    assert not [n for n in outside if kind(n) in ("Tab", "Dataframe")]
    assert not [n for n in outside if kind(n) == "Metric" and n.label in (T.LABEL_DISTANCE,) + CARD_LABELS]
    ok = TAR.allowed(result)
    strings = area_strings(inside)
    for name, (text, count) in FIXED_TOKEN_CONSTANTS.items():
        assert strings.count(text) == count, name
        strings = strings.replace(text, "")
    title, n = TAR.expected_daylight_title(result)                    # Amendment 1 (§12.2, CL-MVP-7)
    prefix = T.TX_VIS_DAY.split("{from}")[0]
    assert n == 1 and strings.count(prefix) == strings.count(title) == n
    strings = strings.replace(title, "")
    bodies = [node.value for node in inside if kind(node) == "Html"]   # Amendment 2 (§13.2, CL-MVP-8)
    assert all(body.startswith(TAR.V.STYLE) and body.count("<style") == 1 for body in bodies)
    assert strings.count(TAR.V.STYLE) == len(bodies)
    strings = strings.replace(TAR.V.STYLE, "")
    found = 0
    for token in re.findall(r"(?<!\d)(\d{2}:\d{2})(?!\d)", strings):
        assert token in ok["time"], token
        found += 1
    for token in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)%", strings):
        assert token in ok["pct"], token
        found += 1
    for token in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?) 公里", strings):
        assert token in ok["km"] or token in ok["liters"], token
        found += 1
    candidate = recommended(result)
    cards = {
        T.TX_APP_CARD_DEPART: fmt_time(candidate["departure_time"]),
        T.LABEL_CARD_TYP: T.LABEL_NONE if candidate["eta_typ_end"] is None else fmt_time(candidate["eta_typ_end"]),
        T.LABEL_CARD_SAFE: T.LABEL_NONE if candidate["eta_safe_end"] is None else fmt_time(candidate["eta_safe_end"]),
        T.LABEL_CARD_MARGIN: R.margin_text(candidate["time_margin_s"]),
    }
    for metric in metrics:
        label, value = metric.label, metric.value
        if label == T.LABEL_DISTANCE:
            assert value == fmt_km(result["route"]["distance_m"])
        elif label == T.LABEL_CARD_MARGIN:
            assert value in ok["minutes"] | {"—"}
        else:
            assert value in ok["time"] | {"—"}, (label, value)
        if label in cards:
            assert value == cards[label], label
        found += 1
    frames = [n.value for n in inside if kind(n) == "Dataframe"]
    candidate_frames = [f for f in frames if T.LABEL_CAND_DEPART in frame_columns(f)]
    assert len(candidate_frames) == 1 and len(frames) == len(candidate_frames) + len(weather_frames)
    others = [f for f in frames if T.LABEL_CAND_DEPART not in frame_columns(f)]
    assert [frame_columns(f) for f in others] == [WX_COLUMNS] * len(weather_frames)
    assert [frame_rows(f) for f in others] == [frame_rows(w) for w in weather_frames]   # checked cell by cell
    frame = candidate_frames[0]
    columns = TAR.table_columns(frame)
    by_time = {fmt_time(c["departure_time"]): c for c in R.last_round(result)}
    rows = TAR.table_rows(frame)
    assert rows
    for row in rows:
        cells = dict(zip(columns, row))
        c = by_time[cells[T.LABEL_CAND_DEPART]]
        assert cells[T.LABEL_CARD_MARGIN] == R.margin_text(c["time_margin_s"])
        assert cells[T.LABEL_CARD_TYP] == (T.LABEL_NONE if c["eta_typ_end"] is None else fmt_time(c["eta_typ_end"]))
        assert cells[T.LABEL_CARD_SAFE] == (T.LABEL_NONE if c["eta_safe_end"] is None else fmt_time(c["eta_safe_end"]))
        found += 1
    assert found > 0
    return found


def check_ac7_the_sources_on_the_screen(at, result: dict) -> None:
    leaves = TAR.leaves(at.tabs[0])
    texts = [(k, v) for k, v in leaves if isinstance(v, str)]
    where = [i for i, (k, v) in enumerate(texts) if k == "Markdown" and v == f"**{T.LABEL_CITATIONS}**"]
    assert len(where) == 1
    k, listed = texts[where[0] + 1]
    assert k == "Markdown"
    assert "- " + KB_ENTRY["title"] + T.TX_LIST_SEPARATOR + KB_ENTRY["locator"] in listed
    assert ("Markdown", PLANNER_TEXT) in texts
    assert ("Caption", T.TX_PLANNER_SUPPLEMENT) in texts


def check_ac9_wording_and_key(at, capsys) -> None:
    everything = page_strings(at)
    for line in everything.splitlines():
        APE.check_wording(line)
        assert "一週" not in line
    assert P.FAKE_KEY not in everything
    for key, stored in APE.session_values(at).items():
        assert P.FAKE_KEY not in repr(stored) and P.FAKE_KEY not in str(stored), key
    out, err = capsys.readouterr()
    assert P.FAKE_KEY not in out + err


# ================================================================ SCONF-AC2 through `app/main.py --config`

def test_sconf_ac2_a_round_trip_through_main_config_in_snapshot_mode(world, via_main, start_plans, capsys,
                                                                     apptest_socketpair):
    """AC(1) to AC(7), AC(9), AC(10): CL-CONF-22 (a) to (g) on the formal entry (see the module text)."""
    run, seen = via_main
    assert B.ConfiguredBackend.live_routing is True                  # not patched (CONF-7)
    with Opens() as scenario:
        at = run(world, ["main.py", "--config", str(world.config_path)])
        # AC(1): one backend, the replaced key file, every component ready
        assert len(seen) == 1
        backend = seen[0]["backend"]
        assert type(backend) is B.ConfiguredBackend and backend.readiness() == ()
        assert seen[0]["config"] == str(world.config_path) and seen[0]["env_file"] == world.env
        at = APE.fill(at, APE.TEXT_ROUND)
        switch = at.toggle(key=F.K_SNAPSHOT)
        assert switch.proto.disabled is False and switch.value is False
        switch.set_value(True).run()
        assert not at.exception and at.toggle(key=F.K_SNAPSHOT).value is True
        assert T.TX_CONF_SNAPSHOT_ONLY not in [text_value(n) for n in walk(at._tree)]
        at = APE.plan(at)
    assert len(seen) == 1
    # AC(2): one plan, its form is the control's PlanForm
    (form, ctx, opened), = start_plans
    assert form == plan_form()
    outcome = at.session_state[S.OUTCOME]
    assert isinstance(outcome, RUN.PlanOutcome)
    result = outcome.result
    outbound, returning = check_data(world, result)
    # AC(5)(b), AC(6), AC(7), AC(9)
    frames = check_ac5b_the_weather_tables(at, result, outbound, returning)
    check_ac6_every_number_traces_to_the_result(at, result, frames)
    check_ac7_the_sources_on_the_screen(at, result)
    check_ac9_wording_and_key(at, capsys)
    # AC(10): no socket, no Anthropic client; inside start_plan only tmp_path files (and modules)
    assert apptest_socketpair == []
    assert check_opens(opened, world.tmp_path) == []
    assert repo_files_opened(scenario.paths, world.tmp_path) <= scenario_repo_files()


def repo_files_opened(paths, tmp_path: Path) -> set[str]:
    """The repository files (outside the interpreter's environment) that are neither modules nor under
    `tmp_path`, as paths relative to the repository."""
    environment = Path(sys.prefix).absolute()
    return {p.relative_to(ROOT.absolute()).as_posix() for p in check_opens(paths, tmp_path)
            if _inside(p, ROOT) and not _inside(p, environment)}


def scenario_repo_files() -> set[str]:
    """CL-KB-8's reading of AC(10): outside `run.start_plan` the AppTest run may open Streamlit's own
    configuration of the repository and the product's tracked fuel-station snapshot, which
    `load_backend` reads when it loads the components (DD-CONF-4); nothing else of the repository."""
    station = stations_snapshot_path().absolute().relative_to(ROOT.absolute()).as_posix()
    return {".streamlit/config.toml", station}


# ================================================================ AC(8): the control without AppTest

def test_ac8_the_control_without_apptest_has_the_same_data(world, monkeypatch):
    """AC(8): not SCONF-AC2 evidence (that needs AppTest); a re-runnable control for review."""
    monkeypatch.setenv(KEY, P.FAKE_KEY)
    backend = B.load_backend(world.config_path, env_file=world.env, client_factory=world.factory,
                             clock=lambda: P.NOW)
    assert type(backend) is B.ConfiguredBackend and backend.readiness() == ()
    ctx = backend.new_context(request_id="c" * 32, now=P.NOW)
    with Opens() as opened:
        outcome = RUN.start_plan(plan_form(), ctx)
    assert isinstance(outcome, RUN.PlanOutcome)
    check_data(world, outcome.result)
    assert check_opens(opened.paths, world.tmp_path) == []


# ================================================================ AC(13), the file itself

def test_ac13_the_module_text_says_what_the_results_are_not():
    text = " ".join(__doc__.split())
    for phrase in ("replies are scripted", "not the language model's behaviour", "not an AB-1 run",
                   "not a W-LIVE-2 result", "not an E2 result", "AB-1 is not recorded as PASS", "not a real road",
                   "not a summary of a public source", "fixed data snapshot", "not called a live or real run"):
        assert phrase in text, phrase


def test_the_file_is_utf8_without_bom_and_lf():
    data = Path(__file__).read_bytes()
    assert not data.startswith(b"\xef\xbb\xbf")
    data.decode("utf-8")
    assert_committed_lf(Path(__file__))
