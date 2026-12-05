"""W-PLN-LIVE-PREP items (2) to (5), AC(2) to AC(6): `experiments/pln_live/live_check.py`
(`docs/governance/records/decisions/decision-20261128-w-pln-live.md` section 3; R-37-LIVE-1; H-1,
H-3).

Every test runs under the network guard and the fake `anthropic` module of `tests/app_support.py`
(no socket, no SDK client), and every run of the program uses a scripted client given through
`client_factory`: no real API call is made, nothing costs anything. The repository root of each
run is a synthetic one under `tmp_path` (its `docs/governance/records/` file, its `.env` with a
fake key, its `experiments/pln_live/results/`), so the real `.env` is never read. The scripted
client answers each case with that case's own demo script (`DemoCase.script`), so the expected
outcomes are those of the demo's end-to-end test (DM-4); they show what the program does with
these scripted replies only, not the language model's behaviour, and are not an E2 result.

The mutation tests at the end write changed copies of `live_check.py` to `tmp_path` and check
that the checks of this module fail on each of them (H-1: the one `SpendAuthorization`, the 2.40
cap, `--authorization-ref`, the output path, the key).
"""
from __future__ import annotations

import ast
import importlib.util
import io
import json
import os
import re
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest

from app_support import PLUS8, ROOT, no_network_no_llm, preset_form
from moto_copilot.planner import run as RUN
from moto_copilot.planner.llm import budget as B
from moto_copilot.planner.llm import prompts as PP
from moto_copilot.planner.llm.budget import ledger_for

import mtc_demo.backend as DB
from mtc_demo import cases as C
from mtc_demo.scripted import Failure

assert no_network_no_llm  # the fixture is used by `guard` below

LIVE_FILE = ROOT / "experiments" / "pln_live" / "live_check.py"
NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
FAKE_KEY = "sk-ant-api03-FAKE-pln-live-prep-0123456789abcdefXYZ"
OTHER_VALUE = "fake-other-dotenv-value-must-not-be-read"
REF = "docs/governance/records/decisions/decision-synthetic-w-pln-live.md"
OUT = "experiments/pln_live/results/live-20261128-01.json"
KEY = "ANTHROPIC_API_KEY"
OTHER_VARIABLES = ("PLN_LIVE_OTHER_SECRET", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


LC = _load(LIVE_FILE, "pln_live_check_for_prep")

# DM-4 with the scripted replies of each case: (outcome, result_kind, planner_text_status, steps,
# clarification answered). The outcomes are the demo end-to-end test's (tests/test_app_e2e.py
# EXPECTED); the steps are the case scripts' replies in order.
U, R, E = "understand:ok", "replan:ok", "explain:ok"
EXPECTED = {
    "feasible-attached": ("PlanOutcome", "plan", "attached", [U, E], None),
    "conditional-rejected": ("PlanOutcome", "plan", "rejected", [U, E], None),
    "round-trip-break-direction": ("PlanOutcome", "plan", "attached", [U, R, E], True),
    "one-round-several-questions": ("PlanOutcome", "plan", "attached", [U, E], True),
    "replan-found": ("PlanOutcome", "plan", "attached", [U, R, E], None),
    "replan-infeasible": ("PlanOutcome", "infeasible", None, [U, R, R], None),
    "not-in-gazetteer": ("PlanOutcome", "route_error", None, [U], None),
    "snapshot-missing": ("PlanOutcome", "route_error", None, [U], None),
    "evaluation-failed": ("PlanOutcome", "evaluation_failed", None, [U], None),
    "preparation-failed": ("PreparationFailed", None, None, [U], None),
    "planner-unavailable": ("PlannerUnavailable", None, None, ["understand:refusal"], None),
    "refuel-unsupported": ("RefuelUnsupported", None, None, [U], None),
    "break-blocked": ("BreakBlocked", None, None, [U], True),
    "form-blocked": ("FormBlocked", None, None, [], None),
    "target-gpx": ("PlanOutcome", "plan", "attached", [U, E], None),
    "coverage-zero": ("PlanOutcome", "plan", "attached", [U, E], None),
    "default-margin": ("PlanOutcome", "plan", "attached", [U, E], None),
}
# The demo end-to-end test's answers by question number (DM-4 (3), (4), (13)).
E2E_ANSWERS = {"round-trip-break-direction": {0: "回程"},
               "one-round-several-questions": {0: "示範車站", 1: "來回", 2: "示範山莊", 3: "去程"},
               "break-blocked": {}}
# CL-LIVE-2 (R1-PREP-01): the preset strings sent, by question number, with their DM-4 source.
EXPECTED_APPLIED = {
    "round-trip-break-direction": [{"question": 0, "answer": "回程", "source": "DM-4 (3)"}],
    "one-round-several-questions": [{"question": 0, "answer": "示範車站", "source": "DM-4 (4)"},
                                    {"question": 1, "answer": "來回", "source": "DM-4 (4)"},
                                    {"question": 2, "answer": "示範山莊", "source": "DM-4 (4)"},
                                    {"question": 3, "answer": "去程", "source": "DM-4 (4)"}],
    "break-blocked": [],
}
STEP_OF = {PP.UNDERSTAND_SYSTEM: "understand", PP.REPLAN_SYSTEM: "replan", PP.EXPLAIN_SYSTEM: "explain"}
LM1_KEYS = {"model", "max_tokens", "system", "messages", "output_config"}
USAGE = (1000, 100)   # input, output tokens of every scripted reply: US$0.003 per call


@pytest.fixture(autouse=True)
def guard(no_network_no_llm, monkeypatch):
    """No network, no SDK client; no key or endpoint value of the developer's environment."""
    for name in (KEY,) + OTHER_VARIABLES:
        monkeypatch.setenv(name, "unset-by-the-test")     # recorded, so that teardown restores it
        monkeypatch.delenv(name)
    yield no_network_no_llm
    assert no_network_no_llm == []            # no `anthropic.Anthropic` was ever made


# ================================================================ the harness

class _URL:
    scheme, host, port = "https", "api.anthropic.com", None


class _Obj:
    def __init__(self, **fields) -> None:
        self.__dict__.update(fields)


class ScriptedClient:
    """The fake client of one case: replies with the case's script, step by step (as DemoTransport
    does); a `Failure` becomes the matching stop reason, a used-up script raises."""

    def __init__(self, script, log: list, *, error_from: int | None = None, error=None) -> None:
        self.pending = {s: list(getattr(script, s)) for s in ("understand", "replan", "explain")}
        self.log = log
        self.error_from, self.error = error_from, error
        self.base_url = _URL()
        self.messages = self

    def create(self, **kwargs):
        self.log.append(kwargs)
        if self.error_from is not None and len(self.log) >= self.error_from:
            raise self.error
        step = STEP_OF[kwargs["system"]]
        if not self.pending[step]:
            raise RuntimeError("the script is used up")
        reply = self.pending[step].pop(0)
        usage = _Obj(input_tokens=USAGE[0], output_tokens=USAGE[1], cache_creation_input_tokens=None,
                     cache_read_input_tokens=None)
        if type(reply) is Failure:
            stop = {"refusal": "refusal", "truncated": "max_tokens"}[reply.reason]
            return _Obj(model=B.MODEL, stop_reason=stop, content=[], usage=usage)
        return _Obj(model=B.MODEL, stop_reason="end_turn", content=[_Obj(type="text", text=reply)], usage=usage)


class World:
    """A synthetic repository root and the counters of one test."""

    def __init__(self, root: Path, module, monkeypatch) -> None:
        self.root, self.module = root, module
        (root / REF).parent.mkdir(parents=True)
        (root / REF).write_text("synthetic authorization record (test only)\n", encoding="utf-8")
        (root / "docs" / "other.md").write_text("not a record\n", encoding="utf-8")
        (root / "experiments" / "pln_live" / "results").mkdir(parents=True)
        (root / "experiments" / "pln_live" / "outside.json").write_text("{}", encoding="utf-8")
        self.requests: list[dict] = []
        self.factory_calls: list[dict] = []
        self.authorizations: list = []
        self.transports: list = []
        self.client_options: dict = {}
        self.current = {}
        real_auth, real_transport, real_case = module.SpendAuthorization, module.AnthropicTransport, module.run_case

        def counting_authorization(*args, **kwargs):
            made = real_auth(*args, **kwargs)
            self.authorizations.append(made)
            return made

        def counting_transport(*args, **kwargs):
            made = real_transport(*args, **kwargs)
            self.transports.append(made)
            return made

        def tracking_case(case, *args, **kwargs):
            self.current["case"] = case
            return real_case(case, *args, **kwargs)

        monkeypatch.setattr(module, "SpendAuthorization", counting_authorization)
        monkeypatch.setattr(module, "AnthropicTransport", counting_transport)
        monkeypatch.setattr(module, "run_case", tracking_case)

    def dotenv(self, text: str) -> None:
        (self.root / ".env").write_text(text, encoding="utf-8")

    def factory(self, **options):
        self.factory_calls.append(options)
        return ScriptedClient(self.current["case"].script, self.requests, **self.client_options)

    def run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        code = self.module.run(argv, repo_root=self.root, client_factory=self.factory, clock=lambda: NOW,
                               stdout=out, stderr=err)
        return code, out.getvalue(), err.getvalue()

    def report(self, out: str = OUT) -> dict:
        return json.loads((self.root / out).read_text(encoding="utf-8"))

    def nothing_made(self) -> bool:
        return not self.authorizations and not self.transports and not self.factory_calls and not self.requests


def _args(cap="2.40", ref=REF, out=OUT) -> list[str]:
    argv = []
    for name, value in (("--cap-usd", cap), ("--authorization-ref", ref), ("--out", out)):
        if value is not None:
            argv += [name, value]
    return argv


def _world(tmp_path, monkeypatch, module=None) -> World:
    return World(tmp_path / "repo", LC if module is None else module, monkeypatch)


# ================================================================ the checks (also run on the mutants)

def check_one_authorization_one_ledger(module, tmp_path, monkeypatch) -> None:
    """AC(3): one SpendAuthorization for the whole run; every transport on its one ledger."""
    w = _world(tmp_path, monkeypatch, module)
    monkeypatch.setenv(KEY, FAKE_KEY)
    ledgers_before = len(B._LEDGERS)
    code, out, err = w.run(_args())
    assert code == 0, err
    assert len(w.authorizations) == 1
    (auth,) = w.authorizations
    assert len(w.transports) == len(C.CASES) == 17
    assert all(t._ledger is ledger_for(auth) for t in w.transports)
    assert len(B._LEDGERS) == ledgers_before + 1
    assert w.report()["usage"]["calls"] == ledger_for(auth).totals().calls == len(w.requests) == 28


def check_cap_limit(module, tmp_path, monkeypatch) -> None:
    """AC(2): `--cap-usd` above 2.40, not finite or not positive is refused before anything is made."""
    for bad in ("2.41", "2.4000001", "2.401", "3", "3.00", "100", "nan", "inf", "-inf", "Infinity", "0", "0.0",
                "0.00", "-1", "-0.5", "", "abc", "1e0", " 1", "1 ", "+1", "1,0", "0x1", ".5", "1."):
        w = _world(tmp_path / f"cap{abs(hash(bad))}", monkeypatch, module)
        monkeypatch.setenv(KEY, FAKE_KEY)
        code, out, err = w.run([f"--cap-usd={bad}"] + _args(cap=None))   # `=`: also "-1" is a value
        assert code == 2 and err.startswith("refused (cap)"), bad
        assert w.nothing_made() and not (w.root / OUT).exists() and out == "", bad
    for good in ("2.40", "2.4", "2", "0.10", "1.5"):
        assert module.check_cap(good) == float(good), good


def check_authorization_ref(module, tmp_path, monkeypatch) -> None:
    """AC(2): a missing file, or one outside docs/governance/records/, is refused."""
    root = tmp_path / "ref" / "repo"
    outside_root = tmp_path / "ref" / "outside.md"
    for index, bad in enumerate(("docs/governance/records/decisions/missing.md", "docs/other.md",
                                 "docs/governance/records", "docs/governance/records/decisions",
                                 "docs/governance/records/../../other.md", "README.md", str(outside_root),
                                 "experiments/pln_live/outside.json")):
        w = World(root / str(index), module, monkeypatch)
        outside_root.parent.mkdir(parents=True, exist_ok=True)
        outside_root.write_text("x", encoding="utf-8")
        (w.root / "README.md").write_text("x", encoding="utf-8")
        monkeypatch.setenv(KEY, FAKE_KEY)
        code, out, err = w.run(_args(ref=bad))
        assert code == 2 and err.startswith("refused (authorization_ref)"), bad
        assert w.nothing_made() and out == "", bad
    w = World(root / "abs", module, monkeypatch)
    assert module.check_authorization_ref(str((w.root / REF).resolve()), w.root) == REF


def check_both_options_are_required(module, tmp_path, monkeypatch) -> None:
    """AC(2): without --cap-usd or --authorization-ref (or --out) nothing is made or sent, even when
    environment variables offer such values."""
    for name, value in (("PLN_LIVE_CAP_USD", "2.40"), ("CAP_USD", "2.40"), ("PLN_LIVE_AUTHORIZATION_REF", REF),
                        ("AUTHORIZATION_REF", REF), ("SPEND_AUTHORIZATION", "2.40"), ("PLN_LIVE_OUT", OUT)):
        monkeypatch.setenv(name, value)
    monkeypatch.setenv(KEY, FAKE_KEY)
    for index, argv in enumerate(([], _args(cap=None, ref=None), _args(cap=None), _args(ref=None),
                                  _args(out=None), _args(cap=None, out=None), _args(ref=None, out=None))):
        w = _world(tmp_path / f"opt{index}", monkeypatch, module)
        code, out, err = w.run(argv)
        assert code == 2 and err.startswith("refused ("), argv
        assert w.nothing_made() and out == "" and not (w.root / OUT).exists(), argv


def check_output_path(module, tmp_path, monkeypatch) -> None:
    """AC(6): an output outside experiments/pln_live/results/, not .json, or existing is refused
    before anything is made; the report is written once."""
    for index, bad in enumerate(("experiments/pln_live/outside.json", "experiments/pln_live/results",
                                 "experiments/pln_live/results/../x.json", "docs/governance/records/x.json",
                                 "x.json", str(tmp_path / "abs.json"), "experiments/pln_live/results/x.txt",
                                 "experiments/pln_live/results/x")):
        w = _world(tmp_path / f"out{index}", monkeypatch, module)
        monkeypatch.setenv(KEY, FAKE_KEY)
        code, out, err = w.run(_args(out=bad))
        assert code == 2 and err.startswith("refused (out)"), bad
        assert w.nothing_made() and out == "", bad
    w = _world(tmp_path / "exists", monkeypatch, module)
    monkeypatch.setenv(KEY, FAKE_KEY)
    (w.root / OUT).write_text("existing", encoding="utf-8")
    code, out, err = w.run(_args())
    assert code == 2 and err.startswith("refused (out)") and w.nothing_made()
    assert (w.root / OUT).read_text(encoding="utf-8") == "existing"
    w = _world(tmp_path / "twice", monkeypatch, module)
    assert w.run(_args())[0] == 0
    first = (w.root / OUT).read_bytes()
    made = (len(w.authorizations), len(w.transports), len(w.requests))
    code, out, err = w.run(_args())
    assert code == 2 and err.startswith("refused (out)")
    assert (len(w.authorizations), len(w.transports), len(w.requests)) == made
    assert (w.root / OUT).read_bytes() == first
    target = w.root / "experiments" / "pln_live" / "results" / "direct.json"
    target.write_text("before", encoding="utf-8")
    with pytest.raises(FileExistsError):
        module._write(target, {"x": 1})
    assert target.read_text(encoding="utf-8") == "before"


def check_dotenv_only_the_key(module, tmp_path, monkeypatch) -> None:
    """AC(5): `.env` is read for ANTHROPIC_API_KEY only, and only when the environment has none."""
    w = _world(tmp_path / "env", monkeypatch, module)
    w.dotenv(f"PLN_LIVE_OTHER_SECRET={OTHER_VALUE}\nANTHROPIC_AUTH_TOKEN={OTHER_VALUE}\n"
             f"ANTHROPIC_BASE_URL=http://127.0.0.1:9\n# a comment\n{KEY}=\"{FAKE_KEY}\"\n")
    code, out, err = w.run(_args())
    assert code == 0, err
    assert os.environ.get(KEY) == FAKE_KEY
    assert all(name not in os.environ for name in OTHER_VARIABLES)
    assert len(w.requests) == 28                    # the endpoint value of `.env` was not used


def check_key_never_shown(module, tmp_path, monkeypatch) -> None:
    """AC(5): the fake key is in no report, standard output, standard error or exception text."""
    seen = []
    w = _world(tmp_path / "scan", monkeypatch, module)
    w.dotenv(f"{KEY}={FAKE_KEY}\n")
    code, out, err = w.run(_args())
    seen += [out, err, (w.root / OUT).read_text(encoding="utf-8")]
    # a client whose errors carry the key: nothing of them is kept
    monkeypatch.setenv(KEY, FAKE_KEY)
    w = _world(tmp_path / "scan-error", monkeypatch, module)
    w.client_options = {"error_from": 1, "error": RuntimeError(f"rejected key {FAKE_KEY}")}
    code2, out2, err2 = w.run(_args())
    seen += [out2, err2, (w.root / OUT).read_text(encoding="utf-8")]
    # the key typed as an option value or as an extra argument is not echoed
    for index, argv in enumerate((_args(cap=FAKE_KEY), _args(ref=FAKE_KEY), _args(out=FAKE_KEY),
                                  _args() + [FAKE_KEY], ["--" + FAKE_KEY])):
        w = _world(tmp_path / f"scan-arg{index}", monkeypatch, module)
        code3, out3, err3 = w.run(argv)
        assert code3 == 2, argv
        seen += [out3, err3]
    # an exception raised out of the run (interrupted) shows no key either
    w = _world(tmp_path / "scan-interrupt", monkeypatch, module)
    w.client_options = {"error_from": 3, "error": KeyboardInterrupt()}
    with pytest.raises(KeyboardInterrupt) as info:
        w.run(_args())
    seen += [str(info.value), repr(info.value), (w.root / OUT).read_text(encoding="utf-8")]
    assert code == 0 and code2 == 0
    assert all(FAKE_KEY not in text and "FAKE-pln-live" not in text for text in seen)


def check_environment_key_wins(module, tmp_path, monkeypatch) -> None:
    """AC(5): with a key in the environment, `.env` is not used."""
    w = _world(tmp_path / "envwins", monkeypatch, module)
    monkeypatch.setenv(KEY, FAKE_KEY)
    w.dotenv(f"{KEY}=sk-ant-other-fake-key\n")
    assert w.run(_args())[0] == 0
    assert os.environ[KEY] == FAKE_KEY


def check_no_key_is_refused(module, tmp_path, monkeypatch) -> None:
    """No key in the environment or `.env`: refused, nothing made."""
    w = _world(tmp_path / "nokey", monkeypatch, module)
    w.dotenv("PLN_LIVE_OTHER_SECRET=x\nANTHROPIC_API_KEY=\n")
    code, out, err = w.run(_args())
    assert code == 2 and err.startswith("refused (no_key)") and w.nothing_made()
    assert KEY not in os.environ


def check_refusals_do_not_read_dotenv(module, tmp_path, monkeypatch) -> None:
    """A refused run does not read `.env`."""
    for index, argv in enumerate((_args(cap="9"), _args(ref="docs/other.md"), _args(out="x.json"), [])):
        w = _world(tmp_path / f"refenv{index}", monkeypatch, module)
        w.dotenv(f"{KEY}={FAKE_KEY}\n")
        assert w.run(argv)[0] == 2
        assert KEY not in os.environ, argv


def check_report_wording(module, tmp_path, monkeypatch) -> None:
    """H-3: the title says technical check, not an E2 result, not product validation; no claim of
    validation, no percentile, no official warning, no comparison with Google Maps."""
    w = _world(tmp_path / "words", monkeypatch, module)
    monkeypatch.setenv(KEY, FAKE_KEY)
    assert w.run(_args())[0] == 0
    report = w.report()
    assert "技術檢查" in report["title"] and "不是 E2 的結果" in report["title"] and "不是產品的驗證" in report["title"]
    assert report["kind"] == "technical_check"
    assert report["is_e2_result"] is False and report["is_product_validation"] is False
    text = (w.root / OUT).read_text(encoding="utf-8")
    for word in ("P90", "p90", "百分位", "percentile", "警特報", "Google", "已驗證", "驗證通過", "validated",
                 "verified", "比 Google", "更準"):
        assert word not in text, word


def check_applied_answers(module, tmp_path, monkeypatch) -> None:
    """CL-LIVE-2 (R1-PREP-01): the report names, per case, the exact preset string sent for each
    question and its DM-4 source; a case that answers nothing has an empty list."""
    w = _world(tmp_path / "applied", monkeypatch, module)
    monkeypatch.setenv(KEY, FAKE_KEY)
    assert w.run(_args())[0] == 0
    by_id = {c["case_id"]: c for c in w.report()["cases"]}
    for case_id, expected in EXPECTED_APPLIED.items():
        clarification = by_id[case_id]["clarification"]
        assert clarification["applied_answers"] == expected, case_id
        assert clarification["answered_questions"] == [a["question"] for a in expected], case_id
        assert clarification["answered"] is True, case_id
    for case_id, record in by_id.items():
        if case_id not in EXPECTED_APPLIED:
            assert record["clarification"] is None, case_id


H1_CHECKS = (check_one_authorization_one_ledger, check_cap_limit, check_authorization_ref,
             check_both_options_are_required, check_output_path, check_dotenv_only_the_key,
             check_key_never_shown, check_environment_key_wins, check_no_key_is_refused,
             check_refusals_do_not_read_dotenv)


# ================================================================ AC(2)

def test_ac2_without_both_options_nothing_is_made_or_sent(tmp_path, monkeypatch):
    check_both_options_are_required(LC, tmp_path, monkeypatch)


def test_ac2_cap_above_2_40_not_finite_or_not_positive_is_refused(tmp_path, monkeypatch):
    check_cap_limit(LC, tmp_path, monkeypatch)


def test_ac2_authorization_ref_missing_or_outside_records_is_refused(tmp_path, monkeypatch):
    check_authorization_ref(LC, tmp_path, monkeypatch)


def test_ac2_the_cap_limit_is_80_percent_of_the_sub_amount():
    assert LC.CAP_LIMIT_USD == Decimal("3.00") * Decimal("0.8") and str(LC.CAP_LIMIT_USD) == "2.40"


def test_ac2_no_environment_variable_or_settings_file_makes_the_authorization():
    """By AST: `os.environ` is used with ANTHROPIC_API_KEY only, no `getenv`, no settings file
    reader; one `SpendAuthorization(...)` call, in `run`; no copying or serialising module."""
    tree = ast.parse(LIVE_FILE.read_text(encoding="utf-8"))
    imported = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                for alias in node.names}
    imported |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    for name in ("copy", "pickle", "shelve", "marshal", "copyreg", "configparser", "tomllib", "dotenv", "yaml"):
        assert name not in imported, name
    environ_uses = [node for node in ast.walk(tree)
                    if isinstance(node, ast.Attribute) and node.attr in ("environ", "getenv", "environb")]
    assert {node.attr for node in environ_uses} == {"environ"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr == "environ":
            assert isinstance(node.slice, ast.Name) and node.slice.id == "KEY_NAME"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and \
                isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "environ":
            assert node.func.attr == "get" and isinstance(node.args[0], ast.Name) and node.args[0].id == "KEY_NAME"
    assert LC.KEY_NAME == KEY
    calls = [(node.lineno, node) for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name) and node.func.id == "SpendAuthorization"]
    assert len(calls) == 1
    (run_def,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run"]
    assert any(n is calls[0][1] for n in ast.walk(run_def))


# ================================================================ AC(3)

def test_ac3_one_authorization_for_the_run_and_one_shared_ledger(tmp_path, monkeypatch):
    check_one_authorization_one_ledger(LC, tmp_path, monkeypatch)


def test_ac3_at_the_cap_later_calls_are_budget_and_the_report_says_so(tmp_path, monkeypatch):
    """A client that always raises (`api_error`, each call counted as its worst case): once the
    worst cases fill the cap, every later step is `budget`, nothing more is sent, and the report
    records it; the total never passes the cap."""
    w = _world(tmp_path, monkeypatch)
    monkeypatch.setenv(KEY, FAKE_KEY)
    w.client_options = {"error_from": 1, "error": RuntimeError("synthetic")}
    code, out, err = w.run(_args(cap="0.30"))
    assert code == 0, err
    report = w.report()
    (auth,) = w.authorizations
    totals = ledger_for(auth).totals()
    replies = [s["reply"] for c in report["cases"] for s in c["steps"]]
    assert "api_error" in replies and "budget" in replies
    first_budget = replies.index("budget")
    assert all(r == "api_error" for r in replies[:first_budget])
    assert set(replies[first_budget:]) <= {"budget", "api_error"}
    assert totals.calls == len(w.requests) == replies.count("api_error") == totals.unknown_cost_calls
    assert 0 < totals.estimated_usd <= 0.30
    assert report["usage"]["calls"] == totals.calls
    assert report["usage"]["estimated_usd"] == round(totals.estimated_usd, 6)
    assert sum(c["calls"] for c in report["cases"]) == totals.calls
    assert report["cap_usd"] == 0.30 and report["interrupted"] is False


# ================================================================ AC(4)

@pytest.fixture
def scripted_run(tmp_path, monkeypatch):
    w = _world(tmp_path, monkeypatch)
    monkeypatch.setenv(KEY, FAKE_KEY)
    code, out, err = w.run(_args())
    assert code == 0 and err == ""
    return w, out


def test_ac4_every_case_with_the_scripted_client_gives_its_expected_fields(scripted_run):
    w, out = scripted_run
    report = w.report()
    assert [c["case_id"] for c in report["cases"]] == [c.case_id for c in C.CASES]
    assert sorted(EXPECTED) == sorted(c.case_id for c in C.CASES)
    for record in report["cases"]:
        outcome, kind, text_status, steps, answered = EXPECTED[record["case_id"]]
        cid = record["case_id"]
        assert record["outcome"] == outcome, cid
        assert record["result_kind"] == kind, cid
        assert [f"{s['step']}:{s['reply']}" for s in record["steps"]] == steps, cid
        assert record["calls"] == len([s for s in steps if not s.endswith(":budget")]), cid
        assert record["estimated_usd"] == round(record["calls"] * 0.003, 6), cid
        if kind == "plan":
            assert record["rule5"]["planner_text_status"] == text_status, cid
            origins = [(a["text_origin"], a["result"]) for a in record["rule5"]["attempts"]]
            planner = "PASS" if text_status == "attached" else "FAIL"
            assert origins == [("template", "PASS"), ("planner", planner), ("final_output", "PASS")], cid
        else:
            assert record["rule5"] is None, cid
        if answered is None:
            assert record["clarification"] is None, cid
        else:
            assert record["clarification"]["answered"] is True, cid
            assert record["clarification"]["answered_questions"] == sorted(E2E_ANSWERS[cid]), cid
            assert record["clarification"]["applied_answers"] == EXPECTED_APPLIED[cid], cid
        if outcome == "FormBlocked":
            assert record["form_errors"], cid
        assert "untraceable_values" not in json.dumps(record), cid
    assert report["outcome_counts"] == {"BreakBlocked": 1, "FormBlocked": 1, "PlanOutcome": 12,
                                        "PlannerUnavailable": 1, "PreparationFailed": 1, "RefuelUnsupported": 1}
    assert report["cases_planned"] == report["cases_run"] == 17
    usage = report["usage"]
    assert usage == {"calls": 28, "input_tokens": 28 * USAGE[0], "output_tokens": 28 * USAGE[1],
                     "unknown_cost_calls": 0, "estimated_usd": 0.084, "stopped": False, "in_flight": 0}
    assert report["usage_note"] == "估計，不是帳單"
    assert report["authorization_ref"] == REF and report["cap_usd"] == 2.40
    assert report["request"] == {"endpoint": "https://api.anthropic.com", "model": "claude-sonnet-5-5",
                                 "max_tokens": 4096, "effort": "medium"}
    assert report["started_at"] == report["finished_at"] == NOW.isoformat()
    assert report["interrupted"] is False and "interrupted_case" not in report


def test_ac4_every_request_is_lm1_and_nothing_else(scripted_run):
    w, out = scripted_run
    assert len(w.requests) == 28
    for request in w.requests:
        assert set(request) == LM1_KEYS
        assert request["model"] == "claude-sonnet-5-5" and request["max_tokens"] == 4096
        assert request["output_config"] == {"effort": "medium"}
        assert request["system"] in STEP_OF
        (message,) = request["messages"]
        assert set(message) == {"role", "content"} and message["role"] == "user"
        assert type(message["content"]) is str
        for absent in ("tools", "tool_choice", "thinking", "temperature", "top_p", "top_k", "stop_sequences",
                       "metadata", "service_tier"):
            assert absent not in request
    assert all(options == {"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}
               for options in w.factory_calls)
    assert len(w.factory_calls) == 16             # one client per case that sent something


def test_ac4_the_outcomes_equal_the_demo_backends_own_run_of_each_case():
    """An independent run of each case through the demo backend (`DemoBackend.new_context`, the
    scripted `DemoTransport`, the e2e test's answers by number) gives the same outcome class,
    result kind and planner text status as the table above."""
    for case in C.CASES:
        backend = DB.DemoBackend(case.case_id)
        ctx = backend.new_context(request_id="r-demo", now=NOW)
        form = preset_form(case.preset, backend.form_extras())
        outcome = RUN.start_plan(form, ctx)
        if type(outcome) is RUN.Clarification:
            outcome = RUN.continue_plan(outcome.pending, E2E_ANSWERS[case.case_id], ctx)
        expected_outcome, kind, text_status, _, _ = EXPECTED[case.case_id]
        assert type(outcome).__name__ == expected_outcome, case.case_id
        if type(outcome) is RUN.PlanOutcome:
            result = outcome.result
            assert result["result_kind"] == kind, case.case_id
            explanation = result["explanation"]
            assert (explanation["planner_text_status"] if explanation else None) == text_status, case.case_id


def test_ac4_the_inputs_are_the_demo_entry_points(monkeypatch):
    """Item (2): the form is FI-4's composition of the preset and the context is DM-6's, except the
    Planner."""
    for case in C.CASES:
        backend = DB.DemoBackend(case.case_id)
        assert LC.case_form(case) == preset_form(case.preset, backend.form_extras()), case.case_id
        demo = backend.new_context(request_id="r1", now=NOW)
        live = LC.case_context(case, demo.planner, request_id="r1", now=NOW)
        for name in ("profile", "vocabulary", "pace", "dusk", "stations", "road_events", "rule3", "request_id",
                     "now", "planner"):
            assert getattr(live, name) == getattr(demo, name), (case.case_id, name)
        assert type(live.resolve_route) is type(demo.resolve_route)
        assert live.resolve_route._store is demo.resolve_route._store
        assert live.resolve_route._gpx == demo.resolve_route._gpx


def test_ac4_the_preset_answers_are_the_demo_e2e_answers():
    """The option-matched preset answers give the e2e test's answers on the scripted questions."""
    for case_id, answers in E2E_ANSWERS.items():
        case = C.case_by_id(case_id)
        backend = DB.DemoBackend(case_id)
        clarification = RUN.start_plan(preset_form(case.preset, backend.form_extras()),
                                       backend.new_context(request_id="r2", now=NOW))
        assert type(clarification) is RUN.Clarification
        assert LC.preset_answers(case_id, clarification.request["questions"]) == answers, case_id
    questions = [{"topic": "start_point", "text": "q", "options": ["示範山頂"]}]
    assert LC.preset_answers("one-round-several-questions", questions) is None   # a required one left open
    assert LC.preset_answers("feasible-attached", questions) is None               # no preset answers
    optional = [{"topic": "other", "text": "q", "options": ["去程", "回程", "不安排這段休息"]}]
    assert LC.preset_answers("break-blocked", optional) == {}


def test_ac4_a_clarification_without_preset_answers_ends_the_case(tmp_path, monkeypatch):
    """A case whose questions cannot be answered from its presets is recorded as a clarification;
    `continue_plan` is not called."""
    w = _world(tmp_path, monkeypatch)
    monkeypatch.setenv(KEY, FAKE_KEY)
    monkeypatch.setattr(LC, "PRESET_ANSWERS", {})
    calls = []
    real = RUN.continue_plan
    monkeypatch.setattr(LC.planner_run, "continue_plan", lambda *a, **k: calls.append(1) or real(*a, **k))
    assert w.run(_args())[0] == 0
    report = w.report()
    by_id = {c["case_id"]: c for c in report["cases"]}
    for case_id in E2E_ANSWERS:
        assert by_id[case_id]["outcome"] == "Clarification"
        assert by_id[case_id]["clarification"]["answered"] is False
        assert by_id[case_id]["clarification"]["applied_answers"] == []
        assert by_id[case_id]["clarification"]["answered_questions"] == []
    assert calls == []


def test_ac4_standard_output_has_counts_and_the_estimate_only(scripted_run):
    w, out = scripted_run
    allowed = (r"cases run: \d+ of \d+", r"outcome [A-Za-z]+: \d+",
               r"calls: \d+ \(cost unknown, counted as the worst case: \d+\)",
               r"estimated cost \(an estimate, not a bill\): US\$\d+\.\d{6}")
    lines = out.splitlines()
    assert lines and all(any(re.fullmatch(p, line) for p in allowed) for line in lines), lines
    assert lines[-1] == "estimated cost (an estimate, not a bill): US$0.084000"


def test_ac4_an_interrupted_run_still_writes_its_report_and_raises_again(tmp_path, monkeypatch):
    """A KeyboardInterrupt in a call: the charge (one worst case) is in the report, which is
    written with `interrupted`, and the same exception leaves the program."""
    w = _world(tmp_path, monkeypatch)
    monkeypatch.setenv(KEY, FAKE_KEY)
    error = KeyboardInterrupt()
    w.client_options = {"error_from": 4, "error": error}
    with pytest.raises(KeyboardInterrupt) as info:
        w.run(_args())
    assert info.value is error
    report = w.report()
    (auth,) = w.authorizations
    totals = ledger_for(auth).totals()
    # requests 1, 2: the first case; 3: the second case's UNDERSTAND; 4: its EXPLAIN raises
    assert report["interrupted"] is True and report["interrupted_case"] == "conditional-rejected"
    assert report["cases_run"] == 1 and len(w.requests) == 4
    assert totals.calls == 4 and totals.unknown_cost_calls == 1 and totals.in_flight == 0
    assert report["usage"]["estimated_usd"] == round(totals.estimated_usd, 6) > 3 * 0.003


def test_ac4_a_program_error_of_a_case_is_recorded_and_the_next_case_runs(tmp_path, monkeypatch):
    w = _world(tmp_path, monkeypatch)
    monkeypatch.setenv(KEY, FAKE_KEY)
    real = RUN.start_plan

    def failing(form, ctx):
        if form.free_text and "示範出發點" in form.free_text:
            raise ValueError("synthetic program error")
        return real(form, ctx)

    monkeypatch.setattr(LC.planner_run, "start_plan", failing)
    assert w.run(_args())[0] == 0
    first, second = w.report()["cases"][:2]
    assert first == {**first, "outcome": "error", "error_type": "ValueError", "stage": "start_plan"}
    assert "synthetic program error" not in json.dumps(w.report(), ensure_ascii=False)
    assert second["outcome"] == "PlanOutcome"


def test_cl_live_2_the_report_names_each_applied_preset_answer_and_its_source(tmp_path, monkeypatch):
    check_applied_answers(LC, tmp_path, monkeypatch)


def test_cl_live_2_applied_answers_follow_what_is_sent_not_the_question_order():
    """A real model may ask other or reordered questions: the recorded strings are the ones given
    to `continue_plan` for those questions, and a case with no answer has an empty list."""
    reordered = [{"topic": "other", "text": "q", "options": ["去程", "回程", "不安排這段休息"]},
                 {"topic": "trip_type", "text": "q", "options": ["單程", "來回"]},
                 {"topic": "start_point", "text": "q", "options": ["示範出發點", "示範車站", "示範山莊", "示範山頂"]}]
    answers = LC.preset_answers("one-round-several-questions", reordered)
    assert answers == {0: "去程", 1: "來回", 2: "示範車站"}
    assert LC.applied_answers("one-round-several-questions", answers) == [
        {"question": 0, "answer": "去程", "source": "DM-4 (4)"},
        {"question": 1, "answer": "來回", "source": "DM-4 (4)"},
        {"question": 2, "answer": "示範車站", "source": "DM-4 (4)"}]
    assert LC.applied_answers("break-blocked", {}) == []
    assert LC.applied_answers("feasible-attached", None) == []
    assert set(LC.PRESET_SOURCES) == set(LC.PRESET_ANSWERS)


def test_cl_live_1_the_recorder_changes_no_request_no_result_and_no_ledger_total():
    """CL-LIVE-1: each case run once with `LlmPlanner(AnthropicTransport(...))` itself and once
    with the recorder around it (scripted client, same `request_id` and `now`): the requests sent,
    the outcomes (the whole PlanResult) and the ledger totals are the same."""
    for case in C.CASES:
        runs = []
        for recorded in (False, True):
            log: list = []
            auth = B.SpendAuthorization(2.40, "synthetic test authorization (fake client only, no real call)")
            transport = LC.AnthropicTransport(auth, client_factory=lambda **o: ScriptedClient(case.script, log))
            planner = LC.LlmPlanner(transport)
            if recorded:
                planner = LC._StepRecorder(planner)
            ctx = LC.case_context(case, planner, request_id="r-cl-live-1", now=NOW)
            outcome = RUN.start_plan(LC.case_form(case), ctx)
            if type(outcome) is RUN.Clarification:
                answers = LC.preset_answers(case.case_id, outcome.request["questions"])
                first = outcome.request
                outcome = RUN.continue_plan(outcome.pending, answers, ctx) if answers is not None else first
            result = outcome.result if type(outcome) is RUN.PlanOutcome else (type(outcome).__name__,
                                                                              repr(outcome))
            totals = ledger_for(auth).totals()
            runs.append((log, result, (totals.calls, totals.input_tokens, totals.output_tokens,
                                       totals.unknown_cost_calls, totals.estimated_usd, totals.in_flight)))
        assert runs[0] == runs[1], case.case_id


# ================================================================ AC(5), AC(6), H-3

def test_ac5_dotenv_is_read_for_the_key_only(tmp_path, monkeypatch):
    check_dotenv_only_the_key(LC, tmp_path, monkeypatch)


def test_ac5_the_environment_key_wins_and_dotenv_is_not_used(tmp_path, monkeypatch):
    check_environment_key_wins(LC, tmp_path, monkeypatch)


def test_ac5_the_key_value_appears_nowhere(tmp_path, monkeypatch):
    check_key_never_shown(LC, tmp_path, monkeypatch)


def test_ac5_no_key_is_refused_before_anything_is_made(tmp_path, monkeypatch):
    check_no_key_is_refused(LC, tmp_path, monkeypatch)


def test_ac5_refused_runs_do_not_read_dotenv(tmp_path, monkeypatch):
    check_refusals_do_not_read_dotenv(LC, tmp_path, monkeypatch)


def test_ac6_output_outside_results_not_json_or_existing_is_refused(tmp_path, monkeypatch):
    check_output_path(LC, tmp_path, monkeypatch)


def test_h3_report_wording(tmp_path, monkeypatch):
    check_report_wording(LC, tmp_path, monkeypatch)


def test_the_module_imports_no_sdk_and_no_network_module():
    """The tool imports no SDK and no network module of its own (the product transport's default
    client factory imports the SDK inside the function, LM-3); its repository root is this one."""
    tree = ast.parse(LIVE_FILE.read_text(encoding="utf-8"))
    names = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    assert names <= {"__future__", "argparse", "json", "os", "re", "sys", "uuid", "datetime", "decimal", "pathlib",
                     "moto_copilot", "mtc_demo"}, names
    assert "anthropic" not in sys.modules or sys.modules["anthropic"].__name__ == "anthropic"
    assert LC.REPO_ROOT == ROOT


# ================================================================ mutation evidence (H-1)

LIVE_MUTANTS = {
    "an authorization per case": (
        "cases.append(run_case(case, authorization, now=clock(), client_factory=client_factory))",
        "cases.append(run_case(case, SpendAuthorization(cap, reference), now=clock(), client_factory=client_factory))",
        check_one_authorization_one_ledger),
    "a transport made with a second authorization": (
        "    recorder = _StepRecorder(LlmPlanner(AnthropicTransport(authorization, client_factory=client_factory)))",
        "    authorization = SpendAuthorization(authorization.cap_usd, authorization.reference)\n"
        "    recorder = _StepRecorder(LlmPlanner(AnthropicTransport(authorization, client_factory=client_factory)))",
        check_one_authorization_one_ledger),
    "the 2.40 limit raised": ('CAP_LIMIT_USD = Decimal("2.40")', 'CAP_LIMIT_USD = Decimal("3.00")', check_cap_limit),
    "the limit not checked": ("    if amount > CAP_LIMIT_USD:\n", "    if amount > CAP_LIMIT_USD * 100:\n", check_cap_limit),
    "zero accepted": ("    if not amount > 0:\n", "    if not amount >= 0:\n", check_cap_limit),
    "float parsing (nan, inf)": ("    if type(text) is not str or not _DECIMAL.fullmatch(text):\n",
                                 "    if type(text) is not str:\n", check_cap_limit),
    "reference outside records accepted": (
        "    if path is None or not (_inside(path, records) and path.is_file()):",
        "    if path is None or not path.is_file():", check_authorization_ref),
    "missing reference accepted": (
        "    if path is None or not (_inside(path, records) and path.is_file()):",
        "    if path is None or not _inside(path, records):", check_authorization_ref),
    "options from the environment": (
        '    parser.add_argument("--cap-usd", help="the authorized amount in US$, at most 2.40")\n'
        '    parser.add_argument("--authorization-ref", help=',
        '    parser.add_argument("--cap-usd", default=os.environ.get("PLN_LIVE_CAP_USD"), help="x")\n'
        '    parser.add_argument("--authorization-ref", default=os.environ.get("PLN_LIVE_AUTHORIZATION_REF"), help=',
        check_both_options_are_required),
    "output outside results accepted": (
        '    if path is None or not _inside(path, results) or path.suffix != ".json":',
        '    if path is None or path.suffix != ".json":', check_output_path),
    "existing output accepted before the run": (
        "    if path.exists() or path.is_symlink():\n", "    if False:\n", check_output_path),
    "the report overwritten": ('    with open(path, "x", encoding="utf-8", newline="\\n") as handle:',
                               '    with open(path, "w", encoding="utf-8", newline="\\n") as handle:',
                               check_output_path),
    "other .env variables read": (
        "        if sep and key.strip() == KEY_NAME and value.strip():\n"
        "            os.environ[KEY_NAME] = value.strip().strip('\"').strip(\"'\")\n",
        "        if sep and value.strip():\n"
        "            os.environ[key.strip()] = value.strip().strip('\"').strip(\"'\")\n",
        check_dotenv_only_the_key),
    ".env read even with a key in the environment": (
        "    if os.environ.get(KEY_NAME):\n        return True\n", "", check_environment_key_wins),
    "the key printed": (
        '    print(f"cases run: {report[\'cases_run\']} of {report[\'cases_planned\']}", file=out)\n',
        '    print(f"cases run: {report[\'cases_run\']} of {report[\'cases_planned\']}", file=out)\n'
        '    print(os.environ.get(KEY_NAME), file=out)\n', check_key_never_shown),
    "the key written into the report": (
        '        "usage_note": "估計，不是帳單",\n',
        '        "usage_note": "估計，不是帳單",\n        "k": os.environ.get(KEY_NAME),\n', check_key_never_shown),
    "the .env read before the checks": (
        "        cap = check_cap(args.cap_usd)\n", "        load_api_key(repo_root)\n        cap = check_cap(args.cap_usd)\n",
        check_refusals_do_not_read_dotenv),
    "run without a key": ("        if not load_api_key(repo_root):\n", "        if not load_api_key(repo_root) and False:\n",
                          check_no_key_is_refused),
    "the applied answers dropped (R1-PREP-01)": (
        '                "applied_answers": applied_answers(case.case_id, answers),\n', "", check_applied_answers),
    "two applied strings swapped (R1-PREP-01)": (
        '    return [{"question": number, "answer": answers[number], "source": source} for number in sorted(answers)]',
        '    order = sorted(answers)\n'
        '    return [{"question": n, "answer": answers[order[(i + 1) % len(order)]], "source": source}\n'
        '            for i, n in enumerate(order)]', check_applied_answers),
    "two DM-4 sources swapped (R1-PREP-01)": (
        '    "round-trip-break-direction": "DM-4 (3)",\n    "one-round-several-questions": "DM-4 (4)",\n',
        '    "round-trip-break-direction": "DM-4 (4)",\n    "one-round-several-questions": "DM-4 (3)",\n',
        check_applied_answers),
    "the question numbers only": (
        '[{"question": number, "answer": answers[number], "source": source}',
        '[{"question": number}', check_applied_answers),
}


def _live_mutant(tmp_path: Path, label: str, old: str, new: str):
    source = LIVE_FILE.read_text(encoding="utf-8")
    assert source.count(old) == 1, f"the mutation point is not unique: {label}"
    target = tmp_path / "mutant" / "live_check_mutant.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source.replace(old, new), encoding="utf-8")
    return _load(target, f"pln_live_check_mutant_{abs(hash(label))}")


def _fails(check, module, tmp_path, monkeypatch) -> bool:
    with monkeypatch.context() as patch:
        try:
            check(module, tmp_path, patch)
        except (AssertionError, pytest.fail.Exception):   # an assert, or a `pytest.raises` that did not raise
            return True
        except Exception:  # noqa: BLE001 - a mutant that makes the check raise is caught too
            return True
    return False


@pytest.mark.parametrize("label", list(LIVE_MUTANTS))
def test_mutation_each_h1_mutant_of_live_check_is_caught(label, tmp_path, monkeypatch):
    old, new, check = LIVE_MUTANTS[label]
    module = _live_mutant(tmp_path, label, old, new)
    try:
        assert _fails(check, module, tmp_path / "m", monkeypatch), label
    finally:
        sys.modules.pop(module.__name__, None)
        for name in (KEY,) + OTHER_VARIABLES:
            os.environ.pop(name, None)


def test_mutation_an_unchanged_copy_passes_every_h1_check(tmp_path, monkeypatch):
    """The harness itself: an unchanged copy of the file passes every check above."""
    module = _live_mutant(tmp_path, "copy", "def main(", "def main(")
    try:
        for index, check in enumerate(H1_CHECKS + (check_report_wording, check_applied_answers)):
            assert not _fails(check, module, tmp_path / f"c{index}", monkeypatch), check.__name__
            for name in (KEY,) + OTHER_VARIABLES:
                os.environ.pop(name, None)
    finally:
        sys.modules.pop(module.__name__, None)
