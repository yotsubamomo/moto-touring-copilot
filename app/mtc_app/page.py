"""The page (SPEC-APP v1 PG-1 to PG-5, PF-1 to PF-6; APP-2).

`render(backend, demo=None)` draws the one page for both entry points from the `AppBackend` seam
(BE-1) only. The product entry passes `ProductBackend()`; the demo entry passes its `DemoBackend` and
a `DemoPanel` with the demo cases (CL-APP-10: the demo controls of PG-4, FI-6, FI-7, the fixed date
of CL-APP-9 and TX-APP-DEMO-SCRIPT come with the panel). Only the 「模擬」 label of PG-3 depends on
`backend.mode`.

From top to bottom (PG-1): the title and the data labels (PG-3); the demo banner and controls
(PG-4); the Profile block (PF-1 to PF-5); the Trip Planner (FI-*, PF-6); the planning progress
(SS-6); the clarification (SS-3); the route block (RS-3, APP-3); the stale notice (SS-5); the two
tabs, Trip Result first.

The result area of a `run.PlanOutcome` is `render_plan_result` below, the interface APP-3 replaces
with `mtc_app.results.render_plan_result` (only that call); in APP-2 it shows TX-APP-IDLE. The page
decides nothing about a plan (DD-APP-4): every value it shows comes from the outcome or the result.
Only standard Streamlit 1.67.0 elements; no custom HTML, CSS or JavaScript; `st.success` is not used.
"""
from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from moto_copilot.plan import fmt_km
from moto_copilot.plan.tables import CATEGORY_NAMES
import moto_copilot.planner.run as run

from . import form as F
from . import session as S
from . import texts as T

K_DEMO_SELECT = "mtc-demo-select"
K_DEMO_LOAD = "mtc-demo-load"


@dataclass(frozen=True, slots=True)
class DemoChoice:
    """One demo case for the controls of PG-4: its code, its label and its `preset` (FI-* values)."""

    case_id: str
    label: str
    preset: object

    def __repr__(self) -> str:
        return f"DemoChoice(case_id={self.case_id!r})"


@dataclass(frozen=True, slots=True)
class DemoPanel:
    """PG-4: the demo controls the demo entry passes to `render` (the product entry passes none)."""

    choices: tuple[DemoChoice, ...]

    @classmethod
    def of(cls, cases) -> DemoPanel:
        return cls(tuple(DemoChoice(c.case_id, c.label, c.preset) for c in cases))

    def current(self, case_id) -> DemoChoice:
        """The choice of the session's demo case; the first choice when none is loaded (DM-6)."""
        if case_id is None:
            return self.choices[0]
        found = [c for c in self.choices if c.case_id == case_id]
        if len(found) != 1:
            raise ValueError("the session's demo case is not one of the demo choices")
        return found[0]

    def __repr__(self) -> str:
        return f"DemoPanel(n_choices={len(self.choices)})"


# ================================================================ PG-3, PG-4

def badge(spec: tuple[str, str]) -> None:
    label, color = spec
    st.badge(label, color=color)


def data_mode_label(result: dict | None, snapshot_on: bool) -> tuple[str, str]:
    """PG-3: the label of the result's `adopted_conditions.data_mode`; without a result, the
    Snapshot Mode switch (the next plan)."""
    if result is not None:
        mode = result["adopted_conditions"]["data_mode"]
        if mode == "snapshot":
            return T.LABEL_SNAPSHOT
        if mode == "live":
            return T.LABEL_LIVE
        raise ValueError("the result has a data mode the page does not know")
    return T.LABEL_SNAPSHOT if snapshot_on else T.LABEL_LIVE


def _load_case(panel: DemoPanel) -> None:
    """PG-4 (the callback of the load button): the case code, its preset in the fields, no result."""
    ss = st.session_state
    chosen = ss.get(K_DEMO_SELECT)
    found = [c for c in panel.choices if c.case_id == chosen]
    if len(found) != 1:
        return
    choice = found[0]
    preset = choice.preset
    S.clear_result()
    ss[S.DEMO_CASE] = choice.case_id
    ss[F.K_TEXT] = preset.free_text
    ss[F.K_DATE] = preset.plan_date
    ss[F.K_EARLIEST] = preset.earliest_departure
    ss[F.K_DEADLINE] = preset.latest_arrival
    ss[F.K_FUEL] = preset.start_fuel_pct
    ss[F.K_TRIP] = F.trip_label(preset.trip_type)


def render_demo_panel(panel: DemoPanel) -> None:
    """PG-4: TX-APP-DEMO-BANNER, then the case selection and the load button (no plan is made)."""
    st.info(T.TX_APP_DEMO_BANNER)
    labels = {c.case_id: c.label for c in panel.choices}
    st.selectbox(T.TX_APP_DEMO_CASE, [c.case_id for c in panel.choices],
                 format_func=lambda case_id: labels[case_id], key=K_DEMO_SELECT)
    st.button(T.TX_APP_DEMO_LOAD, key=K_DEMO_LOAD, on_click=_load_case, args=(panel,))


# ================================================================ PF-1 to PF-5

def _count_text(value) -> str:
    return T.LABEL_NONE if value is None else str(value)


def render_profile(summary) -> None:
    """PF-1 to PF-5: the coverage summary (or TX-APP-PROFILE-NOT-SET), no upload, the privacy note."""
    with st.expander(T.TX_PROFILE_TITLE, expanded=summary is None):
        if summary is None:
            st.info(T.TX_APP_PROFILE_NOT_SET)
        else:
            columns = st.columns(3)
            columns[0].metric(T.LABEL_METRIC_TRIPS, summary.n_trips)
            columns[1].metric(T.LABEL_METRIC_SEGMENTS, summary.n_segments)
            km = T.LABEL_NONE if summary.total_km is None else fmt_km(summary.total_km * 1000)
            columns[2].metric(T.LABEL_METRIC_KM, km)
            st.table([{T.LABEL_COL_CATEGORY: CATEGORY_NAMES[c.category],
                       T.LABEL_COL_SEGMENTS: str(c.n_segments),
                       T.LABEL_COL_TRIPS: _count_text(c.n_trips),
                       T.LABEL_COL_ENOUGH: T.LABEL_ENOUGH if c.sufficient else T.LABEL_NOT_ENOUGH}
                      for c in summary.categories], hide_index=True)
            if summary.n_trips == 0:
                st.info(T.TX_U6_NO_GPX)
            elif all(c.sufficient for c in summary.categories):
                st.info(T.TX_U6_ALL_ENOUGH)
            else:
                for c in summary.categories:
                    if not c.sufficient:
                        st.warning(T.u6_category_short(CATEGORY_NAMES[c.category], c.n_segments,
                                                       summary.min_segments))
        st.caption(T.TX_APP_PROFILE_UPLOAD_PENDING)
        st.caption(T.TX_U7)


# ================================================================ the result area

def render_plan_result(result: dict, result_meta, *, mode: str, route_area, trip_tab,
                       validation_tab) -> None:
    """The result area of a `run.PlanOutcome` (RS-*). APP-2 keeps only its place: TX-APP-IDLE in
    both tabs; APP-3 replaces this one call with `mtc_app.results.render_plan_result`."""
    trip_tab.info(T.TX_APP_IDLE)
    validation_tab.info(T.TX_APP_IDLE)


def _result_of(outcome) -> dict | None:
    return outcome.result if isinstance(outcome, run.PlanOutcome) else None


def render_outcome(outcome, backend, route_area, trip_slot, validation_slot, progress) -> None:
    """SS-8 for the outcomes that are not a plan; the result area for a `run.PlanOutcome` (ER-1)."""
    if isinstance(outcome, run.PlanOutcome):
        failed = False
        try:
            render_plan_result(outcome.result, S.stored(S.RESULT_META), mode=backend.mode,
                               route_area=route_area, trip_tab=trip_slot.container(),
                               validation_tab=validation_slot.container())
        except Exception:  # noqa: BLE001 - ER-1: nothing of the exception is kept or shown
            failed = True
        if failed:
            route_area.empty()
            S.clear_result()
            progress.error(T.TX_APP_INTERNAL)
            trip_slot.info(T.TX_APP_IDLE)
            validation_slot.info(T.TX_APP_IDLE)
        return
    for slot in (trip_slot, validation_slot):
        if isinstance(outcome, (run.PlannerUnavailable, run.RefuelUnsupported, run.BreakBlocked)):
            slot.info(T.TX_APP_NO_PLAN)
        elif isinstance(outcome, run.PreparationFailed):
            slot.error(outcome.message)
        elif isinstance(outcome, S.NotReady):
            slot.warning(S.not_ready_text(outcome))
        else:
            slot.info(T.TX_APP_IDLE)


# ================================================================ PG-1

def render(backend, demo: DemoPanel | None = None) -> None:
    """PG-1 (see the module text)."""
    st.set_page_config(page_title=T.TX_APP_TITLE, layout="centered")
    demo_date = None
    if demo is not None:                                                # CL-APP-9
        demo_date = demo.current(st.session_state.get(S.DEMO_CASE)).preset.plan_date
    F.init_defaults(backend, demo, demo_date)
    notes = S.RunNotes()
    S.cancel_if_changed(F.current_values(), notes)                     # SS-7

    st.title(T.TX_APP_TITLE)                                            # (1)
    labels = st.container(horizontal=True)
    if demo is not None:
        render_demo_panel(demo)
    render_profile(backend.profile_summary())                          # (2)
    st.header(T.LABEL_PLANNER)                                          # (3)
    slots = F.render_fields(backend, demo)
    values = F.current_values()
    progress = st.container()                                           # (4)
    if slots.plan_clicked:
        S.plan(backend, values, progress, notes)
    clarify_area = st.empty()                                           # (5)
    S.render_clarification(clarify_area, progress, notes)
    route_area = st.empty()                                             # (6)
    stale_area = st.empty()                                             # (7)
    trip_tab, validation_tab = st.tabs(list(T.TAB_NAMES))              # (8)
    trip_slot, validation_slot = trip_tab.empty(), validation_tab.empty()

    outcome = S.stored(S.OUTCOME)
    render_outcome(outcome, backend, route_area, trip_slot, validation_slot, progress)
    outcome = S.stored(S.OUTCOME)
    reason = S.stale_reason(values)
    if reason is not None:
        stale_area.warning(reason)

    F.show_errors(slots, tuple(notes.field_errors))                    # FI-5
    with slots.by_field["free_text"]:                                  # SS-8
        for text in S.form_messages(outcome):
            st.error(text)
    result = _result_of(outcome)
    if result is not None:                                              # FI-3: U-9
        origin = result["adopted_conditions"]["route_request"]["origin"]
        if isinstance(origin, dict) and origin.get("kind") == "start_anchor":
            slots.deadline_note.caption(T.TX_U9)
    with labels:                                                        # PG-3
        badge(data_mode_label(result, values.snapshot))
        if backend.mode == "demo":
            badge(T.LABEL_SIMULATED)
