"""The formal entry's backend (SPEC-CONF DD-CONF-8, DD-CONF-9, DD-CONF-14, DD-CONF-15; CONF-5).

`load_backend(config_path, *, env_file=None, client_factory=None, clock=None, route_transport=None)`
builds the
`ConfiguredBackend` of one configuration file, once per process (the entry keeps it with
`st.cache_resource`, R-37-LIVE-1):

1. `env_file` (DD-CONF-14 (1), D-43): when it is given, `keys.load_api_key(env_file)` is called
   first, so that `ANTHROPIC_API_KEY` is in this process's environment if the file has it. The formal
   entry gives `ENTRY_ENV_FILE` (the acceptor's untracked `.env` of the repository root); tests give a
   file of their own temporary folder. The key's value is never read here.
2. The configuration (`config.load_config`): a file that cannot be read or is not valid gives a
   backend whose `readiness()` lists every code of `components.COMPONENT_CODES` (nothing of the reason
   is kept or shown).
3. The components (`components.load_components`, DD-CONF-4).
4. The Planner (DD-CONF-14 (2)): when the configuration has `planner` and the key is set (the
   component `planner` is ready), one `SpendAuthorization(cap_usd, reference)`, one
   `AnthropicTransport(authorization, client_factory=client_factory)` and one `LlmPlanner(transport)`
   are made here and used by every plan of the process; making them fails -> `planner` is not ready.
   `client_factory` is `AnthropicTransport`'s (None: the SDK client, made only at the first call).
   `planner.llm` is imported only here, when a Planner is made.
5. The routing engine (DD-CONF-17, CL-CONF-16 (2), CL-CONF-19 (3)): when the configuration is valid,
   one `routing.ValhallaClient` is made here and used by every plan of the process, with the backend's
   clock (the `clock` given, otherwise the +08:00 clock) as its clock. `route_transport` (None or a
   callable; anything else raises `TypeError`) is its transport; None gives
   `routing.http_transport.valhalla_client(clock=...)` (the HTTPS transport of DD-CONF-17 (1) and (2)),
   imported only here, when that engine is made. A configuration that cannot be read or is not valid
   makes no engine. Making the engine sends nothing.

`ConfiguredBackend` is BE-1 (with ING-3's `profile_store()`) and:

- `readiness()`: the codes that are not ready, in BE-3's order, then `knowledge` (DD-CONF-4).
- `profile_summary()` is None (CL-CONF-4 (3), AC(15)): the page shows the summary of
  `profile_store()` (the components' `history.store.ProfileStore`) with BE-4's rules of `app`.
- `vocabulary_names()`, `place_name(ref_id)` (the vocabulary's name of a place or a road entry,
  DD-CONF-15 (7)) and `margin_basis()` come from the components.
- `live_routing` is True (DD-CONF-9, DD-CONF-17): the page's Snapshot Mode switch can be turned off,
  and a plan in `live` may make new route requests through the engine.
- `read_target_gpx(path_text)` (DD-CONF-8, FI-6): the spaces around the text are taken off; an empty
  text gives `FormExtras(None, None)`; otherwise only that one path is opened (no `~`, environment
  variable or wildcard is expanded, no folder is listed). More than `history.reading.MAX_FILE_BYTES`
  (50 MB) or a file that cannot be read gives `GpxReadError`; otherwise `FormExtras(SHA-256 of the
  bytes, GPX_LABEL)` (a fixed text, never the file name). The bytes are kept in memory only, at most
  one file, until the next reading; `new_context` moves them into the plan's own `GpxHolder`, so they
  live as long as that plan's `PlanContext` (its clarification and `continue_plan` included).
- `form_extras()`: the `FormExtras` of the bytes held now (None for both without them).
- `new_context(request_id=..., now=...)`: a `PlanContext` with the Profile, the vocabulary, the one
  `LlmPlanner`, a `resolver.ProductResolver` (the one engine, the Profile's `start_anchor`, CL-CONF-1,
  and the backend's clock, CL-CONF-19), the
  `PaceInputs` of the current pace table (DD-CONF-5; a changed table raises, fail closed), the four
  placeholders of DD-CONF-11 (6), the knowledge base (or None) and `route_tools.ProductRouteTools`.
- `usage()`: `ledger_for(authorization).totals()` (counts and the estimated cost only; None without
  a Planner). It is for the caller that records the spending; the page does not show it.
- `now()`: the time of a plan in +08:00 (or the `clock` given).

`FormExtras` is BE-5's shape on the product's side (`product` does not import `app`, DD-CONF-1): the
page only reads its two fields. Errors have fixed messages with no path, file name, coordinate, name,
key or setting value; the `repr`s show counts and flags only. Nothing here writes a file, logs, prints
or opens a network connection itself (the Planner's transport does, only when a plan calls the
Planner; the routing engine's transport does, only when a plan in `live` asks it for a new route).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..history.reading import MAX_FILE_BYTES
from ..planner.run import PlanContext
from ..routing import ValhallaClient
from .components import COMPONENT_CODES, Components, load_components
from .config import AppConfig, PlannerSetting, load_config
from .keys import load_api_key
from .resolver import GpxHolder, ProductResolver
from .route_tools import ProductRouteTools, placeholder_tools

__all__ = [
    "ENTRY_ENV_FILE",
    "GPX_LABEL",
    "GPX_READ_REASONS",
    "NOT_READY_ERROR",
    "ConfiguredBackend",
    "FormExtras",
    "GpxReadError",
    "load_backend",
]

PLUS8 = timezone(timedelta(hours=8))

ENTRY_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"
"""D-43: the acceptor's untracked `.env` of the repository root, given by the formal entry only."""

GPX_LABEL = "已讀取指定的目標路線 GPX"
"""TX-CONF-GPX-LABEL (DD-CONF-18; the same text as `app/mtc_app/texts.py`): the label of a target route
GPX read by path, never its file name."""

GPX_READ_REASONS = ("unreadable", "too_large")
NOT_READY_ERROR = "new_context was called while components are missing (BE-1, DD-CONF-15)"
_HEX64 = re.compile(r"[0-9a-f]{64}")


def _raise(error: Exception):
    """Raise `error` with no `__cause__` and no `__context__` (also inside a caller's handler)."""
    try:
        raise error
    except Exception as same:  # noqa: BLE001 - the same object, raised again with no chain
        same.__cause__ = None
        same.__context__ = None
        same.__suppress_context__ = False
        raise same


def _default_clock() -> datetime:
    return datetime.now(PLUS8)


# ================================================================ BE-5 on the product's side

@dataclass(frozen=True, slots=True, repr=False)
class FormExtras:
    """BE-5: `target_gpx_ref` (64 lowercase hex characters) and `target_gpx_label`, or None."""

    target_gpx_ref: str | None = None
    target_gpx_label: str | None = None

    def __post_init__(self) -> None:
        ref, label = self.target_gpx_ref, self.target_gpx_label
        if ref is not None and (type(ref) is not str or _HEX64.fullmatch(ref) is None):
            _raise(ValueError("FormExtras.target_gpx_ref must be 64 lowercase hex characters or None"))
        if label is not None and (type(label) is not str or not label):
            _raise(ValueError("FormExtras.target_gpx_label must be a non-empty str or None"))

    def __repr__(self) -> str:
        return (f"FormExtras(has_target_gpx_ref={self.target_gpx_ref is not None}, "
                f"has_target_gpx_label={self.target_gpx_label is not None})")


@dataclass(frozen=True, slots=True)
class GpxReadError:
    """DD-CONF-8: the target route GPX of the typed path cannot be used: `unreadable` (missing, not a
    file, cannot be read) or `too_large` (more than 50 MB). The page shows TX-CONF-GPX-UNREADABLE and
    does not plan. Nothing of the path is kept."""

    reason: str

    def __post_init__(self) -> None:
        if self.reason not in GPX_READ_REASONS:
            _raise(ValueError("GpxReadError takes a known reason code"))


def _read_gpx(text: str) -> bytes | GpxReadError:
    """Only the one path `text` (as typed, nothing expanded), at most MAX_FILE_BYTES + 1 bytes."""
    data, failed = None, False
    try:
        path = Path(text)
        if path.is_file():
            with path.open("rb") as handle:
                data = handle.read(MAX_FILE_BYTES + 1)
    except (OSError, ValueError):
        failed = True
    if failed or data is None:
        return GpxReadError("unreadable")
    if len(data) > MAX_FILE_BYTES:
        return GpxReadError("too_large")
    return data


# ================================================================ the backend

class ConfiguredBackend:
    """DD-CONF-15 (2) (see the module text). Made by `load_backend`."""

    __slots__ = ("_components", "_authorization", "_planner", "_staged", "_staged_ref", "_clock",
                 "_engine")
    mode = "product"
    live_routing = True                                       # DD-CONF-9, DD-CONF-17 (CONF-7)

    def __init__(self, components: Components | None, *, authorization=None, planner=None, clock=None,
                 engine=None, _token=None) -> None:
        if _token is not _TOKEN:
            _raise(TypeError("use load_backend"))
        self._components = components
        self._authorization = authorization
        self._planner = planner
        self._staged = GpxHolder()
        self._staged_ref: str | None = None
        self._clock = clock if clock is not None else _default_clock
        self._engine = engine

    def __repr__(self) -> str:
        return (f"ConfiguredBackend(configured={self._components is not None}, "
                f"planner={self._planner is not None}, held_gpx={self._staged.held})")

    # ---------------------------------------------------------------- BE-1
    def readiness(self) -> tuple[str, ...]:
        c = self._components
        if c is None:
            return COMPONENT_CODES
        missing = set(c.readiness())
        if self._planner is None:
            missing.add("planner")
        return tuple(code for code in COMPONENT_CODES if code in missing)

    def profile_summary(self) -> None:
        """CL-CONF-4 (3), AC(15): the page shows the summary of `profile_store()` with BE-4 of `app`."""
        return None

    def profile_store(self):
        c = self._components
        return None if c is None else c.store

    def vocabulary_names(self) -> tuple[str, ...] | None:
        c = self._components
        return None if c is None else c.vocabulary_names()

    def place_name(self, ref_id) -> str | None:
        """DD-CONF-15 (7): the vocabulary's name of a place or a road entry, or None."""
        c = self._components
        return None if c is None else c.place_name(ref_id)

    def margin_basis(self) -> str | None:
        c = self._components
        return None if c is None else c.margin_basis()

    def now(self) -> datetime:
        return self._clock()

    # ---------------------------------------------------------------- FI-6, DD-CONF-8
    def read_target_gpx(self, path_text) -> FormExtras | GpxReadError:
        if type(path_text) is not str:
            _raise(TypeError("read_target_gpx takes the text of the path field"))
        self._staged.clear()
        self._staged_ref = None
        text = path_text.strip()
        if text == "":
            return FormExtras(None, None)
        got = _read_gpx(text)
        if type(got) is GpxReadError:
            return got
        self._staged_ref = self._staged.put(got)
        return FormExtras(self._staged_ref, GPX_LABEL)

    def form_extras(self) -> FormExtras:
        if self._staged_ref is None or self._staged.held == 0:
            return FormExtras(None, None)
        return FormExtras(self._staged_ref, GPX_LABEL)

    def _plan_holder(self) -> GpxHolder:
        """The plan's own holder: the bytes read last move into it (DD-CONF-8)."""
        holder = GpxHolder()
        data = self._staged.get(self._staged_ref) if self._staged_ref is not None else None
        if data is not None:
            holder.put(data)
        self._staged.clear()
        self._staged_ref = None
        return holder

    # ---------------------------------------------------------------- DD-CONF-15 (2)
    def new_context(self, *, request_id: str, now: datetime) -> PlanContext:
        c = self._components
        if c is None or self._planner is None:
            _raise(RuntimeError(NOT_READY_ERROR))
        profile = c.profile
        pace = c.pace_inputs()                                # DD-CONF-5: fail closed
        tools = placeholder_tools()                           # DD-CONF-11 (6)
        resolver = ProductResolver(c.snapshot_store, c.anchors, c.vocabulary, self._plan_holder(),
                                   self._engine, start_anchor=profile.start_anchor,   # CL-CONF-1
                                   clock=self._clock)                       # CL-CONF-19
        return PlanContext(profile=profile, vocabulary=c.vocabulary, planner=self._planner,
                           resolve_route=resolver, pace=pace, dusk=tools.dusk, stations=tools.stations,
                           road_events=tools.road_events, rule3=tools.rule3, request_id=request_id,
                           now=now, knowledge=c.knowledge, route_tools=ProductRouteTools(c))

    def usage(self):
        """DD-CONF-14 (3): `ledger_for(authorization).totals()`, or None without a Planner."""
        if self._authorization is None:
            return None
        from ..planner.llm.budget import ledger_for

        return ledger_for(self._authorization).totals()


_TOKEN = object()


def _make_planner(setting: PlannerSetting, client_factory):
    """DD-CONF-14 (2): the process's one authorization, transport and Planner."""
    from ..planner.llm.budget import SpendAuthorization
    from ..planner.llm.steps import LlmPlanner
    from ..planner.llm.transport import AnthropicTransport

    authorization = SpendAuthorization(setting.cap_usd, setting.reference)
    transport = AnthropicTransport(authorization, client_factory=client_factory)
    return authorization, LlmPlanner(transport)


def _make_engine(route_transport, clock):
    """DD-CONF-17, CL-CONF-16 (2): the process's one routing engine; nothing is sent here."""
    if route_transport is None:
        from ..routing.http_transport import valhalla_client

        return valhalla_client(clock=clock)
    return ValhallaClient(route_transport, clock=clock)


def _config_or_none(config_path) -> AppConfig | None:
    config = None
    try:
        config = load_config(config_path)
    except Exception:  # noqa: BLE001 - DD-CONF-15 (1): every component is not ready; nothing is kept
        config = None
    return config


def load_backend(config_path, *, env_file=None, client_factory=None, clock=None,
                 route_transport=None) -> ConfiguredBackend:
    """DD-CONF-15 (1) (see the module text)."""
    if route_transport is not None and not callable(route_transport):
        _raise(TypeError("load_backend route_transport must be callable or None"))
    if clock is not None and not callable(clock):
        _raise(TypeError("load_backend clock must be callable"))
    if client_factory is not None and not callable(client_factory):
        _raise(TypeError("load_backend client_factory must be callable or None"))
    if env_file is not None:
        load_api_key(env_file)
    config = _config_or_none(config_path)
    if config is None:
        return ConfiguredBackend(None, clock=clock, _token=_TOKEN)
    components = load_components(config, now=(clock or _default_clock)())
    authorization, planner, failed = None, None, False
    if config.planner is not None and "planner" not in components.readiness():
        try:
            authorization, planner = _make_planner(config.planner, client_factory)
        except Exception:  # noqa: BLE001 - DD-CONF-14 (4): `planner` is not ready
            failed = True
    if failed:
        authorization, planner = None, None
    engine = _make_engine(route_transport, clock if clock is not None else _default_clock)
    return ConfiguredBackend(components, authorization=authorization, planner=planner, clock=clock,
                             engine=engine, _token=_TOKEN)
