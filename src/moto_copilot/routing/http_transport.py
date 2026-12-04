"""The real HTTPS transport of the routing engine client (SPEC-R1 R1-4 scope (a); CL-R1-25).

`https_transport(url, body, headers)` fits the `Transport` interface of valhalla.py and sends
exactly one HTTPS POST with the standard library's `http.client.HTTPSConnection`. `valhalla_client()`
builds a `ValhallaClient` that uses it with the default endpoint `VALHALLA_ENDPOINT`.

This is the only module of the routing package that may use the network, and no other module of
the package imports it (`__init__.py` included): `import moto_copilot.routing`, hashing, storage,
selection and the adoption checks load no network module. A caller that needs the real transport
imports `moto_copilot.routing.http_transport` explicitly.

The endpoint cannot be redirected (CL-R1-25 item 2; H-1):
- no redirect is followed: one connection and one request per call; a 3xx reply is returned as it
  is, and the client never adopts a reply that is not 200;
- no proxy is used: `set_tunnel` is never called; this module reads no env variables, and no
  env variable changes the host, the port, a proxy or a redirect; `urllib.request` is not used (it
  follows redirects and takes proxies from the env);
- the URL is checked again here: `https://` plus a host (and port) plus `/route`,
  `/trace_attributes` or `/status`, nothing else; the connection goes only to that host and port;
- TLS verification is always on and there is no switch to turn it off. The context is built with
  explicit settings (CL-R1-28, decision-20261118-issue16-c2r1f3): `ssl.SSLContext(PROTOCOL_TLS_CLIENT)`,
  certificates required, hostname check on, then `load_default_certs(Purpose.SERVER_AUTH)`. It is
  not `ssl.create_default_context()`, so it does not consult `SSLKEYLOGFILE` and no TLS secrets
  are written to a file. Loading the default trust store lets OpenSSL consult `SSL_CERT_FILE` and
  `SSL_CERT_DIR`; those can only add trusted root certificates and do not change the host or the
  port (TI-C2R1F3-1);
- a fixed timeout, `TIMEOUT_S`, and no retry.

Content (CL-R1-25 item 3; H-2): the body is sent as the client gave it. The client's headers must
be within `Content-Type` and `User-Agent` (anything else is refused before connecting); what is
sent is the client's `Content-Type` and the fixed `WIRE_USER_AGENT` in place of whatever
`User-Agent` the client gave, plus the `Host`, `Content-Length` and `Accept-Encoding` that
`http.client` adds. Any failure to connect, send or read becomes `TransportError` with a fixed
message, raised `from None` (no request body, coordinate, shape or reply body in it). HTTP error
statuses (4xx, 5xx) are replies, not exceptions. Nothing here logs, prints, writes a file or keeps
a request or a reply.

Identification (SPEC-CONF DD-CONF-17 (2), TI-LIC-UA; D-49 = Q-CONF-2 (A);
decision-20261128-doc-lic2-qda item 2): every request carries `WIRE_USER_AGENT`, a fixed text made
of the project's name and the address of its public repository. It holds no person's name, no
email address, no key, no file path and no coordinate, and it does not look like a web browser.

Throttle (SPEC-CONF DD-CONF-17 (1), TI-RTE-THROTTLE; D-49): every request of this process goes
through the module's `THROTTLE`, a `RequestThrottle`. It sends one request at a time (a lock is
held from the wait until the request has ended, so requests from several threads are sent one
after the other and never at once) and starts a request to a host only when at least
`MIN_INTERVAL_S` (1 second) has passed since the previous request to that host ended, failed ones
included. Host names are compared without case. A call refused before connecting (a URL, body or
header that is not accepted) neither waits nor takes a turn. The throttle keeps only the time of
the last request per host, in memory.
"""
from __future__ import annotations

import http.client
import re
import ssl
import threading
import time
from collections.abc import Callable, Mapping
from datetime import datetime
from typing import TypeVar

from .valhalla import VALHALLA_ENDPOINT, HttpResponse, TransportError, ValhallaClient

TIMEOUT_S = 30.0  # seconds, for connecting and for each read (CL-R1-25 item 2 (e))
PATHS = ("/route", "/trace_attributes", "/status")
ALLOWED_HEADERS = ("Content-Type", "User-Agent")
MIN_INTERVAL_S = 1.0  # seconds between two requests to the same host (DD-CONF-17 (1); D-49)
WIRE_USER_AGENT = "moto-touring-copilot (+https://github.com/yotsubamomo/moto-touring-copilot)"
"""DD-CONF-17 (2), D-49: the project's name and its public repository's address; nothing else."""

_T = TypeVar("_T")


class RequestThrottle:
    """One request at a time; at least `MIN_INTERVAL_S` from the end of a request to a host to the
    start of the next request to that host (see the module text). `clock` gives seconds of a
    monotonic clock and `sleep` waits that many seconds; tests give their own."""

    __slots__ = ("_clock", "_sleep", "_lock", "_last")

    def __init__(self, *, clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep) -> None:
        if not callable(clock) or not callable(sleep):
            raise TypeError("RequestThrottle needs a callable clock and a callable sleep")
        self._clock = clock
        self._sleep = sleep
        self._lock = threading.Lock()
        self._last: dict[str, float] = {}

    def run(self, host: str, send: Callable[[], _T]) -> _T:
        """Wait for the turn of `host`, then call `send` and return what it returns (or raise what
        it raises). The time it ended is kept for `host` either way."""
        key = host.lower()
        with self._lock:
            last = self._last.get(key)
            if last is not None:
                while True:
                    wait = MIN_INTERVAL_S - (self._clock() - last)
                    if wait <= 0:
                        break
                    self._sleep(wait)
            try:
                return send()
            finally:
                self._last[key] = self._clock()

    def __repr__(self) -> str:
        return f"RequestThrottle(hosts={len(self._last)})"


THROTTLE = RequestThrottle()
"""The process's throttle; `https_transport` looks it up at each call."""

# The host and port rule of valhalla.py's endpoint check, followed by one of the three paths.
_URL = re.compile(
    r"https://(?P<host>[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?)(?::(?P<port>[0-9]{1,5}))?"
    r"(?P<path>/route|/trace_attributes|/status)"
)


def _target(url) -> tuple[str, int | None, str]:
    """(host, port or None for 443, path) of an accepted URL; ValueError otherwise (no connection made)."""
    match = _URL.fullmatch(url) if isinstance(url, str) else None
    if match is None:
        raise ValueError("the transport accepts only https://<host>[:port] with /route, /trace_attributes or /status")
    port = match.group("port")
    if port is not None and not 1 <= int(port) <= 65535:
        raise ValueError("the port of the URL is out of range")
    return match.group("host"), None if port is None else int(port), match.group("path")


def _headers(headers) -> dict[str, str]:
    """The headers sent: the client's `Content-Type` (when given) and `WIRE_USER_AGENT`."""
    if not isinstance(headers, Mapping) or not set(headers) <= set(ALLOWED_HEADERS):
        raise ValueError("the transport sends only the Content-Type and User-Agent headers")
    if not all(isinstance(value, str) for value in headers.values()):
        raise ValueError("header values must be strings")
    sent = {name: value for name, value in headers.items() if name != "User-Agent"}
    sent["User-Agent"] = WIRE_USER_AGENT
    return sent


def _tls_context() -> ssl.SSLContext:
    """The TLS client context (CL-R1-28 item 2): verification required, hostname check on."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    context.load_default_certs(ssl.Purpose.SERVER_AUTH)
    return context


def https_transport(url: str, body: bytes, headers: Mapping[str, str]) -> HttpResponse:
    """Send one HTTPS POST of `body` to `url`, in the turn `THROTTLE` gives, and return the status
    and body of the reply."""
    host, port, path = _target(url)
    if not isinstance(body, bytes):
        raise TypeError("the request body must be bytes")
    sent_headers = _headers(headers)
    return THROTTLE.run(host, lambda: _send(host, port, path, body, sent_headers))


def _send(host: str, port: int | None, path: str, body: bytes, sent_headers: dict[str, str]) -> HttpResponse:
    """One connection and one request (no redirect, proxy or retry)."""
    context = _tls_context()
    connection = None
    failed = False
    try:
        connection = http.client.HTTPSConnection(host, port, timeout=TIMEOUT_S, context=context)
        connection.request("POST", path, body=body, headers=sent_headers)
        reply = connection.getresponse()
        status = reply.status
        data = reply.read()
    except (OSError, http.client.HTTPException):
        failed = True
    finally:
        if connection is not None:
            connection.close()
    if failed:
        # Raised outside the except block and from None: no chained error carries the request.
        raise TransportError("the routing engine could not be reached") from None
    return HttpResponse(status, data)


def valhalla_client(*, endpoint: str = VALHALLA_ENDPOINT,
                    clock: Callable[[], datetime] | None = None) -> ValhallaClient:
    """A ValhallaClient that sends its requests with `https_transport` (default endpoint VALHALLA_ENDPOINT)."""
    return ValhallaClient(https_transport, endpoint=endpoint, clock=clock)
