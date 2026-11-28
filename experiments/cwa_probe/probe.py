"""SRC-2: the CWA open data structure probe (SPEC-SRC v1 §4.3, §5.2; CL-SRC-2, CL-SRC-3, CL-SRC-4;
DD-SRC-3, DD-SRC-4; H-1, H-3). SPEC-SRC v2 SRC-7 (§12.3) adds the further query parts of `--request`;
SRC-8 (§13 CL-SRC-17) renames its first two parts `LocationName` and `ElementName`.

    PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py \
        --key-env-name <name> \
        --request '<dataset_id>[;LocationName=<name,...>][;ElementName=<name,...>][;timeFrom=<time>]
                   [;timeTo=<time>][;Date=<date,...>][;CountyName=<name,...>][;limit=<n>][;offset=<n>]'
                  (1 to 6 times) \
        --raw-dir <an existing, empty folder outside the repository> \
        --summary-out experiments/cwa_probe/results/<new file>.json

What it is. A structural technical check of the replies of the CWA open data service: it records
the keys and types of each reply, the number of locations with at most five location names and
codes, the element names, the distribution of each element's period lengths with the earliest
start and the latest end, and the field names and date range of sunrise and sunset data. It is not
a forecast, not an official weather warning and not a validation of anything; the summary carries
no forecast value. The real run (W-SRC-PROBE) is a separate work item.

The key tree is the authoritative output (CL-SRC-9). The locations, elements and sun data are a
convenience taken by assumed key names (`LocationName`/`CountyName`, `Geocode`, `ElementName`,
`StartTime`/`EndTime`, `Date` with a sunrise or sunset key, any case). When those names are not in
the reply, the field is `null` (an element's `periods` too), never 0 or an empty list, so "not
found" can be told apart from a count that was found.

Every request goes through SRC-1's client, `moto_copilot.sources.cwa.CwaClient` (the fixed
endpoint, the key only in the `Authorization` header, one call per request, no retry). This module
opens no connection of its own; `opener` is passed to the client unchanged (tests give a stand-in).

The order (nothing is sent before all of 1 to 4 pass; a refusal is one fixed line on standard error
that shows no value, exit code 2):

1. `--request`: 1 to 6 of them; each is a dataset id (`[A-Z]-[A-Z][0-9]{4}-[0-9]{3}`), then
   optionally `;LocationName=` and then optionally `;ElementName=`, each a comma-separated list of
   non-empty names without a control character (Unicode category C*), as SRC-1 checks them.
   SRC-8 (CL-SRC-17): these two names are written as the CWA API document writes them and as SRC-1
   sends them; the lowercase `locationName` and `elementName` are not part names and are refused.
   SRC-7: after them, optionally and in this order, `;timeFrom=`, `;timeTo=` (`YYYY-MM-DDThh:mm:ss`),
   `;Date=` (comma-separated `YYYY-MM-DD`, at most 62), `;CountyName=` (comma-separated names, as
   above), `;limit=` (1 to 10,000) and `;offset=` (0 or more), the numbers in plain decimal (`0` or
   no leading zero; no sign, space or other digit). These are `REQUEST_PARTS`, the only names there
   are; each at most once. The values of these further parts are then checked by SRC-1's own check
   (`cwa._request_url` with the dataset id and them; it sends nothing), so a value SRC-1 refuses (for
   example a date that does not exist, `timeFrom` later than `timeTo`, or SRC-8's (CL-SRC-18)
   `timeFrom` or `timeTo` for `A-B0062-001`) refuses the run before the first request is sent.
   `LocationName` and `ElementName` keep the probe's own check above.
2. `--raw-dir`: an existing, empty directory that is not inside the repository (neither the
   `repo_root` given nor the repository this file is in).
3. `--summary-out`: a `.json` file directly in `experiments/cwa_probe/results/` of `repo_root`
   (relative to `repo_root`, or absolute) that does not exist yet.
4. `--key-env-name`: an environment variable name (`[A-Za-z_][A-Za-z0-9_]*`, at most 128
   characters), not one of the Anthropic names (`ANTHROPIC*`), so that no other credential can be
   sent to the CWA.

Then the key: the environment's value of that one name when it is set and not empty, otherwise the
line of that name in `repo_root/.env` (the C3 smoke test's way: `NAME=value`, surrounding quotes
removed); no other variable of either is used. Without a key, or with a key SRC-1 refuses, or with a
request that holds the key (it would be in the URL), the run is refused before anything is sent.
The key is never printed, written or put into the summary.

The requests are sent in order, one call each. The run stops at the first of these, and the later
requests are not sent:

- a `CwaFailure` of SRC-1 (its reason is recorded);
- CL-SRC-4: the reply holds the key, as is or URL-encoded (`quote`, `quote_plus`, with upper or
  lower case hex; JSON string escapes too): that reply is not written, the summary records only
  `key_echoed`, and standard error has the fixed line `key_echoed`;
- CL-SRC-2: the top level of the reply is an object with `success` whose value is not the string
  `"true"`: the summary records only that value (a JSON scalar of at most 64 characters, otherwise
  its type); the reply itself is written to `--raw-dir`;
- the reply cannot be written to `--raw-dir` (each file is created only if it does not exist), or
  its structure cannot be summarised.

CL-SRC-3: a rejection by the CWA (for example of the key in the header, of a reply that is not
strict JSON, or of a request without a User-Agent) shows as the stop reason with a fixed note; the
note says to stop and route to the Design Authority (SPEC-SRC §5.4) and never to move the key into
the URL. SRC-1 is not changed or loosened here.

Output. Each written reply is `<raw-dir>/<NN>-<dataset_id>.json` (`NN` is the request's number), the
bytes as received. The summary is written once, to the new file, and then printed on standard
output; before either, it is scanned for the key as the replies are (found: neither is done, and
standard error has `key_echoed`). Exit code 0 when every request gave a summarised reply, 1 when the
run stopped, 2 when it was refused.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from collections.abc import Mapping
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote, quote_plus

from moto_copilot.contracts.freeze_manifest import parse_strict_json
from moto_copilot.sources.cwa import DATASET_ID, CwaClient, CwaFailure, CwaResponse, _request_url

__all__ = [
    "MAX_REQUESTS",
    "REQUEST_PARTS",
    "Refused",
    "Request",
    "STATEMENT",
    "TITLE",
    "check_key_env_name",
    "check_raw_dir",
    "check_requests",
    "check_summary_out",
    "key_forms",
    "load_key",
    "main",
    "run",
    "summarize_reply",
]

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIRECTORY = ("experiments", "cwa_probe", "results")
PROG = "probe.py"
MAX_REQUESTS = 6
MAX_TEXT = 64            # the longest name, code or time text the summary keeps
MAX_KEYS = 200           # keys per object in the key tree
MAX_DEPTH = 40           # depth of the key tree and of the walk
MAX_LOCATIONS_SHOWN = 5  # §4.3: at most five location names and codes
MAX_ELEMENTS = 50
# SRC-7: the `--request` parts, in the only order they may be given, and the `fetch` parameter of each.
# SRC-8 (CL-SRC-17): `LocationName` and `ElementName` replace the lowercase names, in the same places.
REQUEST_PARTS = ("LocationName", "ElementName", "timeFrom", "timeTo", "Date", "CountyName", "limit", "offset")
_SRC7_PARAMETERS = {"timeFrom": "time_from", "timeTo": "time_to", "Date": "dates", "CountyName": "county_names",
                    "limit": "limit", "offset": "offset"}
_LIST_PARTS = ("LocationName", "ElementName", "Date", "CountyName")
_NUMBER_PARTS = ("limit", "offset")
_DECIMAL = re.compile(r"0|[1-9][0-9]{0,15}")

TITLE = "氣象署開放資料的結構探測（SRC-2，技術檢查）"
STATEMENT = ("本摘要只記錄氣象署開放資料回應的結構：鍵與型別、地點的數目與名稱代號、元素名稱、"
             "時段長度的分布與涵蓋期間、日出日沒資料的欄位名稱與日期範圍。它是結構的技術檢查，"
             "不是天氣預報，不含任何預報數值，不是官方警特報，也不是對產品或資料的驗證，"
             "不是 E1 Lite 或 E2 的結果；降雨機率 ≥70% 的規則不是官方警特報。")

_KEY_ENV_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,127}")
_HEX = re.compile(r"%[0-9A-F]{2}")
_LOCATION_NAME_KEYS = ("locationname", "countyname")
_LOCATION_CODE_KEYS = ("geocode",)
_ELEMENT_NAME_KEY = "elementname"
_SUN_MARKS = ("sunrise", "sunset")

_ROUTE = "依 SPEC-SRC 第 5.4 節與 CL-SRC-3 停止並 route 至 Design Authority；不得把授權碼改放在 URL。之後的請求沒有送出。"
STOP_NOTES = {
    "unauthorized": "氣象署拒絕了授權碼（401／403；授權碼只在 Authorization header，DD-SRC-4）。" + _ROUTE,
    "not_found": "氣象署沒有這個資料集（404；代號是候選）。" + _ROUTE,
    "http_error": "氣象署回覆錯誤的狀態（原因 NOT VERIFIED，例如不接受沒有 User-Agent 的請求）。" + _ROUTE,
    "timeout": "氣象署沒有在時限內回覆。" + _ROUTE,
    "network": "無法連到氣象署。" + _ROUTE,
    "too_large": "回應超過 SRC-1 的上限（20 MB）。" + _ROUTE,
    "not_json": "回應不是嚴格的 JSON（例如有 BOM 或重複的鍵）。" + _ROUTE,
    "redirected": "氣象署回覆重新導向，SRC-1 不跟隨。" + _ROUTE,
    "success_not_true": "HTTP 200，但回應頂層的 success 不是 \"true\"（CL-SRC-2），視為失敗。" + _ROUTE,
    "key_echoed": "回應中含有授權碼，該回應沒有寫出（CL-SRC-4）。" + _ROUTE,
    "raw_not_written": "原始回應無法以「不存在才建立」寫到 --raw-dir。" + _ROUTE,
    "summary_error": "回應的結構無法摘要（探測工具的問題，不是氣象署的回覆）。" + _ROUTE,
}


class Refused(Exception):
    """A refusal before anything is sent: `code` and a fixed `text` that shows no value."""

    def __init__(self, code: str, text: str) -> None:
        super().__init__(code)
        self.code = code
        self.text = text


class Request:
    """One checked `--request`: the dataset id, the two name tuples and (SRC-7) `query`, the further
    parts given, as `CwaClient.fetch` keyword arguments (`time_from`, `dates`, `limit`, ...)."""

    __slots__ = ("dataset_id", "location_names", "element_names", "query")

    def __init__(self, dataset_id: str, location_names: tuple[str, ...], element_names: tuple[str, ...],
                 query: Mapping | None = None):
        self.dataset_id = dataset_id
        self.location_names = location_names
        self.element_names = element_names
        self.query = dict(query or {})

    def texts(self) -> tuple[str, ...]:
        further = []
        for value in self.query.values():
            further.extend(value if isinstance(value, tuple) else (str(value),))
        return (self.dataset_id,) + self.location_names + self.element_names + tuple(further)

    def as_summary(self, index: int) -> dict:
        summary = {"index": index, "dataset_id": self.dataset_id, "LocationName": list(self.location_names),
                   "ElementName": list(self.element_names)}
        for part, parameter in _SRC7_PARAMETERS.items():  # SRC-7: only the parts given
            if parameter in self.query:
                value = self.query[parameter]
                summary[part] = list(value) if isinstance(value, tuple) else value
        return summary


# ================================================================ the command line

class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed."""

    def error(self, message: str):
        raise Refused("invalid_arguments", "unrecognized, missing or invalid arguments (values not shown); see --help")


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="SRC-2 CWA open data structure probe (a structural technical check; "
                                             "not a forecast, not an official warning, not a validation).")
    parser.add_argument("--key-env-name", help="the name of the one variable that holds the CWA key")
    parser.add_argument("--request", action="append", default=None,
                        help="<dataset_id>[;LocationName=<name,...>][;ElementName=<name,...>][;timeFrom=<time>]"
                             "[;timeTo=<time>][;Date=<date,...>][;CountyName=<name,...>][;limit=<n>][;offset=<n>], "
                             "1 to 6 times")
    parser.add_argument("--raw-dir", help="an existing, empty folder outside the repository")
    parser.add_argument("--summary-out", help="a new .json file in experiments/cwa_probe/results/")
    return parser


# ================================================================ the checks (before anything is sent)

def _has_control(text: str) -> bool:
    return any(unicodedata.category(char).startswith("C") for char in text)


def _names(text: str) -> tuple[str, ...]:
    names = tuple(text.split(","))
    for name in names:
        if name == "" or _has_control(name):
            raise Refused("request", "a --request name is empty or has a control character (value not shown)")
    return names


def check_requests(texts) -> tuple[Request, ...]:
    """`--request`: 1 to `MAX_REQUESTS` of `<dataset_id>[;<part>=<value>]...`, the parts from
    `REQUEST_PARTS` in that order, each at most once; then SRC-1's check of the further values (SRC-7)."""
    if not texts:
        raise Refused("request", "at least one --request is required")
    if len(texts) > MAX_REQUESTS:
        raise Refused("request", f"more than {MAX_REQUESTS} --request options; nothing is sent")
    requests = []
    for number, text in enumerate(texts, 1):
        if type(text) is not str:
            raise Refused("request", f"--request {number} is not text")
        parts = text.split(";")
        dataset_id = parts[0]
        if DATASET_ID.fullmatch(dataset_id) is None:
            raise Refused("request", f"--request {number}: the dataset id is not [A-Z]-[A-Z][0-9]{{4}}-[0-9]{{3}} "
                                     "(value not shown)")
        found: dict = {}
        last = -1
        for part in parts[1:]:
            name, sep, value = part.partition("=")
            if not sep or name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last:
                raise Refused("request", f"--request {number} is not <dataset_id>[;<part>=<value>]... with the parts "
                                         "in the order of REQUEST_PARTS, each at most once (value not shown)")
            last = REQUEST_PARTS.index(name)
            if name in _LIST_PARTS:
                found[name] = _names(value)
            elif name in _NUMBER_PARTS:
                if _DECIMAL.fullmatch(value) is None:
                    raise Refused("request", f"--request {number}: {name} is not a plain decimal number "
                                             "(value not shown)")
                found[name] = int(value)
            else:
                found[name] = value
        query = {_SRC7_PARAMETERS[name]: found[name] for name in REQUEST_PARTS[2:] if name in found}
        request = Request(dataset_id, found.get("LocationName", ()), found.get("ElementName", ()), query)
        try:  # SRC-7: SRC-1's own check of the further values (sends nothing): no failure once sending began
            _request_url(request.dataset_id, **request.query)
        except (TypeError, ValueError):
            raise Refused("request", f"--request {number} has a value SRC-1 refuses (value not shown)") from None
        requests.append(request)
    return tuple(requests)


def _inside_or_equal(path: Path, directory: Path) -> bool:
    child = os.path.normcase(str(path))
    parent = os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:  # different drives
        return False


def check_raw_dir(text, repo_root: Path) -> Path:
    """`--raw-dir`: an existing, empty directory outside the repository."""
    if type(text) is not str or not text:
        raise Refused("raw_dir", "--raw-dir is required")
    path = Path(text).resolve()
    if _inside_or_equal(path, Path(repo_root)) or _inside_or_equal(path, REPO_ROOT):
        raise Refused("raw_dir", "--raw-dir is inside the repository; the raw replies stay outside it")
    if not path.is_dir():
        raise Refused("raw_dir", "--raw-dir is not an existing directory")
    with os.scandir(path) as entries:
        if next(entries, None) is not None:
            raise Refused("raw_dir", "--raw-dir is not empty")
    return path


def check_summary_out(text, repo_root: Path) -> Path:
    """`--summary-out`: a new `.json` file directly in `experiments/cwa_probe/results/`."""
    if type(text) is not str or not text:
        raise Refused("summary_out", "--summary-out is required")
    given = Path(text)
    path = (given if given.is_absolute() else Path(repo_root) / given).resolve()
    results = Path(repo_root).joinpath(*RESULTS_DIRECTORY).resolve()
    if os.path.normcase(str(path.parent)) != os.path.normcase(str(results)) or path.suffix != ".json":
        raise Refused("summary_out", "--summary-out is not a .json file in experiments/cwa_probe/results/")
    if path.exists() or path.is_symlink():
        raise Refused("summary_out", "--summary-out already exists; the summary is written once, to a new file")
    return path


def check_key_env_name(text) -> str:
    """`--key-env-name`: one environment variable name, not an Anthropic one."""
    if type(text) is not str or _KEY_ENV_NAME.fullmatch(text) is None:
        raise Refused("key_env_name", "--key-env-name is not an environment variable name (value not shown)")
    if text.upper().startswith("ANTHROPIC"):
        raise Refused("key_env_name", "--key-env-name names an Anthropic variable; only the CWA key is sent to the CWA")
    return text


def load_key(name: str, repo_root: Path, environ: Mapping[str, str]) -> str | None:
    """The value of the one variable `name`: from `environ` when set and not empty, otherwise from the
    line `name=value` of `repo_root/.env`. No other variable is used; the value is returned only."""
    value = environ.get(name)
    if value:
        return value
    env_file = Path(repo_root) / ".env"
    if not env_file.is_file():
        return None
    try:
        lines = env_file.read_bytes().decode("utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return None
    for line in lines:
        variable, sep, text = line.strip().partition("=")
        if sep and variable.strip() == name:
            text = text.strip().strip('"').strip("'")
            return text or None
    return None


# ================================================================ the key scan (CL-SRC-4)

def key_forms(key: str) -> tuple[str, ...]:
    """The key as is, URL-encoded (`quote` and `quote_plus`, with and without "/" kept, hex in upper
    and lower case) and as a JSON string body (with "/" also as "\\/")."""
    forms = {key}
    for safe in ("", "/"):
        for encoded in (quote(key, safe=safe), quote_plus(key, safe=safe)):
            forms.add(encoded)
            forms.add(_HEX.sub(lambda match: match.group(0).lower(), encoded))
    escaped = json.dumps(key)[1:-1]
    forms.update((escaped, escaped.replace("/", "\\/")))
    return tuple(sorted(forms))


def _strings(value):
    """Every string of a parsed reply, object keys included, at any depth (iterative)."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            yield item
        elif isinstance(item, dict):
            for name, child in item.items():
                yield name
                stack.append(child)
        elif isinstance(item, list):
            stack.extend(item)


def _holds_key(raw: bytes, forms: tuple[str, ...], data) -> bool:
    """Whether the bytes, or any decoded JSON string of `data` (keys included), hold one of the forms."""
    if any(form.encode("utf-8") in raw for form in forms):
        return True
    return any(form in text for text in _strings(data) for form in forms)


# ================================================================ the structure summary (§4.3)

def _text(value):
    """A name, code or time text kept in the summary: a string of at most `MAX_TEXT` characters
    without a control character; anything else is None."""
    if isinstance(value, str) and len(value) <= MAX_TEXT and not _has_control(value):
        return value
    return None


def _type_name(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def _key_tree(value, depth: int = 0):
    """Key names and types only: an object is a dict of its keys, an array is a list of its first
    item's tree (empty for an empty array), any other value is its type name."""
    if isinstance(value, dict):
        if depth >= MAX_DEPTH:
            return "<too deep>"
        tree: dict = {}
        for number, (name, item) in enumerate(value.items()):
            if number >= MAX_KEYS:
                tree["<more keys>"] = len(value) - MAX_KEYS
                break
            label = _text(name)
            tree[label if label is not None else f"<omitted key {number}>"] = _key_tree(item, depth + 1)
        return tree
    if isinstance(value, list):
        if depth >= MAX_DEPTH:
            return "<too deep>"
        return [_key_tree(value[0], depth + 1)] if value else []
    return _type_name(value)


def _objects(value):
    """Every object in the reply, in document order (depth-first), at most `MAX_DEPTH` deep."""
    stack = [(value, 0)]
    while stack:
        item, depth = stack.pop()
        if depth > MAX_DEPTH:
            continue
        if isinstance(item, dict):
            yield item
            stack.extend((child, depth + 1) for child in reversed(list(item.values())))
        elif isinstance(item, list):
            stack.extend((child, depth + 1) for child in reversed(item))


def _field(obj: dict, names: tuple[str, ...]):
    """The value of the first key of `obj` whose lower-case form is one of `names` (absent: a marker)."""
    for name, value in obj.items():
        if isinstance(name, str) and name.lower() in names:
            return True, value
    return False, None


def _code(value):
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    return _text(value)


def _locations(data) -> dict | None:
    """CL-SRC-9: None when no object of the reply has a location name key (not found is never 0)."""
    found = [obj for obj in _objects(data) if _field(obj, _LOCATION_NAME_KEYS)[0]]
    if not found:
        return None  # CL-SRC-9: no location name key in the reply
    first = [{"name": _text(_field(obj, _LOCATION_NAME_KEYS)[1]), "code": _code(_field(obj, _LOCATION_CODE_KEYS)[1])}
             for obj in found[:MAX_LOCATIONS_SHOWN]]
    return {"count": len(found), "first": first}


def _instant(value):
    text = _text(value)
    if text is None:
        return None
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def _extreme(points, pick):
    """The text of the earliest (`min`) or latest (`max`) parsed time; None when there is none, or
    when times with and without an offset are mixed (they cannot be ordered)."""
    parsed = [(moment, text) for moment, text in points if moment is not None]
    if not parsed or len({moment.utcoffset() is None for moment, _ in parsed}) > 1:
        return None
    return pick(parsed, key=lambda pair: pair[0])[1]


def _elements(data) -> list[dict] | None:
    """CL-SRC-9: None when no object of the reply has an element name key; an element's `periods`
    is None when it has no entry with both a start and an end time key (not found is never [])."""
    by_name: dict = {}
    for obj in _objects(data):
        present, name = _field(obj, (_ELEMENT_NAME_KEY,))
        if not present:
            continue
        label = _text(name)
        if label not in by_name:
            if len(by_name) >= MAX_ELEMENTS:
                continue
            by_name[label] = {"periods": Counter(), "starts": [], "ends": []}
        slot = by_name[label]
        for entry in _objects(obj):
            has_start, start = _field(entry, ("starttime",))
            has_end, end = _field(entry, ("endtime",))
            if not (has_start and has_end):
                continue
            begin, finish = _instant(start), _instant(end)
            seconds = None
            if begin is not None and finish is not None and (begin.utcoffset() is None) == (finish.utcoffset() is None):
                seconds = int((finish - begin).total_seconds())
            slot["periods"][seconds] += 1
            slot["starts"].append((begin, _text(start)))
            slot["ends"].append((finish, _text(end)))
    if not by_name:
        return None  # CL-SRC-9: no element name key in the reply
    out = []
    for label, slot in by_name.items():
        periods = sorted(slot["periods"].items(), key=lambda pair: (pair[0] is None, pair[0] or 0))
        listed = [{"seconds": seconds, "count": count} for seconds, count in periods]
        out.append({"name": label, "periods": listed if listed else None,  # CL-SRC-9: no time entry found
                    "earliest_start": _extreme(slot["starts"], min), "latest_end": _extreme(slot["ends"], max)})
    return out


def _day(value):
    text = _text(value)
    if text is None:
        return None
    try:
        return datetime.combine(date.fromisoformat(text), datetime.min.time())
    except ValueError:
        return None


def _sun(data):
    """Objects with a `date` key and a key that names sunrise or sunset: their field names and the
    range of their dates. None when the reply has no such object."""
    fields: list[str] = []
    days = []
    for obj in _objects(data):
        present, day = _field(obj, ("date",))
        if not present:
            continue
        if not any(isinstance(name, str) and any(mark in name.lower() for mark in _SUN_MARKS) for name in obj):
            continue
        for name in obj:
            label = _text(name)
            if label is not None and label not in fields and len(fields) < MAX_KEYS:
                fields.append(label)
        days.append((_day(day), _text(day)))
    if not fields:
        return None
    return {"fields": fields, "date_first": _extreme(days, min), "date_last": _extreme(days, max)}


def summarize_reply(response: CwaResponse, data) -> dict:
    """§4.3 for one reply: size and SHA-256, the key tree, the locations, the elements, sun data."""
    return {"size_bytes": len(response.raw), "sha256": response.sha256, "key_tree": _key_tree(data),
            "locations": _locations(data), "elements": _elements(data), "sun": _sun(data)}


def _success_value(value):
    """CL-SRC-2: the recorded `success` value (a JSON scalar of at most `MAX_TEXT` characters, or
    its type)."""
    if value is None or isinstance(value, (bool, int, float)):
        return value
    text = _text(value)
    return text if text is not None else {"type": _type_name(value)}


# ================================================================ the run

def _probe(client: CwaClient, requests: tuple[Request, ...], raw_dir: Path, forms: tuple[str, ...]) -> dict:
    replies = []
    stopped = None
    sent = 0
    for index, request in enumerate(requests, 1):
        entry: dict = {"request": request.as_summary(index)}
        replies.append(entry)
        result = client.fetch(request.dataset_id, location_names=request.location_names,
                              element_names=request.element_names, **request.query)
        sent += 1
        data = None
        if not isinstance(result, CwaFailure):
            try:
                data = parse_strict_json(result.raw)  # SRC-1 returns a CwaResponse only for strict JSON
            except ValueError:
                result = CwaFailure("not_json")
        if isinstance(result, CwaFailure):
            entry["status"] = result.reason
        elif _holds_key(result.raw, forms, data):
            entry["status"] = "key_echoed"
        else:
            success_present = isinstance(data, dict) and "success" in data
            try:
                with open(raw_dir / f"{index:02d}-{request.dataset_id}.json", "xb") as handle:
                    handle.write(result.raw)
            except OSError:
                entry["status"] = "raw_not_written"
            else:
                if success_present and data["success"] != "true":
                    entry["status"] = "success_not_true"
                    entry["success"] = _success_value(data["success"])
                else:
                    try:
                        structure = summarize_reply(result, data)
                    except Exception:  # noqa: BLE001 - a probe defect; nothing of it is kept
                        entry["status"] = "summary_error"
                    else:
                        entry["status"] = "ok"
                        entry.update(structure)
        if entry["status"] != "ok":
            stopped = {"request": index, "reason": entry["status"], "note": STOP_NOTES[entry["status"]]}
            break
    return {"title": TITLE, "statement": STATEMENT, "requests_planned": len(requests), "requests_sent": sent,
            "stopped": stopped, "replies": replies}


def _print(text: str, stream) -> None:
    try:
        stream.write(text)
    except UnicodeEncodeError:
        stream.write(text.encode("ascii", "backslashreplace").decode("ascii"))
    stream.flush()


def run(argv=None, *, repo_root: Path = REPO_ROOT, environ: Mapping[str, str] | None = None, opener=None,
        stdout=None, stderr=None) -> int:
    """The program (see the module text). `repo_root`, `environ` and `opener` are for tests with a
    synthetic repository, environment and transport; the command line passes none of them."""
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    environ = os.environ if environ is None else environ
    repo_root = Path(repo_root)
    try:
        args = _parser().parse_args(sys.argv[1:] if argv is None else list(argv))
        requests = check_requests(args.request)
        raw_dir = check_raw_dir(args.raw_dir, repo_root)
        summary_path = check_summary_out(args.summary_out, repo_root)
        name = check_key_env_name(args.key_env_name)
        key = load_key(name, repo_root, environ)
        if key is None:
            raise Refused("no_key", "no value for --key-env-name in the environment or the repository root's .env; "
                                    "nothing is sent")
        forms = key_forms(key)
        if any(form in text for request in requests for text in request.texts() for form in forms):
            raise Refused("key_in_request", "a --request holds the key; it would be in the URL, so nothing is sent")
        try:
            client = CwaClient(key, opener=opener)
        except (TypeError, ValueError):
            raise Refused("key_invalid", "the key is not 1 to 512 visible ASCII characters (value not shown); "
                                         "nothing is sent") from None
        del key
    except Refused as refusal:
        _print(f"refused: {refusal.text}\n", err)
        return 2

    summary = _probe(client, requests, raw_dir, forms)
    text = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    if any(form in candidate for candidate in (text, json.dumps(summary)) for form in forms):
        _print("key_echoed\n", err)
        return 1
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    written = True
    try:
        with open(summary_path, "x", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except OSError:
        written = False
    _print(text, out)
    stopped = summary["stopped"]
    if stopped is not None:
        if stopped["reason"] == "key_echoed":
            _print("key_echoed\n", err)
        else:
            _print(f"stopped: request {stopped['request']} of {summary['requests_planned']}: {stopped['reason']}; "
                   "no further request was sent; route to the Design Authority (SPEC-SRC 5.4, CL-SRC-3)\n", err)
    if not written:
        _print("the summary file could not be created (it is printed above only)\n", err)
        return 1
    return 0 if stopped is None else 1


def main(argv=None) -> int:
    return run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
