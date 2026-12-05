"""CONF-5 (SPEC-CONF v1 section 6.5; DD-CONF-8, DD-CONF-14, DD-CONF-15): the product's key reading
`moto_copilot.product.keys` and backend `moto_copilot.product.backend`.

Everything is synthetic (section 6.0): the CONF-1 world of tests/product_synthetic.py under each
test's `tmp_path` (invented positions next to 10 deg N, 20 deg E, invented 2030 times, `合成...`
names); `.env` files are written under `tmp_path` with the fake key `sk-test-not-a-key` only; target
route GPX bytes are generated here. No test reads the repository's `.env`, sets a real key, makes an
Anthropic client (every `AnthropicTransport` gets an injected `client_factory`, and the network guard
and the `anthropic.Anthropic` counter of tests/app_support.py are on) or opens a network connection.
"""
from __future__ import annotations

import ast
import builtins
import hashlib
import io
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import pytest

import product_synthetic as P
import test_routing_engine as eng
from app_support import no_network_no_llm  # noqa: F401 - the E-4 guard, used by `guard` below
from moto_copilot.history import reading
from moto_copilot.history.store import ProfileStore
from moto_copilot.planner.llm import budget, transport as TR
from moto_copilot.planner.run import PlanContext
from moto_copilot.product import backend as B
from moto_copilot.product import keys as K
from moto_copilot.product import route_tools as RT
from moto_copilot.product.components import COMPONENT_CODES
from moto_copilot.routing import RouteFailure

import mtc_app.texts as T

ROOT = Path(__file__).resolve().parents[1]
PRODUCT_DIR = ROOT / "src" / "moto_copilot" / "product"
NEW_FILES = [PRODUCT_DIR / "keys.py", PRODUCT_DIR / "backend.py"]
KEY = K.API_KEY_NAME
OTHER = ("ANTHROPIC_BASE_URL", "SYN_CONF5_OTHER", "SYN_CONF5_AFTER")
SECRET_PATH_PART = "合成私人資料夾"


@pytest.fixture(autouse=True)
def guard(no_network_no_llm, monkeypatch):  # noqa: F811 - the fixture of tests/app_support.py
    """No network and no SDK client; no key or endpoint of the developer's environment."""
    for name in (KEY,) + OTHER:
        monkeypatch.setenv(name, "unset-by-the-test")      # recorded, so that teardown restores it
        monkeypatch.delenv(name)
    yield no_network_no_llm


class _URL:
    scheme, host, port = "https", "api.anthropic.com", None


class FakeClient:
    """The injected client: never used for a call in this module."""

    def __init__(self, **options) -> None:
        self.options = options
        self.base_url = _URL()
        self.messages = self

    def create(self, **kwargs):
        raise AssertionError("no call is expected in tests/test_product_backend.py")


@pytest.fixture
def world(tmp_path, tmp_path_factory):
    return P.World(tmp_path / "conf", P.store_template(tmp_path_factory))


def env_file(tmp_path: Path, text: str | bytes) -> Path:
    path = tmp_path / "synthetic.env"
    path.write_bytes(text.encode("utf-8") if isinstance(text, str) else text)
    return path


def backend_of(world, tmp_path, *, key=True, **kwargs) -> B.ConfiguredBackend:
    env = env_file(tmp_path, f"{KEY}={P.FAKE_KEY}\n" if key else "SYN_CONF5_OTHER=1\n")
    return B.load_backend(world.config_path, env_file=env, client_factory=FakeClient,
                          clock=lambda: P.NOW, **kwargs)


def no_chain(error: BaseException) -> None:
    assert error.__cause__ is None and error.__context__ is None


# ================================================================ AC(1): load_api_key

@pytest.mark.parametrize("line", [f"{KEY}={P.FAKE_KEY}", f'  {KEY} = "{P.FAKE_KEY}"  ', f"{KEY}='{P.FAKE_KEY}'"])
def test_ac1_only_the_key_line_enters_the_environment(tmp_path, line):
    path = env_file(tmp_path, "# synthetic\nSYN_CONF5_OTHER=abc\nANTHROPIC_BASE_URL=https://example.invalid\n"
                              f"{line}\nSYN_CONF5_AFTER='x'\n")
    before = dict(os.environ)
    assert K.load_api_key(path) is True
    after = dict(os.environ)
    assert after.pop(KEY) == P.FAKE_KEY
    assert after == before                                   # no other variable was read in


def test_ac1_a_key_already_set_opens_no_file(tmp_path, monkeypatch):
    path = env_file(tmp_path, f"{KEY}=sk-test-another-value\n")
    monkeypatch.setenv(KEY, P.FAKE_KEY)
    opened = []

    def spy(real):
        def wrapped(*args, **kwargs):
            opened.append(1)
            return real(*args, **kwargs)
        return wrapped

    monkeypatch.setattr(builtins, "open", spy(builtins.open))
    monkeypatch.setattr(io, "open", spy(io.open))
    monkeypatch.setattr(Path, "read_text", spy(Path.read_text))
    monkeypatch.setattr(Path, "is_file", spy(Path.is_file))
    assert K.load_api_key(path) is True
    assert opened == [] and os.environ[KEY] == P.FAKE_KEY


@pytest.mark.parametrize("content", [None, "", f"{KEY}=\n", f"{KEY}=   \n", "SYN_CONF5_OTHER=1\n",
                                     b"\xff\xfe" + f"{KEY}={P.FAKE_KEY}".encode("utf-16-le"),
                                     f"{KEY}={P.FAKE_KEY}".encode("utf-8")[:4] + b"\xff\n", "folder"])
def test_ac1_no_file_an_empty_value_or_not_utf8_is_false(tmp_path, content):
    if content is None:
        path = tmp_path / "missing.env"
    elif content == "folder":
        path = tmp_path / "a-folder.env"
        path.mkdir()
    else:
        path = env_file(tmp_path, content)
    before = dict(os.environ)
    assert K.load_api_key(path) is False
    assert not os.environ.get(KEY)
    assert {k: v for k, v in os.environ.items() if k != KEY} == {k: v for k, v in before.items() if k != KEY}


def test_ac1_the_key_is_not_in_any_repr_message_or_output(world, tmp_path, capsys):
    backend = backend_of(world, tmp_path)
    shown = [repr(backend), str(backend), repr(backend.read_target_gpx("")), repr(backend.usage())]
    ctx = backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)
    shown += [repr(ctx), repr(ctx.planner), repr(ctx.resolve_route), repr(ctx.route_tools)]
    broken = B.load_backend(tmp_path / "missing-config.json", env_file=env_file(tmp_path, f"{KEY}={P.FAKE_KEY}"),
                            client_factory=FakeClient)
    with pytest.raises(RuntimeError) as caught:
        broken.new_context(request_id="REQ-CONF5-2", now=P.NOW)
    shown += [str(caught.value), repr(caught.value), repr(broken)]
    out, err = capsys.readouterr()
    assert os.environ[KEY] == P.FAKE_KEY                     # it was read (into the environment only)
    assert all(P.FAKE_KEY not in text for text in shown + [out, err])
    assert out == "" and err == ""


# ================================================================ AC(2): one authorization, transport and Planner

def test_ac2_two_contexts_share_one_authorization_transport_and_planner(world, tmp_path, monkeypatch):
    made = {"auth": 0, "transport": 0}
    real_auth, real_transport = budget.SpendAuthorization.__init__, TR.AnthropicTransport.__init__

    def auth_init(self, *args, **kwargs):
        made["auth"] += 1
        real_auth(self, *args, **kwargs)

    def transport_init(self, *args, **kwargs):
        made["transport"] += 1
        real_transport(self, *args, **kwargs)

    monkeypatch.setattr(budget.SpendAuthorization, "__init__", auth_init)
    monkeypatch.setattr(TR.AnthropicTransport, "__init__", transport_init)
    backend = backend_of(world, tmp_path)
    assert backend.readiness() == ()
    first = backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)
    second = backend.new_context(request_id="REQ-CONF5-2", now=P.NOW)
    assert type(first) is PlanContext and first.planner is second.planner
    assert first.planner._transport is second.planner._transport
    assert type(first.planner._transport) is TR.AnthropicTransport
    assert made == {"auth": 1, "transport": 1}
    authorization = backend._authorization
    assert type(authorization) is budget.SpendAuthorization
    assert authorization.cap_usd == 1.0 and authorization.reference == P.REFERENCE
    assert first.planner._transport._ledger is budget.ledger_for(authorization)
    assert backend.usage() == budget.ledger_for(authorization).totals()
    assert backend.usage().calls == 0


@pytest.mark.parametrize("case", ["planner-null", "no-key"])
def test_ac2_no_planner_setting_or_no_key_is_not_ready_and_makes_no_transport(world, tmp_path, monkeypatch, case):
    made = []
    real_transport = TR.AnthropicTransport.__init__

    def transport_init(self, *args, **kwargs):
        made.append(1)
        real_transport(self, *args, **kwargs)

    monkeypatch.setattr(TR.AnthropicTransport, "__init__", transport_init)
    if case == "planner-null":
        world.write_config(planner=None)
    backend = backend_of(world, tmp_path, key=case != "no-key")
    assert backend.readiness() == ("planner",)
    assert made == [] and backend.usage() is None
    with pytest.raises(RuntimeError) as caught:
        backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)
    assert str(caught.value) == B.NOT_READY_ERROR
    no_chain(caught.value)


def test_ac2_a_planner_that_cannot_be_made_is_not_ready(world, tmp_path, monkeypatch):
    def refuse(self, *args, **kwargs):
        raise RuntimeError(SECRET_PATH_PART)

    monkeypatch.setattr(TR.AnthropicTransport, "__init__", refuse)
    backend = backend_of(world, tmp_path)
    assert backend.readiness() == ("planner",) and backend.usage() is None


def test_ac2_the_env_file_is_read_only_when_given(world, tmp_path):
    backend = B.load_backend(world.config_path, client_factory=FakeClient)
    assert backend.readiness() == ("planner",) and KEY not in os.environ


# ================================================================ AC(4): a broken configuration

@pytest.mark.parametrize("content", [None, b"{", b'{"format": "moto-app-config/1"}', "extra-key"])
def test_ac4_a_broken_configuration_makes_every_component_not_ready(world, tmp_path, content):
    path = tmp_path / "conf" / "app-config.json"
    if content is None:
        path.unlink()
    elif content == "extra-key":
        world.write_config(**{SECRET_PATH_PART: 1})
    else:
        path.write_bytes(content)
    backend = backend_of(world, tmp_path)
    assert backend.readiness() == COMPONENT_CODES and len(COMPONENT_CODES) == 8
    assert backend.profile_store() is None and backend.vocabulary_names() is None
    assert backend.margin_basis() is None and backend.place_name(P.ROAD_N) is None
    assert backend.profile_summary() is None and backend.usage() is None
    with pytest.raises(RuntimeError) as caught:
        backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)
    assert str(caught.value) == B.NOT_READY_ERROR
    no_chain(caught.value)
    assert SECRET_PATH_PART not in repr(backend) and str(tmp_path) not in repr(backend)


def test_ac4_load_backend_checks_its_arguments():
    with pytest.raises(TypeError):
        B.load_backend("x", clock=1)
    with pytest.raises(TypeError):
        B.load_backend("x", client_factory=1)
    with pytest.raises(TypeError):
        B.ConfiguredBackend(None)


# ================================================================ AC(5): the target route GPX by path (DD-CONF-8)

def gpx_bytes() -> bytes:
    return eng.gpx([(10.01 + 0.001 * i, 20.02 + 0.001 * i) for i in range(10)])


def test_ac5_a_readable_gpx_gives_its_sha256_and_the_fixed_label(world, tmp_path):
    backend = backend_of(world, tmp_path)
    data = gpx_bytes()
    folder = tmp_path / SECRET_PATH_PART
    folder.mkdir()
    path = folder / "合成路線.gpx"
    path.write_bytes(data)
    got = backend.read_target_gpx(f"  {path}  ")
    assert type(got) is B.FormExtras
    assert got.target_gpx_ref == hashlib.sha256(data).hexdigest()
    assert got.target_gpx_label == B.GPX_LABEL == T.TX_CONF_GPX_LABEL
    assert backend.form_extras().target_gpx_ref == got.target_gpx_ref
    for text in (repr(got), repr(backend)):
        assert SECRET_PATH_PART not in text and "合成路線" not in text and ".gpx" not in text
    ctx = backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)       # the bytes move to the plan
    assert "held_gpx=1" in repr(ctx.resolve_route)
    assert backend.form_extras().target_gpx_ref is None and "held_gpx=0" in repr(backend)
    again = backend.new_context(request_id="REQ-CONF5-2", now=P.NOW)
    assert "held_gpx=0" in repr(again.resolve_route)


@pytest.mark.parametrize("text", ["", "   ", "\t"])
def test_ac5_an_empty_field_is_no_target_gpx_and_drops_the_bytes(world, tmp_path, text):
    backend = backend_of(world, tmp_path)
    path = tmp_path / "a.gpx"
    path.write_bytes(gpx_bytes())
    backend.read_target_gpx(str(path))
    got = backend.read_target_gpx(text)
    assert type(got) is B.FormExtras and got.target_gpx_ref is None and got.target_gpx_label is None
    assert "held_gpx=0" in repr(backend)


@pytest.mark.parametrize("case", ["missing", "folder", "null"])
def test_ac5_a_path_that_cannot_be_read_is_unreadable(world, tmp_path, case):
    backend = backend_of(world, tmp_path)
    good = tmp_path / "a.gpx"
    good.write_bytes(gpx_bytes())
    backend.read_target_gpx(str(good))
    text = {"missing": str(tmp_path / "missing.gpx"), "folder": str(tmp_path), "null": "a\x00b.gpx"}[case]
    got = backend.read_target_gpx(text)
    assert got == B.GpxReadError("unreadable") and repr(got) == "GpxReadError(reason='unreadable')"
    assert backend.form_extras().target_gpx_ref is None                  # the earlier bytes are dropped


def test_ac5_more_than_the_limit_is_too_large(world, tmp_path, monkeypatch):
    assert B.MAX_FILE_BYTES == reading.MAX_FILE_BYTES == 50 * 1024 * 1024
    monkeypatch.setattr(B, "MAX_FILE_BYTES", 64)
    backend = backend_of(world, tmp_path)
    path = tmp_path / "a.gpx"
    path.write_bytes(b"x" * 64)
    assert type(backend.read_target_gpx(str(path))) is B.FormExtras
    path.write_bytes(b"x" * 65)
    assert backend.read_target_gpx(str(path)) == B.GpxReadError("too_large")


def test_ac5_nothing_in_the_path_is_expanded(world, tmp_path, monkeypatch):
    backend = backend_of(world, tmp_path)
    (tmp_path / "~").mkdir()
    (tmp_path / "~" / "a.gpx").write_bytes(gpx_bytes())
    monkeypatch.chdir(tmp_path)
    assert type(backend.read_target_gpx("~/a.gpx")) is B.FormExtras        # the folder named 「~」
    monkeypatch.setenv("SYN_CONF5_OTHER", str(tmp_path / "~"))
    assert backend.read_target_gpx("$SYN_CONF5_OTHER/a.gpx") == B.GpxReadError("unreadable")
    assert backend.read_target_gpx("%SYN_CONF5_OTHER%/a.gpx") == B.GpxReadError("unreadable")
    assert backend.read_target_gpx("~/*.gpx") == B.GpxReadError("unreadable")


def test_ac5_the_reading_checks_its_types():
    with pytest.raises(ValueError):
        B.GpxReadError("other")
    with pytest.raises(ValueError):
        B.FormExtras("not-hex", None)
    with pytest.raises(ValueError):
        B.FormExtras(None, "")


def test_ac5_read_target_gpx_takes_text_only(world, tmp_path):
    with pytest.raises(TypeError):
        backend_of(world, tmp_path).read_target_gpx(Path("a.gpx"))


# ================================================================ AC(14), AC(15), BE-1

def test_ac14_the_resolver_has_the_profile_start_anchor(world, tmp_path):
    backend = backend_of(world, tmp_path)
    ctx = backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)
    assert "start_anchor=1" in repr(ctx.resolve_route)
    start = {"kind": "start_anchor", "ref_id": P.START_REF, "name": P.START_NAME, "entry_ref_id": None}
    request = {"trip_type": "one_way", "origin": start,
               "destination": {"kind": "landmark", "ref_id": P.PLACE_B, "name": P.NAMES[P.PLACE_B],
                               "entry_ref_id": None},
               "via": [], "target_gpx_ref": None, "target_gpx_turnaround_km": None}
    got = ctx.resolve_route(request, "snapshot")
    assert type(got) is RouteFailure and got.code == "snapshot_missing"    # not routing_unavailable


def test_ac14_without_a_start_anchor_the_resolver_has_none(world, tmp_path):
    world.write("rider_profile", P.dumps(P.profile_doc(start_anchor=None)))
    ctx = backend_of(world, tmp_path).new_context(request_id="REQ-CONF5-1", now=P.NOW)
    assert "start_anchor=0" in repr(ctx.resolve_route)


def test_ac15_profile_summary_is_none_and_the_store_is_the_components(world, tmp_path):
    backend = backend_of(world, tmp_path)
    assert backend.profile_summary() is None
    assert type(backend.profile_store()) is ProfileStore
    assert backend.profile_store() is backend._components.store


def test_be1_the_other_methods(world, tmp_path):
    backend = backend_of(world, tmp_path)
    # CL-CONF-16 (2) (decision-20261204-issue88-qda): live_routing is True from CONF-7 on.
    assert backend.mode == "product" and backend.live_routing is True
    assert backend.vocabulary_names() == (P.NAMES[P.PLACE_A], P.NAMES[P.PLACE_B], P.NAMES[P.ROAD])
    assert backend.place_name(P.ROAD_N) == P.NAMES[P.ROAD_N] and backend.place_name(P.PLACE_A) == P.NAMES[P.PLACE_A]
    assert backend.place_name("SYN-CONF5-NONE") is None and backend.place_name(None) is None
    assert backend.margin_basis() == backend._components.margin_basis() and backend.margin_basis() is not None
    assert backend.now() == P.NOW
    ctx = backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)
    assert ctx.knowledge is backend._components.knowledge and ctx.knowledge is not None
    assert type(ctx.route_tools).__name__ == "ProductRouteTools"
    placeholders = RT.placeholder_tools()                                        # DD-CONF-11 (6)
    assert (ctx.dusk, ctx.stations, ctx.road_events) == (placeholders.dusk, placeholders.stations,
                                                         placeholders.road_events)
    assert ctx.rule3.evaluate is placeholders.rule3.evaluate
    assert ctx.request_id == "REQ-CONF5-1" and ctx.now == P.NOW
    assert backend.now().utcoffset().total_seconds() == 8 * 3600


def test_dd_conf5_a_changed_pace_table_makes_new_context_fail_closed(world, tmp_path):
    backend = backend_of(world, tmp_path)
    assert backend.readiness() == ()
    store = ProfileStore.open(world.path("profile_store"))
    store.update([P.another_ride()], now=P.STORE_NOW + timedelta(hours=1))
    with pytest.raises(RuntimeError):
        backend.new_context(request_id="REQ-CONF5-1", now=P.NOW)


# ================================================================ DD-CONF-1: imports, no print, no log

ALLOWED_PREFIXES = ("moto_copilot.plan", "moto_copilot.planner", "moto_copilot.routes", "moto_copilot.sources",
                    "moto_copilot.kb", "moto_copilot.history", "moto_copilot.pace", "moto_copilot.product")
LLM_ALLOWED = {"moto_copilot.planner.llm.budget", "moto_copilot.planner.llm.transport",
               "moto_copilot.planner.llm.steps"}


def _imports(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                base = "moto_copilot.product" if node.level == 1 else "moto_copilot"
                module = f"{base}.{module}" if module else base
            yield module


def test_dd_conf1_the_new_modules_import_only_what_they_may():
    # CL-CONF-16 (2) (decision-20261204-issue88-qda): backend.py alone may also import exactly these two.
    backend_routing = {"moto_copilot.routing", "moto_copilot.routing.http_transport"}
    for path in NEW_FILES:
        found = list(_imports(path))
        assert found, path.name
        for module in found:
            top = module.split(".")[0]
            if top in sys.stdlib_module_names:
                assert top not in {"logging", "socket", "urllib", "http", "subprocess"}, (path.name, module)
                continue
            if path.name == "backend.py" and module in backend_routing:
                continue
            assert module.startswith(ALLOWED_PREFIXES), (path.name, module)
            if module.startswith("moto_copilot.planner.llm"):
                assert module in LLM_ALLOWED, (path.name, module)
            assert not module.startswith(("moto_copilot.sources.cwa", "moto_copilot.routing.valhalla",
                                          "moto_copilot.routing.http_transport")), (path.name, module)


def test_dd_conf1_no_print_no_log_and_no_direct_anthropic():
    for path in NEW_FILES:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        names |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not names & {"print", "logging", "eval", "exec", "getenv", "putenv", "secrets"}, path.name
        for word in ("import anthropic", "from anthropic", "dotenv", "import logging", "print("):
            assert word not in source, (path.name, word)


E9 = r"""
import sys
sys.path[:0] = [{src!r}]
import moto_copilot.product.backend
bad = [m for m in sorted(sys.modules) if m == "anthropic" or m.startswith(("anthropic.", "experiments", "mtc_",
       "moto_copilot.planner.llm"))]
print("BAD", bad)
"""


def test_dd_conf1_importing_the_backend_loads_no_anthropic_no_llm_and_no_app():
    script = E9.format(src=str(ROOT / "src"))
    out = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=str(ROOT),
                         timeout=180)
    assert out.returncode == 0, out.stderr[-400:]
    assert "BAD []" in out.stdout


def test_the_entry_env_file_is_the_repository_root_one_and_is_never_read_here():
    """D-43: the formal entry's `.env` is the repository root's; this test only compares paths."""
    assert B.ENTRY_ENV_FILE == ROOT / ".env"
