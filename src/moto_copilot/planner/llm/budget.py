"""The spend guard of the Planner's language model calls (SPEC-PLN v1 LM-4; RB-4; H-1).

`SpendAuthorization(cap_usd, reference)` is the only way to allow paid calls: `cap_usd` is the
amount the acceptor authorized (a finite number greater than 0) and `reference` names where that
authorization is written down. Nothing in the program makes one: no environment variable, no
settings file and no product entry point builds it (LM-4). Until the acceptor authorizes spending
for development, the demo or E2 (W-PLN-LIVE), no code path has one.

`SpendLedger` keeps the running total for one `planner.llm.transport.AnthropicTransport`:

- before each call, the worst case of that call is estimated: the input token limit is the number
  of characters of the system prompt and of the input text together, the output is `MAX_TOKENS`
  (4096) tokens, priced with `PRICES` (US$ per million tokens, from
  `experiments/llm_smoke_test/smoke_test.py`, prices of 2026-11-03). The call is refused (`budget`)
  when the total so far plus that worst case is more than `cap_usd`;
- after a call, the total grows by the response's `usage` (input tokens, cache creation and cache
  read tokens at the input price, output tokens at the output price);
- when a call was attempted but its cost cannot be read (the client raised, or `usage` is missing
  or malformed), the total grows by the worst-case estimate of that call, so the total is never
  less than what the estimate allows.

These are estimates, not a bill. The character count as the input token limit is the SPEC-PLN
definition; it was not checked against the token counts of real calls (W-PLN-LIVE).

In memory only: no file, no log, no environment variable (DD-PLN-4, LM-7). The totals are given
only to the caller of the transport; they are not put into a PlanResult (LM-7). Errors are
TypeError or ValueError with a fixed message that never shows a value (DD-CON-2).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

__all__ = [
    "MAX_TOKENS",
    "MODEL",
    "PRICES",
    "SpendAuthorization",
    "SpendLedger",
    "UsageTotals",
    "worst_case_usd",
]

MODEL = "claude-sonnet-5-5"
"""LM-1 / PD-5: the one model of the Planner. Changing it is a PD-5 change (acceptor)."""

MAX_TOKENS = 4096
"""LM-1: `max_tokens` of every call, and the output part of the LM-4 worst case."""

PRICES = {"claude-sonnet-5-5": (2.00, 10.00)}
"""LM-4: US$ per million tokens (input, output). An estimate, not a bill."""


def _is_real_number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _price(model: str) -> tuple[float, float]:
    return PRICES[model]


def worst_case_usd(system: str, user_text: str) -> float:
    """LM-4: the worst-case cost of one call. Input tokens at most the number of characters of
    `system` and `user_text` together; output tokens `MAX_TOKENS`."""
    if type(system) is not str or type(user_text) is not str:
        raise TypeError("worst_case_usd takes two str")
    price_in, price_out = _price(MODEL)
    return (len(system) + len(user_text)) / 1e6 * price_in + MAX_TOKENS / 1e6 * price_out


@dataclass(frozen=True, slots=True, repr=False)
class SpendAuthorization:
    """LM-4: the acceptor's authorization of paid calls. `cap_usd` is a finite number greater than
    0; `reference` (not blank) names where the authorization is recorded. The program never makes
    one by itself."""

    cap_usd: float
    reference: str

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
    """LM-7: what the transport spent so far, for its caller only. `estimated_usd` is an
    estimate; `unknown_cost_calls` counts the calls whose cost was taken as the worst case."""

    calls: int
    input_tokens: int
    output_tokens: int
    unknown_cost_calls: int
    estimated_usd: float


def _token_count(value, nullable: bool) -> int | None:
    if value is None and nullable:
        return 0
    if type(value) is not int or value < 0:
        return None
    return value


class SpendLedger:
    """LM-4: the running total of one transport against its `SpendAuthorization`."""

    __slots__ = ("_cap", "_spent", "_calls", "_input", "_output", "_unknown")

    def __init__(self, authorization: SpendAuthorization) -> None:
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

    def allows(self, worst_usd: float) -> bool:
        """LM-4: True when the total so far plus `worst_usd` is not more than the cap."""
        if not _is_real_number(worst_usd) or worst_usd < 0:
            return False
        return self._spent + worst_usd <= self._cap

    def add_usage(self, usage, worst_usd: float) -> None:
        """After a call: add the cost from `usage` (input, cache creation, cache read and output
        tokens). When `usage` cannot be read as non-negative ints, add `worst_usd` instead."""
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
        self._calls += 1
        self._input += tokens_in
        self._output += tokens_out
        self._spent += tokens_in / 1e6 * price_in + tokens_out / 1e6 * price_out

    def add_unknown(self, worst_usd: float) -> None:
        """A call was attempted and its cost cannot be read: count the worst case."""
        self._calls += 1
        self._unknown += 1
        self._spent += float(worst_usd)

    def totals(self) -> UsageTotals:
        return UsageTotals(calls=self._calls, input_tokens=self._input, output_tokens=self._output,
                           unknown_cost_calls=self._unknown, estimated_usd=self._spent)

    def __repr__(self) -> str:
        return f"SpendLedger(calls={self._calls})"
