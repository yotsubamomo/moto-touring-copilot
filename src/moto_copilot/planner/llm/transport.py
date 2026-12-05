"""The transport of the Planner's language model calls (SPEC-PLN v1 LM-1, LM-3 to LM-5, LM-7,
LM-11; DD-PLN-2; PD-5; H-1).

A transport has one method, `send(system, user_text)`, which returns the reply's final text (a
`str`) or a `TransportFailure(reason)`. `planner.llm.steps.LlmPlanner` uses it; the tests use a
scripted transport of their own and never this module's client (LM-11).

`AnthropicTransport(authorization, client_factory=None)`:

- LM-4: it cannot be made without a `planner.llm.budget.SpendAuthorization` (TypeError). Its
  total is the one ledger of that authorization object, shared with every other transport made
  with the same object (CL-PLN-20). Before each call the worst case is estimated as an upper bound
  (UTF-8 bytes plus 256 input tokens, 4096 output tokens; CL-PLN-19) and reserved on the ledger
  under its lock; when the total so far plus the worst cases of the calls still in flight plus
  this one is more than the cap, or the ledger was stopped, the result is `budget` and nothing is
  sent (R2-37-01: calls in flight at the same time cannot pass the cap together). The
  reservation always ends: released when nothing was sent, settled by the response's `usage` (or
  as the worst case when the call raised or the usage cannot be read) when something was; a cost
  above the estimate stops the ledger. There is no retry, no loop and no fallback.
- LM-3: before the client is made, and before each call, `ANTHROPIC_BASE_URL` is read. When it
  has a value whose scheme, host or port is not the one of `https://api.anthropic.com`, the
  result is `not_configured`: no client is made and nothing is sent. The client is made with
  `client_factory(base_url="https://api.anthropic.com", max_retries=0, timeout=120.0)`; the default
  factory imports `anthropic` inside the function and calls `anthropic.Anthropic` with these
  arguments, so `import moto_copilot.planner.llm` never loads the SDK (CL-PLN-11). After it is made,
  `client.base_url` must have the scheme `https`, the host `api.anthropic.com` and no other port;
  otherwise `not_configured` and the client is dropped. `not_configured` is only for these two
  cases. A factory that raises, or an SDK that cannot be imported, is `api_error` (LM-5): nothing
  of the exception is kept, nothing is retried, nothing was sent, so nothing is added to the
  total (R1-37-02).
- Credentials are resolved by the SDK itself. This module reads no key, prints no key, passes no
  key and does not read `.env`. `ANTHROPIC_BASE_URL` is the only environment variable this
  module, and the whole `planner` package, reads (LM-3, DD-PLN-4).
- LM-1: `client.messages.create` gets exactly `model="claude-sonnet-5-5"`, `max_tokens=4096`,
  `system`, `messages=[{"role": "user", "content": user_text}]` and
  `output_config={"effort": "medium"}`. No `thinking` (the model's default; `{"type": "disabled"}`
  is never sent), no `tools`, no `tool_choice`, no sampling parameter, no stop sequence and no
  server-side fallback.
- LM-5: a response whose `model` is not `MODEL` is `model_mismatch`; then `end_turn` gives the text
  (the `text` blocks joined), `refusal` is `refusal` (no retry, no fallback), `max_tokens` is
  `truncated`, any other stop reason is `unexpected_stop`. Any `Exception` the client raises is
  `api_error`; nothing of it (message, `repr`, chain) is kept. A call that raised counts as the
  worst case in the spend total, because it may have been billed. When the client raises a
  `BaseException` that is not an `Exception` (`KeyboardInterrupt`, `SystemExit`, ...), the call
  is settled as the worst case in the same way and that exception is then raised again unchanged
  (OBS-ALT-4, `decision-20261128-w-pln-live` section 3 item (1)).
- LM-7: no log, no file. `usage()` gives the totals to the caller only.

Nothing in the product makes an `AnthropicTransport` with a `SpendAuthorization` in v1; real calls
are BLOCKED until the acceptor authorizes the spending (W-PLN-LIVE). Errors are TypeError or
ValueError with a fixed message that never shows a value. Every public method and constructor
here (the generated ones included) is behind the package's error boundary (`planner.llm._no_chain`,
`_guarded`): what leaves has no chain, also when the caller is handling another exception, and
shows no input (DD-CON-2, R1-37-01, R2 6.1 of #37).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlsplit

from . import _fixed, _guarded, _no_chain
from .budget import MAX_TOKENS, MODEL, SpendAuthorization, UsageTotals, ledger_for, worst_case_usd

__all__ = [
    "API_HOST",
    "API_URL",
    "EFFORT",
    "MAX_RETRIES",
    "TIMEOUT_S",
    "TRANSPORT_FAILURE_REASONS",
    "AnthropicTransport",
    "TransportFailure",
]

API_URL = "https://api.anthropic.com"
API_HOST = "api.anthropic.com"
EFFORT = "medium"
MAX_RETRIES = 0
TIMEOUT_S = 120.0

TRANSPORT_FAILURE_REASONS = ("refusal", "truncated", "unexpected_stop", "api_error", "budget",
                             "model_mismatch", "not_configured")
"""The `StepFailure` reasons a transport can give (PD-IO); `invalid_output` and `privacy_block` are
decided by `planner.llm.steps`."""

_STOP_REASONS = {"refusal": "refusal", "max_tokens": "truncated"}


@_guarded
@dataclass(frozen=True, slots=True)
class TransportFailure:
    """A call that gave no usable text. `reason` is one of `TRANSPORT_FAILURE_REASONS`."""

    reason: str

    @_no_chain
    def __post_init__(self) -> None:
        if type(self.reason) is not str or self.reason not in TRANSPORT_FAILURE_REASONS:
            raise _fixed(ValueError, "TransportFailure.reason is not one of the allowed values")


def _sdk_client(**options):
    """The default client factory (LM-3). The SDK is imported here, only when a client is made."""
    import anthropic
    return anthropic.Anthropic(**options)


def _endpoint_allowed() -> bool:
    """LM-3: `ANTHROPIC_BASE_URL` is not set (or empty), or it has the scheme, host and port of
    `API_URL`. Only the yes or no is kept; the value is not."""
    raw = os.environ.get("ANTHROPIC_BASE_URL")
    if raw is None or raw == "":
        return True
    if type(raw) is not str:
        return False
    ok = False
    try:
        parts = urlsplit(raw)
        ok = parts.scheme == "https" and parts.hostname == API_HOST and parts.port in (None, 443)
    except Exception:  # noqa: BLE001 - a value that cannot be read is not the official endpoint
        ok = False
    return ok


def _client_endpoint_ok(client) -> bool:
    """LM-3: after the client is made, its `base_url` is the official endpoint."""
    ok = False
    try:
        url = client.base_url
        ok = (url.scheme == "https" and url.host == API_HOST and url.port in (None, 443))
    except Exception:  # noqa: BLE001 - a client whose endpoint cannot be read is not used
        ok = False
    return ok is True


def _request(system: str, user_text: str) -> dict:
    """LM-1: the five arguments of `messages.create`, and nothing else."""
    return {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "system": system,
        "messages": [{"role": "user", "content": user_text}],
        "output_config": {"effort": EFFORT},
    }


def _reply_text(content) -> str:
    """The final text: the `text` of every `text` block, joined. Thinking blocks are skipped."""
    pieces = []
    for block in content:
        if getattr(block, "type", None) == "text":
            text = getattr(block, "text", None)
            if type(text) is not str:
                raise _fixed(TypeError, "a text block without text")
            pieces.append(text)
    return "".join(pieces)


@_guarded
class AnthropicTransport:
    """LM-3 to LM-5 over the Anthropic SDK. See the module text."""

    __slots__ = ("_factory", "_client", "_ledger")

    @_no_chain
    def __init__(self, authorization: SpendAuthorization, client_factory=None) -> None:
        if type(authorization) is not SpendAuthorization:
            raise _fixed(TypeError, "AnthropicTransport needs a SpendAuthorization")
        if client_factory is not None and not callable(client_factory):
            raise _fixed(TypeError, "client_factory must be callable or None")
        self._ledger = ledger_for(authorization)              # CL-PLN-20: shared per authorization
        self._factory = _sdk_client if client_factory is None else client_factory
        self._client = None

    def usage(self) -> UsageTotals:
        """LM-7: the token counts and the estimated cost so far under this transport's
        authorization (all its transports together, CL-PLN-20), for the caller only."""
        return self._ledger.totals()

    def _client_or_failure(self):
        """The client, or a `TransportFailure`: `api_error` when the factory (or the SDK) raised
        (LM-5, R1-37-02), `not_configured` when the client's endpoint is not the official one
        (LM-3)."""
        if self._client is not None:
            return self._client if _client_endpoint_ok(self._client) else TransportFailure("not_configured")
        client, failed = None, False
        try:
            client = self._factory(base_url=API_URL, max_retries=MAX_RETRIES, timeout=TIMEOUT_S)
        except Exception:  # noqa: BLE001 - LM-5: api_error; nothing of the exception is kept
            failed = True
        if failed:
            return TransportFailure("api_error")
        if client is None or not _client_endpoint_ok(client):
            return TransportFailure("not_configured")
        self._client = client
        return client

    @_no_chain
    def send(self, system: str, user_text: str) -> str | TransportFailure:
        """One call, or none. Returns the reply's final text or a `TransportFailure`. The worst
        case is reserved on the authorization's ledger before anything else (R2-37-01) and the
        reservation always ends: released when nothing was sent, settled by the usage (or as the
        worst case) when something was."""
        if type(system) is not str or type(user_text) is not str:
            raise _fixed(TypeError, "AnthropicTransport.send takes two str")
        worst = worst_case_usd(system, user_text)
        if not self._ledger.reserve(worst):                      # LM-4, R2-37-01
            return TransportFailure("budget")
        ended = False
        try:
            if not _endpoint_allowed():                          # LM-3, before the client
                return TransportFailure("not_configured")
            client = self._client_or_failure()
            if type(client) is TransportFailure:
                return client                                    # nothing was sent: released
            response, failed, returned = None, False, False
            try:
                response = client.messages.create(**_request(system, user_text))
                returned = True
            except Exception:  # noqa: BLE001 - LM-5: api_error; nothing of the exception is kept
                failed = True
            finally:
                if not returned and not failed:  # OBS-ALT-4: a BaseException, not an Exception
                    ended = True                 # (KeyboardInterrupt, ...): it leaves unchanged
                    self._ledger.settle_unknown(worst)           # it may have been billed
            if failed:
                ended = True
                self._ledger.settle_unknown(worst)               # it may have been billed
                return TransportFailure("api_error")
            usage = None
            try:
                usage = response.usage
            except Exception:  # noqa: BLE001 - an unreadable usage counts as the worst case
                usage = None
            ended = True
            self._ledger.settle_usage(usage, worst)
            return self._reply(response)
        finally:
            if not ended:
                self._ledger.release(worst)

    def _reply(self, response) -> str | TransportFailure:
        fields, failed = None, False
        try:
            fields = (response.model, response.stop_reason)
        except Exception:  # noqa: BLE001 - a response that cannot be read is an API error
            failed = True
        if failed:
            return TransportFailure("api_error")
        model, stop_reason = fields
        if type(model) is not str or model != MODEL:             # LM-5
            return TransportFailure("model_mismatch")
        if type(stop_reason) is not str:
            return TransportFailure("unexpected_stop")
        if stop_reason != "end_turn":
            return TransportFailure(_STOP_REASONS.get(stop_reason, "unexpected_stop"))
        text, failed = None, False
        try:
            text = _reply_text(response.content)
        except Exception:  # noqa: BLE001 - content that cannot be read is an API error
            failed = True
        if failed:
            return TransportFailure("api_error")
        return text

    def __repr__(self) -> str:
        return f"AnthropicTransport(calls={self._ledger.totals().calls})"
