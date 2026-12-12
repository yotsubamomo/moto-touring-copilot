"""The page (SPEC-APP v1 PG-1 to PG-5, PF-1 to PF-6 with SPEC-ING v1 DD-ING-12; APP-2, ING-3).

`render(backend, demo=None)` draws the one page for both entry points from the `AppBackend` seam
(BE-1) only. The product entry passes `ProductBackend()`; the demo entry passes its `DemoBackend` and
a `DemoPanel` with the demo cases (CL-APP-10: the demo controls of PG-4, FI-6, FI-7, the fixed date
of CL-APP-9 and TX-APP-DEMO-SCRIPT come with the panel). Only the 「模擬」 label of PG-3 and the
caption of a backend without a history store (TX-ING-DEMO-NO-UPLOAD or TX-ING-NO-STORE) depend on
`backend.mode`.

From top to bottom (PG-1): the title and the data labels (PG-3); the demo banner and controls
(PG-4); the Profile block (PF-1 to PF-5, DD-ING-12) with, right under it, the progress and the result
of a Profile update; the Trip Planner (FI-*, PF-6); the planning progress (SS-6); the clarification
(SS-3); the route block (RS-3, APP-3); the stale notice (SS-5); the two tabs, Trip Result first.
SPEC-APP v1.1 §14.1 (CR-02 MVP+, Wide) places them, in the same order, in a wide page: a header row
(the brand logo, the title, the data labels) and the brand strip; then Mission Input on the left (a
bordered container: the demo panel to the route block) and Trip Result on the right (the stale
notice and the two tabs; before any outcome the idle art comes before TX-APP-IDLE).

The Profile block (DD-ING-12). Without a history store (`backend.profile_store()` is None) it shows
`backend.profile_summary()` as PF-1 to PF-3 and PF-5 say, with TX-ING-NO-STORE (product) or
TX-ING-DEMO-NO-UPLOAD (demo) in the place of the former upload notice, and no upload element. With a
store it shows the store's summary (`mtc_app.backend.read_profile`; TX_U6_NO_GPX before the first
pace table, TX-ING-BUSY, TX-ING-INCONSISTENT), the upload element (several GPX files, its key holds the
session's counter) and the 「更新 Profile」 button. The button has no callback (CL-APP-13): a press is
handled in the script body, under the block: no file -> TX-ING-NONE-SELECTED and no update;
otherwise `st.status` with TX-ING-STEPS, `mtc_app.backend.update_profile` with the bytes of the files
and `backend.now()`, the counts stored in the session and the counter raised, so the upload element
is drawn again, empty, under a new key (the old key's state is removed). No file name is shown or
kept by the page. The summary is then read again. The `pace_version` of the summary shown is stored
with a result (SS-1); a different version later makes the result stale (TX-ING-STALE-PROFILE, or
TX-ING-STALE-UNREADABLE when the summary cannot be read) or cancels a pending clarification
(TX-ING-CLARIFY-CANCELLED; DD-ING-12 (4), CL-ING-9, CL-ING-10). A refused update shows its fixed
text (TX-ING-INVALID-ROWS for `invalid_rows`, CL-ING-8). Updating the Profile calls no planning function.

TI-APP-ERR-2 (DD-ING-12 (5)): the update, each reading of the summary and the stale check have their
own `try/except Exception`; an exception shows TX-APP-INTERNAL only (nothing of the exception) and
clears the result, so no old result stays on the page without its stale notice.

The result area of a `run.PlanOutcome` is `mtc_app.results.render_plan_result` (APP-3), called as
`render_plan_result` below. The page decides nothing about a plan (DD-APP-4): every value it shows
comes from the outcome or the result. Only standard Streamlit 1.67.0 elements; no custom HTML, CSS or
JavaScript in this module (the drawings of SPEC-APP v1.1 come from `mtc_app.visual`, the only module
that may draw HTML); `st.success` is not used.

SPEC-CONF (CONF-5). The result area also gets the backend's `place_name` (DD-CONF-15 (7): a road's
entry is named from the vocabulary) and whether the formal entry is in fixed Snapshot Mode
(DD-CONF-9: `live_routing` is False, not the demo), so that a `snapshot_missing` route error is
followed by TX-CONF-SNAPSHOT-ONLY. Both are read inside the ER-1 `try` of the result area. The
not-ready text names `knowledge` too (DD-CONF-4: TX-CONF-MISSING after BE-3's seven names).
"""
from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from moto_copilot.plan import fmt_km
from moto_copilot.plan.tables import CATEGORY_NAMES
import moto_copilot.planner.run as run

from . import backend as BE
from . import form as F
from . import session as S
from . import texts as T
from . import visual

K_DEMO_SELECT = "mtc-demo-select"
K_DEMO_LOAD = "mtc-demo-load"
K_PROFILE_UPDATE = "mtc-profile-update"
K_PROFILE_UPLOAD = "mtc-profile-upload-{count}"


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


# ================================================================ PF-1 to PF-5, DD-ING-12

# DD-ING-12 (2): the fixed text of a refused update (`mtc_app.backend.UPDATE_REFUSALS`), each shown
# with `st.warning`; `invalid_rows` is TX-ING-INVALID-ROWS (CL-ING-8). The store is unchanged, so the
# result is kept.
_REFUSAL_TEXTS = {
    "busy": T.TX_ING_BUSY,
    "inconsistent": T.TX_ING_INCONSISTENT,
    "no_timed_segment": T.TX_ING_NO_TIMED,
    "trip_id_exhausted": T.TX_ING_FULL,
    "invalid_rows": T.TX_ING_INVALID_ROWS,
}


def _count_text(value) -> str:
    return T.LABEL_NONE if value is None else str(value)


def _render_summary(summary) -> None:
    """PF-2: the three metrics, the category table and the plain explanation (U-6)."""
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


def _render_read(view, *, has_store: bool) -> None:
    """PF-2, PF-3 and DD-ING-12 (3): the summary, or why there is none."""
    if view.problem == "busy":
        st.warning(T.TX_ING_BUSY)
    elif view.problem == "inconsistent":
        st.warning(T.TX_ING_INCONSISTENT)
    elif view.problem == "internal":
        st.error(T.TX_APP_INTERNAL)
    elif view.summary is not None:
        _render_summary(view.summary)
    elif has_store:
        st.info(T.TX_U6_NO_GPX)                      # a store without a pace table yet
    else:
        st.info(T.TX_APP_PROFILE_NOT_SET)            # PF-3: nothing is set (not a statement on data)


def _read(store) -> BE.ProfileRead:
    """DD-ING-12 (3), (5): the store's summary; any exception clears the result (TI-APP-ERR-2)."""
    view, failed = None, False
    try:
        view = BE.read_profile(store)
    except Exception:  # noqa: BLE001 - TI-APP-ERR-2: nothing of the exception is kept or shown
        failed = True
    if failed:
        S.clear_result()
        return BE.ProfileRead(None, "internal")
    return view


def _uploader(slot, count: int):
    """DD-ING-12 (2): the upload element (several GPX files) under the key of `count`."""
    return slot.file_uploader(T.TX_ING_UPLOAD_LABEL, type=["gpx"], accept_multiple_files=True,
                              key=K_PROFILE_UPLOAD.format(count=count))


def _update(backend, store, files, below) -> bool:
    """DD-ING-12 (2), (5): one press of 「更新 Profile」, under the block. False when no file was
    selected (TX-ING-NONE-SELECTED, the store is not called); True when the store was asked."""
    st.session_state.pop(S.PROFILE_RESULT, None)
    if not files:
        below.warning(T.TX_ING_NONE_SELECTED)
        return False
    slot = below.empty()
    status = slot.status(T.TX_ING_STATUS_RUNNING, expanded=True)
    for step in T.TX_ING_STEPS:
        status.write(step)
    report, failed = None, False
    try:
        report = BE.update_profile(store, [file.getvalue() for file in files], now=backend.now())
    except Exception:  # noqa: BLE001 - TI-APP-ERR-2: nothing of the exception is kept or shown
        failed = True
    if failed:
        slot.empty()
        S.clear_result()
        below.error(T.TX_APP_INTERNAL)
        return True
    label = T.TX_ING_STATUS_DONE if report.changed else T.TX_ING_STATUS_UNCHANGED
    status.update(label=label, state="complete" if report.refusal is None else "error", expanded=False)
    st.session_state[S.PROFILE_RESULT] = report
    return True


def _render_update_result(area, report) -> None:
    """DD-ING-12 (2): TX-ING-RESULT (`st.warning` when a file could not be read, otherwise
    `st.info`), or the fixed text of a refused update. No file name."""
    if report.refusal is None:
        text = T.ing_result(report.added, report.skipped, report.unreadable)
        if report.unreadable:
            area.warning(text)
        else:
            area.info(text)
    else:
        area.warning(_REFUSAL_TEXTS[report.refusal])


def render_profile(backend):
    """PF-1 to PF-5 with DD-ING-12 (see the module text). Returns the `pace_version` of the summary
    shown (None without a pace table; `S.PACE_UNKNOWN` when the store could not be read)."""
    store = BE.profile_store_of(backend)
    if store is None:
        summary = backend.profile_summary()
        with st.expander(T.TX_PROFILE_TITLE, expanded=summary is None):
            _render_read(BE.ProfileRead(summary), has_store=False)
            st.caption(T.TX_ING_DEMO_NO_UPLOAD if backend.mode == "demo" else T.TX_ING_NO_STORE)
            st.caption(T.TX_U7)
        return None if summary is None else summary.pace_version
    ss = st.session_state
    count = ss.setdefault(S.PROFILE_UPLOAD_COUNT, 0)
    view = _read(store)
    with st.expander(T.TX_PROFILE_TITLE, expanded=view.summary is None):
        summary_area = st.container()
        upload_slot = st.empty()
        files = _uploader(upload_slot, count)
        clicked = st.button(T.TX_ING_UPDATE_BUTTON, key=K_PROFILE_UPDATE)
        st.caption(T.TX_U7)
    below = st.container()                                   # DELTA §3.2: right under the block
    if clicked and _update(backend, store, files, below):
        ss.pop(K_PROFILE_UPLOAD.format(count=count), None)   # the old element's files leave the session
        ss[S.PROFILE_UPLOAD_COUNT] = count + 1
        _uploader(upload_slot, count + 1)                    # drawn again, empty, under a new key
        view = _read(store)
    report = ss.get(S.PROFILE_RESULT)
    if report is not None:
        _render_update_result(below, report)
    with summary_area:
        _render_read(view, has_store=True)
    return S.PACE_UNKNOWN if view.problem is not None else view.pace_version


def _checked(progress, check, *args):
    """TI-APP-ERR-2: one stale check of the result; an exception clears the result and shows
    TX-APP-INTERNAL only."""
    value, failed = None, False
    try:
        value = check(*args)
    except Exception:  # noqa: BLE001 - TI-APP-ERR-2: nothing of the exception is kept or shown
        failed = True
    if failed:
        S.clear_result()
        progress.error(T.TX_APP_INTERNAL)
    return value


# ================================================================ the result area

# APP-3 (SPEC-APP section 6.3): the result area of a `run.PlanOutcome` is RS-1 to RS-19.
from .results import render_plan_result  # noqa: E402


def _result_of(outcome) -> dict | None:
    return outcome.result if isinstance(outcome, run.PlanOutcome) else None


def snapshot_only(backend, demo) -> bool:
    """DD-CONF-9: the formal entry makes no new route request (`live_routing` is False)."""
    return demo is None and getattr(backend, "live_routing", None) is False


def not_ready_text(outcome: S.NotReady) -> str:
    """SS-1 (1): TX-APP-NOT-READY with the names of BE-3 and of `knowledge` (TX-CONF-MISSING)."""
    names = [T.TX_APP_MISSING[code] if code in T.TX_APP_MISSING else T.TX_CONF_MISSING[code]
             for code in outcome.items]
    return T.TX_APP_NOT_READY.format(items=T.TX_APP_MISSING_SEPARATOR.join(names))


def render_outcome(outcome, backend, route_area, trip_slot, validation_slot, progress, demo=None) -> None:
    """SS-8 for the outcomes that are not a plan; the result area for a `run.PlanOutcome` (ER-1)."""
    if isinstance(outcome, run.PlanOutcome):
        failed = False
        try:
            render_plan_result(outcome.result, S.stored(S.RESULT_META), mode=backend.mode,
                               route_area=route_area, trip_tab=trip_slot.container(),
                               validation_tab=validation_slot.container(),
                               entry_name=getattr(backend, "place_name", None),         # DD-CONF-15 (7)
                               snapshot_only=snapshot_only(backend, demo))              # DD-CONF-9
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
            slot.warning(not_ready_text(outcome))
        else:
            slot.info(T.TX_APP_IDLE)


# ================================================================ PG-1

def render(backend, demo: DemoPanel | None = None) -> None:
    """PG-1 (see the module text)."""
    st.set_page_config(page_title=T.TX_APP_TITLE, layout="wide")       # SPEC-APP v1.1 §14.1
    demo_date = None
    if demo is not None:                                                # CL-APP-9
        demo_date = demo.current(st.session_state.get(S.DEMO_CASE)).preset.plan_date
    F.init_defaults(backend, demo, demo_date)
    notes = S.RunNotes()
    S.cancel_if_changed(F.current_values(), notes)                     # SS-7

    mark, name, tags = st.columns([1, 18, 5], vertical_alignment="center")   # the header row
    with mark:
        visual.render_brand_logo()
    with name:
        st.title(T.TX_APP_TITLE)                                        # (1)
    with tags:
        labels = st.container(horizontal=True)
    visual.render_brand_strip()
    mission_zone, result_zone = st.columns([5, 7], gap="large")       # the two zones
    with mission_zone, st.container(border=True):                      # Mission Input
        if demo is not None:
            render_demo_panel(demo)
        pace_version = render_profile(backend)                          # (2), DD-ING-12
        st.header(T.LABEL_PLANNER)                                      # (3)
        slots = F.render_fields(backend, demo)
        values = F.current_values()
        progress = st.container()                                       # (4)
        _checked(progress, S.cancel_if_profile_changed, pace_version, notes)   # DD-ING-12 (4)
        if slots.plan_clicked:
            S.plan(backend, values, progress, notes, pace_version)
        clarify_area = st.empty()                                       # (5)
        S.render_clarification(clarify_area, progress, notes)
        route_area = st.empty()                                         # (6)
    with result_zone:                                                   # Trip Result
        stale_area = st.empty()                                         # (7)
        trip_tab, validation_tab = st.tabs(list(T.TAB_NAMES))          # (8)
        if S.stored(S.OUTCOME) is None:                                 # CL-MVP-1: before TX-APP-IDLE
            with trip_tab:
                visual.render_idle_art()
        trip_slot, validation_slot = trip_tab.empty(), validation_tab.empty()

    reason = _checked(progress, S.stale_reason, values, pace_version)   # SS-5 before the result area
    outcome = S.stored(S.OUTCOME)
    render_outcome(outcome, backend, route_area, trip_slot, validation_slot, progress, demo)
    outcome = S.stored(S.OUTCOME)
    if reason is not None and S.stored(S.SUBMITTED) is not None:       # the result is still there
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
