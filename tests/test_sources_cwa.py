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
    ((NANTOU,), (), f"format=JSON&LocationName={NANTOU_Q}"),
    ((), ("Wx",), "format=JSON&ElementName=Wx"),
    ((NANTOU, "埔里鎮"), ("Wx", "PoP12h", "T"),
     f"format=JSON&LocationName={NANTOU_Q},%E5%9F%94%E9%87%8C%E9%8E%AE&ElementName=Wx,PoP12h,T"),
    (("A B",), ("x/y&z=1",), "format=JSON&LocationName=A%20B&ElementName=x%2Fy%26z%3D1"),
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
        expected.append(("LocationName", ",".join(locations)))
    if elements:
        expected.append(("ElementName", ",".join(elements)))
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
    assert request_line == (f"GET /api/v1/rest/datastore/F-D0047-089?format=JSON&LocationName={NANTOU_Q}"
                            "&ElementName=Wx,PoP12h HTTP/1.1")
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
# SPEC-SRC v2 SRC-7 (Issue #60): the calls its query checks add; the set above is kept as it was.
EXPECTED_CALLS |= {"_DATE.fullmatch", "_TIME.fullmatch", "_check_count", "_check_dates", "_check_time",
                   "date.fromisoformat", "datetime.fromisoformat", "str", "type"}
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
    assert list(fetch) == ["self", "dataset_id", "location_names", "element_names",
                           *SRC7_PARAMETERS]  # SPEC-SRC v2 SRC-7: the closed set of further parameters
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
    # SRC-8 (CL-SRC-17): the query name `LocationName` holds "Location"; only its two literals (in
    # QUERY_NAMES and in the URL) are taken out, so "Location" stays refused everywhere else.
    assert code.count("LocationName") == 2
    code = code.replace("'LocationName='", "").replace("'LocationName'", "")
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


# === SPEC-SRC v2 SRC-7 (Issue #60): the closed set of further query parameters (§12.3) ============
#
# AC(1) each new parameter's URL form, refusal before sending, the key still only in the header;
# AC(2) the names are closed; AC(5) no network (the autouse guard and stand-ins, as above). The
# times and dates are synthetic (2031 and 2032); no request is sent and no CWA value is used.

SRC7_PARAMETERS = ("time_from", "time_to", "dates", "county_names", "limit", "offset")
SRC7_DEFAULTS = {"time_from": None, "time_to": None, "dates": (), "county_names": (), "limit": None, "offset": None}
QUERY_NAMES = ("LocationName", "ElementName", "timeFrom", "timeTo", "Date", "CountyName", "limit", "offset")
T0, T1 = "2031-01-01T00:00:00", "2031-01-02T18:30:59"
DAYS = ("2031-01-01", "2031-01-02")
TAICHUNG = "臺中市"  # a public county name
TAICHUNG_Q = "%E8%87%BA%E4%B8%AD%E5%B8%82"
ALL_SRC7 = {"time_from": T0, "time_to": T1, "dates": DAYS, "county_names": (NANTOU, TAICHUNG), "limit": 500,
            "offset": 1000}
ALL_SRC7_QUERY = (f"format=JSON&timeFrom={T0}&timeTo={T1}&Date=2031-01-01,2031-01-02"
                  f"&CountyName={NANTOU_Q},{TAICHUNG_Q}&limit=500&offset=1000")


class StrSub(str):
    """A str subclass whose text form differs from its content (refused: exactly str is required)."""

    def __str__(self):
        return "x&key=injected"

    def __radd__(self, other):
        return other + "x&key=injected"


class IntSub(int):
    def __str__(self):
        return "1&key=injected"


def all_dates(start: datetime, count: int) -> tuple[str, ...]:
    return tuple((start + timedelta(days=n)).date().isoformat() for n in range(count))


def assert_refused_cleanly(error: BaseException, value=None):
    """Fixed text: no key, no URL, no repeated value, no chained exception that could show one."""
    assert_no_key_and_no_url(error)
    assert error.__cause__ is None
    assert error.__context__ is None or error.__suppress_context__ is True
    if isinstance(value, str) and len(value) > 3:
        for text in texts_of(error):
            assert value not in text


@pytest.mark.parametrize("kwargs, query", [
    ({"time_from": T0}, f"format=JSON&timeFrom={T0}"),
    ({"time_to": T1}, f"format=JSON&timeTo={T1}"),
    ({"time_from": T0, "time_to": T0}, f"format=JSON&timeFrom={T0}&timeTo={T0}"),
    ({"dates": ("2031-01-01",)}, "format=JSON&Date=2031-01-01"),
    ({"dates": DAYS}, "format=JSON&Date=2031-01-01,2031-01-02"),
    ({"dates": ("2032-02-29",)}, "format=JSON&Date=2032-02-29"),
    ({"county_names": (NANTOU,)}, f"format=JSON&CountyName={NANTOU_Q}"),
    ({"county_names": (NANTOU, TAICHUNG)}, f"format=JSON&CountyName={NANTOU_Q},{TAICHUNG_Q}"),
    ({"county_names": ("A B", "x/y&z=1")}, "format=JSON&CountyName=A%20B,x%2Fy%26z%3D1"),
    ({"limit": 1}, "format=JSON&limit=1"),
    ({"limit": 10_000}, "format=JSON&limit=10000"),
    ({"offset": 0}, "format=JSON&offset=0"),
    ({"offset": 123_456_789}, "format=JSON&offset=123456789"),
    (ALL_SRC7, ALL_SRC7_QUERY),
    ({"location_names": (NANTOU,), "element_names": ("Wx",), **ALL_SRC7},
     ALL_SRC7_QUERY.replace("format=JSON", f"format=JSON&LocationName={NANTOU_Q}&ElementName=Wx")),
])
def test_src7_ac1_each_new_parameter_has_its_url_form(kwargs, query):
    opener = FakeOpener()
    assert isinstance(client(opener).fetch(DATASET, **kwargs), CwaResponse)
    assert len(opener.calls) == 1
    url, headers, _ = opener.calls[0]
    assert url == ENDPOINT + DATASET + "?" + query
    assert url == cwa._request_url(DATASET, **kwargs)
    parts = urlsplit(url)
    assert (parts.scheme, parts.netloc, parts.path, parts.fragment) == (
        "https", CWA_HOST, "/api/v1/rest/datastore/F-D0047-089", "")
    pairs = parse_qsl(parts.query, keep_blank_values=True, strict_parsing=True)
    names = [name for name, _ in pairs]
    assert names[0] == "format" and names[1:] == [n for n in QUERY_NAMES if n in names]  # the fixed order
    decoded = dict(pairs)
    expected = {"timeFrom": kwargs.get("time_from"), "timeTo": kwargs.get("time_to"),
                "Date": ",".join(kwargs.get("dates", ())) or None,
                "CountyName": ",".join(kwargs.get("county_names", ())) or None,
                "limit": None if kwargs.get("limit") is None else str(kwargs["limit"]),
                "offset": None if kwargs.get("offset") is None else str(kwargs["offset"])}
    assert {name: decoded.get(name) for name in expected} == expected
    assert headers == {"Authorization": FAKE_KEY} and FAKE_KEY not in url and FAKE_KEY not in unquote(url)


def test_src7_ac1_the_defaults_leave_the_names_out():
    opener = FakeOpener()
    client(opener).fetch(DATASET, **SRC7_DEFAULTS)
    assert opener.calls[0][0] == ENDPOINT + DATASET + "?format=JSON"
    assert cwa._request_url(DATASET, **SRC7_DEFAULTS) == cwa._request_url(DATASET)


def test_src7_ac1_on_the_wire_the_key_is_still_only_in_the_authorization_line(wire, capsys):
    wire["replies"].append(raw_reply(200, "OK"))
    result = client(None).fetch(DATASET, location_names=(NANTOU,), **ALL_SRC7)
    assert isinstance(result, CwaResponse)
    assert len(wire["made"]) == 1 and (wire["made"][0].host, wire["made"][0].port) == (CWA_HOST, 443)
    request_line, headers, body = parse_sent(wire["socks"][0].sent)
    query = ALL_SRC7_QUERY.replace("format=JSON", f"format=JSON&LocationName={NANTOU_Q}")
    assert request_line == f"GET /api/v1/rest/datastore/F-D0047-089?{query} HTTP/1.1"
    assert headers == {"Host": CWA_HOST, "Accept-Encoding": "identity", "Authorization": FAKE_KEY}
    assert body == b"" and wire["socks"][0].sent.count(FAKE_KEY.encode("ascii")) == 1
    assert capsys.readouterr() == ("", "")


def test_src7_ac1_the_default_opener_accepts_the_new_query_and_nothing_else(conn):
    conn.answers = [(200, BODY)]
    assert isinstance(client(None).fetch(DATASET, **ALL_SRC7), CwaResponse)
    assert conn.made[0].requests == [("GET", f"/api/v1/rest/datastore/F-D0047-089?{ALL_SRC7_QUERY}", None,
                                      {"Authorization": FAKE_KEY}, {})]
    assert conn.made[0].host == CWA_HOST and conn.made[0].tunnel is None and conn.made[0].closed is True


BAD_TIMES = [
    "", "2031-01-01", "2031-01-01T00:00", "2031-01-01 00:00:00", "2031-01-01t00:00:00", "2031-01-01T00:00:00Z",
    "2031-01-01T00:00:00+08:00", "2031-01-01T00:00:00.000", "2031-1-01T00:00:00", "20310101T000000",
    "2031-02-29T00:00:00", "2031-04-31T00:00:00", "2031-13-01T00:00:00", "2031-00-10T00:00:00",
    "2031-01-01T24:00:00", "2031-01-01T23:60:00", "2031-01-01T23:59:60", "0000-01-01T00:00:00",
    "２031-01-01T00:00:00", "2031-01-01T00:00:0٩", "2031-01-01T00:00:00\n", " 2031-01-01T00:00:00",
    "2031-01-01T00:00:00 ", "2031-01-01T00:00:00&limit=1", "2031-01-01T00:00:00,2031-01-02T00:00:00",
    "2031-01-01T00:00:00#x", "2031-01-01T00%3A00%3A00",
]


@pytest.mark.parametrize("which", ["time_from", "time_to"])
@pytest.mark.parametrize("value", BAD_TIMES)
def test_src7_ac1_a_time_outside_its_form_is_refused_before_sending(which, value):
    opener = FakeOpener()
    with pytest.raises(ValueError) as caught:
        client(opener).fetch(DATASET, **{which: value})
    assert opener.calls == []
    assert_refused_cleanly(caught.value, value)


@pytest.mark.parametrize("which", ["time_from", "time_to"])
@pytest.mark.parametrize("value", [datetime(2031, 1, 1), 20310101, b"2031-01-01T00:00:00", (T0,), StrSub(T0)])
def test_src7_ac1_a_time_that_is_not_exactly_a_string_is_refused_before_sending(which, value):
    opener = FakeOpener()
    with pytest.raises(TypeError) as caught:
        client(opener).fetch(DATASET, **{which: value})
    assert opener.calls == []
    assert_refused_cleanly(caught.value)


def test_src7_ac1_time_from_later_than_time_to_is_refused_and_equal_is_accepted():
    opener = FakeOpener()
    with pytest.raises(ValueError) as caught:
        client(opener).fetch(DATASET, time_from="2031-01-02T00:00:00", time_to="2031-01-01T23:59:59")
    assert opener.calls == []
    assert_refused_cleanly(caught.value)
    assert isinstance(client(opener).fetch(DATASET, time_from=T1, time_to=T1), CwaResponse)
    assert len(opener.calls) == 1


BAD_DATES = [
    ("",), ("2031-1-01",), ("2031-01-1",), ("20310101",), ("2031/01/01",), ("2031-01-01T00:00:00",),
    ("2031-02-29",), ("2031-02-30",), ("2031-13-01",), ("2031-00-01",), ("0000-01-01",), ("２031-01-01",),
    ("2031-01-01 ",), ("2031-01-01\n",), ("2031-01-01,2031-01-02",), ("2031-01-01&limit=1",),
    DAYS + ("2031-02-30",), all_dates(datetime(2031, 1, 1), 63),
]


@pytest.mark.parametrize("value", BAD_DATES, ids=[f"bad{n}" for n in range(len(BAD_DATES))])
def test_src7_ac1_dates_outside_their_form_or_over_62_are_refused_before_sending(value):
    opener = FakeOpener()
    with pytest.raises(ValueError) as caught:
        client(opener).fetch(DATASET, dates=value)
    assert opener.calls == []
    assert_refused_cleanly(caught.value, value[-1] if value else None)


@pytest.mark.parametrize("value", ["2031-01-01", ["2031-01-01"], (datetime(2031, 1, 1).date(),), (None,),
                                   (StrSub("2031-01-01"),), {"2031-01-01"}, None])
def test_src7_ac1_dates_that_are_not_a_tuple_of_exact_strings_are_refused_before_sending(value):
    opener = FakeOpener()
    with pytest.raises(TypeError) as caught:
        client(opener).fetch(DATASET, dates=value)
    assert opener.calls == []
    assert_refused_cleanly(caught.value)


def test_src7_ac1_sixty_two_dates_are_accepted():
    days = all_dates(datetime(2031, 12, 1), 62)  # synthetic: 2031-12-01 to 2032-01-31
    assert days[0] == "2031-12-01" and days[-1] == "2032-01-31" and len(set(days)) == 62
    opener = FakeOpener()
    assert isinstance(client(opener).fetch(SUN_DATASET, dates=days), CwaResponse)
    assert opener.calls[0][0] == ENDPOINT + SUN_DATASET + "?format=JSON&Date=" + ",".join(days)


SUN_DATASET = "A-B0062-001"


@pytest.mark.parametrize("value, error", BAD_VALUES)
def test_src7_ac1_a_county_name_with_a_comma_or_a_control_character_is_refused_before_sending(value, error):
    opener = FakeOpener()
    with pytest.raises(error) as caught:
        client(opener).fetch(DATASET, county_names=(NANTOU, value))
    assert opener.calls == []
    assert_refused_cleanly(caught.value)
    assert value not in str(caught.value) or value in ("", ",")


@pytest.mark.parametrize("value", [NANTOU, [NANTOU], (1,), (None,), ((NANTOU,),), {NANTOU}, None])
def test_src7_ac1_county_names_that_are_not_a_tuple_of_strings_are_refused_before_sending(value):
    opener = FakeOpener()
    with pytest.raises(TypeError):
        client(opener).fetch(DATASET, county_names=value)
    assert opener.calls == []


@pytest.mark.parametrize("which, value, error", [
    ("limit", 0, ValueError), ("limit", -1, ValueError), ("limit", 10_001, ValueError), ("limit", 10**6, ValueError),
    ("limit", True, TypeError), ("limit", False, TypeError), ("limit", 1.0, TypeError), ("limit", "1", TypeError),
    ("limit", IntSub(5), TypeError), ("limit", (1,), TypeError),
    ("offset", -1, ValueError), ("offset", -(10**6), ValueError), ("offset", True, TypeError),
    ("offset", False, TypeError), ("offset", 0.0, TypeError), ("offset", "0", TypeError), ("offset", IntSub(0), TypeError),
])
def test_src7_ac1_limit_and_offset_outside_their_range_or_type_are_refused_before_sending(which, value, error):
    opener = FakeOpener()
    with pytest.raises(error) as caught:
        client(opener).fetch(DATASET, **{which: value})
    assert opener.calls == []
    assert_refused_cleanly(caught.value)


def test_src7_ac1_a_bad_value_among_good_ones_sends_nothing():
    for bad in ({"limit": 0}, {"dates": ("2031-02-30",)}, {"time_to": "2030-12-31T23:59:59"},
                {"county_names": ("a,b",)}, {"offset": -1}):
        opener = FakeOpener()
        with pytest.raises((TypeError, ValueError)) as caught:
            client(opener).fetch(DATASET, location_names=(NANTOU,), **{**ALL_SRC7, **bad})
        assert opener.calls == [], bad
        assert_refused_cleanly(caught.value)


def test_src7_ac2_fetch_takes_exactly_the_closed_set_of_keyword_parameters():
    fetch = inspect.signature(CwaClient.fetch).parameters
    assert list(fetch) == ["self", "dataset_id", "location_names", "element_names", *SRC7_PARAMETERS]
    for name, default in SRC7_DEFAULTS.items():
        assert fetch[name].kind is inspect.Parameter.KEYWORD_ONLY and fetch[name].default == default, name
    assert not any(p.kind in (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.VAR_POSITIONAL) for p in fetch.values())
    url = inspect.signature(cwa._request_url).parameters
    assert list(url) == ["dataset_id", "location_names", "element_names", *SRC7_PARAMETERS]
    assert not any(p.kind in (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.VAR_POSITIONAL) for p in url.values())
    assert cwa.QUERY_NAMES == QUERY_NAMES and cwa.MAX_DATES == 62 and cwa.MAX_LIMIT == 10_000


@pytest.mark.parametrize("name", ["foo", "timeFrom", "timeTo", "Date", "date", "CountyName", "countyName",
                                  "locationName", "format", "key", "Authorization", "endpoint", "url", "host",
                                  "query", "params", "extra", "headers", "elementName", "Limit", "page"])
def test_src7_ac2_any_other_keyword_is_refused_before_sending(name):
    opener = FakeOpener()
    with pytest.raises(TypeError):
        client(opener).fetch(DATASET, **{name: "x"})
    with pytest.raises(TypeError):
        cwa._request_url(DATASET, **{name: "x"})
    assert opener.calls == []


def test_src7_ac2_the_new_parameters_cannot_be_given_by_position():
    with pytest.raises(TypeError):
        client(FakeOpener()).fetch(DATASET, (), (), T0)  # type: ignore[misc]
    with pytest.raises(TypeError):
        cwa._request_url(DATASET, (), (), T0)  # type: ignore[misc]


def test_src7_ac2_every_combination_writes_only_the_closed_names_in_order():
    """All 64 combinations of the six new parameters: the query names are `format` and then a
    sub-sequence of QUERY_NAMES; each given parameter appears exactly once, the others never."""
    names_of = {"time_from": "timeFrom", "time_to": "timeTo", "dates": "Date", "county_names": "CountyName",
                "limit": "limit", "offset": "offset"}
    for mask in range(64):
        chosen = {p: ALL_SRC7[p] for bit, p in enumerate(SRC7_PARAMETERS) if mask >> bit & 1}
        opener = FakeOpener()
        client(opener).fetch(DATASET, **chosen)
        names = [name for name, _ in parse_qsl(urlsplit(opener.calls[0][0]).query, keep_blank_values=True)]
        assert names == ["format"] + [n for n in QUERY_NAMES if n in {names_of[p] for p in chosen}], chosen
        assert opener.calls[0][1] == {"Authorization": FAKE_KEY}


def test_src7_ac5_runtime_no_environment_and_no_file_access_with_the_new_parameters(wire, capsys):
    wire["replies"].append(raw_reply(200, "OK"))
    refused = []
    with spying() as touched:
        results = [client(FakeOpener()).fetch(DATASET, location_names=(NANTOU,), **ALL_SRC7),
                   client(None).fetch(DATASET, **ALL_SRC7)]
        for bad in ({"dates": ("2031-02-30",)}, {"time_from": "2031-02-30T00:00:00"}, {"limit": 0}):
            try:
                client(FakeOpener()).fetch(DATASET, **bad)
            except ValueError as error:
                refused.append(error)
    assert touched == []
    assert [type(r) for r in results] == [CwaResponse, CwaResponse] and len(refused) == 3
    assert capsys.readouterr() == ("", "")


# === SPEC-SRC v2 SRC-8 (Issue #69): the query names and A-B0062-001 (CL-SRC-17, CL-SRC-18) ========
#
# AC(1) `location_names` and `element_names` are written as `LocationName=` and `ElementName=`, never
# as the lowercase names; the values' encoding and checks are as before; the key is still only in
# the header. AC(2) `A-B0062-001` with `time_from` or `time_to` is refused before sending, `dates`
# is accepted; the forecast datasets keep `time_from`/`time_to`. AC(6) no network (the autouse guard
# and stand-ins). The names are public (南投縣 and its townships, the CWA element names); the times
# and dates are synthetic (2031, 2032).

LOWERCASE = ("locationName", "elementName")
FORECAST_IDS = ("F-D0047-089", "F-D0047-091", "F-D0047-021", "F-D0047-023")  # county and township (SRC-8)


def query_pairs(url: str) -> list[tuple[str, str]]:
    return parse_qsl(urlsplit(url).query, keep_blank_values=True, strict_parsing=True)


@pytest.mark.parametrize("dataset_id", FORECAST_IDS + (SUN_DATASET,))
def test_src8_ac1_the_names_are_written_as_LocationName_and_ElementName(dataset_id):
    opener = FakeOpener()
    assert isinstance(client(opener).fetch(dataset_id, location_names=(NANTOU, "仁愛鄉"),
                                           element_names=("3小時降雨機率",)), CwaResponse)
    url, headers, _ = opener.calls[0]
    assert url == (ENDPOINT + dataset_id + f"?format=JSON&LocationName={NANTOU_Q},%E4%BB%81%E6%84%9B%E9%84%89"
                   "&ElementName=3%E5%B0%8F%E6%99%82%E9%99%8D%E9%9B%A8%E6%A9%9F%E7%8E%87")
    assert query_pairs(url) == [("format", "JSON"), ("LocationName", f"{NANTOU},仁愛鄉"),
                                ("ElementName", "3小時降雨機率")]
    for name in LOWERCASE:  # any spelling of the name occurs once, and that once is the capitalized one
        assert name not in url and url.lower().count(name.lower() + "=") == 1
        assert url.count(name[0].upper() + name[1:] + "=") == 1
    assert headers == {"Authorization": FAKE_KEY} and FAKE_KEY not in url and FAKE_KEY not in unquote(url)


def test_src8_ac1_no_combination_ever_writes_a_lowercase_name():
    """Every combination of the two names with the six further parameters (2 x 2 x 64 cases): the
    names in the query are exactly those given, in QUERY_NAMES order, compared case-sensitively."""
    names_of = {"time_from": "timeFrom", "time_to": "timeTo", "dates": "Date", "county_names": "CountyName",
                "limit": "limit", "offset": "offset"}
    for locations in ((), (NANTOU,)):
        for elements in ((), ("Wx",)):
            for mask in range(64):
                chosen = {p: ALL_SRC7[p] for bit, p in enumerate(SRC7_PARAMETERS) if mask >> bit & 1}
                url = cwa._request_url(DATASET, locations, elements, **chosen)
                names = [name for name, _ in query_pairs(url)]
                given = ({"LocationName"} if locations else set()) | ({"ElementName"} if elements else set())
                given |= {names_of[p] for p in chosen}
                assert names == ["format"] + [n for n in cwa.QUERY_NAMES if n in given]
                assert not any(name in url for name in LOWERCASE)


def test_src8_ac1_on_the_wire_the_names_and_the_key_header(wire, capsys):
    wire["replies"].append(raw_reply(200, "OK"))
    result = client(None).fetch("F-D0047-021", location_names=("仁愛鄉",), element_names=("3小時降雨機率",))
    assert isinstance(result, CwaResponse)
    request_line, headers, body = parse_sent(wire["socks"][0].sent)
    assert request_line == ("GET /api/v1/rest/datastore/F-D0047-021?format=JSON&LocationName=%E4%BB%81%E6%84%9B%E9%84%89"
                            "&ElementName=3%E5%B0%8F%E6%99%82%E9%99%8D%E9%9B%A8%E6%A9%9F%E7%8E%87 HTTP/1.1")
    assert headers == {"Host": CWA_HOST, "Accept-Encoding": "identity", "Authorization": FAKE_KEY}
    assert body == b"" and wire["socks"][0].sent.count(FAKE_KEY.encode("ascii")) == 1
    assert b"locationName" not in wire["socks"][0].sent and b"elementName" not in wire["socks"][0].sent
    assert capsys.readouterr() == ("", "")


def test_src8_ac1_the_closed_names_and_no_lowercase_literal_in_the_code():
    assert cwa.QUERY_NAMES == ("LocationName", "ElementName", "timeFrom", "timeTo", "Date", "CountyName", "limit",
                               "offset")
    assert not set(LOWERCASE) & set(cwa.QUERY_NAMES)
    tree = module_tree()
    docstrings = docstring_nodes(tree)
    literals = [node.value for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings]
    assert not [text for text in literals if any(name in text for name in LOWERCASE)]
    assert literals.count("LocationName=") == 1 and literals.count("ElementName=") == 1
    # the Python parameter names do not change (§4.2): only what is written into the query
    assert list(inspect.signature(CwaClient.fetch).parameters)[2:4] == ["location_names", "element_names"]


@pytest.mark.parametrize("value, error", BAD_VALUES)
def test_src8_ac1_the_value_checks_are_unchanged_for_both_names(value, error):
    for which in ("location_names", "element_names"):
        opener = FakeOpener()
        with pytest.raises(error) as caught:
            client(opener).fetch("F-D0047-021", **{which: ("仁愛鄉", value)})
        assert opener.calls == []
        assert_refused_cleanly(caught.value)


SUN_TIME_VALUES = [T0, T1, "2031-12-01", "", "not a time", 20311201, None]


@pytest.mark.parametrize("which", ["time_from", "time_to", "both"])
@pytest.mark.parametrize("value", SUN_TIME_VALUES[:-1])
def test_src8_ac2_a_time_range_for_a_b0062_001_is_refused_before_sending(which, value):
    kwargs = {"time_from": value, "time_to": value} if which == "both" else {which: value}
    opener = FakeOpener()
    with pytest.raises(ValueError) as caught:
        client(opener).fetch(SUN_DATASET, dates=DAYS, **kwargs)
    assert opener.calls == []
    assert str(caught.value) == ("time_from and time_to are not accepted for the sunrise and sunset dataset; "
                                 "give dates")
    assert_refused_cleanly(caught.value, value)
    assert SUN_DATASET not in str(caught.value)
    with pytest.raises(ValueError):
        cwa._request_url(SUN_DATASET, **kwargs)


def test_src8_ac2_one_time_bound_with_the_other_none_is_refused_too():
    for kwargs in ({"time_from": T0, "time_to": None}, {"time_from": None, "time_to": T1}):
        opener = FakeOpener()
        with pytest.raises(ValueError):
            client(opener).fetch(SUN_DATASET, **kwargs)
        assert opener.calls == []


def test_src8_ac2_a_b0062_001_with_dates_and_the_other_parameters_is_accepted():
    days = all_dates(datetime(2031, 12, 1), 62)  # synthetic: 2031-12-01 to 2032-01-31
    for kwargs, query in [
        ({"dates": days}, "format=JSON&Date=" + ",".join(days)),
        ({"dates": DAYS, "time_from": None, "time_to": None}, "format=JSON&Date=2031-01-01,2031-01-02"),
        ({"dates": DAYS, "county_names": (NANTOU,), "limit": 22, "offset": 0},
         f"format=JSON&Date=2031-01-01,2031-01-02&CountyName={NANTOU_Q}&limit=22&offset=0"),
        ({}, "format=JSON"),
        ({"county_names": (NANTOU,)}, f"format=JSON&CountyName={NANTOU_Q}"),
    ]:
        opener = FakeOpener()
        assert isinstance(client(opener).fetch(SUN_DATASET, **kwargs), CwaResponse), kwargs
        assert opener.calls[0][0] == ENDPOINT + SUN_DATASET + "?" + query
        assert opener.calls[0][1] == {"Authorization": FAKE_KEY}
    assert cwa.SUN_DATASET_ID == SUN_DATASET == "A-B0062-001"


@pytest.mark.parametrize("dataset_id", FORECAST_IDS + ("A-B0062-002", "A-B0061-001", "O-A0001-001"))
def test_src8_ac2_other_datasets_keep_time_from_and_time_to(dataset_id):
    opener = FakeOpener()
    assert isinstance(client(opener).fetch(dataset_id, time_from=T0, time_to=T1), CwaResponse)
    assert opener.calls[0][0] == ENDPOINT + dataset_id + f"?format=JSON&timeFrom={T0}&timeTo={T1}"
    with pytest.raises(ValueError):  # SRC-7's own checks are unchanged for them
        client(FakeOpener()).fetch(dataset_id, time_from=T1, time_to=T0)
    with pytest.raises(ValueError):
        client(FakeOpener()).fetch(dataset_id, time_from="2031-12-01")


def test_src8_ac2_the_dataset_check_comes_first_and_the_refusal_is_whatever_the_other_values():
    """The A-B0062-001 refusal does not depend on the other arguments being valid: a time range with
    an otherwise valid request, or with other bad values, is a ValueError and nothing is sent."""
    for kwargs in ({"time_from": T0, "dates": all_dates(datetime(2031, 1, 1), 63)},
                   {"time_to": T1, "limit": 0}, {"time_from": T0, "county_names": ("a,b",)}):
        opener = FakeOpener()
        with pytest.raises(ValueError) as caught:
            client(opener).fetch(SUN_DATASET, **kwargs)
        assert opener.calls == []
        assert "sunrise and sunset dataset" in str(caught.value)


def test_src8_ac6_no_environment_no_file_and_no_output(wire, capsys):
    wire["replies"].append(raw_reply(200, "OK"))
    refused = []
    with spying() as touched:
        results = [client(FakeOpener()).fetch("F-D0047-023", location_names=(NANTOU,), element_names=("Wx",)),
                   client(None).fetch(SUN_DATASET, dates=DAYS)]
        try:
            client(FakeOpener()).fetch(SUN_DATASET, time_from=T0)
        except ValueError as error:
            refused.append(error)
    assert touched == [] and [type(r) for r in results] == [CwaResponse, CwaResponse] and len(refused) == 1
    assert capsys.readouterr() == ("", "")
