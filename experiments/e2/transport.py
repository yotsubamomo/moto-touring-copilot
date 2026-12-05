"""E2 transports: A2's tool transport and A3's task-instruction wrapper (SPEC-E2 v1 GR-1, GR-3,
GR-4, RN-6, RN-7; E2-6; H-1).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.2, the Ticket in
section 6.6). This module makes no call by itself and nothing in it makes a `SpendAuthorization`:
the Runner makes one only from `--cap-usd` and `--authorization-ref` (RN-7, E2-7), and the tests
never make a real client.

- `ToolTransport(authorization, client_factory=None)` (GR-4): A2's calls with tools. One method,
  `send_turn(system, messages, tools)`, gives a `ToolTurn` or a `planner.llm.transport.
  TransportFailure`. It follows the product transport (`planner.llm.transport.AnthropicTransport`,
  LM-1 to LM-5) with the same constants and the same spend machinery:
  - the same `MODEL`, `MAX_TOKENS`, `EFFORT`, `API_URL`, `MAX_RETRIES` (0) and `TIMEOUT_S`;
  - the one ledger of the authorization object, `budget.ledger_for(authorization)`, shared with
    the A1 and A3 transports made with the same object (GR-4, CL-PLN-20). Before each call the
    worst case is `budget.worst_case_usd(system, <the JSON text of messages, tools and
    tool_choice>)` (CL-PLN-19: the UTF-8 bytes of what is sent plus 256 input tokens, 4096 output
    tokens) and is reserved under the ledger's lock; when it does not fit the result is `budget`
    and nothing is sent. The reservation always ends: released when nothing was sent, settled by
    the response's `usage`, or as the worst case when the call raised or the usage cannot be read.
    Whether the fixed reserve also covers the input the API adds for tool definitions was not
    checked with real calls (NOT VERIFIED); a cost above the estimate stops the ledger (CL-PLN-19
    point 2);
  - the endpoint is fixed to `https://api.anthropic.com` with the product's two checks
    (`ANTHROPIC_BASE_URL` before the client is made and before each call, the client's
    `base_url` after it is made): another value is `not_configured` and no client is made;
  - `client.messages.create` gets exactly `model`, `max_tokens`, `system`, `messages`, `tools`,
    `tool_choice = {"type": "auto"}` and `output_config = {"effort": EFFORT}`: no `thinking`, no
    sampling parameter, no stop sequence, no server-side fallback, no retry (GR-1);
  - LM-5: a reply whose `model` is not `MODEL` is `model_mismatch`; `end_turn` gives the final
    text; `tool_use` gives the tool calls; `refusal` is `refusal`; `max_tokens` is `truncated`;
    any other stop reason is `unexpected_stop`; an exception of the client, or content that
    cannot be read, is `api_error`, and nothing of the exception is kept. A `BaseException` of
    the client that is not an `Exception` (`KeyboardInterrupt`, ...) is settled as the worst case
    like the product transport does and then raised again unchanged (OBS-ALT-4,
    `decision-20261128-w-pln-live` section 3 item (1)).
  The assistant content of the reply is given back as plain dicts (`text`, `tool_use`, `thinking`
  with its signature, `redacted_thinking`) so the caller can send it back unchanged on the next
  call; another block type is `api_error`.
- `TaskInstructionTransport(inner)` (GR-3): A3's wrapper. `send(system, user_text)` sends
  `prompts.compose_system(system)` (the product prompt, the fixed separator, then `TI`) through
  `inner.send`; the product prompts are not changed.
- `a1_transport`, `a2_transport`, `a3_transport`: the three transports of one authorization. A1
  is the product `AnthropicTransport`; A3 is it wrapped; A2 is `ToolTransport`.

`anthropic` is imported only inside `_sdk_client`, the default client factory, so importing this
module loads no SDK. Credentials are resolved by the SDK; this module reads no key, prints no key
and does not read `.env`; `ANTHROPIC_BASE_URL` is the only environment variable read (through the
product's check). In memory only: no file, no log.
"""
from __future__ import annotations

import copy
import json
from typing import NamedTuple

from moto_copilot.planner.llm import transport as _product
from moto_copilot.planner.llm.budget import (
    MAX_TOKENS,
    MODEL,
    SpendAuthorization,
    UsageTotals,
    ledger_for,
    worst_case_usd,
)
from moto_copilot.planner.llm.transport import (
    API_URL,
    EFFORT,
    MAX_RETRIES,
    TIMEOUT_S,
    AnthropicTransport,
    TransportFailure,
)

import prompts  # experiments/e2/prompts.py (GR-2, GR-3)

__all__ = [
    "TOOL_CHOICE",
    "TaskInstructionTransport",
    "ToolCall",
    "ToolTransport",
    "ToolTurn",
    "a1_transport",
    "a2_transport",
    "a3_transport",
    "tool_request",
]

TOOL_CHOICE = {"type": "auto"}
"""GR-1 (PD-5 record section 3): A2's `tool_choice`."""

_STOP_REASONS = {"refusal": "refusal", "max_tokens": "truncated"}


class ToolCall(NamedTuple):
    """One `tool_use` block of a reply: its `id`, the tool `name` and the `input` object."""

    id: str
    name: str
    input: dict


class ToolTurn(NamedTuple):
    """A reply that ended with `end_turn` (`stop = "end_turn"`, `text` is the final text) or with
    `tool_use` (`stop = "tool_use"`, `tool_calls` holds one or more calls). `content` is the
    reply's assistant content as plain dicts, to be sent back unchanged."""

    stop: str
    text: str
    tool_calls: tuple
    content: tuple


def _sdk_client(**options):
    """The default client factory. The SDK is imported here, only when a client is made."""
    import anthropic
    return anthropic.Anthropic(**options)


def tool_request(system: str, messages: list, tools: list) -> dict:
    """GR-1, GR-4: the seven arguments of A2's `messages.create`, and nothing else."""
    return {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "system": system,
        "messages": copy.deepcopy(messages),
        "tools": copy.deepcopy(tools),
        "tool_choice": dict(TOOL_CHOICE),
        "output_config": {"effort": EFFORT},
    }


def _sent_text(messages: list, tools: list) -> str:
    """The JSON text of what is sent besides the system prompt (the worst case's input part)."""
    return json.dumps({"messages": messages, "tools": tools, "tool_choice": TOOL_CHOICE},
                      ensure_ascii=False, allow_nan=False)


def _plain(value):
    """A JSON value as plain dicts, lists, str, int, float, bool and None (raises otherwise)."""
    return json.loads(json.dumps(value, ensure_ascii=False, allow_nan=False))


def _block(block) -> dict:
    kind = getattr(block, "type", None)
    if kind == "text":
        text = getattr(block, "text", None)
        if type(text) is not str:
            raise TypeError("a text block without text")
        return {"type": "text", "text": text}
    if kind == "tool_use":
        ident, name, data = getattr(block, "id", None), getattr(block, "name", None), getattr(block, "input", None)
        if type(ident) is not str or type(name) is not str or not isinstance(data, dict):
            raise TypeError("a tool_use block without id, name or input")
        return {"type": "tool_use", "id": ident, "name": name, "input": _plain(data)}
    if kind == "thinking":
        thinking, signature = getattr(block, "thinking", None), getattr(block, "signature", None)
        if type(thinking) is not str or type(signature) is not str:
            raise TypeError("a thinking block without thinking or signature")
        return {"type": "thinking", "thinking": thinking, "signature": signature}
    if kind == "redacted_thinking":
        data = getattr(block, "data", None)
        if type(data) is not str:
            raise TypeError("a redacted_thinking block without data")
        return {"type": "redacted_thinking", "data": data}
    raise TypeError("a content block of another type")


class ToolTransport:
    """GR-1, GR-4: A2's calls with tools over the Anthropic SDK. See the module text."""

    __slots__ = ("_factory", "_client", "_ledger")

    def __init__(self, authorization: SpendAuthorization, client_factory=None) -> None:
        if type(authorization) is not SpendAuthorization:
            raise TypeError("ToolTransport needs a SpendAuthorization")
        if client_factory is not None and not callable(client_factory):
            raise TypeError("client_factory must be callable or None")
        self._ledger = ledger_for(authorization)
        self._factory = _sdk_client if client_factory is None else client_factory
        self._client = None

    def usage(self) -> UsageTotals:
        """The totals of this transport's authorization (all its transports together)."""
        return self._ledger.totals()

    def _client_or_failure(self):
        if self._client is not None:
            return self._client if _product._client_endpoint_ok(self._client) else TransportFailure("not_configured")
        client, failed = None, False
        try:
            client = self._factory(base_url=API_URL, max_retries=MAX_RETRIES, timeout=TIMEOUT_S)
        except Exception:  # noqa: BLE001 - api_error; nothing of the exception is kept
            failed = True
        if failed:
            return TransportFailure("api_error")
        if client is None or not _product._client_endpoint_ok(client):
            return TransportFailure("not_configured")
        self._client = client
        return client

    def send_turn(self, system: str, messages: list, tools: list) -> ToolTurn | TransportFailure:
        """One call, or none. The worst case is reserved before anything else and the reservation
        always ends (released, settled by the usage, or settled as the worst case)."""
        if type(system) is not str or type(messages) is not list or type(tools) is not list:
            raise TypeError("ToolTransport.send_turn takes a str and two lists")
        try:
            sent = _sent_text(messages, tools)
        except (TypeError, ValueError):
            raise TypeError("messages and tools must be JSON values") from None
        worst = worst_case_usd(system, sent)
        if not self._ledger.reserve(worst):
            return TransportFailure("budget")
        ended = False
        try:
            if not _product._endpoint_allowed():
                return TransportFailure("not_configured")
            client = self._client_or_failure()
            if type(client) is TransportFailure:
                return client
            response, failed, returned = None, False, False
            try:
                response = client.messages.create(**tool_request(system, messages, tools))
                returned = True
            except Exception:  # noqa: BLE001 - api_error; nothing of the exception is kept
                failed = True
            finally:
                if not returned and not failed:  # OBS-ALT-4: a BaseException, not an Exception
                    ended = True                 # (KeyboardInterrupt, ...): it leaves unchanged
                    self._ledger.settle_unknown(worst)           # it may have been billed
            if failed:
                ended = True
                self._ledger.settle_unknown(worst)
                return TransportFailure("api_error")
            usage = None
            try:
                usage = response.usage
            except Exception:  # noqa: BLE001 - an unreadable usage counts as the worst case
                usage = None
            ended = True
            self._ledger.settle_usage(usage, worst)
            return _reply(response)
        finally:
            if not ended:
                self._ledger.release(worst)

    def __repr__(self) -> str:
        return f"ToolTransport(calls={self._ledger.totals().calls})"


def _reply(response) -> ToolTurn | TransportFailure:
    fields, failed = None, False
    try:
        fields = (response.model, response.stop_reason)
    except Exception:  # noqa: BLE001 - a response that cannot be read is an API error
        failed = True
    if failed:
        return TransportFailure("api_error")
    model, stop_reason = fields
    if type(model) is not str or model != MODEL:
        return TransportFailure("model_mismatch")
    if type(stop_reason) is not str:
        return TransportFailure("unexpected_stop")
    if stop_reason in _STOP_REASONS:
        return TransportFailure(_STOP_REASONS[stop_reason])
    if stop_reason not in ("end_turn", "tool_use"):
        return TransportFailure("unexpected_stop")
    content, failed = None, False
    try:
        content = tuple(_block(b) for b in response.content)
    except Exception:  # noqa: BLE001 - content that cannot be read is an API error
        failed = True
    if failed:
        return TransportFailure("api_error")
    text = "".join(b["text"] for b in content if b["type"] == "text")
    calls = tuple(ToolCall(b["id"], b["name"], b["input"]) for b in content if b["type"] == "tool_use")
    if stop_reason == "tool_use" and not calls:
        return TransportFailure("api_error")
    if stop_reason == "end_turn":
        calls = ()
    return ToolTurn(stop_reason, text, calls, content)


class TaskInstructionTransport:
    """GR-3: A3's wrapper. `send(system, user_text)` sends `prompts.compose_system(system)` and
    `user_text` through the inner transport and gives back what it gives."""

    __slots__ = ("_inner",)

    def __init__(self, inner) -> None:
        usable = False
        try:
            usable = callable(getattr(inner, "send", None))
        except Exception:  # noqa: BLE001 - not a usable transport
            usable = False
        if not usable:
            raise TypeError("TaskInstructionTransport needs a transport with a send method")
        self._inner = inner

    def send(self, system: str, user_text: str):
        if type(system) is not str or type(user_text) is not str:
            raise TypeError("TaskInstructionTransport.send takes two str")
        return self._inner.send(prompts.compose_system(system), user_text)

    def usage(self):
        return self._inner.usage()

    def __repr__(self) -> str:
        return "TaskInstructionTransport()"


def a1_transport(authorization: SpendAuthorization, client_factory=None) -> AnthropicTransport:
    """GR-4: A1's one call per question, the product transport."""
    return AnthropicTransport(authorization, client_factory=client_factory)


def a2_transport(authorization: SpendAuthorization, client_factory=None) -> ToolTransport:
    """GR-4: A2's tool transport, on the same ledger."""
    return ToolTransport(authorization, client_factory=client_factory)


def a3_transport(authorization: SpendAuthorization, client_factory=None) -> TaskInstructionTransport:
    """GR-3: A3's product transport with `TI` after each product prompt, on the same ledger."""
    return TaskInstructionTransport(AnthropicTransport(authorization, client_factory=client_factory))
