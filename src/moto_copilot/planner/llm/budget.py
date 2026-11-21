"""The spend guard of the Planner's language model calls (SPEC-PLN v1 LM-4 with CL-PLN-19 and
CL-PLN-20; RB-4; H-1).

`SpendAuthorization(cap_usd, reference)` is the only way to allow paid calls: `cap_usd` is the
amount the acceptor authorized (a finite number greater than 0) and `reference` names where that
authorization is written down. Nothing in the program makes one: no environment variable, no
settings file and no product entry point builds it (LM-4). Until the acceptor authorizes spending
for development, the demo or E2 (W-PLN-LIVE), no code path has one.

One authorization object has exactly one `SpendLedger` (CL-PLN-20): `ledger_for(authorization)`
gives it, found by the object's identity and kept for the life of the program's process (in
memory; nothing is written). Every `planner.llm.transport.AnthropicTransport` made with the same
authorization object, also one made again later, uses that one ledger, so the cap is the total of
all of them; a second transport does not start again from 0. Two authorization objects, even with
the same values, have two ledgers. The total is not kept across processes: after a restart a new
authorization object starts from 0 (the meaning of a cap over several runs is the acceptor's
decision when spending is authorized, Q-ACC-37-1 of decision-20261121-issue37-qda).

The ledger:

- before each call, the worst case of that call is estimated as an upper bound (CL-PLN-19): the
  input tokens are at most the UTF-8 bytes of the system prompt and of the input text (the JSON
  text that is sent) together plus 256 (the message framing and special tokens); the output is
  `MAX_TOKENS` (4096) tokens; priced with `PRICES` (US$ per million tokens, from
  `experiments/llm_smoke_test/smoke_test.py`, prices of 2026-11-03). The call is refused
  (`budget`) when the total so far plus that worst case is more than `cap_usd`. The byte count as
  an upper bound of the tokens, and the 256 reserve, were not checked against Claude's tokenizer
  or real calls (NOT VERIFIED, W-PLN-LIVE);
- after a call, the total grows by the response's `usage` (input tokens, cache creation and cache
  read tokens at the input price, output tokens at the output price). When that cost is more than
  the worst case estimated before the call, the upper bound did not hold: the cost is added as it
  is, and every later call of that ledger is refused (`budget`) (CL-PLN-19 point 2);
- when a call was attempted but its cost cannot be read (the client raised during the call, or
  `usage` is missing or malformed), the total grows by the worst case of that call.

These are estimates, not a bill.

In memory only: no file, no log, no environment variable (DD-PLN-4, LM-7). The totals are given
only to the caller of the transport; they are not put into a PlanResult (LM-7). Errors are
TypeError or ValueError with a fixed message that never shows a value, and leave with no chain
(DD-CON-2, R1-37-01).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import _no_chain

__all__ = [
    "INPUT_RESERVE_TOKENS",
    "MAX_TOKENS",
    "MODEL",
    "PRICES",
    "SpendAuthorization",
    "SpendLedger",
    "UsageTotals",
    "ledger_for",
    "worst_case_usd",
]

MODEL = "claude-sonnet-5-5"
"""LM-1 / PD-5: the one model of the Planner. Changing it is a PD-5 change (acceptor)."""

MAX_TOKENS = 4096
"""LM-1: `max_tokens` of every call, and the output part of the LM-4 worst case."""

INPUT_RESERVE_TOKENS = 256
"""CL-PLN-19: the fixed reserve added to the UTF-8 byte count (message framing, special tokens);
an MVP setting, NOT VERIFIED with real calls."""

PRICES = {"claude-sonnet-5-5": (2.00, 10.00)}
"""LM-4: US$ per million tokens (input, output). An estimate, not a bill."""


def _is_real_number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _price(model: str) -> tuple[float, float]:
    return PRICES[model]


def _utf8_bytes(text: str) -> int:
    # `surrogatepass`: a lone surrogate counts 3 bytes like any other code point of its range,
    # instead of making the count fail.
    return len(text.encode("utf-8", "surrogatepass"))


@_no_chain
def worst_case_usd(system: str, user_text: str) -> float:
    """CL-PLN-19: the worst-case cost of one call. Input tokens at most the UTF-8 bytes of `system`
    and `user_text` together plus `INPUT_RESERVE_TOKENS`; output tokens `MAX_TOKENS`."""
    if type(system) is not str or type(user_text) is not str:
        raise TypeError("worst_case_usd takes two str")
    price_in, price_out = _price(MODEL)
    tokens_in = _utf8_bytes(system) + _utf8_bytes(user_text) + INPUT_RESERVE_TOKENS
    return tokens_in / 1e6 * price_in + MAX_TOKENS / 1e6 * price_out


@dataclass(frozen=True, slots=True, repr=False)
class SpendAuthorization:
    """LM-4: the acceptor's authorization of paid calls. `cap_usd` is a finite number greater than
    0; `reference` (not blank) names where the authorization is recorded. The program never makes
    one by itself. Its ledger is `ledger_for(this object)` (CL-PLN-20)."""

    cap_usd: float
    reference: str

    @_no_chain
    def __post_init__(self) -> None:
        if not _is_real_number(self.cap_usd):
            raise TypeError("SpendAuthorization.cap_usd must be a finite int or float")
        if not self.cap_usd > 0:
            raise ValueError("SpendAuthorization.cap_usd must be greater than 0")
        if type(self.reference) is not str:
            raise TypeError("SpendAuthorization.reference must be a str")
        if not self.reference.strip():
            raise ValueError("SpendAuthorization.reference must not be blank")

    def __repr__(self) -> str:
        return f"SpendAuthorization(cap_usd={self.cap_usd!r})"


@dataclass(frozen=True, slots=True)
class UsageTotals:
    """LM-7: what was spent so far under one authorization, for the caller only. `estimated_usd`
    is an estimate; `unknown_cost_calls` counts the calls whose cost was taken as the worst case;
    `stopped` is True after a cost above its estimate stopped the ledger (CL-PLN-19 point 2)."""

    calls: int
    input_tokens: int
    output_tokens: int
    unknown_cost_calls: int
    estimated_usd: float
    stopped: bool = False


def _token_count(value, nullable: bool) -> int | None:
    if value is None and nullable:
        return 0
    if type(value) is not int or value < 0:
        return None
    return value


_KEY = object()  # only `ledger_for` makes SpendLedger objects


class SpendLedger:
    """LM-4, CL-PLN-19: the running total of one `SpendAuthorization` object. Made only by
    `ledger_for` (one per authorization object, CL-PLN-20)."""

    __slots__ = ("_cap", "_spent", "_calls", "_input", "_output", "_unknown", "_stopped")

    @_no_chain
    def __init__(self, key, authorization: SpendAuthorization) -> None:
        if key is not _KEY:
            raise TypeError("a SpendLedger is given by ledger_for")
        if type(authorization) is not SpendAuthorization:
            raise TypeError("SpendLedger takes a SpendAuthorization")
        cap = authorization.cap_usd
        if not _is_real_number(cap) or not cap > 0:  # checked again: a frozen object can be changed
            raise ValueError("SpendAuthorization.cap_usd must be a finite number greater than 0")
        self._cap = float(cap)
        self._spent = 0.0
        self._calls = 0
        self._input = 0
        self._output = 0
        self._unknown = 0
        self._stopped = False

    def allows(self, worst_usd: float) -> bool:
        """LM-4: True when the ledger is not stopped and the total so far plus `worst_usd` is not
        more than the cap."""
        if self._stopped:
            return False
        if not _is_real_number(worst_usd) or worst_usd < 0:
            return False
        return self._spent + worst_usd <= self._cap

    def add_usage(self, usage, worst_usd: float) -> None:
        """After a call: add the cost from `usage` (input, cache creation, cache read and output
        tokens). When `usage` cannot be read as non-negative ints, add `worst_usd` instead. When
        the cost is more than `worst_usd`, add it and stop the ledger (CL-PLN-19 point 2)."""
        counts = None
        try:
            counts = (_token_count(getattr(usage, "input_tokens", None), False),
                      _token_count(getattr(usage, "cache_creation_input_tokens", None), True),
                      _token_count(getattr(usage, "cache_read_input_tokens", None), True),
                      _token_count(getattr(usage, "output_tokens", None), False))
        except Exception:  # noqa: BLE001 - an unreadable usage counts as the worst case
            counts = None
        if counts is None or any(c is None for c in counts):
            self.add_unknown(worst_usd)
            return
        tokens_in = counts[0] + counts[1] + counts[2]
        tokens_out = counts[3]
        price_in, price_out = _price(MODEL)
        cost = tokens_in / 1e6 * price_in + tokens_out / 1e6 * price_out
        self._calls += 1
        self._input += tokens_in
        self._output += tokens_out
        self._spent += cost
        if not cost <= worst_usd:  # the upper bound did not hold (also a non-number worst case)
            self._stopped = True

    def add_unknown(self, worst_usd: float) -> None:
        """A call was attempted and its cost cannot be read: count the worst case."""
        self._calls += 1
        self._unknown += 1
        if _is_real_number(worst_usd) and worst_usd >= 0:
            self._spent += float(worst_usd)
        else:
            self._stopped = True

    def totals(self) -> UsageTotals:
        return UsageTotals(calls=self._calls, input_tokens=self._input, output_tokens=self._output,
                           unknown_cost_calls=self._unknown, estimated_usd=self._spent,
                           stopped=self._stopped)

    def __repr__(self) -> str:
        return f"SpendLedger(calls={self._calls})"


# CL-PLN-20: authorization object identity -> (the object, its one ledger), for the life of the
# process. The object is kept, so its identity cannot be given to another object meanwhile.
_LEDGERS: dict[int, tuple[SpendAuthorization, SpendLedger]] = {}


@_no_chain
def ledger_for(authorization: SpendAuthorization) -> SpendLedger:
    """CL-PLN-20: the one `SpendLedger` of this `SpendAuthorization` object (made the first time)."""
    if type(authorization) is not SpendAuthorization:
        raise TypeError("ledger_for takes a SpendAuthorization")
    entry = _LEDGERS.get(id(authorization))
    if entry is not None and entry[0] is authorization:
        return entry[1]
    ledger = SpendLedger(_KEY, authorization)
    _LEDGERS[id(authorization)] = (authorization, ledger)
    return ledger
