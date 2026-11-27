"""SPEC-SRC v1 SRC-1 (Issue #55): the CWA open data client, sources/cwa.py (§4.2; DD-SRC-3, DD-SRC-4).

No test sends a network request. The transport is replaced in one of three ways:
- `FakeOpener`: the `opener` of `CwaClient`, which records each call and answers from a script;
- `scripted`: `http.client.HTTPSConnection` replaced by a recorder, to check the default opener's
  connection (host, port, TLS context, timeout, tunnel, close) without a socket;
- `wire`: the real `HTTPSConnection` with `connect` replaced, so http.client itself writes the
  request bytes into an in-memory socket and parses a canned reply from it.
An autouse fixture also makes every socket call fail. The key is the synthetic string `FAKE_KEY`;
no real key is read or set. Reply bodies are synthetic JSON, not CWA data.
"""
from __future__ import annotations

import ast
import builtins
import contextlib
import copy
import dataclasses
import hashlib
import http.client
import inspect
import io
import json
import os
import pathlib
import pickle
import socket
import ssl
import subprocess
import sys
import traceback
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

import pytest

from moto_copilot.contracts.freeze_manifest import rule_b_sha256, rule_t_sha256
from moto_copilot.sources import cwa
from moto_copilot.sources.cwa import (
    CWA_HOST,
    ENDPOINT,
    FAILURE_REASONS,
    MAX_RESPONSE_BYTES,
    TIMEOUT_S,
    CwaClient,
    CwaFailure,
    CwaResponse,
)

FAKE_KEY = "CWA-SYNTH0000-TEST-KEY0-FAKE00000001"  # synthetic; never a real key
DATASET = "F-D0047-089"
NANTOU = "南投縣"  # 南投縣, a public county name
NANTOU_Q = "%E5%8D%97%E6%8A%95%E7%B8%A3"
BODY = b'{"success": "true", "records": {"synthetic": [1, 2, 3]}}'
SRC_DIR = Path(cwa.__file__).resolve().parents[2]
URL_PARTS = (CWA_HOST, "datastore", "format=JSON", "https://", DATASET)


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# --- stand-ins ------------------------------------------------------------------------------------

class FakeReply:
    def __init__(self, opener, status, chunks):
        self._opener, self.status, self._chunks = opener, status, list(chunks)

    def read(self, amount):
        self._opener.reads.append(amount)
        if self._opener.read_error is not None:
            raise self._opener.read_error
        if not self._chunks:
            return b""
        chunk = self._chunks.pop(0)
        return chunk

    def close(self):
        self._opener.closed += 1


class FakeOpener:
    """The `opener` of CwaClient: records (url, headers, timeout) and answers from a script."""

    def __init__(self, status=200, body=BODY, *, chunks=None, error=None, read_error=None, reply=None):
        self.status, self.error, self.read_error, self.reply = status, error, read_error, reply
        self.chunks = [body] if chunks is None else chunks
        self.calls, self.reads, self.closed = [], [], 0

    def __call__(self, url, headers, timeout):
        self.calls.append((url, dict(headers), timeout))
        if self.error is not None:
            raise self.error
        if self.reply is not None:
            return self.reply
        return FakeReply(self, self.status, self.chunks)


def client(opener) -> CwaClient:
    return CwaClient(FAKE_KEY, opener=opener)


class Recorder:
    def __init__(self):
        self.made = []
        self.answers = []  # (status, body)
        self.fail_at = None  # "init", "request", "getresponse" or "read"
        self.error = None


def scripted(recorder: Recorder):
    class Reply:
        def __init__(self, status, body):
            self.status, self._body = status, io.BytesIO(body)

        def read(self, amount=None):
            if recorder.fail_at == "read":
                raise recorder.error
            return self._body.read(amount)

    class Scripted:
        def __init__(self, host, port=None, timeout=None, context=None, **kwargs):
            self.host, self.port, self.timeout, self.context, self.kwargs = host, port, timeout, context, kwargs
            self.requests, self.tunnel, self.closed = [], None, False
            recorder.made.append(self)
            if recorder.fail_at == "init":
                raise recorder.error

        def set_tunnel(self, *args, **kwargs):
            self.tunnel = (args, kwargs)

        def request(self, method, url, body=None, headers=None, **kwargs):
            self.requests.append((method, url, body, dict(headers or {}), kwargs))
            if recorder.fail_at == "request":
                raise recorder.error

        def getresponse(self):
            if recorder.fail_at == "getresponse":
                raise recorder.error
            return Reply(*recorder.answers.pop(0))

        def close(self):
            self.closed = True

    return Scripted


@pytest.fixture
def conn(monkeypatch) -> Recorder:
    recorder = Recorder()
    monkeypatch.setattr(http.client, "HTTPSConnection", scripted(recorder))
    return recorder


class WireSock:
    def __init__(self, reply: bytes):
        self.sent = b""
        self.reply = reply

    def sendall(self, data):
        self.sent += bytes(data)

    def makefile(self, mode, *args, **kwargs):
        return io.BytesIO(self.reply)

    def close(self):
        pass


@pytest.fixture
def wire(monkeypatch):
    real = http.client.HTTPSConnection
    state = {"replies": [], "socks": [], "made": []}

    class Wire(real):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            state["made"].append(self)

        def connect(self):
            self.sock = WireSock(state["replies"].pop(0))
            state["socks"].append(self.sock)

    def factory(*args, **kwargs):
        # HTTPSConnection.__init__ calls super() by the module-level name: put the real class back
        # while the stand-in is built.
        http.client.HTTPSConnection = real
        try:
            return Wire(*args, **kwargs)
        finally:
            http.client.HTTPSConnection = factory

    monkeypatch.setattr(http.client, "HTTPSConnection", factory)
    return state


def raw_reply(status: int, reason: str, body: bytes = BODY, extra: str = "") -> bytes:
    return f"HTTP/1.1 {status} {reason}\r\n{extra}Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body


def chunked_reply(parts: list[bytes]) -> bytes:
    out = b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
    for part in parts:
        out += f"{len(part):x}\r\n".encode("ascii") + part + b"\r\n"
    return out + b"0\r\n\r\n"


def parse_sent(data: bytes):
    head, _, body = data.partition(b"\r\n\r\n")
    lines = head.decode("ascii").split("\r\n")
    headers = dict(line.split(": ", 1) for line in lines[1:])
    return lines[0], headers, body


def texts_of(value) -> list[str]:
    """Every text a value can show: str, repr, and for exceptions the args and the traceback."""
    out = [str(value), repr(value), format(value)]
    if isinstance(value, BaseException):
        out += [repr(arg) for arg in value.args]
        out.append("".join(traceback.format_exception(value)))
        assert value.__cause__ is None
    if isinstance(value, CwaFailure):
        out.append(value.message)
    return out


def assert_no_key_and_no_url(value):
    for text in texts_of(value):
        assert FAKE_KEY not in text
        for part in URL_PARTS:
            assert part not in text, part


# --- AC(1): the URL and the header -----------------------------------------------------------------

def test_ac1_the_endpoint_is_the_fixed_constant():
    assert ENDPOINT == "https://opendata.cwa.gov.tw/api/v1/rest/datastore/"
    assert CWA_HOST == "opendata.cwa.gov.tw"


@pytest.mark.parametrize("locations, elements, query", [
    ((), (), "format=JSON"),
    ((NANTOU,), (), f"format=JSON&locationName={NANTOU_Q}"),
    ((), ("Wx",), "format=JSON&elementName=Wx"),
    ((NANTOU, "埔里鎮"), ("Wx", "PoP12h", "T"),
     f"format=JSON&locationName={NANTOU_Q},%E5%9F%94%E9%87%8C%E9%8E%AE&elementName=Wx,PoP12h,T"),
    (("A B",), ("x/y&z=1",), "format=JSON&locationName=A%20B&elementName=x%2Fy%26z%3D1"),
])
def test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query(locations, elements, query):
    opener = FakeOpener()
    client(opener).fetch(DATASET, location_names=locations, element_names=elements)
    assert len(opener.calls) == 1
    url, _, _ = opener.calls[0]
    assert url == "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-D0047-089?" + query
    parts = urlsplit(url)
    assert (parts.scheme, parts.netloc, parts.path, parts.fragment) == (
        "https", "opendata.cwa.gov.tw", "/api/v1/rest/datastore/F-D0047-089", "")
    pairs = parse_qsl(parts.query, keep_blank_values=True)
    expected = [("format", "JSON")]
    if locations:
        expected.append(("locationName", ",".join(locations)))
    if elements:
        expected.append(("elementName", ",".join(elements)))
    assert pairs == expected


def test_ac1_the_key_is_only_in_the_authorization_header():
    opener = FakeOpener()
    client(opener).fetch(DATASET, location_names=(NANTOU,), element_names=("Wx",))
    url, headers, timeout = opener.calls[0]
    assert headers == {"Authorization": FAKE_KEY}
    assert FAKE_KEY not in url and FAKE_KEY not in unquote(url)
    assert "Authorization" not in url and "key" not in url.lower()
    assert timeout == TIMEOUT_S == 30.0


def test_ac1_on_the_wire_the_key_is_only_in_the_authorization_line(wire, capsys):
    wire["replies"].append(raw_reply(200, "OK"))
    result = client(None).fetch(DATASET, location_names=(NANTOU,), element_names=("Wx", "PoP12h"))
    assert isinstance(result, CwaResponse) and result.raw == BODY
    assert len(wire["made"]) == 1 and len(wire["socks"]) == 1
    made = wire["made"][0]
    assert (made.host, made.port) == (CWA_HOST, 443) and made.timeout == TIMEOUT_S
    request_line, headers, body = parse_sent(wire["socks"][0].sent)
    assert request_line == (f"GET /api/v1/rest/datastore/F-D0047-089?format=JSON&locationName={NANTOU_Q}"
                            "&elementName=Wx,PoP12h HTTP/1.1")
    assert headers == {"Host": CWA_HOST, "Accept-Encoding": "identity", "Authorization": FAKE_KEY}
    assert body == b""
    assert wire["socks"][0].sent.count(FAKE_KEY.encode("ascii")) == 1
    assert capsys.readouterr() == ("", "")


def test_ac1_the_default_opener_connects_only_to_the_cwa_host_with_tls_verification(conn):
    conn.answers = [(200, BODY)]
    result = client(None).fetch(DATASET)
    assert isinstance(result, CwaResponse)
    assert len(conn.made) == 1
    made = conn.made[0]
    assert (made.host, made.port, made.timeout, made.kwargs, made.tunnel) == (CWA_HOST, None, TIMEOUT_S, {}, None)
    assert isinstance(made.context, ssl.SSLContext)
    assert made.context.verify_mode == ssl.CERT_REQUIRED and made.context.check_hostname is True
    assert made.requests == [("GET", "/api/v1/rest/datastore/F-D0047-089?format=JSON", None,
                              {"Authorization": FAKE_KEY}, {})]
    assert made.closed is True


@pytest.mark.parametrize("url", [
    "https://elsewhere.invalid/api/v1/rest/datastore/F-D0047-089?format=JSON",
    "http://opendata.cwa.gov.tw/api/v1/rest/datastore/F-D0047-089?format=JSON",
    "https://opendata.cwa.gov.tw:8443/api/v1/rest/datastore/F-D0047-089?format=JSON",
    "https://opendata.cwa.gov.tw@elsewhere.invalid/api/v1/rest/datastore/F-D0047-089?format=JSON",
    "https://opendata.cwa.gov.tw.elsewhere.invalid/api/v1/rest/datastore/F-D0047-089?format=JSON",
    "https://opendata.cwa.gov.tw/api/v1/rest/other/F-D0047-089?format=JSON",
    "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-D0047-089?format=JSON\r\nX: 1",
    None,
])
def test_ac1_the_default_opener_refuses_any_other_url(conn, url):
    with pytest.raises(ValueError) as caught:
        cwa._https_get(url, {"Authorization": FAKE_KEY}, TIMEOUT_S)
    assert conn.made == []
    assert_no_key_and_no_url(caught.value)


def test_ac1_the_default_opener_closes_the_connection_when_the_request_fails(conn):
    conn.fail_at, conn.error = "request", ConnectionResetError("synthetic")
    assert client(None).fetch(DATASET) == CwaFailure("network")
    assert len(conn.made) == 1 and conn.made[0].closed is True


# --- AC(2): refused before sending -----------------------------------------------------------------

@pytest.mark.parametrize("dataset_id", [
    "", "f-d0047-089", "F-d0047-089", "F-D0047-89", "F-D0047-0891", "F-D00047-089", "FD0047-089", "F-D0047089",
    "FF-D0047-089", "F-D0047-089 ", " F-D0047-089", "F-D0047-089\n", "F-D0047-089/../x", "F-D0047-089?x=1",
    "F-D0047-089#x", "Ｆ-D0047-089", "F-D0047-08９", "F-D0047-08٩", "F_D0047_089",
])
def test_ac2_a_dataset_id_outside_the_grammar_is_refused_before_sending(dataset_id):
    opener = FakeOpener()
    with pytest.raises(ValueError) as caught:
        client(opener).fetch(dataset_id)
    assert opener.calls == []
    assert_no_key_and_no_url(caught.value)


@pytest.mark.parametrize("dataset_id", [None, 1, b"F-D0047-089", ("F-D0047-089",)])
def test_ac2_a_dataset_id_that_is_not_a_string_is_refused_before_sending(dataset_id):
    opener = FakeOpener()
    with pytest.raises(TypeError):
        client(opener).fetch(dataset_id)
    assert opener.calls == []


BAD_VALUES = [
    ("a,b", ValueError), (NANTOU + ",", ValueError), (",", ValueError), ("", ValueError),
    ("a\nb", ValueError), ("a\rb", ValueError), ("\t", ValueError), ("\x00", ValueError), ("\x7f", ValueError),
    ("\x85", ValueError), ("a​b", ValueError), ("‮", ValueError), ("﻿", ValueError),
    ("", ValueError), ("\ud800", ValueError),
]


@pytest.mark.parametrize("which", ["location_names", "element_names"])
@pytest.mark.parametrize("value, error", BAD_VALUES)
def test_ac2_a_query_value_with_a_comma_or_a_control_character_is_refused_before_sending(which, value, error):
    opener = FakeOpener()
    with pytest.raises(error) as caught:
        client(opener).fetch(DATASET, **{which: ("Wx", value)})
    assert opener.calls == []
    assert_no_key_and_no_url(caught.value)
    assert value not in str(caught.value) or value in ("", ",")


@pytest.mark.parametrize("which", ["location_names", "element_names"])
@pytest.mark.parametrize("value", [NANTOU, [NANTOU], (1,), (None,), ((NANTOU,),), {NANTOU}])
def test_ac2_query_values_that_are_not_a_tuple_of_strings_are_refused_before_sending(which, value):
    opener = FakeOpener()
    with pytest.raises(TypeError):
        client(opener).fetch(DATASET, **{which: value})
    assert opener.calls == []


def test_ac2_the_location_and_element_names_are_keyword_only():
    with pytest.raises(TypeError):
        client(FakeOpener()).fetch(DATASET, (NANTOU,))  # type: ignore[misc]


# --- AC(3): every failure reason, no retry ------------------------------------------------------------

FAILURE_CASES = {
    "401": (dict(status=401), "unauthorized"),
    "403": (dict(status=403), "unauthorized"),
    "404": (dict(status=404), "not_found"),
    "500": (dict(status=500), "http_error"),
    "400": (dict(status=400), "http_error"),
    "429": (dict(status=429), "http_error"),
    "502": (dict(status=502), "http_error"),
    "503": (dict(status=503), "http_error"),
    "201": (dict(status=201), "http_error"),
    "204": (dict(status=204, chunks=[]), "http_error"),
    "301": (dict(status=301), "redirected"),
    "302": (dict(status=302), "redirected"),
    "303": (dict(status=303), "redirected"),
    "307": (dict(status=307), "redirected"),
    "308": (dict(status=308), "redirected"),
    "timeout-open": (dict(error=TimeoutError("timed out")), "timeout"),
    "timeout-socket": (dict(error=socket.timeout("timed out")), "timeout"),
    "timeout-read": (dict(read_error=TimeoutError("timed out")), "timeout"),
    "refused": (dict(error=ConnectionRefusedError("refused")), "network"),
    "reset": (dict(error=ConnectionResetError("reset")), "network"),
    "dns": (dict(error=socket.gaierror("no such host")), "network"),
    "tls": (dict(error=ssl.SSLCertVerificationError("certificate verify failed")), "network"),
    "remote-closed": (dict(error=http.client.RemoteDisconnected("closed")), "network"),
    "incomplete-read": (dict(read_error=http.client.IncompleteRead(b"{")), "network"),
    "read-oserror": (dict(read_error=OSError("synthetic")), "network"),
    "other-error": (dict(error=RuntimeError("synthetic")), "network"),
    "too-large-one-chunk": (dict(chunks=[b" " * (MAX_RESPONSE_BYTES + 1)]), "too_large"),
    "too-large-chunks": (dict(chunks=[b" " * (MAX_RESPONSE_BYTES // 2), b" " * (MAX_RESPONSE_BYTES // 2), b"{}"]),
                         "too_large"),
    "empty": (dict(chunks=[]), "not_json"),
    "text": (dict(body=b"not json"), "not_json"),
    "html": (dict(body=b"<html><body>synthetic</body></html>"), "not_json"),
    "truncated": (dict(body=b'{"records": ['), "not_json"),
    "nan": (dict(body=b'{"a": NaN}'), "not_json"),
    "infinity": (dict(body=b'{"a": 1e999}'), "not_json"),
    "duplicate-key": (dict(body=b'{"a": 1, "a": 2}'), "not_json"),
    "bom": (dict(body=b'\xef\xbb\xbf{"a": 1}'), "not_json"),
    "not-utf8": (dict(body=b'{"a": "\xff"}'), "not_json"),
    "utf16": (dict(body='{"a": 1}'.encode("utf-16")), "not_json"),
}


@pytest.mark.parametrize("case", list(FAILURE_CASES))
def test_ac3_each_failure_reason_with_one_call_and_no_retry(case, capsys):
    script, reason = FAILURE_CASES[case]
    opener = FakeOpener(**script)
    result = client(opener).fetch(DATASET, location_names=(NANTOU,))
    assert result == CwaFailure(reason)
    assert type(result) is CwaFailure and [f.name for f in dataclasses.fields(result)] == ["reason"]
    assert len(opener.calls) == 1
    assert opener.closed == (0 if "error" in script else 1)
    assert_no_key_and_no_url(result)
    assert capsys.readouterr() == ("", "")


def test_ac3_the_failure_reasons_are_the_closed_list():
    assert FAILURE_REASONS == ("unauthorized", "not_found", "http_error", "timeout", "network", "too_large",
                               "not_json", "redirected")
    assert {reason for _, reason in FAILURE_CASES.values()} == set(FAILURE_REASONS)
    with pytest.raises(ValueError):
        CwaFailure("other")


def test_ac3_a_redirect_on_the_wire_to_another_host_is_not_followed(wire):
    wire["replies"].append(raw_reply(302, "Found", b"{}", "Location: https://elsewhere.invalid/x\r\n"))
    assert client(None).fetch(DATASET) == CwaFailure("redirected")
    assert len(wire["made"]) == 1 and len(wire["socks"]) == 1
    assert wire["made"][0].host == CWA_HOST


@pytest.mark.parametrize("status, reason", [(401, "unauthorized"), (403, "unauthorized"), (404, "not_found"),
                                            (500, "http_error")])
def test_ac3_error_statuses_on_the_wire(wire, status, reason):
    wire["replies"].append(raw_reply(status, "Synthetic", b'{"success": "false"}'))
    assert client(None).fetch(DATASET) == CwaFailure(reason)
    assert len(wire["made"]) == 1


def test_ac3_a_timeout_and_a_connection_error_through_the_default_opener(conn):
    conn.fail_at, conn.error = "getresponse", TimeoutError("timed out")
    assert client(None).fetch(DATASET) == CwaFailure("timeout")
    conn.fail_at, conn.error = "init", ConnectionRefusedError("refused")
    assert client(None).fetch(DATASET) == CwaFailure("network")
    conn.fail_at, conn.error = "read", TimeoutError("timed out")
    conn.answers = [(200, BODY)]
    assert client(None).fetch(DATASET) == CwaFailure("timeout")
    assert len(conn.made) == 3 and all(len(c.requests) <= 1 for c in conn.made)


def test_ac3_exactly_the_limit_is_accepted_and_one_byte_more_is_too_large():
    filler = MAX_RESPONSE_BYTES - len(b'{"a": ""}')
    body = b'{"a": "' + b"x" * filler + b'"}'
    assert len(body) == MAX_RESPONSE_BYTES == 20_000_000
    chunks = [body[i:i + (1 << 20)] for i in range(0, len(body), 1 << 20)]
    result = client(FakeOpener(chunks=chunks)).fetch(DATASET)
    assert isinstance(result, CwaResponse) and len(result.raw) == MAX_RESPONSE_BYTES
    assert client(FakeOpener(chunks=chunks + [b" "])).fetch(DATASET) == CwaFailure("too_large")


def test_ac3_the_read_stops_at_the_limit():
    opener = FakeOpener(chunks=[b" " * (MAX_RESPONSE_BYTES + 1)] + [b" "] * 1000)
    assert client(opener).fetch(DATASET) == CwaFailure("too_large")
    assert len(opener.reads) == 1


class OddReply:
    def __init__(self, status, read_value=b""):
        self.status, self._value, self.closed = status, read_value, 0

    def read(self, amount):
        return self._value

    def close(self):
        self.closed += 1


@pytest.mark.parametrize("reply", [object(), OddReply(None), OddReply("200"), OddReply(True), OddReply(200.0),
                                   OddReply(200, "{}"), OddReply(200, None)])
def test_ac3_a_reply_that_cannot_be_read_is_network(reply):
    opener = FakeOpener(reply=reply)
    assert client(opener).fetch(DATASET) == CwaFailure("network")
    assert len(opener.calls) == 1


def test_ac3_h4_a_non_200_reply_with_a_json_body_is_still_a_failure_and_gives_no_data():
    for status in (201, 203, 206, 401, 404, 500, 302):
        result = client(FakeOpener(status=status, body=BODY)).fetch(DATASET)
        assert isinstance(result, CwaFailure) and not hasattr(result, "raw")


# --- AC(4): no key or URL in messages, failures or repr --------------------------------------------------

def test_ac4_repr_and_str_of_the_client_hide_the_key():
    c = client(FakeOpener())
    assert repr(c) == str(c) == "CwaClient(api_key=<hidden>)"
    assert FAKE_KEY not in format(c)
    with pytest.raises(TypeError) as caught:
        vars(c)
    assert FAKE_KEY not in str(caught.value)


@pytest.mark.parametrize("action", [pickle.dumps, copy.copy, copy.deepcopy])
def test_ac4_the_client_cannot_be_pickled_or_copied(action):
    with pytest.raises(TypeError) as caught:
        action(client(FakeOpener()))
    assert_no_key_and_no_url(caught.value)


def test_ac4_an_opener_error_that_holds_the_key_and_the_url_is_dropped():
    leaky = OSError(f"failed {ENDPOINT}{DATASET}?format=JSON with Authorization: {FAKE_KEY}")
    for opener in (FakeOpener(error=leaky), FakeOpener(read_error=leaky), FakeOpener(error=ValueError(FAKE_KEY))):
        result = client(opener).fetch(DATASET)
        assert result == CwaFailure("network")
        assert_no_key_and_no_url(result)


@pytest.mark.parametrize("key", ["", "with space", "line\nbreak", "tab\tkey", "\x00", "鍵", "x" * 513,
                                 FAKE_KEY + "\r\nX-Injected: 1"])
def test_ac4_a_key_that_could_break_a_header_is_refused_and_not_echoed(key):
    with pytest.raises(ValueError) as caught:
        CwaClient(key, opener=FakeOpener())
    for text in texts_of(caught.value):
        assert (key not in text) if key else True
        assert FAKE_KEY not in text


@pytest.mark.parametrize("key", [None, b"CWA-SYNTH", 12345])
def test_ac4_a_key_that_is_not_a_string_is_refused(key):
    with pytest.raises(TypeError):
        CwaClient(key, opener=FakeOpener())


def test_ac4_every_failure_and_every_refusal_shows_neither_the_key_nor_the_url(capsys):
    seen = []
    for script, _ in FAILURE_CASES.values():
        seen.append(client(FakeOpener(**script)).fetch(DATASET, location_names=(NANTOU,), element_names=("Wx",)))
    for bad in ("x", "F-D0047-089?x"):
        with pytest.raises(ValueError) as caught:
            client(FakeOpener()).fetch(bad)
        seen.append(caught.value)
    with pytest.raises(ValueError) as caught:
        client(FakeOpener()).fetch(DATASET, location_names=("a,b",))
    seen.append(caught.value)
    with pytest.raises(TypeError) as caught:
        CwaClient(FAKE_KEY, opener="not callable")
    seen.append(caught.value)
    for value in seen:
        assert_no_key_and_no_url(value)
    for reason in FAILURE_REASONS:
        assert_no_key_and_no_url(CwaFailure(reason))
    assert capsys.readouterr() == ("", "")


def test_ac4_the_response_repr_holds_no_raw_body_or_key():
    body = b'{"echo": "' + FAKE_KEY.encode("ascii") + b'"}'  # even a body that held the key
    result = client(FakeOpener(body=body)).fetch(DATASET)
    assert isinstance(result, CwaResponse)
    assert FAKE_KEY not in repr(result) and "echo" not in repr(result)


# --- AC(5): no environment variable, no .env, no file; no endpoint parameter ----------------------------------

ALLOWED_IMPORTS = {"__future__", "http.client", "re", "ssl", "unicodedata", "collections.abc", "dataclasses",
                   "datetime", "urllib.parse", "moto_copilot.contracts.freeze_manifest"}
FORBIDDEN_NAMES = {"os", "environ", "getenv", "getenvb", "putenv", "unsetenv", "sys", "io", "open", "pathlib",
                   "Path", "dotenv", "load_dotenv", "dotenv_values", "logging", "print", "write", "write_text",
                   "write_bytes", "read_text", "read_bytes", "tempfile", "shutil", "set_tunnel", "urlopen",
                   "urllib", "set_debuglevel", "CERT_NONE", "_create_unverified_context", "create_default_context",
                   "exec", "eval", "__import__", "importlib", "globals", "locals", "vars", "breakpoint", "input"}
EXPECTED_CALLS = {
    "'&'.join", "','.join", "CwaFailure", "CwaResponse", "DATASET_ID.fullmatch", "TypeError", "ValueError",
    "_HttpsReply", "_KEY.fullmatch", "_URL.fullmatch", "_check_dataset_id", "_check_names", "_now", "_request_url",
    "_result", "_tls_context", "any", "b''.join", "bytes", "callable", "chunks.append", "close", "connection.close",
    "connection.getresponse", "connection.request", "context.load_default_certs", "dataclass", "datetime.now", "dict",
    "field", "getattr", "http.client.HTTPSConnection", "isinstance", "len", "match.group", "parse_strict_json",
    "query.append", "quote", "re.compile", "reply.read", "rule_b_sha256", "self._connection.close", "self._opener",
    "self._response.read", "ssl.SSLContext", "timedelta", "timezone", "unicodedata.category",
    "unicodedata.category(char).startswith",
}
FORBIDDEN_BUILTIN_CALLS = {"compile", "open", "print", "exec", "eval", "input"}


def module_tree():
    return ast.parse(Path(cwa.__file__).read_text(encoding="utf-8"))


def docstring_nodes(tree) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                ids.add(id(first.value))
    return ids


def test_ac5_ast_the_module_imports_only_the_allowed_modules():
    imported = set()
    for node in ast.walk(module_tree()):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module)
    assert imported == ALLOWED_IMPORTS


def test_ac5_ast_no_environment_file_log_or_print_access():
    tree = module_tree()
    docstrings = docstring_nodes(tree)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            for text in (".env", "environ", "CWA_API_KEY", "API_KEY", "dotenv"):
                assert text not in node.value
    assert names & FORBIDDEN_NAMES == set()
    called = {node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert called & FORBIDDEN_BUILTIN_CALLS == set()
    # every call in the module, as written: nothing reads the environment, a file or a log
    assert {ast.unparse(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)} == EXPECTED_CALLS
    # the only `request` attribute call is the connection's GET; checked as text, not as a name:
    source = Path(cwa.__file__).read_text(encoding="utf-8")
    assert source.count("connection.request(") == 1
    assert "check_hostname = True" in source and "check_hostname = False" not in source


def test_ac5_there_is_no_endpoint_parameter():
    assert list(inspect.signature(CwaClient).parameters) == ["api_key", "opener"]
    assert inspect.signature(CwaClient).parameters["opener"].kind is inspect.Parameter.KEYWORD_ONLY
    fetch = inspect.signature(CwaClient.fetch).parameters
    assert list(fetch) == ["self", "dataset_id", "location_names", "element_names"]
    assert fetch["location_names"].default == () and fetch["element_names"].default == ()
    assert fetch["location_names"].kind is fetch["element_names"].kind is inspect.Parameter.KEYWORD_ONLY
    assert list(inspect.signature(cwa._https_get).parameters) == ["url", "headers", "timeout"]


class Touched(Exception):
    pass


@contextlib.contextmanager
def spying():
    """While active, every way to read the environment or open, write or list a file records itself
    and fails. Applied only around the calls under test, so pytest's own file access is not hit."""
    touched = []

    class SpyEnviron(dict):
        def __getitem__(self, key):
            touched.append(("environ[]", key))
            raise Touched("environ")

        def get(self, key, default=None):
            touched.append(("environ.get", key))
            raise Touched("environ")

        def __contains__(self, key):
            touched.append(("in environ", key))
            raise Touched("environ")

        def __iter__(self):
            touched.append(("iter environ", None))
            raise Touched("environ")

        def copy(self):
            touched.append(("environ.copy", None))
            raise Touched("environ")

    def spy(name):
        def call(*args, **kwargs):
            touched.append((name, None))
            raise Touched(name)
        return call

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(os, "environ", SpyEnviron())
        for name in ("getenv", "getenvb", "putenv", "unsetenv", "open", "listdir", "scandir", "mkdir", "makedirs",
                     "remove", "unlink", "rename", "replace", "stat"):
            if hasattr(os, name):
                patch.setattr(os, name, spy(f"os.{name}"))
        patch.setattr(builtins, "open", spy("open"))
        patch.setattr(io, "open", spy("io.open"))
        for name in ("open", "read_text", "read_bytes", "write_text", "write_bytes", "exists", "is_file", "touch",
                     "mkdir", "iterdir"):
            patch.setattr(pathlib.Path, name, spy(f"Path.{name}"))
        yield touched


def test_ac5_runtime_no_environment_and_no_file_access(wire, capsys):
    scripts = [script for script, _ in FAILURE_CASES.values() if "chunks" not in script or script["chunks"] == []]
    openers = [FakeOpener(**script) for script in scripts]
    wire["replies"].append(raw_reply(200, "OK"))
    refused = []
    with spying() as touched:
        results = [client(FakeOpener()).fetch(DATASET, location_names=(NANTOU,), element_names=("Wx",))]
        results += [client(opener).fetch(DATASET) for opener in openers]
        for action in (lambda: client(FakeOpener()).fetch("bad"), lambda: CwaClient("bad key", opener=FakeOpener())):
            try:
                action()
            except ValueError as error:
                refused.append(error)
        # the default opener too, through the real http.client on an in-memory socket
        results.append(client(None).fetch(DATASET))
    assert touched == []
    assert len(refused) == 2
    assert isinstance(results[0], CwaResponse) and isinstance(results[-1], CwaResponse)
    assert [type(r) for r in results[1:-1]] == [CwaFailure] * len(openers)
    assert capsys.readouterr() == ("", "")


def test_ac5_the_spies_detect_access():
    with spying() as touched:
        for action in (lambda: os.environ.get("CWA_API_KEY"), lambda: os.getenv("X"), lambda: open("x"),
                       lambda: Path("x").read_bytes(), lambda: Path("x").write_text("x")):
            try:
                action()
            except Touched:
                pass
    assert [name for name, _ in touched] == ["environ.get", "os.getenv", "open", "Path.read_bytes",
                                             "Path.write_text"]


def test_ac5_environment_variables_change_neither_the_key_nor_the_host_nor_add_a_proxy(tmp_path):
    code = (
        "import http.client, json, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "seen = []\n"
        "class Reply:\n"
        "    status = 200\n"
        "    def __init__(self):\n"
        "        self.parts = [b'{}']\n"
        "    def read(self, amount=None):\n"
        "        return self.parts.pop() if self.parts else b''\n"
        "class Fake:\n"
        "    def __init__(self, host, port=None, timeout=None, context=None, **kw):\n"
        "        self.entry = {'host': host, 'port': port, 'tunnel': None, 'kw': sorted(kw)}\n"
        "        seen.append(self.entry)\n"
        "    def set_tunnel(self, *a, **k):\n"
        "        self.entry['tunnel'] = [list(a), k]\n"
        "    def request(self, method, url, body=None, headers=None, **kw):\n"
        "        self.entry.update(method=method, path=url, headers=dict(headers or {}))\n"
        "    def getresponse(self):\n"
        "        return Reply()\n"
        "    def close(self):\n"
        "        pass\n"
        "http.client.HTTPSConnection = Fake\n"
        "from moto_copilot.sources.cwa import CwaClient\n"
        "result = CwaClient(sys.argv[2]).fetch('F-D0047-089')\n"
        "print(json.dumps({'result': type(result).__name__, 'seen': seen}))\n"
    )
    env = {key: value for key, value in os.environ.items() if key.upper() in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[name] = "http://proxy.invalid:3128"
    for name in ("CWA_ENDPOINT", "CWA_URL", "CWA_HOST", "CWA_BASE_URL"):
        env[name] = "https://redirected.invalid"
    env["CWA_API_KEY"] = "CWA-OTHER-VALUE-FROM-THE-ENVIRONMENT"
    done = subprocess.run([sys.executable, "-I", "-c", code, str(SRC_DIR), FAKE_KEY], capture_output=True,
                          text=True, encoding="utf-8", env=env, timeout=120, cwd=tmp_path)
    assert done.returncode == 0, done.stderr
    report = json.loads(done.stdout)
    assert report == {"result": "CwaResponse", "seen": [{
        "host": CWA_HOST, "port": None, "tunnel": None, "kw": [], "method": "GET",
        "path": "/api/v1/rest/datastore/F-D0047-089?format=JSON", "headers": {"Authorization": FAKE_KEY}}]}
    assert list(tmp_path.iterdir()) == []


def test_ac5_the_module_has_no_switch_for_tls_redirects_or_proxies():
    tree = module_tree()
    docstrings = docstring_nodes(tree)
    for node in ast.walk(tree):
        for child_body in ("body",):
            body = getattr(node, child_body, None)
            if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and id(body[0].value) in docstrings:
                body[0] = ast.Pass()
    code = ast.unparse(tree)  # the code without its docstrings
    for text in ("CERT_NONE", "check_hostname = False", "_create_unverified_context", "set_tunnel", "urlopen",
                 "urllib.request", "follow_redirects", "allow_redirects", "getheader", "Location", "retry", "retries",
                 "set_debuglevel", "proxy", "verify_mode = ssl.CERT_O"):
        assert text not in code, text
    assert "verify_mode = ssl.CERT_REQUIRED" in code and "check_hostname = True" in code


# --- AC(6): the response ----------------------------------------------------------------------------

def test_ac6_sha256_is_the_rule_b_hash_of_the_raw_bytes_and_fetched_at_is_plus_eight():
    parts = [b'{"a":\r\n', b' "\xe5\x8d\x97"', b", \"b\": [1,\r\n2]}"]
    raw = b"".join(parts)
    before = datetime.now().astimezone()
    result = client(FakeOpener(chunks=parts)).fetch(DATASET, location_names=(NANTOU,))
    after = datetime.now().astimezone()
    assert isinstance(result, CwaResponse)
    assert result.raw == raw and type(result.raw) is bytes
    assert result.sha256 == hashlib.sha256(raw).hexdigest() == rule_b_sha256(raw)
    assert result.sha256 != rule_t_sha256(raw)  # rule B: the raw bytes, CR LF kept
    assert result.dataset_id == DATASET
    assert result.fetched_at.utcoffset() == timedelta(hours=8)
    assert result.fetched_at.isoformat().endswith("+08:00")
    assert before <= result.fetched_at <= after


def test_ac6_fetched_at_comes_from_the_clock_after_the_reply_is_read(monkeypatch):
    order = []

    class Reply:
        status = 200

        def __init__(self):
            self.parts = [b"{}"]

        def read(self, amount):
            order.append("read")
            return self.parts.pop() if self.parts else b""

    def clock():
        order.append("clock")
        return datetime(2026, 1, 2, 3, 4, 5, tzinfo=cwa.TAIPEI)

    monkeypatch.setattr(cwa, "_now", clock)
    result = client(FakeOpener(reply=Reply())).fetch(DATASET)
    assert result.fetched_at == datetime(2026, 1, 2, 3, 4, 5, tzinfo=cwa.TAIPEI)
    assert order == ["read", "read", "clock"]


def test_ac6_a_chunked_reply_on_the_wire_is_read_whole(wire):
    parts = [b'{"records": ', b'{"x": "' + b"y" * 100_000 + b'"}', b"}"]
    wire["replies"].append(chunked_reply(parts))
    result = client(None).fetch(DATASET)
    assert isinstance(result, CwaResponse) and result.raw == b"".join(parts)
    assert result.sha256 == hashlib.sha256(b"".join(parts)).hexdigest()


def test_ac6_the_response_and_the_failure_are_frozen():
    result = client(FakeOpener()).fetch(DATASET)
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.raw = b"{}"
    with pytest.raises(dataclasses.FrozenInstanceError):
        CwaFailure("network").reason = "timeout"
    assert [f.name for f in dataclasses.fields(CwaResponse)] == ["raw", "fetched_at", "dataset_id", "sha256"]


def test_no_network_guard_is_in_effect():
    with pytest.raises(AssertionError):
        socket.create_connection(("opendata.cwa.gov.tw", 443))
