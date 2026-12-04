"""CONF-6 (SPEC-CONF v1 section 6.6; DD-CONF-16): the turnaround position command line
`python -m moto_copilot.product plan ...` (`moto_copilot.product.__main__`).

Everything is synthetic (section 6.0, H-2): the CONF-1 world of tests/product_synthetic.py under each
test's `tmp_path` (invented positions next to 10 deg N, 20 deg E, invented 2030 times, `合成...`
names); the target route GPX bytes are generated here and written under `tmp_path` only (a square
loop whose turnaround is ambiguous, and a clearly out-and-back line); the `.env` is a file under
`tmp_path` with the fake key `sk-test-not-a-key`. `main` gets that `.env` and an injected
`client_factory` whose client answers by step with scripted texts: the results show what the program
does with those replies, not the language model's behaviour, and nothing here is a result on real
files or ride data, of E1 Lite or of E2. The network guard and the `anthropic.Anthropic` counter of
tests/app_support.py are on for every test; no test opens the repository's `.env` or anything under
`data/`. The out-and-back detection of `routing.target_gpx` is a heuristic that has not been
validated with real rides; these tests only check how the command line passes the rider's position.
"""
from __future__ import annotations

import ast
import inspect
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import product_synthetic as P
import test_integration_pln as integ
from app_support import no_network_no_llm  # noqa: F401 - the E-4 guard, used by `guard` below
from test_product_components import _dd_conf_1_violations, _module_imports
from moto_copilot.plan import has_coordinate_pair, has_gpx_name, starts_like_path, validate_plan_response
from moto_copilot.plan import texts as TX
from moto_copilot.plan.texts import ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP
from moto_copilot.planner import run as RUN
from moto_copilot.planner.llm import budget, explain_kb, prompts
from moto_copilot.product import __main__ as CLI
from moto_copilot.product import backend as B
from moto_copilot.product.keys import API_KEY_NAME
from moto_copilot.routing.target_gpx import (
    target_gpx_route_from_bytes,
    target_gpx_route_id,
    turnaround_m_from_km,
)

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
CLI_FILE = SRC / "moto_copilot" / "product" / "__main__.py"
KEY = API_KEY_NAME
FOLDER = "合成私人資料夾"
LOOP_NAME = "合成環狀路線.gpx"
LINE_NAME = "合成去回路線.gpx"
TRIP_TEXT = "合成哨兵行程描述：沿合成環狀路線騎一圈，整趟不休息。"
SECRET = "SECRET-CONF6 合成私人資料夾 C:\\rider\\home.gpx 10.0123, 20.0456"
GPX11 = "http://www.topografix.com/GPX/1/1"
TURNAROUND_TEXT = ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP["turnaround_unconfirmed"].message


@pytest.fixture(autouse=True)
def guard(no_network_no_llm, monkeypatch):  # noqa: F811 - the fixture of tests/app_support.py
    """No network and no SDK client; no key or endpoint of the developer's environment."""
    for name in (KEY, "ANTHROPIC_BASE_URL"):
        monkeypatch.setenv(name, "unset-by-the-test")      # recorded, so that teardown restores it
        monkeypatch.delenv(name)
    yield no_network_no_llm


# ================================================================ the synthetic target route GPX

def gpx(points) -> bytes:
    body = "".join(f'<trkpt lat="{lat!r}" lon="{lon!r}"/>' for lat, lon in points)
    return f'<?xml version="1.0"?><gpx xmlns="{GPX11}" version="1.1"><trk><trkseg>{body}</trkseg></trk></gpx>'.encode()


def loop_points() -> list[tuple[float, float]]:
    """A square loop of about 6.6 km (steps of 0.001 deg) that ends at its start: the end is at the
    start, but the track is not out and back, so its turnaround cannot be detected (ambiguous)."""
    lat0, lon0, n = 10.0, 20.0, 15
    side = [(lat0, lon0 + k / 1000) for k in range(n)]
    side += [(lat0 + k / 1000, lon0 + n / 1000) for k in range(n)]
    side += [(lat0 + n / 1000, lon0 + (n - k) / 1000) for k in range(n)]
    side += [(lat0 + (n - k) / 1000, lon0) for k in range(n)]
    return [(round(a, 6), round(b, 6)) for a, b in side] + [(lat0, lon0)]


def out_and_back_points() -> list[tuple[float, float]]:
    """About 2.7 km east and back about 10 m to the north: clearly out and back."""
    out = [(10.0, round(20.0 + k * 0.0009, 6)) for k in range(31)]
    back = [(10.00009, round(20.0 + k * 0.0009, 6)) for k in range(30, -1, -1)]
    return out + back


def write_gpx(tmp_path: Path, name: str, data: bytes) -> Path:
    folder = tmp_path / FOLDER
    folder.mkdir(exist_ok=True)
    path = folder / name
    path.write_bytes(data)
    return path


def total_m(data: bytes) -> float:
    got = target_gpx_route_from_bytes(data, "one_way")
    return got.total_length_m


def test_the_loop_is_ambiguous_and_the_line_is_out_and_back():
    loop, line = gpx(loop_points()), gpx(out_and_back_points())
    assert 6000 < total_m(loop) < 7000
    unconfirmed = target_gpx_route_from_bytes(loop, "round_trip")
    assert (unconfirmed.code, unconfirmed.case) == ("target_gpx_not_round_trip", "turnaround_unconfirmed")
    detected = target_gpx_route_from_bytes(line, "round_trip")
    assert detected.turnaround_source == "detected"


# ================================================================ the scripted client and the world

class _URL:
    scheme, host, port = "https", "api.anthropic.com", None


class _Obj:
    def __init__(self, **fields) -> None:
        self.__dict__.update(fields)


class FakeClient:
    """The injected client: UNDERSTAND gets the next scripted reply, EXPLAIN a short text and REPLAN
    no change; every request is recorded."""

    def __init__(self, log: list, understand: list) -> None:
        self.log, self.understand = log, understand
        self.base_url = _URL()
        self.messages = self

    def create(self, **kwargs):
        self.log.append(kwargs)
        system = kwargs["system"]
        if system == prompts.UNDERSTAND_SYSTEM:
            reply = self.understand.pop(0)
        elif system == prompts.EXPLAIN_SYSTEM:
            reply = integ.explain_reply("計畫狀態：CONDITIONAL。")
        elif system == explain_kb.EXPLAIN_KB_SYSTEM:
            reply = json.dumps({"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": []}, ensure_ascii=False)
        else:
            reply = json.dumps({"changes": []})
        usage = _Obj(input_tokens=1000, output_tokens=100, cache_creation_input_tokens=None,
                     cache_read_input_tokens=None)
        return _Obj(model=budget.MODEL, stop_reason="end_turn", content=[_Obj(type="text", text=reply)], usage=usage)


def gpx_reply(**changes) -> str:
    """UNDERSTAND with a target GPX: no place, no break, the Profile's default breaks."""
    values = {"trip_type": None, "origin": None, "destination": None, "via": [], "break_requests": []}
    values.update(changes)
    return integ.understand_reply(**values)


class Cli:
    """One synthetic world (configuration with `planner`), a `.env` under `tmp_path` and the fake
    client's log; `run(...)` calls `main` and returns (exit code, stdout, stderr)."""

    def __init__(self, tmp_path: Path, tmp_path_factory, capsys, *, replies=(), key=True, profile=None):
        self.tmp_path, self.capsys = tmp_path, capsys
        self.world = P.World(tmp_path / "conf", P.store_template(tmp_path_factory))
        if profile is not None:
            self.world.write("rider_profile", P.dumps(P.profile_doc(**profile)))
        self.env = tmp_path / "synthetic.env"
        self.env.write_text(f"{KEY}={P.FAKE_KEY}\n" if key else "SYN_CONF6_OTHER=1\n", encoding="utf-8")
        self.log: list = []
        self.understand = list(replies)
        self.factory_calls: list = []
        self.loop = write_gpx(tmp_path, LOOP_NAME, gpx(loop_points()))
        self.outputs: list[str] = []

    def factory(self, **options):
        self.factory_calls.append(options)
        return FakeClient(self.log, self.understand)

    def argv(self, *, gpx_path=None, trip_type="round_trip", km=None, text=None, json_out=None,
             config=None, **override) -> list[str]:
        values = {"--config": str(config if config is not None else self.world.config_path),
                  "--gpx": str(gpx_path if gpx_path is not None else self.loop), "--trip-type": trip_type,
                  "--date": P.PLAN_DATE.isoformat(), "--earliest": "06:00", "--deadline": "17:00", "--fuel": "80"}
        values.update(override)
        argv = ["plan"]
        for name, value in values.items():
            if value is not None:
                argv += [name, value]
        if km is not None:
            argv += [f"--turnaround-km={km}"]         # one token, so that "-inf" is a value
        if text is not None:
            argv += ["--text", text]
        if json_out is not None:
            argv += ["--json", str(json_out)]
        return argv

    def run(self, argv: list[str]) -> tuple[int, str, str]:
        self.capsys.readouterr()
        code = CLI.main(argv, env_file=self.env, client_factory=self.factory, clock=lambda: P.NOW)
        out, err = self.capsys.readouterr()
        self.outputs += [out, err]
        return code, out, err

    def steps(self) -> list[str]:
        names = {prompts.UNDERSTAND_SYSTEM: "understand", prompts.EXPLAIN_SYSTEM: "explain",
                 explain_kb.EXPLAIN_KB_SYSTEM: "explain"}
        return [names.get(request["system"], "replan") for request in self.log]


@pytest.fixture
def cli_of(tmp_path, tmp_path_factory, capsys):
    def make(**kwargs) -> Cli:
        return Cli(tmp_path, tmp_path_factory, capsys, **kwargs)
    return make


def summary(out: str) -> dict:
    lines = out.splitlines()
    assert [line.split(": ", 1)[0] for line in lines] == ["result_kind", "plan_status", "route_error"], lines
    return dict(line.split(": ", 1) for line in lines)


def recommended_status(result: dict) -> str:
    found = [c["plan_status"] for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"]]
    return found[0] if found else "-"


# ================================================================ AC(1): the ambiguous loop and the rider's position

def test_ac1_without_a_turnaround_position_the_loop_is_the_route_error(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    target = tmp_path / "out" / "result.json"
    target.parent.mkdir()
    code, out, err = cli.run(cli.argv(json_out=target))
    assert code == 0 and err == ""
    assert summary(out) == {"result_kind": "route_error", "plan_status": "-",
                            "route_error": "target_gpx_not_round_trip"}
    result = json.loads(target.read_text(encoding="utf-8"))
    assert validate_plan_response(result) == []
    assert result["route_error"]["code"] == "target_gpx_not_round_trip"
    assert result["route_error"]["message"] == TURNAROUND_TEXT          # the case turnaround_unconfirmed
    assert result["route"] is None and result["candidates"] == []
    request = result["adopted_conditions"]["route_request"]
    assert request["target_gpx_turnaround_km"] is None and request["trip_type"] == "round_trip"
    assert cli.steps() == ["understand"]


def test_ac1_a_legal_turnaround_position_cuts_the_loop_there(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    data = cli.loop.read_bytes()
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(km="3.3", json_out=target))
    assert code == 0 and err == ""
    result = json.loads(target.read_text(encoding="utf-8"))
    assert validate_plan_response(result) == []
    shown = summary(out)
    assert shown == {"result_kind": result["result_kind"], "plan_status": recommended_status(result),
                     "route_error": "-"}
    assert result["result_kind"] == "plan" and result["route_error"] is None
    # adopted_conditions and the route's turnaround_m correspond (CL-R1-18, CL-R1-22)
    expected = target_gpx_route_from_bytes(data, "round_trip", 3.3)
    assert expected.turnaround_source == "rider" and abs(expected.turnaround_m - 3300) < 120
    assert turnaround_m_from_km(3.3) == 3300
    conditions = result["adopted_conditions"]
    assert conditions["route_request"]["target_gpx_turnaround_km"] == 3.3
    assert conditions["route_request"]["target_gpx_ref"] == expected.target_gpx_ref
    assert conditions["data_mode"] == "snapshot"
    route = result["route"]
    assert route["route_source"] == "target_gpx" and route["trip_type"] == "round_trip"
    assert route["route_id"] == expected.route_id == target_gpx_route_id(expected.target_gpx_ref, "round_trip",
                                                                         expected.turnaround_m)
    assert conditions["route_id"] == route["route_id"]
    assert route["turnaround_checkpoint_id"] is not None
    assert route["distance_m"] == round(expected.total_length_m) or abs(route["distance_m"] - expected.total_length_m) < 1
    assert cli.steps()[0] == "understand"


def test_ac1_two_positions_give_two_routes(cli_of):
    first = cli_of(replies=[gpx_reply(), gpx_reply()])
    routes = []
    for km in ("1.7", "4.9"):
        target = first.tmp_path / f"r-{km}.json"
        code, _, _ = first.run(first.argv(km=km, json_out=target))
        assert code == 0
        result = json.loads(target.read_text(encoding="utf-8"))
        assert result["adopted_conditions"]["route_request"]["target_gpx_turnaround_km"] == float(km)
        expected = target_gpx_route_from_bytes(first.loop.read_bytes(), "round_trip", float(km))
        assert result["route"]["route_id"] == expected.route_id
        routes.append(result["route"]["route_id"])
    assert routes[0] != routes[1]


def test_ac1_a_clearly_out_and_back_line_turns_at_its_farthest_point_without_a_position(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    data = gpx(out_and_back_points())
    path = write_gpx(tmp_path, LINE_NAME, data)
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(gpx_path=path, json_out=target))
    assert code == 0 and err == "" and summary(out)["route_error"] == "-"
    result = json.loads(target.read_text(encoding="utf-8"))
    expected = target_gpx_route_from_bytes(data, "round_trip")
    assert expected.turnaround_source == "detected"
    assert result["route"]["route_id"] == expected.route_id
    assert result["adopted_conditions"]["route_request"]["target_gpx_turnaround_km"] is None


def illegal_values(data: bytes) -> list[str]:
    total = total_m(data)
    return ["0", "-1", "-0.5", f"{math.ceil(total) / 1000}", f"{total / 1000 + 0.001:.3f}", "100", "abc", "",
            "nan", "inf", "-inf", "1e400", "3,3"]


@pytest.mark.parametrize("index", range(13))
def test_ac1_an_illegal_turnaround_position_is_the_form_error_exit_2(cli_of, tmp_path, index):
    cli = cli_of(replies=[gpx_reply()])
    km = illegal_values(cli.loop.read_bytes())[index]
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(km=km, json_out=target))
    assert (code, out, err) == (2, "", "表單錯誤：turnaround_invalid\n")
    assert cli.log == [] and not target.exists()                   # the Planner was not called


def test_ac1_the_illegal_values_cover_zero_negative_total_and_not_a_number(cli_of):
    cli = cli_of()
    values = illegal_values(cli.loop.read_bytes())
    total = total_m(cli.loop.read_bytes())
    assert len(values) == 13
    assert turnaround_m_from_km(float(values[3])) >= total > turnaround_m_from_km(float(values[3])) - 1000
    assert {"0", "-1", "abc", "nan"} <= set(values)


def test_ac1_a_position_just_under_the_total_is_legal(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    km = f"{math.floor(total_m(cli.loop.read_bytes()) - 1) / 1000}"
    target = tmp_path / "result.json"
    code, out, _ = cli.run(cli.argv(km=km, json_out=target))
    assert code == 0 and summary(out)["route_error"] == "-"


@pytest.mark.parametrize("trip_type", ["round_trip", "one_way"])
def test_ac1_a_position_that_is_not_a_number_is_never_dropped(cli_of, tmp_path, trip_type):
    """A value that is not a number is the form error, also where no position would plan (the clearly
    out-and-back line, or a one-way trip): it is never turned into "no position"."""
    cli = cli_of(replies=[gpx_reply()])
    path = write_gpx(tmp_path, LINE_NAME, gpx(out_and_back_points()))
    for km in ("abc", "", "3,3"):
        code, out, err = cli.run(cli.argv(gpx_path=path, km=km, trip_type=trip_type))
        assert (code, out, err) == (2, "", "表單錯誤：turnaround_invalid\n")
    assert cli.log == []


def test_the_plan_status_is_the_recommended_candidates():
    def candidate(plan_id, status):
        return {"plan_id": plan_id, "plan_status": status}

    result = {"recommended_plan_id": "P-2", "candidates": [candidate("P-1", "NO_GO"), candidate("P-2", "GO"),
                                                           candidate("P-3", "CONDITIONAL")]}
    assert CLI._plan_status(result) == "GO"
    assert CLI._plan_status(dict(result, recommended_plan_id=None)) == "-"
    assert CLI._plan_status(dict(result, recommended_plan_id="P-9")) == "-"


@pytest.mark.parametrize("km", ["-1", "0", "nan"])
def test_ac1_one_way_with_an_illegal_position_is_the_form_check_error(cli_of, km):
    cli = cli_of(replies=[gpx_reply()])
    code, out, err = cli.run(cli.argv(km=km, trip_type="one_way"))
    assert (code, out, err) == (2, "", "表單錯誤：turnaround_invalid\n")
    assert cli.log == []


def test_ac1_a_track_whose_end_is_not_at_its_start_keeps_its_own_route_error(cli_of, tmp_path):
    """CL-R1-10 item 4: `end_not_at_start` comes first, even when a position is given (also an
    illegal one); the command line does not hide it as a form error."""
    cli = cli_of(replies=[gpx_reply()])
    open_line = [(10.0, round(20.0 + k * 0.0009, 6)) for k in range(31)]
    path = write_gpx(tmp_path, LINE_NAME, gpx(open_line))
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(gpx_path=path, km="100", json_out=target))
    assert code == 0 and err == ""
    assert summary(out)["route_error"] == "target_gpx_not_round_trip"
    message = json.loads(target.read_text(encoding="utf-8"))["route_error"]["message"]
    assert message == ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP["end_not_at_start"].message


# ================================================================ AC(2): clarification

def test_ac2_a_clarification_prints_only_the_questions_and_exit_3(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply(rest_policy="default")],
                 profile={"default_break_interval_min": None, "default_break_duration_min": None})
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(km="3.3", json_out=target))
    assert code == 3 and err == ""
    assert out.splitlines() == ["1. Rider Profile 沒有預設休息的長度。這次規劃的預設休息每次要休息幾分鐘？請輸入分鐘數。",
                                "2. Rider Profile 沒有預設休息的間隔。這次規劃中，連續騎乘多少分鐘要休息一次？請輸入分鐘數。"]
    assert not target.exists() and cli.steps() == ["understand"]


SENTINEL = "合成哨兵休息片段甲"
SENTINEL_TEXT = "合成環狀路線一圈，" + SENTINEL + "。"
QUOTING = (TX.TX_BREAK_PLACE_QUESTION, TX.TX_BREAK_DIRECTION_QUESTION, TX.TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN,
           TX.TX_Q_DIR_PLACE, TX.TX_Q_BDUR)
FIXED = (TX.TX_Q_TRIP, TX.TX_Q_DDUR, TX.TX_Q_DINT)
PROGRAM_ERROR = (4, "", "程式錯誤：這次規劃沒有完成。\n")


def sentinel_reply() -> str:
    """One break without a place and without a length, quoting the sentinel of `SENTINEL_TEXT`."""
    return gpx_reply(rest_policy="none", break_requests=[{"place": None, "direction": None, "duration_min": None,
                                                          "source_text": SENTINEL}])


def hidden(template: str) -> str:
    return template.format(source_text=CLI.TX_CLI_QUOTE_HIDDEN)


def test_ac2_t1_the_quoted_trip_text_is_hidden_and_the_options_follow_their_question(cli_of, tmp_path):
    """CL-CONF-13 T1: the scripted flow; the quote of each question is the fixed text."""
    cli = cli_of(replies=[sentinel_reply()])
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(km="3.3", text=SENTINEL_TEXT, json_out=target))
    assert code == 3 and err == ""
    assert out.splitlines() == ["1. " + hidden(TX.TX_BREAK_PLACE_QUESTION), "   - 折返點", "   - 不安排這段休息",
                                "2. " + hidden(TX.TX_Q_BDUR)]
    for text in (out, err):
        assert SENTINEL not in text and SENTINEL_TEXT not in text
        assert "{" not in text and "}" not in text
    assert not target.exists() and cli.steps() == ["understand"]
    assert CLI.TX_CLI_QUOTE_HIDDEN == "（這裡引用的行程描述不在命令列顯示）"


def test_t2_the_quoting_templates_are_shown_with_the_fixed_text():
    for template in QUOTING:
        assert template.count("{source_text}") == 1
        got = CLI._question_text(template.format(source_text=SENTINEL))
        assert got == hidden(template) and SENTINEL not in got
    assert CLI._QUOTING_TEMPLATES == QUOTING and all(a is b for a, b in zip(CLI._QUOTING_TEMPLATES, QUOTING))


def test_t2_the_three_fixed_questions_are_shown_as_they_are():
    for question in FIXED:
        assert CLI._question_text(question) == question
    assert CLI._FIXED_QUESTIONS == FIXED


def test_t2_any_other_question_is_refused():
    others = [TX.TX_Q_START, TX.TX_Q_ENTRY.format(road_name="合成公路"), "合成的其他題目？", "", SENTINEL]
    others += [template.replace("{source_text}", "") for template in QUOTING]          # the quote is empty
    for text in others:
        assert CLI._question_text(text) is None, text


def test_t2_two_matching_templates_are_refused(monkeypatch):
    monkeypatch.setattr(CLI, "_QUOTING_TEMPLATES", (TX.TX_Q_BDUR, TX.TX_Q_BDUR))
    assert CLI._question_text(TX.TX_Q_BDUR.format(source_text=SENTINEL)) is None


def test_t2_the_templates_are_imported_and_never_copied_as_literals():
    for text in _strings(CLI_FILE):
        for template in QUOTING + FIXED:
            prefix = template.split("{source_text}")[0]
            assert prefix not in text, prefix


@pytest.mark.parametrize("refused", [TX.TX_Q_BDUR, TX.TX_BREAK_PLACE_QUESTION])
def test_t3_one_refused_question_means_no_question_is_shown(cli_of, monkeypatch, tmp_path, refused):
    monkeypatch.setattr(CLI, "_QUOTING_TEMPLATES", tuple(t for t in QUOTING if t is not refused))
    cli = cli_of(replies=[sentinel_reply()])
    target = tmp_path / "result.json"
    assert cli.run(cli.argv(km="3.3", text=SENTINEL_TEXT, json_out=target)) == PROGRAM_ERROR
    assert not target.exists()


# ================================================================ AC(3): --json and the scan of the outputs

FORBIDDEN_WORDS = ("P90", "百分位", "分位數", "Google Maps", "Google 地圖", "已驗證", "經過驗證", "驗證過", "已證實",
                   "只留在", "這台電腦", "只在你的電腦", "官方")


def check_wording(text: str) -> None:
    """DD-CONF-19 with CL-CONF-8: none of the words; 「警特報」 only inside 「不是…警特報」."""
    for word in FORBIDDEN_WORDS:
        assert word not in text, word
    assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text)


def check_no_location(text: str, tmp_path: Path, *extra: str) -> None:
    """H-2: no path, file name, coordinate, trip description, setting value or key."""
    for part in (str(tmp_path), tmp_path.name, FOLDER, LOOP_NAME, LINE_NAME, ".gpx", "app-config", "synthetic.env",
                 "rider-profile", "route-snapshots", TRIP_TEXT, P.FAKE_KEY, "10.0", "20.0", "10.015", "20.015",
                 SECRET, "SECRET-CONF6", *extra):
        assert part not in text, part
    for line in text.splitlines():
        assert not has_coordinate_pair(line) and not has_gpx_name(line) and not starts_like_path(line), line
        assert re.search(r"[0-9]+\.[0-9]{3,}", line) is None, line
        assert re.search(r"[A-Za-z]:[\\/]", line) is None and "\\" not in line, line


def test_check_no_location_catches_what_it_must(tmp_path):
    for bad in (str(tmp_path / FOLDER / LOOP_NAME), LOOP_NAME, "route 10.0123, 20.0456", TRIP_TEXT, P.FAKE_KEY,
                "C:\\rider\\x", "lat 10.0123"):
        with pytest.raises(AssertionError):
            check_no_location(bad, tmp_path)
    check_no_location("result_kind: plan\nplan_status: CONDITIONAL\nroute_error: -\n", tmp_path)


def test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location(cli_of, tmp_path, monkeypatch):
    cli = cli_of(replies=[gpx_reply() for _ in range(3)])
    written = []
    for name, extra in (("a.json", {}), ("b.json", {"km": "3.3"}), ("c.json", {"km": "2.2", "text": TRIP_TEXT})):
        target = tmp_path / name
        code, out, err = cli.run(cli.argv(json_out=target, **extra))
        assert code == 0 and err == ""
        result = json.loads(target.read_text(encoding="utf-8"))
        assert validate_plan_response(result) == []
        assert summary(out)["result_kind"] == result["result_kind"]
        assert target.read_bytes().endswith(b"\n")
        written.append(result)
    assert written[2]["adopted_conditions"]["free_text"] == TRIP_TEXT     # only in the caller's file
    # every other ending of the command line
    for km in ("0", "abc", "100"):
        cli.run(cli.argv(km=km))
    cli.run(cli.argv(gpx_path=tmp_path / FOLDER / "missing.gpx"))
    cli.run(cli.argv(config=tmp_path / FOLDER / "missing-config.json"))
    cli.run(cli.argv(**{"--date": "2030-13-40"}))
    cli.run(cli.argv(**{"--fuel": "much"}))
    cli.run(cli.argv(**{"--trip-type": "loop"}))
    cli.run(["plan", "--config", str(tmp_path / FOLDER / LOOP_NAME)])
    cli.run(cli.argv(text="從 C:\\rider\\home" + LOOP_NAME + " 出發"))         # the guard's own form error
    cli.run(cli.argv(json_out=tmp_path / FOLDER / "no-such-folder" / "x.json"))
    cli.understand[:] = [sentinel_reply()]                            # T4: the questions that quote the text
    code, out, err = cli.run(cli.argv(km="3.3", text=SENTINEL_TEXT))
    assert code == 3 and err == "" and out.startswith("1. ")

    def boom(*args, **kwargs):
        raise RuntimeError(SECRET)

    monkeypatch.setattr(RUN, "start_plan", boom)
    code, out, err = cli.run(cli.argv(km="3.3", text=TRIP_TEXT))
    assert (code, out, err) == (4, "", "程式錯誤：這次規劃沒有完成。\n")
    everything = "\n".join(cli.outputs)
    assert everything.count("result_kind:") >= 3
    check_no_location(everything, tmp_path, SENTINEL, SENTINEL_TEXT)
    check_wording(everything)


def test_ac3_an_unwritable_json_path_is_reported_without_the_path(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    code, out, err = cli.run(cli.argv(json_out=tmp_path / FOLDER / "no-such-folder" / "x.json"))
    assert code == 2 and summary(out)["route_error"] == "target_gpx_not_round_trip"
    assert err == "無法寫入 --json 指定的檔案。\n"


def test_ac3_json_is_written_only_to_the_given_path(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    before = sorted(str(p) for p in tmp_path.rglob("*"))
    target = tmp_path / "only-here.json"
    code, _, _ = cli.run(cli.argv(km="3.3", json_out=target))
    assert code == 0
    after = sorted(str(p) for p in tmp_path.rglob("*"))
    assert after == sorted(before + [str(target)])


def test_ac3_a_result_that_does_not_pass_validate_is_not_shown(cli_of, monkeypatch, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    monkeypatch.setattr(CLI, "validate_plan_response", lambda result: ["V-1: synthetic refusal"])
    target = tmp_path / "result.json"
    code, out, err = cli.run(cli.argv(km="3.3", json_out=target))
    assert (code, out, err) == (4, "", "程式錯誤：這次規劃沒有完成。\n")
    assert not target.exists()


# ================================================================ the other endings and exit codes

def test_exit_2_for_arguments_dates_times_fuel_and_trip_type(cli_of):
    cli = cli_of()
    cases = [(cli.argv(**{"--date": "2030-5-2"}), "--date"), (cli.argv(**{"--date": "2030-02-30"}), "--date"),
             (cli.argv(**{"--earliest": "6:00"}), "--earliest"), (cli.argv(**{"--deadline": "24:00"}), "--deadline"),
             (cli.argv(**{"--fuel": "x"}), "--fuel")]
    for argv, name in cases:
        assert cli.run(argv) == (2, "", f"參數錯誤：{name}。請以 --help 查看用法。\n")
    for argv in (cli.argv(**{"--trip-type": "loop"}), cli.argv(**{"--config": None}), ["plan"], [],
                 ["other"], cli.argv() + ["--unknown", "1"]):
        assert cli.run(argv) == (2, "", "參數錯誤：參數不完整或無法辨識。請以 --help 查看用法。\n")
    assert cli.log == [] and cli.factory_calls == []


def test_exit_2_for_a_form_error_of_the_deadline(cli_of):
    cli = cli_of(replies=[gpx_reply()])
    assert cli.run(cli.argv(**{"--deadline": "05:00"})) == (2, "", "表單錯誤：deadline_not_after_departure\n")
    assert cli.run(cli.argv(**{"--fuel": "120"})) == (2, "", "表單錯誤：start_fuel_out_of_range\n")
    assert cli.log == []


def test_exit_2_for_an_unreadable_or_empty_gpx_path(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply()])
    unreadable = "讀不到這個路徑的目標路線 GPX：請確認路徑正確、檔案不超過 50 MB。\n"
    for path in (tmp_path / FOLDER / "missing.gpx", tmp_path / FOLDER, "   "):
        assert cli.run(cli.argv(gpx_path=path)) == (2, "", unreadable)
    assert cli.log == []
    assert CLI.TX_CLI_GPX_UNREADABLE == "讀不到這個路徑的目標路線 GPX：請確認路徑正確、檔案不超過 50 MB。"


def test_exit_2_for_a_configuration_that_is_not_ready(cli_of, tmp_path):
    cli = cli_of()
    code, out, err = cli.run(cli.argv(config=tmp_path / "missing-config.json"))
    assert (code, out) == (2, "")
    assert err == "設定錯誤：下列元件沒有就緒：" + ", ".join(B.COMPONENT_CODES) + "\n"
    assert cli.factory_calls == [] and cli.log == []


@pytest.mark.parametrize("outcome, code, kind", [("refuel", 2, "refuel_unsupported"), ("break", 2, "break_blocked"),
                                                 ("planner", 4, "planner_unavailable"),
                                                 ("preparation", 4, "preparation_failed")])
def test_outcomes_without_a_plan_result_show_only_their_kind(cli_of, monkeypatch, outcome, code, kind):
    cli = cli_of()
    made = {"refuel": lambda: RUN.RefuelUnsupported((SECRET,)), "break": lambda: RUN.BreakBlocked((SECRET,)),
            "planner": lambda: RUN.PlannerUnavailable(RUN.texts.TX_PLANNER_UNAVAILABLE),
            "preparation": lambda: RUN.PreparationFailed(RUN.texts.TX_EVALUATION_FAILED)}
    monkeypatch.setattr(RUN, "start_plan", lambda form, ctx: made[outcome]())
    assert cli.run(cli.argv(km="3.3")) == (code, "", f"沒有產生 PlanResult：{kind}\n")


def test_exit_4_for_an_exception_with_nothing_of_it_shown(cli_of, monkeypatch):
    cli = cli_of()

    def boom(*args, **kwargs):
        raise ValueError(SECRET)

    monkeypatch.setattr(B.ConfiguredBackend, "new_context", boom)
    assert cli.run(cli.argv(km="3.3")) == (4, "", "程式錯誤：這次規劃沒有完成。\n")


@pytest.mark.parametrize("held", [None, "not bytes", bytearray(b"<gpx/>")])
def test_t5_a_holder_that_gives_no_bytes_is_a_program_error(cli_of, monkeypatch, tmp_path, held):
    """CL-CONF-15 point 2: nothing is shown, the Planner is not called and no JSON is written."""
    monkeypatch.setattr(CLI, "_held_bytes", lambda backend, ref: held)
    cli = cli_of(replies=[gpx_reply()])
    target = tmp_path / "result.json"
    assert cli.run(cli.argv(km="3.3", json_out=target)) == PROGRAM_ERROR
    assert cli.steps() == [] and not target.exists()


def test_t6_the_only_private_member_read_is_staged_in_held_bytes():
    """CL-CONF-15 point 1: one attribute whose name starts with `_`: `_staged`, read, in `_held_bytes`."""
    tree = ast.parse(CLI_FILE.read_text(encoding="utf-8"))
    private = [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr.startswith("_")]
    assert len(private) == 1
    assert private[0].attr == "_staged" and isinstance(private[0].ctx, ast.Load)
    held = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_held_bytes"]
    assert len(held) == 1
    assert any(node is private[0] for statement in held[0].body for node in ast.walk(statement))
    assert "CL-CONF-15" in ast.get_docstring(held[0])


def test_help_exits_0_and_names_no_path(cli_of, tmp_path):
    cli = cli_of()
    for argv, word in ((["--help"], "plan"), (["plan", "--help"], "--turnaround-km")):
        code, out, err = cli.run(argv)
        assert code == 0 and err == "" and word in out
        check_wording(out)
        assert str(tmp_path) not in out


# ================================================================ AC(4): the key and the Planner of CONF-5, no network

def test_ac4_main_uses_load_backend_with_the_env_file_and_the_injected_factory(cli_of, monkeypatch):
    cli = cli_of(replies=[gpx_reply()])
    seen = []
    real = B.load_backend

    def recording(config_path, *, env_file=None, client_factory=None, clock=None):
        seen.append((config_path, env_file, client_factory))
        return real(config_path, env_file=env_file, client_factory=client_factory, clock=clock)

    monkeypatch.setattr(B, "load_backend", recording)
    code, _, _ = cli.run(cli.argv(km="3.3"))
    assert code == 0
    assert seen == [(str(cli.world.config_path), cli.env, cli.factory)]
    assert len(cli.factory_calls) == 1 and cli.steps()[0] == "understand"
    assert os.environ[KEY] == P.FAKE_KEY                    # read from the `.env` under tmp_path
    assert inspect.signature(CLI.main).parameters["env_file"].default is B.ENTRY_ENV_FILE


def test_ac4_without_a_key_the_planner_is_not_ready_and_no_client_is_made(cli_of):
    cli = cli_of(key=False)
    code, out, err = cli.run(cli.argv(km="3.3"))
    assert (code, out, err) == (2, "", "設定錯誤：下列元件沒有就緒：planner\n")
    assert cli.factory_calls == [] and cli.log == []
    assert not os.environ.get(KEY)


def test_ac4_the_key_is_in_no_output(cli_of, tmp_path):
    cli = cli_of(replies=[gpx_reply(), gpx_reply()])
    cli.run(cli.argv(km="3.3", json_out=tmp_path / "r.json"))
    cli.run(cli.argv())
    assert all(P.FAKE_KEY not in text for text in cli.outputs)
    assert P.FAKE_KEY not in (tmp_path / "r.json").read_text(encoding="utf-8")


def test_ac4_the_guards_are_in_effect():
    import socket

    from app_support import ANTHROPIC_CLIENTS, NetworkUsed

    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    import anthropic
    anthropic.Anthropic()
    assert ANTHROPIC_CLIENTS == [1]
    ANTHROPIC_CLIENTS.clear()


def test_ac4_python_m_runs_the_command_line_without_opening_the_repository_env(tmp_path):
    """`python -m moto_copilot.product` in a child process: `--help` (exit 0) and a configuration
    that does not exist (exit 2, every component not ready). The fake key is in the child's
    environment, so `load_api_key` opens no file (also not the repository's `.env`, CONF-5 AC(1));
    nothing reaches the Planner."""
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", ""), "PYTHONPATH": str(SRC), KEY: P.FAKE_KEY,
           "PYTHONIOENCODING": "utf-8"}
    base = [sys.executable, "-m", "moto_copilot.product"]
    shown = subprocess.run(base + ["--help"], capture_output=True, env=env, timeout=120)
    assert shown.returncode == 0 and b"plan" in shown.stdout
    gpx_path = write_gpx(tmp_path, LOOP_NAME, gpx(loop_points()))
    argv = ["plan", "--config", str(tmp_path / "missing-config.json"), "--gpx", str(gpx_path),
            "--trip-type", "round_trip", "--date", "2030-05-02", "--earliest", "06:00", "--deadline", "17:00",
            "--fuel", "80", "--turnaround-km", "3.3"]
    done = subprocess.run(base + argv, capture_output=True, env=env, timeout=120)
    assert done.returncode == 2 and done.stdout == b""
    err = done.stderr.decode("utf-8").replace("\r\n", "\n")     # the child's text stream on Windows
    assert err == "設定錯誤：下列元件沒有就緒：" + ", ".join(B.COMPONENT_CODES) + "\n"
    check_no_location(err, tmp_path)


# ================================================================ static checks of the module

def _strings(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def test_dd_conf_1_the_command_line_imports_only_what_is_allowed():
    names = _module_imports(CLI_FILE, "moto_copilot.product")
    assert _dd_conf_1_violations(names) == []
    assert not [n for n in names if n.startswith("moto_copilot.planner.llm")]
    assert not [n for n in names if n.startswith("moto_copilot.routing.") and n != "moto_copilot.routing.target_gpx"]


def test_no_print_logging_environment_or_spend_authorization_in_the_module():
    tree = ast.parse(CLI_FILE.read_text(encoding="utf-8"))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
        {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert names & {"print", "logging", "getLogger", "environ", "getenv", "putenv", "SpendAuthorization",
                    "AnthropicTransport", "LlmPlanner", "expanduser", "expandvars", "glob", "rglob", "socket",
                    "urlopen", "load_api_key", "mkdir", "unlink"} == set()


def test_the_module_texts_follow_the_wording_rules():
    for text in _strings(CLI_FILE):
        check_wording(text)
    doc = ast.get_docstring(ast.parse(CLI_FILE.read_text(encoding="utf-8")))
    assert "has not been validated" in doc and doc.count("validated") == 1      # H-3: never described as validated
    assert "CL-CONF-13" in doc
    for text in (CLI.TX_CLI_USAGE, CLI.TX_CLI_NOT_READY, CLI.TX_CLI_FORM, CLI.TX_CLI_NO_RESULT, CLI.TX_CLI_PROGRAM,
                 CLI.TX_CLI_JSON_UNWRITABLE, CLI.TX_CLI_GPX_UNREADABLE, CLI.TX_CLI_QUOTE_HIDDEN):
        check_wording(text)
        assert "{" not in text.replace("{name}", "").replace("{codes}", "").replace("{kind}", "")


def test_the_exit_codes_are_dd_conf_16s():
    assert (CLI.EXIT_OK, CLI.EXIT_USAGE, CLI.EXIT_CLARIFICATION, CLI.EXIT_PROGRAM) == (0, 2, 3, 4)


@pytest.mark.parametrize("path", [CLI_FILE, Path(__file__)])
def test_lf_line_endings(path):
    assert b"\r\n" not in path.read_bytes()
