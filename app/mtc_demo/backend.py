"""The demo backend (SPEC-APP v1 DM-6; APP-1).

`DemoBackend(case_id, *, clock=None)` is the `mtc_app.backend.AppBackend` of the demo entry point:
`mode = "demo"`, `readiness()` is empty, `cases()` gives the DM-4 cases, and `new_context`,
`profile_summary`, `margin_basis`, `form_extras` and `vocabulary_names` follow the chosen case.
`profile_store()` is None: the demo entry has no history store and offers no upload (DD-ING-12).
SPEC-CONF DD-CONF-15 (8): `live_routing` is False (Snapshot Mode stays fixed on, FI-7) and
`read_target_gpx(path_text)` gives the case's `form_extras()` whatever the text (nothing is opened).
`case_id = None` is the first case. `clock` gives the time of a plan (`now()`); by default it is
the current time in `+08:00`.

`new_context` makes a new `LlmPlanner(DemoTransport(case.script))` each time (so every plan has its
own scripted replies) and reuses the other inputs, which are frozen and made once per process
(`fixtures`). Everything is synthetic and every result is simulated: the Planner replies are
scripts, the route is a synthetic snapshot in a temporary directory (DM-2) or synthetic target
GPX bytes, and the tool inputs are invented. No API is called, nothing costs anything, no network
connection is made and nothing is written outside the DM-2 directory.
"""
from __future__ import annotations

from datetime import datetime

from mtc_app.backend import FormExtras, ProfileSummary, profile_summary_from
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.run import PlanContext

from . import fixtures
from .cases import CASES, DemoCase, case_by_id
from .scripted import DemoTransport

__all__ = ["DemoBackend"]


def _raise(error: Exception):
    """Raise `error` with no `__cause__` and no `__context__`."""
    try:
        raise error
    except Exception as same:  # noqa: BLE001 - the same object, raised again with no chain
        same.__cause__ = None
        same.__context__ = None
        same.__suppress_context__ = False
        raise same


def _default_clock() -> datetime:
    return datetime.now(fixtures.PLUS8)


class DemoBackend:
    """DM-6 (see the module text). Read-only after it is made."""

    __slots__ = ("_case", "_clock")
    mode = "demo"
    live_routing = False                                      # DD-CONF-15 (8)

    def __init__(self, case_id: str | None = None, *, clock=None) -> None:
        if case_id is not None and type(case_id) is not str:
            _raise(TypeError("DemoBackend takes a demo case code or None"))
        if clock is not None and not callable(clock):
            _raise(TypeError("DemoBackend.clock must be callable"))
        found, failed = None, False
        try:
            found = case_by_id(case_id)
        except ValueError:
            failed = True
        if failed:
            _raise(ValueError("DemoBackend takes the code of one of its demo cases"))
        object.__setattr__(self, "_case", found)
        object.__setattr__(self, "_clock", clock if clock is not None else _default_clock)

    def __setattr__(self, name, value) -> None:
        _raise(AttributeError("DemoBackend is read-only"))

    # ---------------------------------------------------------------- the cases
    @staticmethod
    def cases() -> tuple[DemoCase, ...]:
        return CASES

    @property
    def case(self) -> DemoCase:
        return self._case

    @property
    def case_id(self) -> str:
        return self._case.case_id

    # ---------------------------------------------------------------- BE-1
    def readiness(self) -> tuple[str, ...]:
        return ()

    def _pace(self) -> fixtures.PaceWorld:
        return fixtures.pace_world(self._case.tools.pace)

    def profile_summary(self) -> ProfileSummary:
        world = self._pace()
        header, categories = world.inputs.header, world.inputs.categories
        return profile_summary_from(dict(header), list(categories), [dict(r) for r in world.rows])

    def profile_store(self) -> None:
        """DD-ING-12 (1): the demo entry offers no history GPX upload (TX-ING-DEMO-NO-UPLOAD)."""
        return None

    def vocabulary_names(self) -> tuple[str, ...]:
        return tuple(option.name for option in fixtures.VOCABULARY.options)

    def margin_basis(self) -> str:
        return self._pace().inputs.header["margin_basis"]

    def form_extras(self) -> FormExtras:
        key = self._case.target_gpx
        if key is None:
            return FormExtras(None, None)
        return FormExtras(fixtures.gpx_ref(key), fixtures.GPX_LABELS[key])

    def read_target_gpx(self, path_text) -> FormExtras:
        """DD-CONF-15 (8): the case's target route GPX; the text of the path field is not used."""
        return self.form_extras()

    def now(self) -> datetime:
        return self._clock()

    def new_context(self, *, request_id: str, now: datetime) -> PlanContext:
        case = self._case
        tools = case.tools
        return PlanContext(
            profile=fixtures.PROFILE,
            vocabulary=fixtures.VOCABULARY,
            planner=LlmPlanner(DemoTransport(case.script)),
            resolve_route=fixtures.DemoResolver(fixtures.snapshot_store(case.snapshot_present),
                                                case.target_gpx),
            pace=self._pace().inputs,
            dusk=fixtures.dusk_input(),
            stations=fixtures.station_inputs(tools.stations),
            road_events=fixtures.road_events_input(tools.road_source),
            rule3=fixtures.demo_rule3(tools.rule3, tools.rule3_raise_at),
            request_id=request_id,
            now=now,
        )

    def __repr__(self) -> str:
        return f"DemoBackend(case_id={self._case.case_id!r})"
