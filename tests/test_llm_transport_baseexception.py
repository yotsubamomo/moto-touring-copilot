"""W-PLN-LIVE-PREP item (1), AC(1): the conservative charge of OBS-ALT-4
(`docs/governance/records/decisions/decision-20261128-w-pln-live.md` section 3; H-1).

When `client.messages.create` raises a `BaseException` that is not an `Exception`
(`KeyboardInterrupt`, `SystemExit`, a class of its own), the call may have been sent and billed:
both transports (`planner.llm.transport.AnthropicTransport.send` and
`experiments/e2/transport.ToolTransport.send_turn`) settle it on the ledger as exactly one worst
case, leave nothing in flight and raise the very same exception again. An `Exception` keeps its
behaviour (`api_error`, one worst case). A `BaseException` before anything is sent (the client
factory) still releases the reservation.

Every client here is a fake: no network, no SDK, no real call. The mutation tests at the end
write changed copies of the two transport files to `tmp_path` and check that the checks of this
module fail on each of them.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from moto_copilot.planner.llm import transport as PT
from moto_copilot.planner.llm.budget import SpendAuthorization, ledger_for, worst_case_usd
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.llm.transport import TransportFailure

ROOT = Path(__file__).resolve().parents[1]
PRODUCT_FILE = ROOT / "src" / "moto_copilot" / "planner" / "llm" / "transport.py"
E2_DIR = ROOT / "experiments" / "e2"
E2_FILE = E2_DIR / "transport.py"
SYSTEM = "synthetic system prompt"
USER = "synthetic user text"
MESSAGES = [{"role": "user", "content": USER}]
TOOLS = [{"name": "synthetic_tool", "description": "synthetic", "input_schema": {"type": "object"}}]


def _load(path: Path, name: str, *, e2: bool = False):
    if e2:
        sys.path.insert(0, str(E2_DIR))           # the E2 modules import `prompts` by name
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    finally:
        if e2:
            sys.path.remove(str(E2_DIR))
    return module


E2T = _load(E2_FILE, "e2_transport_for_pln_live_prep", e2=True)


class Interrupt(BaseException):
    """A BaseException of its own (not an Exception)."""


class _URL:
    scheme, host, port = "https", "api.anthropic.com", None


class RaisingClient:
    base_url = _URL()

    def __init__(self, error: BaseException) -> None:
        self.error = error
        self.calls = 0
        self.messages = self

    def create(self, **kwargs):
        self.calls += 1
        raise self.error


def _authorization(cap: float = 1.0) -> SpendAuthorization:
    return SpendAuthorization(cap, "synthetic test authorization (fake client only, no real call)")


def _product_send(module, error):
    auth = _authorization()
    client = RaisingClient(error)
    transport = module.AnthropicTransport(auth, client_factory=lambda **options: client)
    return auth, client, (lambda: transport.send(SYSTEM, USER)), worst_case_usd(SYSTEM, USER)


def _e2_send(module, error):
    auth = _authorization()
    client = RaisingClient(error)
    transport = module.ToolTransport(auth, client_factory=lambda **options: client)
    worst = worst_case_usd(SYSTEM, module._sent_text(MESSAGES, TOOLS))
    return auth, client, (lambda: transport.send_turn(SYSTEM, MESSAGES, TOOLS)), worst


BASE_ERRORS = {"KeyboardInterrupt": KeyboardInterrupt, "SystemExit": SystemExit, "own class": Interrupt}


# ================================================================ the checks (also run on the mutants)

def check_base_exception_is_charged_and_raised_again(module, make_send) -> None:
    """AC(1): one worst case is added, nothing stays in flight, the same object is raised again."""
    for name, kind in BASE_ERRORS.items():
        error = kind()
        auth, client, send, worst = make_send(module, error)
        try:
            send()
        except BaseException as caught:  # noqa: BLE001 - the test inspects what comes out
            assert caught is error, name
        else:
            raise AssertionError(f"{name}: nothing was raised")
        totals = ledger_for(auth).totals()
        assert client.calls == 1, name
        assert totals.calls == 1 and totals.unknown_cost_calls == 1, name
        assert totals.estimated_usd == worst > 0, name
        assert totals.in_flight == 0 and totals.stopped is False, name


def check_another_call_in_flight_keeps_its_reservation(module, make_send) -> None:
    """The charge ends only this call's reservation (it is not also released afterwards)."""
    auth, client, send, worst = make_send(module, KeyboardInterrupt())
    ledger = ledger_for(auth)
    assert ledger.reserve(0.25)                     # another call of the same ledger, still in flight
    with pytest.raises(KeyboardInterrupt):
        send()
    totals = ledger.totals()
    assert totals.in_flight == 1 and totals.unknown_cost_calls == 1
    assert totals.estimated_usd == worst
    assert not ledger.reserve(1.0 - worst - 0.25 + 1e-9)   # the other call's 0.25 still counts
    assert ledger.reserve(1.0 - worst - 0.25 - 1e-9)


def check_an_exception_keeps_its_behaviour(module, make_send) -> None:
    """The existing `Exception` path: `api_error`, one worst case, nothing in flight."""
    auth, client, send, worst = make_send(module, RuntimeError("synthetic"))
    failure = send()
    assert type(failure) is module.TransportFailure and failure.reason == "api_error"
    totals = ledger_for(auth).totals()
    assert (totals.calls, totals.unknown_cost_calls, totals.in_flight) == (1, 1, 0)
    assert totals.estimated_usd == worst


PRODUCT_CHECKS = (check_base_exception_is_charged_and_raised_again,
                  check_another_call_in_flight_keeps_its_reservation,
                  check_an_exception_keeps_its_behaviour)


# ================================================================ AC(1), product transport

def test_ac1_product_base_exception_is_charged_as_the_worst_case_and_raised_again():
    check_base_exception_is_charged_and_raised_again(PT, _product_send)


def test_ac1_product_another_call_in_flight_keeps_its_reservation():
    check_another_call_in_flight_keeps_its_reservation(PT, _product_send)


def test_ac1_product_exception_behaviour_is_unchanged():
    check_an_exception_keeps_its_behaviour(PT, _product_send)


def test_ac1_product_base_exception_passes_through_llmplanner_unchanged():
    """The same object leaves `LlmPlanner` (its boundary handles `Exception` only), charged once."""
    from moto_copilot.planner.types import UnderstandForm, UnderstandInput
    from moto_copilot.planner.profile import PlaceOption

    error = KeyboardInterrupt()
    auth = _authorization()
    client = RaisingClient(error)
    planner = LlmPlanner(PT.AnthropicTransport(auth, client_factory=lambda **options: client))
    request = UnderstandInput(free_text="從示範車站出發到示範山頂。",
                              form=UnderstandForm(trip_type=None, plan_date="2026-11-22",
                                                  earliest_departure="06:00", latest_arrival="17:00",
                                                  start_fuel_pct=80.0, has_target_gpx=False),
                              vocabulary=(PlaceOption("DEMO-ORIGIN", "landmark", "示範車站"),
                                          PlaceOption("DEMO-DEST", "landmark", "示範山頂")),
                              start_anchor=None)
    with pytest.raises(KeyboardInterrupt) as info:
        planner.understand(request)
    assert info.value is error and client.calls == 1
    totals = ledger_for(auth).totals()
    assert (totals.calls, totals.unknown_cost_calls, totals.in_flight) == (1, 1, 0)


def test_ac1_product_base_exception_of_the_factory_sends_nothing_and_releases():
    """Unchanged: a BaseException before anything is sent (the client factory) releases."""
    auth = _authorization()

    def factory(**options):
        raise KeyboardInterrupt

    transport = PT.AnthropicTransport(auth, client_factory=factory)
    with pytest.raises(KeyboardInterrupt):
        transport.send(SYSTEM, USER)
    totals = ledger_for(auth).totals()
    assert (totals.calls, totals.unknown_cost_calls, totals.in_flight, totals.estimated_usd) == (0, 0, 0, 0.0)


# ================================================================ AC(1), E2 tool transport

def test_ac1_e2_base_exception_is_charged_as_the_worst_case_and_raised_again():
    check_base_exception_is_charged_and_raised_again(E2T, _e2_send)


def test_ac1_e2_another_call_in_flight_keeps_its_reservation():
    check_another_call_in_flight_keeps_its_reservation(E2T, _e2_send)


def test_ac1_e2_exception_behaviour_is_unchanged():
    check_an_exception_keeps_its_behaviour(E2T, _e2_send)


def test_ac1_e2_a1_and_a3_use_the_product_transport_and_are_charged_too():
    """A1 is the product `AnthropicTransport`; A3 wraps it: both get the product's charge."""
    for make in (E2T.a1_transport, E2T.a3_transport):
        error = SystemExit()
        auth = _authorization()
        client = RaisingClient(error)
        transport = make(auth, client_factory=lambda **options: client)
        with pytest.raises(SystemExit) as info:
            transport.send(SYSTEM, USER)
        assert info.value is error
        totals = ledger_for(auth).totals()
        assert (totals.calls, totals.unknown_cost_calls, totals.in_flight) == (1, 1, 0)


# ================================================================ mutation evidence (H-1)

CHARGE = ("            finally:\n"
          "                if not returned and not failed:  # OBS-ALT-4: a BaseException, not an Exception\n"
          "                    ended = True                 # (KeyboardInterrupt, ...): it leaves unchanged\n"
          "                    self._ledger.settle_unknown(worst)           # it may have been billed\n")
SETTLE = "                    self._ledger.settle_unknown(worst)           # it may have been billed\n"
MUTANTS = {
    "the charge removed (the old release)": (CHARGE, ""),
    "release instead of the worst-case charge": (SETTLE, "                    self._ledger.release(worst)\n"),
    "charged but swallowed": (SETTLE, SETTLE + "                    return TransportFailure(\"api_error\")\n"),
    "charged and then also released (ended not set)": (
        "                    ended = True                 # (KeyboardInterrupt, ...): it leaves unchanged\n",
        "                    pass\n"),
    "a different exception raised": (SETTLE, SETTLE + "                    raise RuntimeError(\"replaced\")\n"),
}


def _mutant(path: Path, old: str, new: str, tmp_path: Path, name: str, *, e2: bool):
    source = path.read_text(encoding="utf-8")
    assert source.count(old) == 1, f"the mutation point is not unique in {path.name}"
    target = tmp_path / f"{name}.py"
    target.write_text(source.replace(old, new), encoding="utf-8")
    if e2:
        return _load(target, name, e2=True)
    # loaded inside the package, so that its relative imports resolve
    return _load(target, f"moto_copilot.planner.llm.{name}")


def _passes(check, module, make_send) -> bool:
    try:
        check(module, make_send)
    except AssertionError:
        return False
    return True


def _all_checks_pass(module, make_send) -> bool:
    return all(_passes(check, module, make_send) for check in PRODUCT_CHECKS)


@pytest.mark.parametrize("label", list(MUTANTS))
@pytest.mark.parametrize("which", ["product", "e2"])
def test_mutation_each_mutant_of_the_charge_is_caught(label, which, tmp_path):
    """Each mutant fails a BaseException check, while the `Exception` check still passes on it (the
    mutant changed only the BaseException path, and the harness does not fail for another reason)."""
    old, new = MUTANTS[label]
    index = list(MUTANTS).index(label)
    name = f"_pln_live_prep_mutant_{which}_{index}"
    path, make_send = (PRODUCT_FILE, _product_send) if which == "product" else (E2_FILE, _e2_send)
    try:
        module = _mutant(path, old, new, tmp_path, name, e2=(which == "e2"))
        base_checks = (check_base_exception_is_charged_and_raised_again,
                       check_another_call_in_flight_keeps_its_reservation)
        caught = not all(_passes(check, module, make_send) for check in base_checks)
        exception_path_intact = _passes(check_an_exception_keeps_its_behaviour, module, make_send)
    finally:
        sys.modules.pop(name, None)
        sys.modules.pop(f"moto_copilot.planner.llm.{name}", None)
    assert caught, label
    assert exception_path_intact, label


def test_mutation_the_unchanged_copies_pass_every_check(tmp_path):
    """The harness itself: an unchanged copy of each file passes all the checks."""
    for which, path, make_send in (("product", PRODUCT_FILE, _product_send), ("e2", E2_FILE, _e2_send)):
        name = f"_pln_live_prep_copy_{which}"
        try:
            module = _mutant(path, CHARGE, CHARGE, tmp_path, name, e2=(which == "e2"))
            assert _all_checks_pass(module, make_send), which
        finally:
            sys.modules.pop(name, None)
            sys.modules.pop(f"moto_copilot.planner.llm.{name}", None)
