"""SPEC-SRC v1 SRC-2 (Issue #56): the CWA structure probe, experiments/cwa_probe/probe.py (§4.3,
§5.2 AC(1) to AC(6); CL-SRC-2, CL-SRC-3, CL-SRC-4; H-1, H-3).

No test sends a network request: every run gives the probe a stand-in `opener` (`Opener`), which
SRC-1's `CwaClient` calls instead of its HTTPS transport, and an autouse fixture makes every socket
call fail. Every run uses a synthetic repository root under `tmp_path` (its own `.env` with fake
values, its own `experiments/cwa_probe/results/`), a synthetic environment mapping and a raw
directory under `tmp_path`, so the real `.env` is never read: a guard makes reading any file
outside `tmp_path` fail during a run. The key is the synthetic `FAKE_KEY`; it holds "/", "+" and
"=" so that its URL-encoded forms differ from it. Reply bodies are synthetic JSON shaped like an
open data reply; the place names are public administrative names (南投縣 and its townships), the
codes, coordinates, values and dates (2031) are made up, and none of it is CWA data.

The checks are functions `check_*(module, tmp_path, monkeypatch)`; the AC tests run them on the
probe, and the mutation tests at the end run them on changed copies of the probe written to
`tmp_path` (H-1 and H-3 mutation evidence).
"""
from __future__ import annotations

import ast
import importlib.util
import io
import json
import pathlib
import socket
import sys
from pathlib import Path
from urllib.parse import quote

import pytest

from moto_copilot.contracts.freeze_manifest import rule_b_sha256
from moto_copilot.sources import cwa

ROOT = Path(__file__).resolve().parents[1]
PROBE_FILE = ROOT / "experiments" / "cwa_probe" / "probe.py"
FAKE_KEY = "CWA-SYNTH-PROBE/FAKE+KEY=0001"  # synthetic; never a real key
KEY_NAME = "CWA_API_KEY"
OTHER_NAME = "SYNTH_OTHER_SECRET"
OTHER_VALUE = "fake-other-variable-value-never-to-be-used"
SUMMARY_REL = "experiments/cwa_probe/results/probe-20311231.json"
F3H, F12H, SUN = "F-D0047-089", "F-D0047-091", "A-B0062-001"
COUNTY = "南投縣"  # a public county name
TOWNS = ("埔里鎮", "魚池鄉", "仁愛鄉", "竹山鎮", "水里鄉", "信義鄉", "國姓鄉")  # public township names
SENTINEL = "VALUE-SENTINEL"  # every forecast value of the synthetic replies holds it
REQUESTS3 = (f"{F3H};LocationName={COUNTY}", f"{F12H};LocationName={COUNTY}", f"{SUN};LocationName={COUNTY}")


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


P = _load(PROBE_FILE, "cwa_probe_under_test")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# ================================================================ synthetic replies

def _iso(hour: int) -> str:
    day, hour = divmod(hour, 24)
    return f"2031-01-{1 + day:02d}T{hour:02d}:00:00+08:00"


ABSENT = object()


def forecast(*, towns=TOWNS, step=3, count=4, success="true", data_time=True) -> dict:
    """A synthetic forecast reply shaped like an open data reply (made-up codes and values)."""
    locations = []
    for number, town in enumerate(towns):
        elements = [{"ElementName": "天氣現象", "Time": [
            {"StartTime": _iso(i * step), "EndTime": _iso((i + 1) * step),
             "ElementValue": [{"Weather": f"{SENTINEL}-W{i}", "WeatherCode": "99"}]} for i in range(count)]}]
        if data_time:
            elements.append({"ElementName": "溫度", "Time": [
                {"DataTime": _iso(i * step), "ElementValue": [{"Temperature": f"{SENTINEL}-T{i}"}]}
                for i in range(count)]})
        locations.append({"LocationName": town, "Geocode": f"SYN{number:04d}", "Latitude": "1.25",
                          "Longitude": "2.5", "WeatherElement": elements})
    reply = {"result": {"resource_id": "synthetic", "fields": [{"id": "x", "type": "String"}]},
             "records": {"Locations": [{"DatasetDescription": "synthetic", "LocationsName": COUNTY,
                                        "Dataid": "SYN", "Location": locations}]}}
    if success is not ABSENT:
        reply = {"success": success, **reply}
    return reply


def sun_reply(dates=("2031-01-03", "2031-01-01", "2031-01-02")) -> dict:
    return {"success": "true", "records": {"locations": {"location": [{"CountyName": COUNTY, "time": [
        {"Date": day, "SunRiseTime": "06:40", "SunSetTime": "17:20", "BeginCivilTwilightTime": "06:15",
         "EndCivilTwilightTime": "17:45"} for day in dates]}]}}}


def body(reply) -> bytes:
    return json.dumps(reply, ensure_ascii=False).encode("utf-8")


OK3 = (body(forecast(step=3)), body(forecast(step=12, count=2)), body(sun_reply()))


# ================================================================ stand-ins

class Reply:
    def __init__(self, status: int, data: bytes):
        self.status = status
        self._stream = io.BytesIO(data)
        self.closed = False

    def read(self, amount: int) -> bytes:
        return self._stream.read(amount)

    def close(self) -> None:
        self.closed = True


class Opener:
    """SRC-1's `opener` stand-in: records each call and answers from a script of bytes (a 200),
    `(status, bytes)` or an exception."""

    def __init__(self, script, before=None):
        self.script = list(script)
        self.calls: list[tuple[str, dict, float]] = []
        self.before = before

    def __call__(self, url, headers, timeout):
        self.calls.append((url, dict(headers), timeout))
        if self.before is not None:
            self.before(len(self.calls))
        item = self.script[len(self.calls) - 1]
        if isinstance(item, BaseException):
            raise item
        status, data = (200, item) if isinstance(item, bytes) else item
        return Reply(status, data)


class RecordingEnviron(dict):
    """An environment mapping that records every name asked for and any listing of it."""

    def __init__(self, values=()):
        super().__init__(values)
        self.asked: list[str] = []
        self.listed = False

    def get(self, name, default=None):
        self.asked.append(name)
        return super().get(name, default)

    def __getitem__(self, name):
        self.asked.append(name)
        return super().__getitem__(name)

    def __contains__(self, name):
        self.asked.append(name)
        return super().__contains__(name)

    def __iter__(self):
        self.listed = True
        return super().__iter__()

    def keys(self):
        self.listed = True
        return super().keys()

    def items(self):
        self.listed = True
        return super().items()

    def values(self):
        self.listed = True
        return super().values()

    def copy(self):
        self.listed = True
        return super().copy()


class Outcome:
    def __init__(self, world, code, out, err, opener):
        self.code, self.out, self.err, self.opener = code, out, err, opener
        self.reads = list(world.reads)
        path = world.root / SUMMARY_REL
        self.summary_text = path.read_text(encoding="utf-8") if path.exists() else None
        self.summary = json.loads(self.summary_text) if self.summary_text is not None else None
        self.raw = {p.name: p.read_bytes() for p in sorted(world.raw.iterdir())}

    @property
    def sent(self) -> int:
        return len(self.opener.calls)


class World:
    """A synthetic repository root, raw directory and environment under `tmp_path`."""

    def __init__(self, tmp_path: Path, module, monkeypatch):
        self.tmp = tmp_path
        self.module = module
        self.monkeypatch = monkeypatch
        self.root = tmp_path / "repo"
        (self.root / "experiments" / "cwa_probe").mkdir(parents=True)
        self.raw = tmp_path / "raw"
        self.raw.mkdir()
        # A stand-in for the repository this probe file is in (its `REPO_ROOT`), so that a run does
        # not depend on where `tmp_path` is: with a base temp inside the real repository, the raw
        # directory would otherwise be refused as inside it. The real root is tested separately.
        self.real = tmp_path / "real-repo"
        (self.real / "src").mkdir(parents=True)
        self.reads: list[Path] = []

    def dotenv(self, text: str) -> None:
        (self.root / ".env").write_text(text, encoding="utf-8")

    def argv(self, requests=REQUESTS3, *, name=KEY_NAME, raw=None, summary=SUMMARY_REL) -> list[str]:
        argv = [] if name is None else ["--key-env-name", name]
        for request in requests:
            argv += ["--request", request]
        if raw is not False:
            argv += ["--raw-dir", str(self.raw if raw is None else raw)]
        if summary is not None:
            argv += ["--summary-out", summary]
        return argv

    def _guard_reads(self, patch):
        """During a run: reads outside `tmp_path` fail, and the probe's `REPO_ROOT` is `self.real`."""
        world = self
        patch.setattr(self.module, "REPO_ROOT", self.real)
        tmp = str(self.tmp.resolve()).lower()

        def guarded(original):
            def read(path, *args, **kwargs):
                resolved = Path(path).resolve()
                if not str(resolved).lower().startswith(tmp):
                    raise AssertionError("a file outside tmp_path was read")
                world.reads.append(resolved)
                return original(path, *args, **kwargs)
            return read

        for name in ("read_bytes", "read_text"):
            patch.setattr(pathlib.Path, name, guarded(getattr(pathlib.Path, name)))
        real_open = open

        def module_open(file, mode="r", *args, **kwargs):
            if "r" in mode or "+" in mode:
                return guarded(real_open)(file, mode, *args, **kwargs)
            return real_open(file, mode, *args, **kwargs)
        patch.setattr(self.module, "open", module_open, raising=False)

    def run(self, script=OK3, *, argv=None, environ=None, opener=None, **argv_options) -> Outcome:
        opener = Opener(script) if opener is None else opener
        environ = RecordingEnviron({KEY_NAME: FAKE_KEY}) if environ is None else environ
        out, err = io.StringIO(), io.StringIO()
        self.reads = []
        with self.monkeypatch.context() as patch:
            self._guard_reads(patch)
            code = self.module.run(self.argv(**argv_options) if argv is None else argv, repo_root=self.root,
                                   environ=environ, opener=opener, stdout=out, stderr=err)
        return Outcome(self, code, out.getvalue(), err.getvalue(), opener)


def _lower_hex(text: str) -> str:
    out, i = [], 0
    while i < len(text):
        if text[i] == "%" and i + 3 <= len(text):
            out.append(text[i:i + 3].lower())
            i += 3
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def key_variants(key: str = FAKE_KEY) -> dict[str, str]:
    """The key's forms a reply could echo. `quote_plus` equals `quote` for a key SRC-1 accepts (no
    space), so it adds no form of its own."""
    return {"as is": key, "quote": quote(key, safe=""), "quote keeping /": quote(key),
            "quote lower hex": _lower_hex(quote(key, safe="")), "quote keeping / lower hex": _lower_hex(quote(key)),
            "json \\/": key.replace("/", "\\/")}


def assert_no_key_anywhere(outcome: Outcome) -> None:
    """AC(1): the key, in each of its forms, is in neither output, nor the summary, nor a raw file
    name, nor a raw file's content (CL-SRC-4)."""
    places = {"stdout": outcome.out, "stderr": outcome.err, "summary": outcome.summary_text or "",
              "raw names": " ".join(outcome.raw)}
    for label, text in places.items():
        for form, value in key_variants().items():
            assert value not in text, f"the key ({form}) is in {label}"
    for name, data in outcome.raw.items():
        for form, value in key_variants().items():
            assert value.encode() not in data, f"the key ({form}) is in the raw file {name}"


# ================================================================ checks: AC(1) the key

def check_environment_value_is_used_and_dotenv_is_not_read(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    world.dotenv(f"{KEY_NAME}=fake-dotenv-value-not-to-be-used\n")
    environ = RecordingEnviron({KEY_NAME: FAKE_KEY, OTHER_NAME: OTHER_VALUE})
    outcome = world.run(environ=environ)
    assert outcome.code == 0 and outcome.sent == 3
    assert [call[1] for call in outcome.opener.calls] == [{"Authorization": FAKE_KEY}] * 3
    assert outcome.reads == [], "the .env was read although the environment has the key"
    assert environ.asked == [KEY_NAME] and not environ.listed
    assert_no_key_anywhere(outcome)


def check_dotenv_is_read_for_the_one_variable_only(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    world.dotenv(f"# synthetic\n{OTHER_NAME}={OTHER_VALUE}\nCWA_API_KEY_OTHER=x-{OTHER_VALUE}\n"
                 f"  {KEY_NAME} = \"{FAKE_KEY}\"  \nANTHROPIC_API_KEY=sk-ant-{OTHER_VALUE}\n")
    environ = RecordingEnviron({OTHER_NAME: OTHER_VALUE, "CWA_API_KEY_OTHER": OTHER_VALUE})
    outcome = world.run(environ=environ)
    assert outcome.code == 0 and outcome.sent == 3
    assert [call[1] for call in outcome.opener.calls] == [{"Authorization": FAKE_KEY}] * 3
    assert outcome.reads == [(world.root / ".env").resolve()]
    assert environ.asked == [KEY_NAME] and not environ.listed
    for text in (outcome.out, outcome.err, outcome.summary_text):
        assert OTHER_VALUE not in text
    assert_no_key_anywhere(outcome)


def check_an_empty_environment_value_falls_back_to_dotenv(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    world.dotenv(f"{KEY_NAME}='{FAKE_KEY}'\n")
    outcome = world.run(environ=RecordingEnviron({KEY_NAME: ""}))
    assert outcome.code == 0
    assert outcome.opener.calls[0][1] == {"Authorization": FAKE_KEY}


def check_other_variables_never_make_a_key(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    world.dotenv(f"{OTHER_NAME}={OTHER_VALUE}\nCWA_API_KEY_OTHER={OTHER_VALUE}\n{KEY_NAME}=\n")
    environ = RecordingEnviron({OTHER_NAME: OTHER_VALUE, "cwa_api_key": OTHER_VALUE})
    outcome = world.run(environ=environ)
    assert outcome.code == 2 and outcome.sent == 0
    assert outcome.err.startswith("refused: no value for --key-env-name")
    assert outcome.summary is None and outcome.raw == {}
    assert OTHER_VALUE not in outcome.out + outcome.err


def check_no_dotenv_and_no_environment_is_refused(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run(environ=RecordingEnviron())
    assert outcome.code == 2 and outcome.sent == 0 and outcome.summary is None


def check_the_key_is_never_shown(module, tmp_path, monkeypatch):
    """Every path of a run: all replies, each failure, CL-SRC-2, CL-SRC-4 and the refusals."""
    scripts = [OK3, ((401, b"{}"),), ((500, b"{}"),), (TimeoutError("synthetic"),), (OSError(FAKE_KEY),),
               (b"\xef\xbb\xbf{}",), (body(forecast(success="false")),),
               (body({"echo": FAKE_KEY}),), (body({"echo": quote(FAKE_KEY, safe="")}),)]
    for number, script in enumerate(scripts):
        world = World(tmp_path / f"s{number}", module, monkeypatch)
        outcome = world.run(script)
        if script is OK3:
            assert outcome.code == 0 and outcome.summary is not None and len(outcome.raw) == 3
        assert_no_key_anywhere(outcome)
    for number, argv_options in enumerate([{"requests": ()}, {"raw": False}, {"summary": None},
                                           {"requests": (f"{F3H};LocationName={FAKE_KEY}",)},
                                           {"name": "ANTHROPIC_API_KEY"}]):
        world = World(tmp_path / f"r{number}", module, monkeypatch)
        outcome = world.run(**argv_options)
        assert outcome.code == 2 and outcome.sent == 0
        assert_no_key_anywhere(outcome)


def check_a_reply_echoing_the_key_is_not_written_and_stops(module, tmp_path, monkeypatch):
    """CL-SRC-4: each form of the key in the first reply, in a value and in a key name."""
    for number, (form, value) in enumerate(key_variants().items()):
        for where, raw in (("value", ('{"success": "true", "note": "x' + value + 'y"}').encode()),
                           ("key name", ('{"success": "true", "' + value + '": 1}').encode())):
            world = World(tmp_path / f"e{number}{where[0]}", module, monkeypatch)
            outcome = world.run((raw,) + OK3[1:])
            assert outcome.code == 1, (form, where)
            assert outcome.sent == 1, f"a request was sent after key_echoed ({form}, {where})"
            assert outcome.raw == {}, f"the reply that echoes the key was written ({form}, {where})"
            assert outcome.err == "key_echoed\n"
            entry = outcome.summary["replies"][0]
            assert set(entry) == {"request", "status"} and entry["status"] == "key_echoed"
            assert outcome.summary["stopped"]["reason"] == "key_echoed"
            assert_no_key_anywhere(outcome)


def check_a_unicode_escaped_echo_is_found(module, tmp_path, monkeypatch):
    """The key spelled with JSON \\u escapes is found in the decoded strings."""
    world = World(tmp_path, module, monkeypatch)
    escaped = "".join(f"\\u{ord(char):04x}" for char in FAKE_KEY)
    outcome = world.run((('{"success": "true", "note": "' + escaped + '"}').encode(),) + OK3[1:])
    assert outcome.code == 1 and outcome.sent == 1 and outcome.raw == {}
    assert outcome.err == "key_echoed\n"


def check_a_later_echo_keeps_the_earlier_replies(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run((OK3[0], body({"success": "true", "k": FAKE_KEY}), OK3[2]))
    assert outcome.code == 1 and outcome.sent == 2
    assert list(outcome.raw) == [f"01-{F3H}.json"] and outcome.raw[f"01-{F3H}.json"] == OK3[0]
    assert [entry["status"] for entry in outcome.summary["replies"]] == ["ok", "key_echoed"]


def check_a_request_holding_the_key_is_refused(module, tmp_path, monkeypatch):
    for number, request in enumerate([f"{F3H};LocationName={FAKE_KEY}", f"{F3H};ElementName=a{quote(FAKE_KEY, safe='')}"]):
        world = World(tmp_path / f"q{number}", module, monkeypatch)
        outcome = world.run(requests=(request,))
        assert outcome.code == 2 and outcome.sent == 0
        assert "holds the key" in outcome.err


def check_the_key_env_name_is_checked(module, tmp_path, monkeypatch):
    for number, name in enumerate(["ANTHROPIC_API_KEY", "anthropic_api_key", "Anthropic_Base", "", "1ABC",
                                   "CWA-API-KEY", "CWA API KEY", "CWA_API_KEY\n", "X" * 129]):
        world = World(tmp_path / f"n{number}", module, monkeypatch)
        environ = RecordingEnviron({name: FAKE_KEY, KEY_NAME: FAKE_KEY})
        outcome = world.run(environ=environ, name=name)
        assert outcome.code == 2 and outcome.sent == 0, repr(name)
        assert environ.asked == [] and outcome.reads == []
        assert "--key-env-name" in outcome.err
    world = World(tmp_path / "missing", module, monkeypatch)
    outcome = world.run(name=None)
    assert outcome.code == 2 and outcome.sent == 0


def check_a_key_refused_by_src1_is_refused_before_sending(module, tmp_path, monkeypatch):
    for number, key in enumerate(["has space", "tab\tkey", "非ASCII", "x" * 513]):
        world = World(tmp_path / f"k{number}", module, monkeypatch)
        outcome = world.run(environ=RecordingEnviron({KEY_NAME: key}))
        assert outcome.code == 2 and outcome.sent == 0
        assert outcome.err.startswith("refused: the key is not 1 to 512 visible ASCII characters")
        assert key not in outcome.err + outcome.out


def check_refusals_do_not_read_the_key(module, tmp_path, monkeypatch):
    """A refusal of --request, --raw-dir or --summary-out comes before the key is looked up."""
    cases = [{"requests": ("bad",)}, {"requests": (F3H,) * 7}, {"raw": False}, {"summary": "x.json"}]
    for number, argv_options in enumerate(cases):
        world = World(tmp_path / f"c{number}", module, monkeypatch)
        world.dotenv(f"{KEY_NAME}={FAKE_KEY}\n")
        environ = RecordingEnviron({KEY_NAME: FAKE_KEY})
        outcome = world.run(environ=environ, **argv_options)
        assert outcome.code == 2 and outcome.sent == 0
        assert environ.asked == [] and outcome.reads == [], argv_options


# ================================================================ checks: AC(2) the requests

BAD_REQUESTS = [
    "", "f-d0047-089", "F-D0047-08", "F-D0047-0890", " F-D0047-089", "F-D0047-089 ", "F-D0047-089;",
    "F-D0047-089;LocationName", "F-D0047-089;LocationName=", f"F-D0047-089;LocationName={COUNTY},",
    f"F-D0047-089;LocationName=,{COUNTY}", f"F-D0047-089;LocationName={COUNTY},,埔里鎮",
    "F-D0047-089;ElementName=溫度;LocationName=南投縣", "F-D0047-089;LocationName=a;LocationName=b",
    "F-D0047-089;ElementName=a;ElementName=b", "F-D0047-089;foo=bar", "F-D0047-089;locationName=南投縣",
    "F-D0047-089;LocationName=南投縣;ElementName=溫度;", "F-D0047-089;LocationName=南投縣;x=1",
    "F-D0047-089;LocationName=a\x00b", "F-D0047-089;LocationName=a\nb", "F-D0047-089;ElementName=a\u200bb",
    "F-D0047-089;ElementName=a\x7fb", "F-D0047-089;LocationName=a\ufeff", "Ｆ-D0047-089",
]


def check_bad_requests_are_refused_before_sending(module, tmp_path, monkeypatch):
    for number, request in enumerate(BAD_REQUESTS):
        world = World(tmp_path / f"b{number}", module, monkeypatch)
        outcome = world.run(requests=(request, REQUESTS3[0]))
        assert outcome.code == 2 and outcome.sent == 0, repr(request)
        assert outcome.err.startswith("refused: ") and outcome.summary is None
        if request.strip():
            assert request not in outcome.err


def check_more_than_six_requests_are_refused(module, tmp_path, monkeypatch):
    world = World(tmp_path / "seven", module, monkeypatch)
    outcome = world.run(requests=(REQUESTS3[0],) * 7)
    assert outcome.code == 2 and outcome.sent == 0 and "more than 6" in outcome.err
    world = World(tmp_path / "none", module, monkeypatch)
    outcome = world.run(requests=())
    assert outcome.code == 2 and outcome.sent == 0
    world = World(tmp_path / "six", module, monkeypatch)
    outcome = world.run((OK3[0],) * 6, requests=(REQUESTS3[0],) * 6)
    assert outcome.code == 0 and outcome.sent == 6
    assert sorted(outcome.raw) == [f"{n:02d}-{F3H}.json" for n in range(1, 7)]


def check_good_requests_are_sent_as_given(module, tmp_path, monkeypatch):
    requests = (F3H, f"{F12H};LocationName={COUNTY},埔里鎮", f"{SUN};ElementName=a b,c=d",
                f"{F3H};LocationName={COUNTY};ElementName=溫度,天氣現象")
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run((OK3[0],) * 4, requests=requests)
    assert outcome.code == 0
    expected = [cwa._request_url(F3H), cwa._request_url(F12H, (COUNTY, "埔里鎮")),
                cwa._request_url(SUN, (), ("a b", "c=d")),
                cwa._request_url(F3H, (COUNTY,), ("溫度", "天氣現象"))]
    assert [call[0] for call in outcome.opener.calls] == expected
    assert [entry["request"] for entry in outcome.summary["replies"]] == [
        {"index": 1, "dataset_id": F3H, "LocationName": [], "ElementName": []},
        {"index": 2, "dataset_id": F12H, "LocationName": [COUNTY, "埔里鎮"], "ElementName": []},
        {"index": 3, "dataset_id": SUN, "LocationName": [], "ElementName": ["a b", "c=d"]},
        {"index": 4, "dataset_id": F3H, "LocationName": [COUNTY], "ElementName": ["溫度", "天氣現象"]}]


# ================================================================ checks: AC(3) stop at the first failure

FAILURES = {
    "unauthorized 401": ((401, b'{"x": 1}'), "unauthorized"),
    "unauthorized 403": ((403, b"{}"), "unauthorized"),
    "not_found": ((404, b"{}"), "not_found"),
    "http_error 500": ((500, b"{}"), "http_error"),
    "http_error 429": ((429, b"{}"), "http_error"),
    "redirected": ((302, b""), "redirected"),
    "timeout": (TimeoutError("synthetic"), "timeout"),
    "network": (ConnectionResetError("synthetic"), "network"),
    "not_json BOM": (b'\xef\xbb\xbf{"success": "true"}', "not_json"),
    "not_json duplicate": (b'{"a": 1, "a": 2}', "not_json"),
    "not_json text": (b"<html></html>", "not_json"),
}


def check_each_failure_stops_the_run(module, tmp_path, monkeypatch):
    for number, (label, (item, reason)) in enumerate(FAILURES.items()):
        for at in (1, 2):
            world = World(tmp_path / f"f{number}{at}", module, monkeypatch)
            script = list(OK3)
            script[at - 1] = item
            outcome = world.run(tuple(script))
            assert outcome.code == 1, label
            assert outcome.sent == at, f"a request was sent after {label}"
            entries = outcome.summary["replies"]
            assert [entry["status"] for entry in entries] == ["ok"] * (at - 1) + [reason]
            assert set(entries[-1]) == {"request", "status"}
            assert outcome.summary["stopped"] == {"request": at, "reason": reason, "note": module.STOP_NOTES[reason]}
            assert outcome.summary["requests_sent"] == at and outcome.summary["requests_planned"] == 3
            assert len(outcome.raw) == at - 1
            assert f"stopped: request {at} of 3: {reason}" in outcome.err
            assert "route to the Design Authority" in outcome.err


def check_a_too_large_reply_stops_the_run(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run((b" " * (cwa.MAX_RESPONSE_BYTES + 1),) + OK3[1:])
    assert outcome.code == 1 and outcome.sent == 1
    assert outcome.summary["stopped"]["reason"] == "too_large"


SUCCESS_VALUES = [("false", "false"), (False, False), (True, True), ("TRUE", "TRUE"), (" true", " true"),
                  (None, None), (0, 0), (1.5, 1.5), ({"a": 1}, {"type": "object"}), ([1], {"type": "array"}),
                  ("x" * 65, {"type": "string"}), ("a\nb", {"type": "string"})]


def check_success_not_true_is_recorded_and_stops(module, tmp_path, monkeypatch):
    """CL-SRC-2: only the value is recorded; the request counts as failed; the reply is written."""
    for number, (value, recorded) in enumerate(SUCCESS_VALUES):
        for at in (1, 2):
            world = World(tmp_path / f"v{number}{at}", module, monkeypatch)
            script = list(OK3)
            script[at - 1] = body(forecast(success=value))
            outcome = world.run(tuple(script))
            assert outcome.code == 1 and outcome.sent == at, repr(value)
            entry = outcome.summary["replies"][-1]
            assert entry == {"request": entry["request"], "status": "success_not_true", "success": recorded}
            assert outcome.summary["stopped"]["reason"] == "success_not_true"
            assert len(outcome.raw) == at
            assert SENTINEL not in outcome.summary_text


def check_success_true_or_absent_is_a_reply(module, tmp_path, monkeypatch):
    for number, success in enumerate(("true", ABSENT)):
        world = World(tmp_path / f"t{number}", module, monkeypatch)
        outcome = world.run((body(forecast(success=success)),) + OK3[1:])
        assert outcome.code == 0 and outcome.sent == 3
        assert outcome.summary["replies"][0]["status"] == "ok"
    world = World(tmp_path / "array", module, monkeypatch)
    outcome = world.run((b'[{"success": "false"}]',) + OK3[1:])
    assert outcome.code == 0, "only a top-level object's success counts (CL-SRC-2)"


def check_a_raw_file_that_exists_stops_the_run(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)

    def plant(call_number):
        if call_number == 2:
            (world.raw / f"02-{F12H}.json").write_bytes(b"planted")

    outcome = world.run(opener=Opener(OK3, before=plant))
    assert outcome.code == 1 and outcome.sent == 2
    assert outcome.raw[f"02-{F12H}.json"] == b"planted", "an existing raw file was overwritten"
    assert outcome.summary["stopped"]["reason"] == "raw_not_written"


def check_a_summary_defect_stops_the_run(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)

    def broken(*args, **kwargs):
        raise RuntimeError(f"synthetic defect {FAKE_KEY}")

    monkeypatch.setattr(module, "summarize_reply", broken)
    outcome = world.run()
    assert outcome.code == 1 and outcome.sent == 1
    assert outcome.summary["replies"][0] == {"request": outcome.summary["replies"][0]["request"],
                                            "status": "summary_error"}
    assert_no_key_anywhere(outcome)


def check_cl_src_3_rejections_say_route_to_da_and_never_url(module, tmp_path, monkeypatch):
    for reason in ("unauthorized", "not_json", "http_error", "success_not_true"):
        note = module.STOP_NOTES[reason]
        assert "Design Authority" in note and "不得把授權碼改放在 URL" in note and "之後的請求沒有送出" in note
    assert set(module.STOP_NOTES) == set(cwa.FAILURE_REASONS) | {"success_not_true", "key_echoed",
                                                                  "raw_not_written", "summary_error"}


# ================================================================ checks: AC(4) the places

def check_raw_dir_is_outside_the_repository_existing_and_empty(module, tmp_path, monkeypatch):
    world = World(tmp_path / "w", module, monkeypatch)
    inside = world.root / "experiments"
    (world.root / "empty_inside").mkdir()
    afile = tmp_path / "w" / "a_file"
    afile.write_bytes(b"x")
    full = tmp_path / "w" / "full"
    full.mkdir()
    (full / "x").write_bytes(b"x")
    cases = {"inside": inside, "empty inside": world.root / "empty_inside", "the root": world.root,
             "the probe's repository": world.real / "src", "missing": tmp_path / "w" / "missing",
             "a file": afile, "not empty": full}
    for label, raw in cases.items():
        environ = RecordingEnviron({KEY_NAME: FAKE_KEY})
        outcome = world.run(raw=raw, environ=environ)
        assert outcome.code == 2 and outcome.sent == 0, label
        assert "--raw-dir" in outcome.err and environ.asked == []
        assert outcome.summary is None
    outcome = world.run(raw=world.real / "src")
    assert "inside the repository" in outcome.err
    assert (full / "x").read_bytes() == b"x"


def check_the_true_repository_is_refused_as_raw_dir(module, tmp_path, monkeypatch):
    """Without the stand-in: the probe's own `REPO_ROOT` is the repository this file is in, and a
    directory inside it is refused as inside the repository (before its content is looked at)."""
    assert module.REPO_ROOT == ROOT
    world = World(tmp_path, module, monkeypatch)
    opener, environ = Opener(OK3), RecordingEnviron({KEY_NAME: FAKE_KEY})
    out, err = io.StringIO(), io.StringIO()
    code = module.run(world.argv(raw=ROOT / "src"), repo_root=world.root, environ=environ, opener=opener,
                      stdout=out, stderr=err)
    assert code == 2 and opener.calls == [] and environ.asked == []
    assert "inside the repository" in err.getvalue()


def check_summary_out_is_a_new_json_file_in_results(module, tmp_path, monkeypatch):
    world = World(tmp_path / "w", module, monkeypatch)
    results = world.root / "experiments" / "cwa_probe" / "results"
    results.mkdir()
    (results / "old.json").write_text("{}", encoding="utf-8")
    bad = ["experiments/cwa_probe/x.json", "experiments/cwa_probe/results/sub/x.json",
           "experiments/cwa_probe/results/x.txt", "experiments/cwa_probe/results/x", "x.json",
           "experiments/cwa_probe/results/../x.json", "experiments/cwa_probe/results/old.json",
           str(tmp_path / "w" / "outside.json"), str(module.REPO_ROOT / SUMMARY_REL), ""]
    for text in bad:
        environ = RecordingEnviron({KEY_NAME: FAKE_KEY})
        outcome = world.run(summary=text, environ=environ)
        assert outcome.code == 2 and outcome.sent == 0, text
        assert "--summary-out" in outcome.err and environ.asked == []
    assert (results / "old.json").read_text(encoding="utf-8") == "{}"
    outcome = world.run(summary=str(results / "new.json"))
    assert outcome.code == 0 and (results / "new.json").is_file()


def check_the_results_directory_is_made_when_missing(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    assert not (world.root / "experiments" / "cwa_probe" / "results").exists()
    outcome = world.run()
    assert outcome.code == 0 and outcome.summary is not None


# ================================================================ checks: AC(5) the summary

TOP_KEYS = {"title", "statement", "requests_planned", "requests_sent", "stopped", "replies"}
REPLY_KEYS = {"request", "status", "size_bytes", "sha256", "key_tree", "locations", "elements", "sun"}


def check_the_summary_has_exactly_the_fields(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run()
    summary = outcome.summary
    assert outcome.code == 0 and outcome.err == ""
    assert set(summary) == TOP_KEYS
    assert summary["requests_planned"] == summary["requests_sent"] == 3 and summary["stopped"] is None
    for number, (entry, raw) in enumerate(zip(summary["replies"], OK3), 1):
        assert set(entry) == REPLY_KEYS and entry["status"] == "ok"
        assert set(entry["request"]) == {"index", "dataset_id", "LocationName", "ElementName"}
        assert entry["size_bytes"] == len(raw) and entry["sha256"] == rule_b_sha256(raw)
        assert set(entry["locations"]) == {"count", "first"}
        for location in entry["locations"]["first"]:
            assert set(location) == {"name", "code"}
        for element in entry["elements"] or []:
            assert set(element) == {"name", "periods", "earliest_start", "latest_end"}
            for period in element["periods"] or []:
                assert set(period) == {"seconds", "count"}
    assert outcome.out == outcome.summary_text
    assert outcome.raw == {f"01-{F3H}.json": OK3[0], f"02-{F12H}.json": OK3[1], f"03-{SUN}.json": OK3[2]}


def check_the_summary_values(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    summary = world.run().summary
    three, twelve, sun = summary["replies"]
    assert three["locations"] == {"count": 7, "first": [{"name": town, "code": f"SYN{n:04d}"}
                                                         for n, town in enumerate(TOWNS[:5])]}
    assert three["elements"] == [
        {"name": "天氣現象", "periods": [{"seconds": 10800, "count": 28}],
         "earliest_start": "2031-01-01T00:00:00+08:00", "latest_end": "2031-01-01T12:00:00+08:00"},
        {"name": "溫度", "periods": None, "earliest_start": None, "latest_end": None}]
    assert twelve["elements"][0] == {"name": "天氣現象", "periods": [{"seconds": 43200, "count": 14}],
                                     "earliest_start": "2031-01-01T00:00:00+08:00",
                                     "latest_end": "2031-01-02T00:00:00+08:00"}
    assert three["sun"] is None and twelve["sun"] is None
    assert sun["locations"] == {"count": 1, "first": [{"name": COUNTY, "code": None}]}
    assert sun["elements"] is None  # CL-SRC-9: no ElementName key in the sun reply
    assert sun["sun"] == {"fields": ["Date", "SunRiseTime", "SunSetTime", "BeginCivilTwilightTime",
                                     "EndCivilTwilightTime"],
                          "date_first": "2031-01-01", "date_last": "2031-01-03"}
    assert three["key_tree"]["records"]["Locations"][0]["Location"][0]["WeatherElement"][0] == {
        "ElementName": "string", "Time": [{"StartTime": "string", "EndTime": "string",
                                           "ElementValue": [{"Weather": "string", "WeatherCode": "string"}]}]}
    assert three["key_tree"]["success"] == "string"
    assert three["key_tree"]["result"]["fields"] == [{"id": "string", "type": "string"}]


def check_at_most_five_locations_are_named(module, tmp_path, monkeypatch):
    for count in (0, 1, 5, 6, 7):
        world = World(tmp_path / f"l{count}", module, monkeypatch)
        towns = TOWNS[:count]
        entry = world.run((body(forecast(towns=towns)),) + OK3[1:]).summary["replies"][0]
        if count == 0:  # CL-SRC-9: no LocationName key anywhere, so not found (null), not 0
            assert entry["locations"] is None
            continue
        assert entry["locations"]["count"] == count
        assert [location["name"] for location in entry["locations"]["first"]] == list(towns[:5])


def check_period_distribution_and_mixed_times(module, tmp_path, monkeypatch):
    reply = {"records": {"location": [{"locationName": "埔里鎮", "geocode": 1234, "weatherElement": [
        {"elementName": "PoP", "time": [
            {"startTime": "2031-01-01 06:00:00", "endTime": "2031-01-01 18:00:00", "parameter": {"v": SENTINEL}},
            {"startTime": "2031-01-01 18:00:00", "endTime": "2031-01-02 06:00:00"},
            {"startTime": "2031-01-02 06:00:00", "endTime": "2031-01-02 09:00:00"},
            {"startTime": "not a time", "endTime": "2031-01-02 09:00:00"}]},
        {"elementName": "Mixed", "time": [
            {"startTime": "2031-01-01T00:00:00+08:00", "endTime": "2031-01-01T03:00:00+08:00"},
            {"startTime": "2031-01-01 03:00:00", "endTime": "2031-01-01T06:00:00+08:00"}]}]}]}}
    world = World(tmp_path, module, monkeypatch)
    entry = world.run((body(reply),) + OK3[1:]).summary["replies"][0]
    assert entry["locations"] == {"count": 1, "first": [{"name": "埔里鎮", "code": "1234"}]}
    assert entry["elements"] == [
        {"name": "PoP", "periods": [{"seconds": 10800, "count": 1}, {"seconds": 43200, "count": 2},
                                    {"seconds": None, "count": 1}],
         "earliest_start": "2031-01-01 06:00:00", "latest_end": "2031-01-02 09:00:00"},
        {"name": "Mixed", "periods": [{"seconds": 10800, "count": 1}, {"seconds": None, "count": 1}],
         "earliest_start": None, "latest_end": "2031-01-01T06:00:00+08:00"}]


def check_no_url_header_key_or_values_in_the_summary(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run()
    for text in (outcome.summary_text, outcome.out):
        for forbidden in ("https://", "http://", cwa.CWA_HOST, "datastore", "format=JSON", "Authorization",
                          "header", SENTINEL, "06:40", "17:20", "1.25", "2.5", "SYN\"", "synthetic"):
            assert forbidden not in text, forbidden
    assert_no_key_anywhere(outcome)


def check_long_or_odd_texts_are_not_kept(module, tmp_path, monkeypatch):
    long_name = "長" * 65
    reply = {"success": "true", "records": {"location": [
        {"locationName": long_name, "geocode": {"nested": SENTINEL}},
        {"locationName": "a\tb", "geocode": "x" * 65}],
        "weatherElement": [{"elementName": long_name, "time": []}], long_name: 1}}
    world = World(tmp_path, module, monkeypatch)
    entry = world.run((body(reply),) + OK3[1:]).summary["replies"][0]
    assert entry["locations"] == {"count": 2, "first": [{"name": None, "code": None}, {"name": None, "code": None}]}
    assert entry["elements"] == [{"name": None, "periods": None, "earliest_start": None, "latest_end": None}]
    assert "<omitted key 2>" in entry["key_tree"]["records"]
    assert long_name not in json.dumps(entry, ensure_ascii=False)


def check_cl_src_9_assumed_key_names_not_found_are_null(module, tmp_path, monkeypatch):
    """CL-SRC-9: a reply without any assumed key name (only StationName / MetricName): locations,
    elements and sun are null, never 0 or an empty list; the key tree still shows the structure."""
    reply = {"success": "true", "records": {"Stations": [
        {"StationName": "南投", "StationId": "SYN-ST-1", "Metrics": [
            {"MetricName": "Rain", "ObsTime": "2031-01-01T00:00:00+08:00", "Value": SENTINEL}]}]}}
    data = json.loads(body(reply))
    direct = module.summarize_reply(cwa.CwaResponse(raw=body(reply), fetched_at=None, dataset_id=F3H,
                                                    sha256=rule_b_sha256(body(reply))), data)
    assert direct["locations"] is None and direct["elements"] is None and direct["sun"] is None
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run((body(reply),) + OK3[1:])
    assert outcome.code == 0
    entry = outcome.summary["replies"][0]
    assert set(entry) == REPLY_KEYS
    assert entry["locations"] is None and entry["elements"] is None and entry["sun"] is None
    assert entry["key_tree"]["records"]["Stations"] == [
        {"StationName": "string", "StationId": "string",
         "Metrics": [{"MetricName": "string", "ObsTime": "string", "Value": "string"}]}]
    text = json.dumps(entry, ensure_ascii=False)
    assert '"count": 0' not in text and '"locations": {' not in text and '"elements": []' not in text
    assert '"periods": []' not in outcome.summary_text


def check_cl_src_9_found_keys_give_their_counts(module, tmp_path, monkeypatch):
    """CL-SRC-9, the other side: when the assumed key names are found, the fields are counted
    values, and a found zero (a period of length 0) is 0, not null. An element found without any
    StartTime/EndTime entry has `periods` null while the element itself is listed."""
    reply = {"success": "true", "records": {"location": [{"locationName": "埔里鎮", "weatherElement": [
        {"elementName": "Instant", "time": [{"startTime": "2031-01-01 06:00:00", "endTime": "2031-01-01 06:00:00"}]},
        {"elementName": "NoPeriods", "time": [{"dataTime": "2031-01-01 06:00:00"}]}]}]}}
    world = World(tmp_path, module, monkeypatch)
    entry = world.run((body(reply),) + OK3[1:]).summary["replies"][0]
    assert entry["locations"] == {"count": 1, "first": [{"name": "埔里鎮", "code": None}]}
    assert entry["elements"] == [
        {"name": "Instant", "periods": [{"seconds": 0, "count": 1}],
         "earliest_start": "2031-01-01 06:00:00", "latest_end": "2031-01-01 06:00:00"},
        {"name": "NoPeriods", "periods": None, "earliest_start": None, "latest_end": None}]
    assert entry["sun"] is None


def check_h3_statement_wording(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    summary = world.run().summary
    assert summary["title"] == module.TITLE and summary["statement"] == module.STATEMENT
    for phrase in ("技術檢查", "不是天氣預報", "不含任何預報數值", "不是官方警特報", "不是對產品或資料的驗證",
                   "不是 E1 Lite 或 E2 的結果", "降雨機率 ≥70% 的規則不是官方警特報"):
        assert phrase in module.STATEMENT, phrase
    assert "技術檢查" in module.TITLE
    text = world.root.joinpath(SUMMARY_REL).read_text(encoding="utf-8")
    for claim in ("P90", "百分位", "驗證通過", "已驗證", "PASS", "準確", "警報發布", "official warning issued",
                  "E2 結果", "E1 Lite 結果"):
        assert claim not in text, claim


def check_stdout_survives_a_console_without_cjk(module, tmp_path, monkeypatch):
    class AsciiConsole(io.StringIO):
        def write(self, text):
            text.encode("ascii")
            return super().write(text)

    world = World(tmp_path, module, monkeypatch)
    console = AsciiConsole()
    with monkeypatch.context() as patch:
        world._guard_reads(patch)
        code = module.run(world.argv(), repo_root=world.root, environ=RecordingEnviron({KEY_NAME: FAKE_KEY}),
                          opener=Opener(OK3), stdout=console, stderr=io.StringIO())
    assert code == 0 and "\\u5357" in console.getvalue()
    assert "南投縣" in world.root.joinpath(SUMMARY_REL).read_text(encoding="utf-8")


# ================================================================ checks: AC(6) no network, SRC-1 only

def check_every_request_goes_through_src1_and_the_stand_in(module, tmp_path, monkeypatch):
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run()
    assert outcome.sent == 3
    for url, headers, timeout in outcome.opener.calls:
        assert url.startswith(cwa.ENDPOINT) and FAKE_KEY not in url
        assert headers == {"Authorization": FAKE_KEY} and timeout == cwa.TIMEOUT_S


def check_without_an_opener_the_client_uses_src1s_transport(module, tmp_path, monkeypatch):
    stand_in = Opener(OK3)
    monkeypatch.setattr(cwa, "_https_get", stand_in)
    world = World(tmp_path, module, monkeypatch)
    out, err = io.StringIO(), io.StringIO()
    with monkeypatch.context() as patch:
        world._guard_reads(patch)
        code = module.run(world.argv(), repo_root=world.root, environ=RecordingEnviron({KEY_NAME: FAKE_KEY}),
                          stdout=out, stderr=err)
    assert code == 0 and len(stand_in.calls) == 3


ALLOWED_IMPORTS = {"__future__", "argparse", "json", "os", "re", "sys", "unicodedata", "collections",
                   "collections.abc", "datetime", "pathlib", "urllib.parse", "moto_copilot.contracts.freeze_manifest",
                   "moto_copilot.sources.cwa"}


def check_the_probe_imports_no_network_module(module, tmp_path, monkeypatch):
    tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
    imported = set()
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
    assert imported <= ALLOWED_IMPORTS, imported - ALLOWED_IMPORTS
    for forbidden in ("socket", "urlopen", "HTTPSConnection", "HTTPConnection", "ssl", "_https_get",
                      "print", "logging", "putenv", "setdefault"):
        assert forbidden not in names, forbidden
    assert "CwaClient" in names


# ================================================================ the AC tests

AC_CHECKS = {
    "ac1 environment value used, .env not read": check_environment_value_is_used_and_dotenv_is_not_read,
    "ac1 .env read for the one variable only": check_dotenv_is_read_for_the_one_variable_only,
    "ac1 empty environment value falls back": check_an_empty_environment_value_falls_back_to_dotenv,
    "ac1 other variables never make a key": check_other_variables_never_make_a_key,
    "ac1 no key refused": check_no_dotenv_and_no_environment_is_refused,
    "ac1 key never shown": check_the_key_is_never_shown,
    "ac1 cl-src-4 echo not written, stops": check_a_reply_echoing_the_key_is_not_written_and_stops,
    "ac1 cl-src-4 unicode escaped echo": check_a_unicode_escaped_echo_is_found,
    "ac1 cl-src-4 later echo keeps earlier": check_a_later_echo_keeps_the_earlier_replies,
    "ac1 request holding the key refused": check_a_request_holding_the_key_is_refused,
    "ac1 key env name checked": check_the_key_env_name_is_checked,
    "ac1 key refused by SRC-1": check_a_key_refused_by_src1_is_refused_before_sending,
    "ac1 refusals do not read the key": check_refusals_do_not_read_the_key,
    "ac2 bad requests refused": check_bad_requests_are_refused_before_sending,
    "ac2 more than six refused": check_more_than_six_requests_are_refused,
    "ac2 good requests sent as given": check_good_requests_are_sent_as_given,
    "ac3 each failure stops": check_each_failure_stops_the_run,
    "ac3 too large stops": check_a_too_large_reply_stops_the_run,
    "ac3 cl-src-2 success not true": check_success_not_true_is_recorded_and_stops,
    "ac3 cl-src-2 success true or absent": check_success_true_or_absent_is_a_reply,
    "ac3 existing raw file stops": check_a_raw_file_that_exists_stops_the_run,
    "ac3 summary defect stops": check_a_summary_defect_stops_the_run,
    "ac3 cl-src-3 notes": check_cl_src_3_rejections_say_route_to_da_and_never_url,
    "ac4 raw dir": check_raw_dir_is_outside_the_repository_existing_and_empty,
    "ac4 the true repository as raw dir": check_the_true_repository_is_refused_as_raw_dir,
    "ac4 summary out": check_summary_out_is_a_new_json_file_in_results,
    "ac4 results directory made": check_the_results_directory_is_made_when_missing,
    "ac5 exact fields": check_the_summary_has_exactly_the_fields,
    "ac5 values": check_the_summary_values,
    "ac5 at most five locations": check_at_most_five_locations_are_named,
    "ac5 periods and mixed times": check_period_distribution_and_mixed_times,
    "ac5 no url header key values": check_no_url_header_key_or_values_in_the_summary,
    "ac5 long or odd texts": check_long_or_odd_texts_are_not_kept,
    "ac5 cl-src-9 not found is null": check_cl_src_9_assumed_key_names_not_found_are_null,
    "ac5 cl-src-9 found keys counted": check_cl_src_9_found_keys_give_their_counts,
    "ac5 h3 wording": check_h3_statement_wording,
    "ac5 ascii console": check_stdout_survives_a_console_without_cjk,
    "ac6 every request through SRC-1": check_every_request_goes_through_src1_and_the_stand_in,
    "ac6 default transport is SRC-1's": check_without_an_opener_the_client_uses_src1s_transport,
    "ac6 no network module": check_the_probe_imports_no_network_module,
}


@pytest.mark.parametrize("label", list(AC_CHECKS))
def test_ac(label, tmp_path, monkeypatch):
    AC_CHECKS[label](P, tmp_path, monkeypatch)


def test_ac6_the_network_guard_is_in_effect():
    with pytest.raises(AssertionError):
        socket.create_connection((cwa.CWA_HOST, 443))
    with pytest.raises(AssertionError):
        socket.getaddrinfo(cwa.CWA_HOST, 443)


def test_ac6_the_read_guard_refuses_files_outside_tmp_path(tmp_path, monkeypatch):
    world = World(tmp_path, P, monkeypatch)
    with monkeypatch.context() as patch:
        world._guard_reads(patch)
        with pytest.raises(AssertionError):
            PROBE_FILE.read_bytes()


def test_key_variants_differ_from_the_key():
    variants = key_variants()
    assert len(set(variants.values())) == len(variants)
    assert set(variants.values()) <= set(P.key_forms(FAKE_KEY))


def test_main_is_the_command_line_entry():
    tree = ast.parse(PROBE_FILE.read_text(encoding="utf-8"))
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    call = main.body[0].value
    assert isinstance(call, ast.Call) and call.func.id == "run" and call.keywords == []


# ================================================================ mutation evidence (H-1, H-3)

MUTANTS = {
    # H-1: the key
    "H1 any .env variable used": (
        "        if sep and variable.strip() == name:\n", "        if sep:\n",
        check_dotenv_is_read_for_the_one_variable_only),
    ".env read although the environment has the key": (
        "    value = environ.get(name)\n    if value:\n        return value\n",
        "    value = environ.get(name)\n", check_environment_value_is_used_and_dotenv_is_not_read),
    "H1 the environment listed": (
        "    value = environ.get(name)\n", "    value = dict(environ).get(name)\n",
        check_environment_value_is_used_and_dotenv_is_not_read),
    "H1 a case-insensitive name": (
        "    value = environ.get(name)\n",
        "    value = next((v for k, v in environ.items() if k.upper() == name.upper()), None)\n",
        check_other_variables_never_make_a_key),
    "H1 the key printed": (
        "        del key\n", "        _print(key + \"\\n\", err)\n        del key\n", check_the_key_is_never_shown),
    "H1 the key written into the summary": (
        '            "stopped": stopped, "replies": replies}\n',
        '            "stopped": stopped, "replies": replies, "k": forms[0]}\n', check_the_key_is_never_shown),
    "H1 the key in the raw file name": (
        'raw_dir / f"{index:02d}-{request.dataset_id}.json"',
        'raw_dir / f"{index:02d}-{request.dataset_id}-{forms[0]}.json"', check_the_key_is_never_shown),
    "H1 no scan before writing (CL-SRC-4)": (
        "        elif _holds_key(result.raw, forms, data):\n", "        elif False:\n",
        check_a_reply_echoing_the_key_is_not_written_and_stops),
    "H1 the key only as is (no URL-encoded forms)": (
        "    return tuple(sorted(forms))\n", "    return (key,)\n",
        check_a_reply_echoing_the_key_is_not_written_and_stops),
    "H1 no lower-case hex forms": (
        "            forms.add(_HEX.sub(lambda match: match.group(0).lower(), encoded))\n", "",
        check_a_reply_echoing_the_key_is_not_written_and_stops),
    "H1 decoded strings not scanned": (
        "    return any(form in text for text in _strings(data) for form in forms)\n", "    return False\n",
        check_a_unicode_escaped_echo_is_found),
    "H1 the run goes on after key_echoed": (
        '        if entry["status"] != "ok":\n', '        if entry["status"] not in ("ok", "key_echoed"):\n',
        check_a_reply_echoing_the_key_is_not_written_and_stops),
    "H1 a request holding the key sent": (
        '            raise Refused("key_in_request",', '            if False: raise Refused("key_in_request",',
        check_a_request_holding_the_key_is_refused),
    "H1 an Anthropic name accepted": (
        '    if text.upper().startswith("ANTHROPIC"):\n', '    if False:\n', check_the_key_env_name_is_checked),
    "H1 the key looked up before the checks": (
        "        requests = check_requests(args.request)\n",
        "        load_key(str(args.key_env_name), repo_root, environ)\n        requests = check_requests(args.request)\n",
        check_refusals_do_not_read_the_key),
    "H1 a transport of its own": (
        "            client = CwaClient(key, opener=opener)\n",
        "            client = CwaClient(key, opener=opener or (lambda *a: None))\n",
        check_without_an_opener_the_client_uses_src1s_transport),
    # H-1: requests sent and stopping
    "H1 seven requests allowed": ("MAX_REQUESTS = 6\n", "MAX_REQUESTS = 7\n", check_more_than_six_requests_are_refused),
    "H1 a failure does not stop": (
        '        if entry["status"] != "ok":\n', '        if entry["status"] not in ("ok",) + cwa_reasons():\n',
        check_each_failure_stops_the_run),
    "H1 success not true does not stop (CL-SRC-2)": (
        '                if success_present and data["success"] != "true":\n',
        '                if success_present and data["success"] not in ("true", "false", False):\n',
        check_success_not_true_is_recorded_and_stops),
    "H1 the success value not recorded (CL-SRC-2)": (
        '                    entry["success"] = _success_value(data["success"])\n', "",
        check_success_not_true_is_recorded_and_stops),
    "H1 an order of names not checked": (  # SPEC-SRC v2 SRC-7: the order check is now over REQUEST_PARTS
        '            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:\n',
        '            if not sep or name not in REQUEST_PARTS or name in found:\n',
        check_bad_requests_are_refused_before_sending),
    "H1 control characters allowed": (
        '        if name == "" or _has_control(name):\n', '        if name == "":\n',
        check_bad_requests_are_refused_before_sending),
    # H-1: the places
    "H1 a raw dir inside the repository": (
        "    if _inside_or_equal(path, Path(repo_root)) or _inside_or_equal(path, REPO_ROOT):\n", "    if False:\n",
        check_raw_dir_is_outside_the_repository_existing_and_empty),
    "H1 only the given root checked": (
        "    if _inside_or_equal(path, Path(repo_root)) or _inside_or_equal(path, REPO_ROOT):\n",
        "    if _inside_or_equal(path, Path(repo_root)):\n", check_raw_dir_is_outside_the_repository_existing_and_empty),
    "H1 a raw dir not empty": (
        "        if next(entries, None) is not None:\n", "        if False:\n",
        check_raw_dir_is_outside_the_repository_existing_and_empty),
    "H1 a raw file overwritten": ('"xb") as handle:', '"wb") as handle:', check_a_raw_file_that_exists_stops_the_run),
    "H1 summary out anywhere": (
        "    if os.path.normcase(str(path.parent)) != os.path.normcase(str(results)) or path.suffix != \".json\":\n",
        "    if path.suffix != \".json\":\n", check_summary_out_is_a_new_json_file_in_results),
    "H1 an existing summary accepted": (
        "    if path.exists() or path.is_symlink():\n", "    if False:\n", check_summary_out_is_a_new_json_file_in_results),
    # H-3: the summary's statements and content
    "H3 the statement claims a forecast": (
        "不是天氣預報，不含任何預報數值，", "是天氣預報，", check_h3_statement_wording),
    "H3 the warning sentence dropped": (
        "；降雨機率 ≥70% 的規則不是官方警特報。", "。", check_h3_statement_wording),
    "H3 a validation claim": (
        "也不是對產品或資料的驗證，", "並已驗證通過，", check_h3_statement_wording),
    "H3 forecast values kept": (
        '    if isinstance(value, list):\n        if depth >= MAX_DEPTH:\n            return "<too deep>"\n'
        '        return [_key_tree(value[0], depth + 1)] if value else []\n    return _type_name(value)\n',
        '    if isinstance(value, list):\n        if depth >= MAX_DEPTH:\n            return "<too deep>"\n'
        '        return [_key_tree(value[0], depth + 1)] if value else []\n    return value\n',
        check_no_url_header_key_or_values_in_the_summary),
    "H3 more than five locations named": (
        "MAX_LOCATIONS_SHOWN = 5 ", "MAX_LOCATIONS_SHOWN = 7 ", check_at_most_five_locations_are_named),
    "H3 the request URL in the summary": (
        '        entry: dict = {"request": request.as_summary(index)}\n',
        '        entry: dict = {"request": {**request.as_summary(index), "url": cwa_url(request)}}\n',
        check_no_url_header_key_or_values_in_the_summary),
    "H3 a failure recorded as ok": (
        "            entry[\"status\"] = result.reason\n", "            entry[\"status\"] = \"ok\"\n",
        check_each_failure_stops_the_run),
    "H3 a status other than ok called ok in the exit code": (
        "    return 0 if stopped is None else 1\n", "    return 0\n", check_each_failure_stops_the_run),
    "H3 the period lengths wrong": (
        "                seconds = int((finish - begin).total_seconds())\n",
        "                seconds = int((finish - begin).total_seconds()) // 60\n", check_the_summary_values),
    "H3 the earliest start is the first": (
        '"earliest_start": _extreme(slot["starts"], min)', '"earliest_start": _extreme(slot["starts"][-1:], min)',
        check_period_distribution_and_mixed_times),
    "H3 CL-SRC-9 not-found locations written as 0": (
        "        return None  # CL-SRC-9: no location name key in the reply\n",
        '        return {"count": 0, "first": []}\n', check_cl_src_9_assumed_key_names_not_found_are_null),
    "H3 CL-SRC-9 not-found elements written as []": (
        "        return None  # CL-SRC-9: no element name key in the reply\n", "        return []\n",
        check_cl_src_9_assumed_key_names_not_found_are_null),
    "H3 CL-SRC-9 not-found periods written as []": (
        '"periods": listed if listed else None,', '"periods": listed,', check_cl_src_9_found_keys_give_their_counts),
    "H3 CL-SRC-9 no not-found branch for locations (the count 0 case)": (
        "    if not found:\n        return None  # CL-SRC-9: no location name key in the reply\n", "",
        check_at_most_five_locations_are_named),
    "H3 the sun dates unordered": (
        '"date_first": _extreme(days, min)', '"date_first": days[0][1]', check_the_summary_values),
}

_HELPERS = ("\nfrom moto_copilot.sources.cwa import FAILURE_REASONS as _FR, _request_url as _RU\n"
            "def cwa_reasons():\n    return tuple(_FR)\n"
            "def cwa_url(request):\n    return _RU(request.dataset_id, request.location_names, request.element_names)\n")


def _mutant(tmp_path: Path, label: str, old: str, new: str):
    source = PROBE_FILE.read_text(encoding="utf-8")
    assert source.count(old) == 1, f"the mutation point is not unique: {label}"
    target = tmp_path / "mutant" / "probe_mutant.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source.replace(old, new) + _HELPERS, encoding="utf-8")
    module = _load(target, f"cwa_probe_mutant_{abs(hash(label))}")
    module.REPO_ROOT = P.REPO_ROOT  # the mutant's copy lives under tmp_path; keep the repository's root
    return module


def _fails(check, module, tmp_path, monkeypatch) -> bool:
    with monkeypatch.context() as patch:
        try:
            check(module, tmp_path, patch)
        except (AssertionError, pytest.fail.Exception):
            return True
        except Exception:  # noqa: BLE001 - a mutant that makes the check raise is caught too
            return True
    return False


@pytest.mark.parametrize("label", list(MUTANTS))
def test_mutation_each_mutant_is_caught(label, tmp_path, monkeypatch):
    old, new, check = MUTANTS[label]
    module = _mutant(tmp_path, label, old, new)
    try:
        assert _fails(check, module, tmp_path / "m", monkeypatch), label
    finally:
        sys.modules.pop(module.__name__, None)


def test_mutation_an_unchanged_copy_passes_every_check(tmp_path, monkeypatch):
    """The harness itself: an unchanged copy (with the same helpers and root) passes every check."""
    module = _mutant(tmp_path, "copy", "def main(", "def main(")
    try:
        for index, check in enumerate(AC_CHECKS.values()):
            assert not _fails(check, module, tmp_path / f"c{index}", monkeypatch), check.__name__
    finally:
        sys.modules.pop(module.__name__, None)


# ================================================================ SPEC-SRC v2 SRC-7 (Issue #60)
#
# The further `--request` parts (§12.3): `;timeFrom=`, `;timeTo=`, `;Date=`, `;CountyName=`,
# `;limit=`, `;offset=`, in that order after `LocationName` and `ElementName`. The checks run on the
# probe in `test_ac` and on its mutants below (H-1). The times and dates are synthetic (2031).

TA, TB = "2031-01-01T00:00:00", "2031-01-02T00:00:00"


def check_src7_parts_are_sent_as_given(module, tmp_path, monkeypatch):
    requests = (f"{SUN};Date=2031-12-01,2031-12-02;CountyName={COUNTY}",
                f"{F3H};LocationName={COUNTY};ElementName=溫度;timeFrom={TA};timeTo={TB};limit=100;offset=0",
                f"{F12H};timeFrom={TA}", f"{SUN};limit=10000;offset=20", F3H)
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run((OK3[0],) * 5, requests=requests)
    assert outcome.code == 0 and outcome.sent == 5
    expected = [cwa._request_url(SUN, dates=("2031-12-01", "2031-12-02"), county_names=(COUNTY,)),
                cwa._request_url(F3H, (COUNTY,), ("溫度",), time_from=TA, time_to=TB, limit=100, offset=0),
                cwa._request_url(F12H, time_from=TA), cwa._request_url(SUN, limit=10000, offset=20),
                cwa._request_url(F3H)]
    assert [call[0] for call in outcome.opener.calls] == expected
    assert expected[0].endswith("?format=JSON&Date=2031-12-01,2031-12-02&CountyName=%E5%8D%97%E6%8A%95%E7%B8%A3")
    assert expected[3].endswith("?format=JSON&limit=10000&offset=20")
    for _, headers, _ in outcome.opener.calls:
        assert headers == {"Authorization": FAKE_KEY}
    base = {"LocationName": [], "ElementName": []}
    assert [entry["request"] for entry in outcome.summary["replies"]] == [
        {"index": 1, "dataset_id": SUN, **base, "Date": ["2031-12-01", "2031-12-02"], "CountyName": [COUNTY]},
        {"index": 2, "dataset_id": F3H, "LocationName": [COUNTY], "ElementName": ["溫度"], "timeFrom": TA,
         "timeTo": TB, "limit": 100, "offset": 0},
        {"index": 3, "dataset_id": F12H, **base, "timeFrom": TA},
        {"index": 4, "dataset_id": SUN, **base, "limit": 10000, "offset": 20},
        {"index": 5, "dataset_id": F3H, **base}]
    assert_no_key_anywhere(outcome)


SRC7_BAD_REQUESTS = [
    # order and repetition
    f"{SUN};CountyName={COUNTY};Date=2031-12-01", f"{F3H};limit=1;timeFrom={TA}", f"{F3H};timeTo={TB};timeFrom={TA}",
    f"{F3H};offset=1;limit=1", f"{F3H};timeFrom={TA};ElementName=溫度", f"{F3H};Date=2031-12-01;LocationName={COUNTY}",
    f"{SUN};Date=2031-12-01;Date=2031-12-02", f"{F3H};limit=1;limit=2", f"{F3H};timeFrom={TA};timeFrom={TB}",
    # names: only the closed set, as written
    f"{SUN};date=2031-12-01", f"{SUN};countyName={COUNTY}", f"{F3H};TimeFrom={TA}", f"{F3H};LIMIT=1",
    f"{F3H};endpoint=x", f"{F3H};key=x", f"{F3H};format=XML", f"{F3H};Authorization=x", f"{F3H};timeFrom",
    # empty values
    f"{F3H};timeFrom=", f"{F3H};timeTo=", f"{SUN};Date=", f"{SUN};CountyName=", f"{F3H};limit=", f"{F3H};offset=",
    # numbers: plain decimal, in range
    f"{F3H};limit=0", f"{F3H};limit=10001", f"{F3H};limit=01", f"{F3H};limit=+1", f"{F3H};limit= 1",
    f"{F3H};limit=1 ", f"{F3H};limit=1_0", f"{F3H};limit=１", f"{F3H};limit=1.0", f"{F3H};limit=-1",
    f"{F3H};offset=-1", f"{F3H};offset=00", f"{F3H};offset=1e3", f"{F3H};offset=٣", f"{F3H};offset=0x1",
    # times
    f"{F3H};timeFrom=2031-01-01 00:00:00", f"{F3H};timeFrom=2031-02-30T00:00:00", f"{F3H};timeTo={TA}Z",
    f"{F3H};timeFrom={TB};timeTo={TA}", f"{F3H};timeFrom=2031-01-01T00:00", f"{F3H};timeTo=2031-01-01T24:00:00",
    # dates
    f"{SUN};Date=2031-02-30", f"{SUN};Date=2031-12-01,", f"{SUN};Date=,2031-12-01", f"{SUN};Date=2031/12/01",
    f"{SUN};Date=2031-12-01,,2031-12-02", f"{SUN};Date=2031-12-1", f"{SUN};Date=2031-12-01\n",
    f"{SUN};Date=" + ",".join(f"2031-{m:02d}-{d:02d}" for m in (1, 2, 3) for d in range(1, 22)),
    # county names
    f"{SUN};CountyName={COUNTY},", f"{SUN};CountyName=a\x00b", f"{SUN};CountyName=a​b",
    f"{SUN};CountyName=a\nb",
]


def check_src7_bad_parts_are_refused_before_sending(module, tmp_path, monkeypatch):
    for number, request in enumerate(SRC7_BAD_REQUESTS):
        world = World(tmp_path / f"s{number}", module, monkeypatch)
        environ = RecordingEnviron({KEY_NAME: FAKE_KEY})
        outcome = world.run(environ=environ, requests=(REQUESTS3[0], request))
        assert outcome.code == 2 and outcome.sent == 0, repr(request)
        assert outcome.err.startswith("refused: ") and outcome.summary is None and outcome.raw == {}
        assert environ.asked == [] and outcome.reads == [], repr(request)  # refused before the key is looked up
        assert request not in outcome.err and request.split(";", 1)[1] not in outcome.err


def check_src7_values_src1_refuses_send_nothing(module, tmp_path, monkeypatch):
    """A value only SRC-1's own check refuses (a date or time that does not exist, a time order)
    refuses the run before the first request, not when its own request would be sent."""
    for number, later in enumerate([f"{SUN};Date=2031-02-29", f"{F3H};timeFrom={TB};timeTo={TA}",
                                    f"{F3H};timeFrom=2031-04-31T00:00:00", f"{F3H};limit=10001"]):
        world = World(tmp_path / f"v{number}", module, monkeypatch)
        outcome = world.run((OK3[0],) * 3, requests=(REQUESTS3[0], REQUESTS3[1], later))
        assert outcome.code == 2 and outcome.sent == 0, later
        assert outcome.err.startswith("refused: ") and outcome.raw == {}


def check_src7_a_part_holding_the_key_is_refused(module, tmp_path, monkeypatch):
    for number, request in enumerate([f"{SUN};CountyName={FAKE_KEY}",
                                      f"{SUN};CountyName={COUNTY},{quote(FAKE_KEY, safe='')}"]):
        world = World(tmp_path / f"k{number}", module, monkeypatch)
        outcome = world.run(requests=(request,))
        assert outcome.code == 2 and outcome.sent == 0
        assert "holds the key" in outcome.err


def check_src7_request_parts_are_the_closed_set(module, tmp_path, monkeypatch):
    assert module.REQUEST_PARTS == ("LocationName", "ElementName") + tuple(
        name for name in cwa.QUERY_NAMES if name not in ("LocationName", "ElementName"))
    assert module.REQUEST_PARTS == cwa.QUERY_NAMES


SRC7_CHECKS = {
    "src7 ac1 parts sent as given": check_src7_parts_are_sent_as_given,
    "src7 ac1 bad parts refused": check_src7_bad_parts_are_refused_before_sending,
    "src7 ac1 values SRC-1 refuses send nothing": check_src7_values_src1_refuses_send_nothing,
    "src7 ac1 a part holding the key refused": check_src7_a_part_holding_the_key_is_refused,
    "src7 ac2 closed set of parts": check_src7_request_parts_are_the_closed_set,
}
AC_CHECKS.update(SRC7_CHECKS)  # so that `test_mutation_an_unchanged_copy_passes_every_check` runs them too

SRC7_MUTANTS = {
    "H1 SRC-7 SRC-1's check skipped before sending": (
        "            _request_url(request.dataset_id, **request.query)\n", "            pass\n",
        check_src7_values_src1_refuses_send_nothing),
    "H1 SRC-7 a number not in plain decimal accepted": (
        "                if _DECIMAL.fullmatch(value) is None:\n", "                if False:\n",
        check_src7_bad_parts_are_refused_before_sending),
    "H1 SRC-7 a repeated part accepted": (
        "REQUEST_PARTS.index(name) <= last:", "REQUEST_PARTS.index(name) < last:",
        check_src7_bad_parts_are_refused_before_sending),
    "H1 SRC-7 any part name accepted": (
        "            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:\n",
        "            if not sep or (name in REQUEST_PARTS and REQUEST_PARTS.index(name) <= last):\n",
        check_src7_bad_parts_are_refused_before_sending),
    "H1 SRC-7 the further values not scanned for the key": (
        "            further.extend(value if isinstance(value, tuple) else (str(value),))\n", "            pass\n",
        check_src7_a_part_holding_the_key_is_refused),
    "H1 SRC-7 the further parts not passed to fetch": (
        "element_names=request.element_names, **request.query)", "element_names=request.element_names)",
        check_src7_parts_are_sent_as_given),
    "H1 SRC-7 county names not taken as a list of names": (
        "            if name in _LIST_PARTS:\n", "            if name in _LIST_PARTS[:3]:\n",
        check_src7_parts_are_sent_as_given),
    "H3 SRC-7 the given parts not in the summary": (
        "                summary[part] = list(value) if isinstance(value, tuple) else value\n", "",
        check_src7_parts_are_sent_as_given),
}


@pytest.mark.parametrize("label", list(SRC7_CHECKS))
def test_src7_ac(label, tmp_path, monkeypatch):
    SRC7_CHECKS[label](P, tmp_path, monkeypatch)


@pytest.mark.parametrize("label", list(SRC7_MUTANTS))
def test_src7_mutation_each_mutant_is_caught(label, tmp_path, monkeypatch):
    old, new, check = SRC7_MUTANTS[label]
    module = _mutant(tmp_path, label, old, new)
    try:
        assert _fails(check, module, tmp_path / "m", monkeypatch), label
    finally:
        sys.modules.pop(module.__name__, None)


# ================================================================ SPEC-SRC v2 SRC-8 (Issue #69)
#
# CL-SRC-17: the first two `--request` parts are `LocationName` and `ElementName` (the lowercase
# names are refused); their order, "each at most once" and the probe's own value check are as
# before; the summary's `request` uses the new names. CL-SRC-18: `A-B0062-001` with `timeFrom` or
# `timeTo` is refused before the first request is sent. CL-SRC-19 (3): the three requests of the
# W-SRC-PROBE-2 plan pass the checks (only checked and sent to the stand-in; no network). The
# names are public (南投縣 and its townships, the CWA element names); the 2031 dates are synthetic;
# the plan's 2026-12-01 to 2027-01-31 dates are the plan's request text, not data.

TOWN3H, TOWN12H = "F-D0047-021", "F-D0047-023"
POP3_NAME, POP12_NAME = "3小時降雨機率", "12小時降雨機率"


def _plan_dates() -> tuple[str, ...]:
    from datetime import date, timedelta
    first = date(2026, 12, 1)
    return tuple((first + timedelta(days=n)).isoformat() for n in range(62))


PLAN_REQUESTS = (f"{TOWN3H};ElementName={POP3_NAME}", f"{TOWN12H};ElementName={POP12_NAME}",
                 f"{SUN};Date=" + ",".join(_plan_dates()))


def check_src8_new_names_are_sent_as_given(module, tmp_path, monkeypatch):
    requests = (f"{TOWN3H};LocationName={COUNTY},仁愛鄉;ElementName={POP3_NAME}",
                f"{TOWN12H};ElementName={POP12_NAME},溫度", f"{F3H};LocationName=仁愛鄉;timeFrom={TA}")
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run((OK3[0],) * 3, requests=requests)
    assert outcome.code == 0 and outcome.sent == 3
    urls = [call[0] for call in outcome.opener.calls]
    assert urls == [cwa._request_url(TOWN3H, (COUNTY, "仁愛鄉"), (POP3_NAME,)),
                    cwa._request_url(TOWN12H, (), (POP12_NAME, "溫度")),
                    cwa._request_url(F3H, ("仁愛鄉",), (), time_from=TA)]
    assert "&LocationName=" in urls[0] and "&ElementName=" in urls[0] and "&ElementName=" in urls[1]
    assert not any("locationName" in url or "elementName" in url for url in urls)
    assert [entry["request"] for entry in outcome.summary["replies"]] == [
        {"index": 1, "dataset_id": TOWN3H, "LocationName": [COUNTY, "仁愛鄉"], "ElementName": [POP3_NAME]},
        {"index": 2, "dataset_id": TOWN12H, "LocationName": [], "ElementName": [POP12_NAME, "溫度"]},
        {"index": 3, "dataset_id": F3H, "LocationName": ["仁愛鄉"], "ElementName": [], "timeFrom": TA}]
    text = json.dumps(outcome.summary, ensure_ascii=False)
    assert '"locationName"' not in text and '"elementName"' not in text
    assert_no_key_anywhere(outcome)


SRC8_BAD_REQUESTS = [
    # the lowercase names of SPEC-SRC v1 §4.2 (CL-SRC-17) and other spellings
    f"{F3H};locationName={COUNTY}", f"{F3H};elementName=溫度", f"{TOWN3H};elementName={POP3_NAME}",
    f"{F3H};locationName={COUNTY};elementName=溫度", f"{F3H};LocationName={COUNTY};elementName=溫度",
    f"{F3H};locationName={COUNTY};ElementName=溫度", f"{F3H};Locationname={COUNTY}", f"{F3H};LOCATIONNAME={COUNTY}",
    f"{F3H};elementname=溫度", f"{F3H};Elementname=溫度", f"{F3H};ELEMENTNAME=溫度", f"{F3H};LocationName ={COUNTY}",
    f"{F3H}; LocationName={COUNTY}",
    # order and "each at most once" with the new names
    f"{F3H};ElementName=溫度;LocationName={COUNTY}", f"{F3H};LocationName=a;LocationName=b",
    f"{F3H};ElementName=a;ElementName=b", f"{F3H};timeFrom={TA};LocationName={COUNTY}",
    # the probe's own value check of the new names
    f"{F3H};LocationName=", f"{F3H};ElementName=", f"{F3H};LocationName={COUNTY},", f"{F3H};ElementName=a\x00b",
    f"{F3H};LocationName=a​b",
    # CL-SRC-18: no time range for A-B0062-001
    f"{SUN};timeFrom={TA}", f"{SUN};timeTo={TB}", f"{SUN};timeFrom={TA};timeTo={TB}",
    f"{SUN};timeFrom={TA};Date=2031-12-01", f"{SUN};LocationName={COUNTY};timeTo={TB};CountyName={COUNTY}",
]


def check_src8_old_names_and_a_sun_time_range_are_refused_before_sending(module, tmp_path, monkeypatch):
    control = World(tmp_path / "control", module, monkeypatch).run(requests=(REQUESTS3[0], REQUESTS3[1]))
    assert control.code == 0 and control.sent == 2  # the good requests alone are sent: the refusals below are the bad one's
    for number, request in enumerate(SRC8_BAD_REQUESTS):
        for position in (0, 2):  # first, or after two good requests: nothing is ever sent
            requests = [REQUESTS3[0], REQUESTS3[1]]
            requests.insert(position, request)
            world = World(tmp_path / f"e{number}-{position}", module, monkeypatch)
            environ = RecordingEnviron({KEY_NAME: FAKE_KEY})
            outcome = world.run(environ=environ, requests=tuple(requests))
            assert outcome.code == 2 and outcome.sent == 0, repr(request)
            assert outcome.err.startswith("refused: ") and outcome.summary is None and outcome.raw == {}
            assert (f"--request {position + 1} " in outcome.err  # refused for this one, not the others
                    or "a --request name is empty or has a control character" in outcome.err), repr(request)
            assert environ.asked == [] and outcome.reads == [], repr(request)
            assert request not in outcome.err and request.split(";", 1)[1] not in outcome.err


def check_src8_the_plan_requests_pass_the_checks(module, tmp_path, monkeypatch):
    checked = module.check_requests(list(PLAN_REQUESTS))
    assert [(r.dataset_id, r.location_names, r.element_names, r.query) for r in checked] == [
        (TOWN3H, (), (POP3_NAME,), {}), (TOWN12H, (), (POP12_NAME,), {}), (SUN, (), (), {"dates": _plan_dates()})]
    assert len(_plan_dates()) == 62 and _plan_dates()[0] == "2026-12-01" and _plan_dates()[-1] == "2027-01-31"
    world = World(tmp_path, module, monkeypatch)
    outcome = world.run(OK3, requests=PLAN_REQUESTS)
    assert outcome.code == 0 and outcome.sent == 3
    urls = [call[0] for call in outcome.opener.calls]
    assert urls == [cwa.ENDPOINT + TOWN3H + "?format=JSON&ElementName=3%E5%B0%8F%E6%99%82%E9%99%8D%E9%9B%A8%E6%A9%9F%E7%8E%87",
                    cwa.ENDPOINT + TOWN12H + "?format=JSON&ElementName=12%E5%B0%8F%E6%99%82%E9%99%8D%E9%9B%A8%E6%A9%9F%E7%8E%87",
                    cwa.ENDPOINT + SUN + "?format=JSON&Date=" + ",".join(_plan_dates())]
    assert not any(name in url for url in urls for name in ("LocationName", "CountyName", "limit", "offset", "time"))
    assert_no_key_anywhere(outcome)


def check_src8_request_parts_have_the_new_names(module, tmp_path, monkeypatch):
    assert module.REQUEST_PARTS[:2] == ("LocationName", "ElementName")
    assert module.REQUEST_PARTS == cwa.QUERY_NAMES
    assert "locationName" not in module.REQUEST_PARTS and "elementName" not in module.REQUEST_PARTS


SRC8_CHECKS = {
    "src8 ac3 new names sent as given": check_src8_new_names_are_sent_as_given,
    "src8 ac3 old names and a sun time range refused": check_src8_old_names_and_a_sun_time_range_are_refused_before_sending,
    "src8 ac3 the plan requests pass": check_src8_the_plan_requests_pass_the_checks,
    "src8 ac3 request parts renamed": check_src8_request_parts_have_the_new_names,
}
AC_CHECKS.update(SRC8_CHECKS)  # so that `test_mutation_an_unchanged_copy_passes_every_check` runs them too

SRC8_MUTANTS = {
    "H1 SRC-8 the lowercase part names kept": (
        'REQUEST_PARTS = ("LocationName", "ElementName", ',
        'REQUEST_PARTS = ("locationName", "elementName", ',
        check_src8_old_names_and_a_sun_time_range_are_refused_before_sending),
    "H1 SRC-8 the lowercase names accepted as well": (
        "            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:\n",
        "            name = name[0].upper() + name[1:] if name in ('locationName', 'elementName') else name\n"
        "            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:\n",
        check_src8_old_names_and_a_sun_time_range_are_refused_before_sending),
    "H1 SRC-8 any case of the names accepted": (
        "            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:\n",
        "            name = {n.lower(): n for n in REQUEST_PARTS}.get(name.lower(), name)\n"
        "            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:\n",
        check_src8_old_names_and_a_sun_time_range_are_refused_before_sending),
    "H1 SRC-8 the location names dropped": (
        'found.get("LocationName", ())', 'found.get("locationName", ())', check_src8_new_names_are_sent_as_given),
    "H1 SRC-8 the element names dropped": (
        'found.get("ElementName", ())', 'found.get("elementName", ())', check_src8_the_plan_requests_pass_the_checks),
    "H1 SRC-8 SRC-1's check skipped (a sun time range sent)": (
        "            _request_url(request.dataset_id, **request.query)\n", "            pass\n",
        check_src8_old_names_and_a_sun_time_range_are_refused_before_sending),
    "H3 SRC-8 the summary keeps the old names": (
        '"LocationName": list(self.location_names),\n                   "ElementName": list(self.element_names)}',
        '"locationName": list(self.location_names),\n                   "elementName": list(self.element_names)}',
        check_src8_new_names_are_sent_as_given),
}


@pytest.mark.parametrize("label", list(SRC8_CHECKS))
def test_src8_ac(label, tmp_path, monkeypatch):
    SRC8_CHECKS[label](P, tmp_path, monkeypatch)


@pytest.mark.parametrize("label", list(SRC8_MUTANTS))
def test_src8_mutation_each_mutant_is_caught(label, tmp_path, monkeypatch):
    old, new, check = SRC8_MUTANTS[label]
    module = _mutant(tmp_path, label, old, new)
    try:
        assert _fails(check, module, tmp_path / "m", monkeypatch), label
    finally:
        sys.modules.pop(module.__name__, None)
