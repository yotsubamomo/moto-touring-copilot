"""The configuration file of the formal entry (SPEC-CONF DD-CONF-2; CONF-1).

The file is strict JSON in UTF-8 with no repeated key and no `NaN` or `Infinity`, and its key set
is closed:

    {"format": "moto-app-config/1", "rider_profile": P, "anchors": P, "vocabulary": P,
     "knowledge": P or null, "profile_store": P, "route_snapshots": P, "town_areas": P,
     "forecast": P, "dusk": P, "road_events": P or null,
     "planner": {"cap_usd": number, "reference": string} or null}

`P` is a non-empty string: an absolute path, or a path relative to **the folder of the
configuration file** (made absolute when the file is loaded, so a later change of the working folder
changes nothing). `~`, environment variables (`$VAR`, `%VAR%`) and wildcards (`*`) are not
expanded: they stay part of the name. `cap_usd` is a finite number greater than 0 (not a bool);
`reference` is a relative path under `docs/governance/records/` (only its form is checked; it is not
opened).

`load_config(path)` opens the configuration file and nothing else: it parses and checks, and does
not open, list or stat any path the file names. Any departure rejects the whole file with
`ConfigError`, whose message is fixed for the rule and carries no path or value (the file being
unreadable is the rule `unreadable`). `AppConfig` is a frozen dataclass whose `repr` shows only
whether each key has a value. The product has no default configuration path: the caller gives it,
and neither the path nor the values are shown on the page (H-1).

Nothing here reads an environment variable, makes a network request or writes a log.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, fields
from pathlib import Path
from types import MappingProxyType

from .files import finite_number, strict_json

__all__ = [
    "CONFIG_FORMAT",
    "CONFIG_KEYS",
    "CONFIG_MESSAGES",
    "NULLABLE_PATH_KEYS",
    "PATH_KEYS",
    "PLANNER_KEYS",
    "REFERENCE_PREFIX",
    "AppConfig",
    "ConfigError",
    "PlannerSetting",
    "load_config",
]

CONFIG_FORMAT = "moto-app-config/1"
PATH_KEYS = ("rider_profile", "anchors", "vocabulary", "knowledge", "profile_store", "route_snapshots",
             "town_areas", "forecast", "dusk", "road_events")
NULLABLE_PATH_KEYS = frozenset(("knowledge", "road_events"))
CONFIG_KEYS = frozenset(("format", *PATH_KEYS, "planner"))
PLANNER_KEYS = frozenset(("cap_usd", "reference"))
REFERENCE_PREFIX = "docs/governance/records/"
_REFERENCE_SEGMENT = re.compile(r"[A-Za-z0-9_.\-]+")

CONFIG_MESSAGES = MappingProxyType({
    "path_type": "load_config takes the configuration file path as a str or a path object",
    "unreadable": "the configuration file cannot be read",
    "not_utf8": "the configuration file is not UTF-8",
    "not_json": "the configuration file is not strict JSON",
    "duplicate_key": "the configuration file has a repeated key",
    "keys": "the configuration file must have exactly the keys of moto-app-config/1",
    "format": "the configuration format must be moto-app-config/1",
    "path": "every path of the configuration must be a non-empty string",
    "nullable_path": "knowledge and road_events must be a non-empty string or null",
    "planner": "planner must be null or an object with exactly cap_usd and reference",
    "cap_usd": "planner.cap_usd must be a finite number greater than 0",
    "reference": "planner.reference must be a relative path under docs/governance/records/",
})
"""The fixed message of each rule (`ConfigError.rule`). No message carries a path or a value."""


class ConfigError(ValueError):
    """A configuration file that breaks DD-CONF-2. `rule` names the rule; the message is
    `CONFIG_MESSAGES[rule]`."""

    def __init__(self, rule: str) -> None:
        super().__init__(CONFIG_MESSAGES[rule])
        self.rule = rule

    def __repr__(self) -> str:
        return f"ConfigError(rule={self.rule!r})"


@dataclass(frozen=True, slots=True, repr=False)
class PlannerSetting:
    """The `planner` part of the configuration: the cap of the `SpendAuthorization` and where the
    authorization is recorded (DD-CONF-14 builds it; nothing here makes one)."""

    cap_usd: float
    reference: str

    def __repr__(self) -> str:
        return "PlannerSetting()"


@dataclass(frozen=True, slots=True, repr=False)
class AppConfig:
    """DD-CONF-2: every path made absolute (relative ones against the configuration file's folder),
    `None` for a null `knowledge` or `road_events`, and the `planner` setting or None."""

    rider_profile: Path
    anchors: Path
    vocabulary: Path
    knowledge: Path | None
    profile_store: Path
    route_snapshots: Path
    town_areas: Path
    forecast: Path
    dusk: Path
    road_events: Path | None
    planner: PlannerSetting | None

    def __repr__(self) -> str:
        parts = ", ".join(f"{f.name}={getattr(self, f.name) is not None}" for f in fields(self))
        return f"AppConfig({parts})"


def _reference_ok(value) -> bool:
    if type(value) is not str or not value.startswith(REFERENCE_PREFIX):
        return False
    segments = value[len(REFERENCE_PREFIX):].split("/")
    return all(_REFERENCE_SEGMENT.fullmatch(s) is not None and s not in (".", "..") for s in segments)


def _planner(value) -> PlannerSetting | None:
    if value is None:
        return None
    if type(value) is not dict or set(value) != PLANNER_KEYS:
        raise ConfigError("planner")
    cap = value["cap_usd"]
    if not finite_number(cap) or not cap > 0:
        raise ConfigError("cap_usd")
    if not _reference_ok(value["reference"]):
        raise ConfigError("reference")
    return PlannerSetting(cap, value["reference"])


def _read(path: Path) -> bytes:
    data, failed = None, False
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except (OSError, ValueError):
        failed = True
    if failed:
        raise ConfigError("unreadable")
    return data


def load_config(path) -> AppConfig:
    """Read and check the configuration file at `path` (DD-CONF-2; see the module text)."""
    if not isinstance(path, (str, os.PathLike)) or isinstance(path, bytes):
        raise ConfigError("path_type")
    folder = Path(os.path.abspath(path)).parent
    data, rule = strict_json(_read(Path(path)))
    if rule is not None:
        raise ConfigError(rule)
    if type(data) is not dict or set(data) != CONFIG_KEYS:
        raise ConfigError("keys")
    if type(data["format"]) is not str or data["format"] != CONFIG_FORMAT:
        raise ConfigError("format")
    paths = {}
    for key in PATH_KEYS:
        value = data[key]
        if value is None and key in NULLABLE_PATH_KEYS:
            paths[key] = None
            continue
        if type(value) is not str or value == "":
            raise ConfigError("nullable_path" if key in NULLABLE_PATH_KEYS else "path")
        given = Path(value)
        paths[key] = given if given.is_absolute() else folder / given
    return AppConfig(**paths, planner=_planner(data["planner"]))
