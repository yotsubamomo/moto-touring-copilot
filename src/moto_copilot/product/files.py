"""The Rider Profile file and the anchor file of the formal entry (SPEC-CONF DD-CONF-3; CONF-1).

Both files are strict JSON in UTF-8 with no repeated key and no `NaN` or `Infinity`, and every key set
is closed:

    {"format": "moto-rider-profile/1", "version", "tank_capacity_l", "consumption_l_per_100km",
     "reserve_pct", "refuel_duration_min", "default_break_interval_min",
     "default_break_duration_min", "start_anchor": {"ref_id", "name"} or null}

    {"format": "moto-anchors/1", "anchors_version": "ANCH-v<N>",
     "anchors": {ref_id: {"lat": number, "lon": number}, ...}}

- `load_rider_profile(raw)` gives a `planner.profile.RiderProfile`; its values are checked by
  `RiderProfile` itself (PD-PRO), and `start_anchor` becomes a `PlaceOption` of kind `start_anchor`
  (a code and a name only).
- `load_anchors(raw)` gives `Anchors`, a read-only mapping `ref_id -> {"lat", "lon"}` with the values
  exactly as written (no conversion: the fingerprints of `routing.request_key` are those of the
  file's values, CL-CONF-2). Each `ref_id` passes `check_ref_id` (SC-1); `lat` is in [-90, 90] and
  `lon` in [-180, 180], both finite numbers; each item has exactly these two keys. The anchor file
  may hold the start anchor's coordinates, so it is read only from the path the caller gives (it is
  not part of the repository).

Any departure from a format rejects the whole file with `ProfileFileError` or `AnchorsError`, whose
message is fixed for the broken rule and carries no value, coordinate, name or path of the input,
and no chained exception. The `repr` of `Anchors` shows counts only. Nothing here opens a file,
reads an environment variable, makes a network request or writes a log: the caller passes the bytes.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping
from types import MappingProxyType

from ..planner.profile import PlaceOption, RiderProfile, check_ref_id

__all__ = [
    "ANCHORS_FILE_KEYS",
    "ANCHORS_FORMAT",
    "ANCHORS_MESSAGES",
    "PROFILE_FILE_KEYS",
    "PROFILE_FORMAT",
    "PROFILE_MESSAGES",
    "START_ANCHOR_KEYS",
    "Anchors",
    "AnchorsError",
    "ProfileFileError",
    "load_anchors",
    "load_rider_profile",
]

PROFILE_FORMAT = "moto-rider-profile/1"
PROFILE_FILE_KEYS = frozenset(("format", "version", "tank_capacity_l", "consumption_l_per_100km",
                               "reserve_pct", "refuel_duration_min", "default_break_interval_min",
                               "default_break_duration_min", "start_anchor"))
START_ANCHOR_KEYS = frozenset(("ref_id", "name"))

ANCHORS_FORMAT = "moto-anchors/1"
ANCHORS_FILE_KEYS = frozenset(("format", "anchors_version", "anchors"))
ANCHOR_KEYS = frozenset(("lat", "lon"))
_ANCHORS_VERSION = re.compile(r"ANCH-v[1-9][0-9]*")

PROFILE_MESSAGES = MappingProxyType({
    "bytes": "the Rider Profile file must be given as bytes",
    "not_utf8": "the Rider Profile file is not UTF-8",
    "not_json": "the Rider Profile file is not strict JSON",
    "duplicate_key": "the Rider Profile file has a repeated key",
    "file_keys": "the Rider Profile file must have exactly the keys of moto-rider-profile/1",
    "format": "the Rider Profile format must be moto-rider-profile/1",
    "start_anchor": "start_anchor must be null or an object with exactly ref_id and name",
    "values": "the Rider Profile values do not form a valid RiderProfile (PD-PRO)",
})
"""The fixed message of each rule (`ProfileFileError.rule`). No message carries an input value."""

ANCHORS_MESSAGES = MappingProxyType({
    "bytes": "the anchor file must be given as bytes",
    "not_utf8": "the anchor file is not UTF-8",
    "not_json": "the anchor file is not strict JSON",
    "duplicate_key": "the anchor file has a repeated key",
    "file_keys": "the anchor file must have exactly the keys format, anchors_version and anchors",
    "format": "the anchor file format must be moto-anchors/1",
    "anchors_version": "anchors_version must be ANCH-v followed by a positive integer",
    "anchors": "anchors must be an object",
    "ref_id": "every anchor ref_id must be 1 to 64 characters without control characters",
    "anchor_keys": "every anchor must have exactly the keys lat and lon",
    "lat": "every anchor lat must be a finite number from -90 to 90",
    "lon": "every anchor lon must be a finite number from -180 to 180",
})
"""The fixed message of each rule (`AnchorsError.rule`). No message carries an input value."""


class ProfileFileError(ValueError):
    """A Rider Profile file that breaks DD-CONF-3 (1). `rule` names the rule; the message is
    `PROFILE_MESSAGES[rule]`."""

    def __init__(self, rule: str) -> None:
        super().__init__(PROFILE_MESSAGES[rule])
        self.rule = rule

    def __repr__(self) -> str:
        return f"ProfileFileError(rule={self.rule!r})"


class AnchorsError(ValueError):
    """An anchor file that breaks DD-CONF-3 (2). `rule` names the rule; the message is
    `ANCHORS_MESSAGES[rule]`."""

    def __init__(self, rule: str) -> None:
        super().__init__(ANCHORS_MESSAGES[rule])
        self.rule = rule

    def __repr__(self) -> str:
        return f"AnchorsError(rule={self.rule!r})"


# ================================================================ strict JSON (shared with config)

class _RepeatedKey(Exception):
    pass


class _Constant(Exception):
    pass


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise _RepeatedKey
        out[key] = value
    return out


def _reject_constant(_text: str):
    raise _Constant  # NaN, Infinity, -Infinity


def strict_json(raw: bytes) -> tuple[object, str | None]:
    """`(value, None)` for strict UTF-8 JSON without a repeated key or a `NaN`/`Infinity` constant;
    otherwise `(None, rule)` with the rule `not_utf8`, `not_json` or `duplicate_key`. Internal helper
    of this package: the caller raises its own error outside any `except` block, so no exception is
    chained."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "not_utf8"
    rule = None
    try:
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant), None
    except _RepeatedKey:
        rule = "duplicate_key"
    except (_Constant, json.JSONDecodeError, RecursionError, ValueError):
        rule = "not_json"
    return None, rule


def finite_number(value) -> bool:
    """An int or a float (not a bool) that is finite."""
    if type(value) not in (int, float):
        return False
    return math.isfinite(value)


# ================================================================ the Rider Profile file

def _start_anchor(value) -> PlaceOption | None:
    if value is None:
        return None
    if type(value) is not dict or set(value) != START_ANCHOR_KEYS:
        raise ProfileFileError("start_anchor")
    option, failed = None, False
    try:
        option = PlaceOption(ref_id=value["ref_id"], kind="start_anchor", name=value["name"])
    except (TypeError, ValueError):
        failed = True
    if failed:
        raise ProfileFileError("values")
    return option


def load_rider_profile(raw: bytes) -> RiderProfile:
    """Read a Rider Profile file (DD-CONF-3 (1)) from the bytes the caller has read. Any departure
    from the format raises `ProfileFileError` for the whole file."""
    if type(raw) is not bytes:
        raise ProfileFileError("bytes")
    data, rule = strict_json(raw)
    if rule is not None:
        raise ProfileFileError(rule)
    if type(data) is not dict or set(data) != PROFILE_FILE_KEYS:
        raise ProfileFileError("file_keys")
    if type(data["format"]) is not str or data["format"] != PROFILE_FORMAT:
        raise ProfileFileError("format")
    start_anchor = _start_anchor(data["start_anchor"])
    profile, failed = None, False
    try:
        profile = RiderProfile(
            version=data["version"], tank_capacity_l=data["tank_capacity_l"],
            consumption_l_per_100km=data["consumption_l_per_100km"], reserve_pct=data["reserve_pct"],
            refuel_duration_min=data["refuel_duration_min"],
            default_break_interval_min=data["default_break_interval_min"],
            default_break_duration_min=data["default_break_duration_min"], start_anchor=start_anchor)
    except (TypeError, ValueError):
        failed = True
    if failed:
        raise ProfileFileError("values")
    return profile


# ================================================================ the anchor file

class Anchors(Mapping):
    """DD-CONF-3 (2): `ref_id -> {"lat", "lon"}` (read-only), with the values as written in the file.
    `anchors_version` is the file's `ANCH-v<N>`; `version` is the SHA-256 of the file bytes. The
    `repr` shows the count only."""

    __slots__ = ("_items", "anchors_version", "version")

    def __init__(self, items: Mapping, anchors_version: str, version: str) -> None:
        self._items = MappingProxyType({ref_id: MappingProxyType({"lat": item["lat"], "lon": item["lon"]})
                                        for ref_id, item in items.items()})
        self.anchors_version = anchors_version
        self.version = version

    def __getitem__(self, ref_id):
        return self._items[ref_id]

    def __iter__(self):
        return iter(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __repr__(self) -> str:
        return f"Anchors(anchors={len(self._items)})"


def _anchor_ref_id_ok(ref_id) -> bool:
    ok = True
    try:
        check_ref_id(ref_id, "anchor ref_id")
    except (TypeError, ValueError):
        ok = False
    return ok


def load_anchors(raw: bytes) -> Anchors:
    """Read an anchor file (DD-CONF-3 (2)) from the bytes the caller has read. Any departure from the
    format raises `AnchorsError` for the whole file."""
    if type(raw) is not bytes:
        raise AnchorsError("bytes")
    data, rule = strict_json(raw)
    if rule is not None:
        raise AnchorsError(rule)
    if type(data) is not dict or set(data) != ANCHORS_FILE_KEYS:
        raise AnchorsError("file_keys")
    if type(data["format"]) is not str or data["format"] != ANCHORS_FORMAT:
        raise AnchorsError("format")
    version_text = data["anchors_version"]
    if type(version_text) is not str or _ANCHORS_VERSION.fullmatch(version_text) is None:
        raise AnchorsError("anchors_version")
    items = data["anchors"]
    if type(items) is not dict:
        raise AnchorsError("anchors")
    for ref_id, item in items.items():
        if not _anchor_ref_id_ok(ref_id):
            raise AnchorsError("ref_id")
        if type(item) is not dict or set(item) != ANCHOR_KEYS:
            raise AnchorsError("anchor_keys")
        lat, lon = item["lat"], item["lon"]
        if not finite_number(lat) or not -90 <= lat <= 90:
            raise AnchorsError("lat")
        if not finite_number(lon) or not -180 <= lon <= 180:
            raise AnchorsError("lon")
    return Anchors(items, version_text, hashlib.sha256(raw).hexdigest())
