"""The scripted transport of the demo entry point (SPEC-APP v1 DM-5; APP-1).

`DemoTransport(script)` has the `send(system, user_text)` of a Planner transport. It tells the step
by comparing `system` with the three system prompts of `planner.llm.prompts` and gives that step's
scripted replies in order: a text, or a `TransportFailure` with the scripted reason. When a step's
list is used up, or the step is not one of the three, it gives `TransportFailure("api_error")`.
It keeps no `user_text`, writes no log and counts only how many times each step was called.

The Planner of the demo is `LlmPlanner(DemoTransport(...))`, so every reply goes through the same
parsing (LM-2) and the same check before sending (LM-6) as a real call. It calls no API and costs
nothing. The scripted replies only show how the program handles these replies; they are not the
behaviour of a language model, and the demo's results are not a real run.
"""
from __future__ import annotations

from dataclasses import dataclass

from moto_copilot.planner.llm import prompts
from moto_copilot.planner.llm.transport import TransportFailure

__all__ = ["STEPS", "DemoScript", "DemoTransport", "Failure"]

STEPS = ("understand", "replan", "explain")


@dataclass(frozen=True, slots=True)
class Failure:
    """A scripted call that gives `TransportFailure(reason)` (the reason is checked when made)."""

    reason: str

    def __post_init__(self) -> None:
        TransportFailure(self.reason)       # an unknown reason raises the transport's fixed error


def _replies(value, name: str) -> tuple:
    if type(value) not in (tuple, list):
        raise TypeError(f"DemoScript.{name} must be a tuple")
    items = tuple(value)
    if not all(type(item) is str or type(item) is Failure for item in items):
        raise TypeError(f"DemoScript.{name} items must be a str or a Failure")
    return items


@dataclass(frozen=True, slots=True, repr=False)
class DemoScript:
    """The replies of each step, in order (DM-4 `script`)."""

    understand: tuple = ()
    replan: tuple = ()
    explain: tuple = ()

    def __post_init__(self) -> None:
        for name in STEPS:
            object.__setattr__(self, name, _replies(getattr(self, name), name))

    def __repr__(self) -> str:
        return ("DemoScript(" + ", ".join(f"n_{name}={len(getattr(self, name))}" for name in STEPS)
                + ")")


_SYSTEMS = ((prompts.UNDERSTAND_SYSTEM, "understand"), (prompts.REPLAN_SYSTEM, "replan"),
            (prompts.EXPLAIN_SYSTEM, "explain"))


def _step_of(system) -> str | None:
    if type(system) is not str:
        return None
    for text, step in _SYSTEMS:
        if system == text:
            return step
    return None


class DemoTransport:
    """DM-5: the scripted transport of one plan (see the module text)."""

    __slots__ = ("_pending", "_counts")

    def __init__(self, script: DemoScript) -> None:
        if type(script) is not DemoScript:
            raise TypeError("DemoTransport takes a DemoScript")
        self._pending = {name: list(getattr(script, name)) for name in STEPS}
        self._counts = {name: 0 for name in STEPS + ("unknown",)}

    def send(self, system, user_text):
        step = _step_of(system)
        if step is None:
            self._counts["unknown"] += 1
            return TransportFailure("api_error")
        self._counts[step] += 1
        if not self._pending[step]:
            return TransportFailure("api_error")
        reply = self._pending[step].pop(0)
        if type(reply) is Failure:
            return TransportFailure(reply.reason)
        return reply

    @property
    def calls(self) -> dict:
        """How many times each step was called (counts only)."""
        return dict(self._counts)

    def __repr__(self) -> str:
        return f"DemoTransport(calls={sum(self._counts.values())})"
