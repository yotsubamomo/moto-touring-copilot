"""The Central Weather Administration (CWA) open data client (SPEC-SRC v1 SRC-1, §4.2; DD-SRC-3,
DD-SRC-4; SPEC-SRC v2 SRC-7, §12.3: the closed set of further query parameters; SRC-8, §13
CL-SRC-17 and CL-SRC-18: the query names `LocationName`, `ElementName` and no time range for
`A-B0062-001`).

`CwaClient(api_key, *, opener=None).fetch(dataset_id, *, location_names=(), element_names=(),
time_from=None, time_to=None, dates=(), county_names=(), limit=None, offset=None)` sends
one GET to the fixed endpoint `ENDPOINT + dataset_id` and returns either a `CwaResponse` (the raw
bytes, the time they were received in +08:00, the dataset id and the rule-B SHA-256 of the bytes) or
a `CwaFailure` whose `reason` is one of `FAILURE_REASONS`. Parsing the reply is not done here (v2).

The key (DD-SRC-3, DD-SRC-4; H-1):
- the caller passes it in; this module reads no environment variable and no `.env` or other file;
- it is sent only as the value of the `Authorization` header, never in the URL, so the URL, the
  failures and the exceptions of this module cannot carry it;
- it must be 1 to 512 visible ASCII characters (no space, no control character), checked when the
  client is built, so it cannot break or add a header line and `http.client` never has a reason to
  quote it back in an error;
- `repr(client)` hides it, and a client cannot be pickled or copied.

The endpoint cannot be changed (H-1): it is the constant `ENDPOINT`; there is no endpoint or URL
parameter. The default opener connects only to `CWA_HOST` on port 443 and checks the URL again;
it uses `http.client.HTTPSConnection` directly (not `urllib.request`, which follows redirects and
takes proxies from the environment), never calls `set_tunnel`, and verifies TLS with the same
explicit settings as `routing/http_transport.py` (`PROTOCOL_TLS_CLIENT`, certificate required,
hostname check on, default trust store; no switch to turn it off). No redirect is followed: any
3xx reply is the failure `redirected`, whatever its `Location`.

The request (§4.2; SRC-7; SRC-8): the query has `format=JSON`, then, each only when given and in
this order, `LocationName`, `ElementName`, `timeFrom`, `timeTo`, `Date`, `CountyName`, `limit` and
`offset`. These are all the names there are (`QUERY_NAMES`): `fetch` takes exactly the keyword
parameters above and nothing else, so no other key or value can reach the query.
`location_names` is written as `LocationName` and `element_names` as `ElementName`, the names of
the CWA API document for the datasets this project uses (CL-SRC-17: §4.2's lowercase names were a
specification error); the lowercase names are never sent. The rules:
- `dataset_id` must match `[A-Z]-[A-Z][0-9]{4}-[0-9]{3}`;
- CL-SRC-18: for `SUN_DATASET_ID` (`A-B0062-001`, whose `timeFrom`/`timeTo` are dates, a form
  `time_from`/`time_to` cannot write), `time_from` and `time_to` are refused when either is given
  (not None), whatever its value; its dates are asked for with `dates`. For every other dataset the
  time range is as below;
- `location_names`, `element_names`, `county_names` (`CountyName`): a tuple of non-empty strings
  without a comma or a control character (Unicode category C*), comma-joined, each percent-encoded
  as UTF-8 with the joining commas kept literal;
- `time_from`, `time_to` (`timeFrom`, `timeTo`): a string `YYYY-MM-DDThh:mm:ss` (ASCII digits, no
  offset, no fraction) that is a real date and time; when both are given, `time_from` is not later
  than `time_to`;
- `dates` (`Date`): a tuple of 1 to `MAX_DATES` (62) strings `YYYY-MM-DD` that are real dates,
  comma-joined;
- `limit`: an int from 1 to `MAX_LIMIT` (10,000); `offset`: an int, 0 or more; written in decimal;
- the time and date values must be exactly `str` and the numbers exactly `int` (not a bool or any
  other subclass), so nothing but the checked text can be written into the URL;
- `None` or `()` (the defaults) leave the name out of the query.
A request that breaks these rules raises TypeError or ValueError before anything is sent; the
messages are fixed text and never repeat a value. The checked time, date and number values hold
only ASCII digits, `-`, `T` and `:`, and are written as given (a `:` is allowed in a query).

Failures (H-4): every reply other than a 200 whose body is JSON is a `CwaFailure`, never a partial
or default value. 401 or 403 is `unauthorized`, 404 `not_found`, any 3xx `redirected`, any other
status `http_error`; a timeout of the connection or of a read (`TIMEOUT_S` each) is `timeout`; any
other error of the opener, the connection or the reply is `network`; a body over
`MAX_RESPONSE_BYTES` is `too_large` (the read stops there); a body that is not strict UTF-8 JSON
(`contracts.freeze_manifest.parse_strict_json`) is `not_json`. There is no retry: one opener call
per `fetch`. A failure keeps only its reason; its `message` is fixed text per reason, without the
key, a header or the URL.

The opener: `opener(url, headers, timeout)` is called once per `fetch` with the URL, a fresh dict
holding only the `Authorization` header, and `TIMEOUT_S`. It returns a reply with an int `status`,
`read(amount) -> bytes` (`b""` at the end) and, optionally, `close()`, which `fetch` always calls.
The default is `_https_get`; tests give a stand-in so that nothing reaches the network.

No file, no log, no print. Imports: the standard library and
`moto_copilot.contracts.freeze_manifest` (`rule_b_sha256`, `parse_strict_json`).
"""
from __future__ import annotations

import http.client
import re
import ssl
import unicodedata
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote

from moto_copilot.contracts.freeze_manifest import parse_strict_json, rule_b_sha256

CWA_HOST = "opendata.cwa.gov.tw"
ENDPOINT = f"https://{CWA_HOST}/api/v1/rest/datastore/"
TIMEOUT_S = 30.0  # seconds, for connecting and for each read
MAX_RESPONSE_BYTES = 20_000_000  # 20 MB; a longer body is `too_large`
READ_CHUNK_BYTES = 1 << 16

FAILURE_REASONS = ("unauthorized", "not_found", "http_error", "timeout", "network", "too_large", "not_json",
                   "redirected")
_FAILURE_MESSAGES = {
    "unauthorized": "the CWA open data service refused the key",
    "not_found": "the CWA open data service has no such dataset",
    "http_error": "the CWA open data service answered with an error status",
    "timeout": "the CWA open data service did not answer in time",
    "network": "the CWA open data service could not be reached",
    "too_large": "the CWA reply is larger than the limit",
    "not_json": "the CWA reply is not JSON",
    "redirected": "the CWA open data service answered with a redirect, which is not followed",
}

TAIPEI = timezone(timedelta(hours=8))
DATASET_ID = re.compile(r"[A-Z]-[A-Z][0-9]{4}-[0-9]{3}")
# SRC-7: the closed set of query names, in the order they are written after `format=JSON`.
# SRC-8 (CL-SRC-17): `LocationName` and `ElementName`, as the CWA API document writes them.
QUERY_NAMES = ("LocationName", "ElementName", "timeFrom", "timeTo", "Date", "CountyName", "limit", "offset")
# SRC-8 (CL-SRC-18): the sunrise and sunset dataset; `time_from`/`time_to` are refused for it.
SUN_DATASET_ID = "A-B0062-001"
MAX_DATES = 62
MAX_LIMIT = 10_000
_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_KEY = re.compile(r"[\x21-\x7e]{1,512}")
# The URLs this module builds: the fixed endpoint, a dataset id and an already encoded query.
_URL = re.compile(r"https://opendata\.cwa\.gov\.tw(?P<target>/api/v1/rest/datastore/[A-Z]-[A-Z][0-9]{4}-[0-9]{3}"
                  r"\?[\x21-\x7e]*)")
_QUERY_SAFE = ","  # the joining commas stay literal; everything else outside quote()'s unreserved set is encoded


@dataclass(frozen=True)
class CwaResponse:
    """A 200 reply whose body is JSON: the raw bytes as received (not parsed here)."""
    raw: bytes = field(repr=False)
    fetched_at: datetime
    dataset_id: str
    sha256: str


@dataclass(frozen=True)
class CwaFailure:
    """A request that gave no usable reply. Only the reason is kept."""
    reason: str

    def __post_init__(self):
        if self.reason not in FAILURE_REASONS:
            raise ValueError("the failure reason is not one of FAILURE_REASONS")

    @property
    def message(self) -> str:
        return _FAILURE_MESSAGES[self.reason]


def _now() -> datetime:
    """The receive time, in +08:00 (fixed offset, no time zone database)."""
    return datetime.now(TAIPEI)


def _check_dataset_id(dataset_id) -> str:
    if not isinstance(dataset_id, str):
        raise TypeError("dataset_id must be a string")
    if DATASET_ID.fullmatch(dataset_id) is None:
        raise ValueError("dataset_id must match [A-Z]-[A-Z][0-9]{4}-[0-9]{3}")
    return dataset_id


def _check_names(names, what: str) -> tuple[str, ...]:
    if not isinstance(names, tuple):
        raise TypeError(f"{what} must be a tuple of strings")
    for name in names:
        if not isinstance(name, str):
            raise TypeError(f"{what} must be a tuple of strings")
        if name == "":
            raise ValueError(f"a value of {what} is empty")
        if "," in name:
            raise ValueError(f"a value of {what} contains a comma")
        if any(unicodedata.category(char).startswith("C") for char in name):
            raise ValueError(f"a value of {what} contains a control character")
    return names


def _check_time(value, what: str) -> str | None:
    """SRC-7: `YYYY-MM-DDThh:mm:ss`, a real date and time; None leaves it out."""
    if value is None:
        return None
    if type(value) is not str:  # exactly str: a subclass could change how it is joined into the URL
        raise TypeError(f"{what} must be a string or None")
    if _TIME.fullmatch(value) is None:
        raise ValueError(f"{what} must be YYYY-MM-DDThh:mm:ss")
    try:
        datetime.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{what} is not a date and time that exists") from None
    return value


def _check_dates(dates) -> tuple[str, ...]:
    """SRC-7: a tuple of 1 to MAX_DATES real dates `YYYY-MM-DD`; () leaves it out."""
    if not isinstance(dates, tuple):
        raise TypeError("dates must be a tuple of strings")
    if len(dates) > MAX_DATES:
        raise ValueError(f"dates holds more than {MAX_DATES} values")
    for value in dates:
        if type(value) is not str:
            raise TypeError("dates must be a tuple of strings")
        if _DATE.fullmatch(value) is None:
            raise ValueError("a value of dates is not YYYY-MM-DD")
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("a value of dates is not a date that exists") from None
    return dates


def _check_count(value, what: str, low: int, high: int | None) -> int | None:
    """SRC-7: exactly an int from `low` to `high` (no upper bound when None); None leaves it out."""
    if value is None:
        return None
    if type(value) is not int:  # exactly int: not a bool, and no subclass with its own text form
        raise TypeError(f"{what} must be an int or None")
    if value < low or (high is not None and value > high):
        raise ValueError(f"{what} is out of range")
    return value


def _request_url(dataset_id: str, location_names: tuple[str, ...] = (), element_names: tuple[str, ...] = (), *,
                 time_from: str | None = None, time_to: str | None = None, dates: tuple[str, ...] = (),
                 county_names: tuple[str, ...] = (), limit: int | None = None, offset: int | None = None) -> str:
    """The URL `fetch` requests (checked as `fetch` checks it; nothing is sent). It never holds the key."""
    dataset_id = _check_dataset_id(dataset_id)
    if dataset_id == SUN_DATASET_ID and (time_from is not None or time_to is not None):  # CL-SRC-18
        raise ValueError("time_from and time_to are not accepted for the sunrise and sunset dataset; give dates")
    location_names = _check_names(location_names, "location_names")
    element_names = _check_names(element_names, "element_names")
    time_from = _check_time(time_from, "time_from")
    time_to = _check_time(time_to, "time_to")
    if time_from is not None and time_to is not None and time_from > time_to:  # same format: text order is time order
        raise ValueError("time_from is later than time_to")
    dates = _check_dates(dates)
    county_names = _check_names(county_names, "county_names")
    limit = _check_count(limit, "limit", 1, MAX_LIMIT)
    offset = _check_count(offset, "offset", 0, None)
    query = ["format=JSON"]
    if location_names:
        query.append("LocationName=" + quote(",".join(location_names), safe=_QUERY_SAFE))
    if element_names:
        query.append("ElementName=" + quote(",".join(element_names), safe=_QUERY_SAFE))
    if time_from is not None:
        query.append("timeFrom=" + time_from)
    if time_to is not None:
        query.append("timeTo=" + time_to)
    if dates:
        query.append("Date=" + ",".join(dates))
    if county_names:
        query.append("CountyName=" + quote(",".join(county_names), safe=_QUERY_SAFE))
    if limit is not None:
        query.append("limit=" + str(limit))
    if offset is not None:
        query.append("offset=" + str(offset))
    return ENDPOINT + dataset_id + "?" + "&".join(query)


def _tls_context() -> ssl.SSLContext:
    """TLS client context: certificate required, hostname check on (as routing/http_transport.py)."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    context.load_default_certs(ssl.Purpose.SERVER_AUTH)
    return context


class _HttpsReply:
    """The reply of the default opener: `status`, `read(amount)` and `close()` (closes the connection)."""

    def __init__(self, connection: http.client.HTTPSConnection, response: http.client.HTTPResponse):
        self._connection = connection
        self._response = response
        self.status = response.status

    def read(self, amount: int) -> bytes:
        return self._response.read(amount)

    def close(self) -> None:
        self._connection.close()


def _https_get(url: str, headers: Mapping[str, str], timeout: float) -> _HttpsReply:
    """The default opener: one HTTPS GET to `CWA_HOST` on port 443, no proxy, no redirect followed.

    Only a URL of the form `_request_url` builds is accepted (ValueError otherwise, nothing sent).
    Errors of the connection propagate to `fetch`, which turns them into a `CwaFailure`."""
    match = _URL.fullmatch(url) if isinstance(url, str) else None
    if match is None:
        raise ValueError("the opener accepts only URLs of the CWA open data endpoint")
    connection = http.client.HTTPSConnection(CWA_HOST, timeout=timeout, context=_tls_context())
    try:
        connection.request("GET", match.group("target"), headers=dict(headers))
        response = connection.getresponse()
    except BaseException:
        connection.close()
        raise
    return _HttpsReply(connection, response)


Opener = Callable[[str, Mapping[str, str], float], object]


class CwaClient:
    """One CWA open data key and an opener. `fetch` sends one request per call and never retries."""

    __slots__ = ("__api_key", "_opener")

    def __init__(self, api_key: str, *, opener: Opener | None = None):
        if not isinstance(api_key, str):
            raise TypeError("the key must be a string")
        if _KEY.fullmatch(api_key) is None:
            raise ValueError("the key must be 1 to 512 visible ASCII characters")
        if opener is not None and not callable(opener):
            raise TypeError("the opener must be callable")
        self.__api_key = api_key
        self._opener = _https_get if opener is None else opener

    def __repr__(self) -> str:
        return "CwaClient(api_key=<hidden>)"

    def __reduce_ex__(self, protocol):
        raise TypeError("a CwaClient cannot be pickled or copied")

    def fetch(self, dataset_id: str, *, location_names: tuple[str, ...] = (), element_names: tuple[str, ...] = (),
              time_from: str | None = None, time_to: str | None = None, dates: tuple[str, ...] = (),
              county_names: tuple[str, ...] = (), limit: int | None = None,
              offset: int | None = None) -> CwaResponse | CwaFailure:
        url = _request_url(dataset_id, location_names, element_names, time_from=time_from, time_to=time_to,
                           dates=dates, county_names=county_names, limit=limit, offset=offset)
        headers = {"Authorization": self.__api_key}
        try:
            reply = self._opener(url, headers, TIMEOUT_S)
        except TimeoutError:
            return CwaFailure("timeout")
        except Exception:  # any other error of the opener; nothing of it is kept or raised
            return CwaFailure("network")
        try:
            return _result(reply, dataset_id)
        except TimeoutError:
            return CwaFailure("timeout")
        except Exception:
            return CwaFailure("network")
        finally:
            close = getattr(reply, "close", None)
            if callable(close):
                try:
                    close()
                except Exception:
                    pass


def _result(reply, dataset_id: str) -> CwaResponse | CwaFailure:
    status = getattr(reply, "status", None)
    if not isinstance(status, int) or isinstance(status, bool):
        return CwaFailure("network")
    if status in (401, 403):
        return CwaFailure("unauthorized")
    if status == 404:
        return CwaFailure("not_found")
    if 300 <= status <= 399:
        return CwaFailure("redirected")
    if status != 200:
        return CwaFailure("http_error")
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = reply.read(READ_CHUNK_BYTES)
        if not isinstance(chunk, (bytes, bytearray)):
            return CwaFailure("network")
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_RESPONSE_BYTES:
            return CwaFailure("too_large")
        chunks.append(bytes(chunk))
    raw = b"".join(chunks)
    try:
        parse_strict_json(raw)
    except ValueError:
        return CwaFailure("not_json")
    return CwaResponse(raw=raw, fetched_at=_now(), dataset_id=dataset_id, sha256=rule_b_sha256(raw))
