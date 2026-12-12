"""CR-02 MVP+ (Ridgeline): full-page proof of concept on the real demo page.

Standalone; not part of the product and not under `app/`. It runs the product's own `page.render`
with the synthetic `DemoBackend`, exactly as `app/demo.py` does, so the initial page, the demo
controls, the Profile block, the Trip Planner, the route block and both tabs are the real page under
the Ridgeline theme (this folder's `.streamlit/config.toml`). PoC-only changes, made at run time in
this process and never in `app/`:

1. `st.title` is wrapped so the brand band (logo and contour lines, `ridgeline.brand_band`) is drawn
   right above the unchanged native title.
2. Three result functions of `mtc_app.results` are replaced by the copies below. Each copy is the
   frozen function with the changes marked `# MVP+`; everything else in it is unchanged.

Run from this folder so that the theme applies:

    cd docs/cr/CR-02-art-direction/poc-streamlit
    ../../../../.venv/Scripts/python.exe -m streamlit run app_mvp.py --server.port 8512
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE), str(ROOT / "app"), str(ROOT / "src")]

import streamlit as st  # noqa: E402

import ridgeline as RG  # noqa: E402
from mtc_app import page, session, texts as T  # noqa: E402
from mtc_app import results as R  # noqa: E402
from mtc_demo.backend import DemoBackend  # noqa: E402


def html(*parts: str) -> None:
    st.html(RG.STYLE + "".join(parts))


# ------------------------------------------------------------------ 1. brand band above the title
if not hasattr(st, "_rg_native_title"):
    st._rg_native_title = st.title


def _title(body, *args, **kwargs):
    html(RG.brand_band())
    return st._rg_native_title(body, *args, **kwargs)


st.title = _title


# ------------------------------------------------------------------ 2. the result area
def render_trip_plan(result: dict, result_meta, mode: str, entry_name=None) -> None:
    """Copy of `results.render_trip_plan` (RS-4)."""
    candidate = R.recommended(result)
    status = candidate["plan_status"]
    if status not in R.PLAN_STATUSES:
        raise ValueError("a plan's recommended candidate is not FEASIBLE or CONDITIONAL")
    if result["evaluation"]["completed"] is not True:
        raise ValueError("a plan's evaluation is not completed")
    R._badge(T.STATUS_LABELS[status])
    if status == "CONDITIONAL":
        unknown = R.unknown_rules(candidate)
        lines = [f"**{R.md(T.TX_CHECK_TITLE.format(n=len(unknown)))}**", ""]
        lines += [f"{i}. {R.md(T.TX_ITEM.format(label=T.RULE_NAMES[r['rule_id']], value=r['manual_check_guidance']))}"
                  for i, r in enumerate(unknown, start=1)]
        st.warning("\n".join(lines))
        st.caption(T.TX_APP_SELF_CHECK)
    # MVP+: Departure Clock = the dial beside the same four native metric cards (same order, same
    # labels and values), instead of one row of four cards. No value is repeated in the dial.
    dial, numbers = st.columns([10, 9], vertical_alignment="center")
    with dial:
        html(RG.departure_clock(result))
    with numbers:
        top, bottom = st.columns(2), st.columns(2)
        cards = [top[0], top[1], bottom[0], bottom[1]]
        cards[0].metric(T.TX_APP_CARD_DEPART, R.fmt_time(candidate["departure_time"]))
        cards[1].metric(T.LABEL_CARD_TYP, R._time_or_none(candidate["eta_typ_end"]))
        cards[2].metric(T.LABEL_CARD_SAFE, R._time_or_none(candidate["eta_safe_end"]))
        cards[3].metric(T.LABEL_CARD_MARGIN, R.margin_text(candidate["time_margin_s"]))
        if result["route"]["trip_type"] == "round_trip":
            cards[1].caption(T.TX_APP_ROUND_ARRIVAL)
            cards[2].caption(T.TX_APP_ROUND_ARRIVAL)
    st.caption(R.md(R.TX_ETA_NOTE))
    if result_meta == "default":
        st.caption(R.md(R.TX_DEFAULT_MARGIN))
    html(RG.daylight_window(result))                                   # MVP+: Daylight Window
    st.markdown(R.md(R.route_summary(result)))
    st.info(R.md(R.coverage_text(result["route"])))
    R.render_explanation(result)
    R.render_conditions(result, entry_name)
    R.render_fuel(result, candidate)
    R.render_weather(candidate, result["route"]["trip_type"])
    R.render_sources(result, mode)


def render_validation_plan(result: dict) -> None:
    """Copy of `results.render_validation_plan`."""
    html(RG.mission_validation(result), RG.validation_matrix(result))   # MVP+: overview first
    R.render_rules(result, R.recommended(result), T.TX_RECOMMENDED_CANDIDATE)
    R.render_final_check(result)
    R.render_candidates(result)
    R.render_replan(result)


def render_infeasible(result: dict, mode: str, trip_tab, validation_tab, entry_name=None) -> None:
    """Copy of `results.render_infeasible` (RS-7)."""
    report = result["infeasibility_report"]
    if result["evaluation"]["completed"] is not True or result["recommended_plan_id"] is not None:
        raise ValueError("an infeasible result must be completed and have no recommendation")
    with trip_tab:
        R._badge(T.STATUS_LABELS["INFEASIBLE"])
        st.error(R.md(report["summary"]))
        html(RG.departure_clock(result), RG.daylight_window(result))     # MVP+: why no time works
        st.caption(T.TX_APP_INF_POINTER)
        R.render_conditions(result, entry_name)
        R.render_sources(result, mode)
    with validation_tab:
        st.error(T.TX_INF_SUMMARY_LABEL + R.md(report["summary"]))
        representative = report["representative"]
        if representative is not None:
            # MVP+: the matrix replaces the caption and the two-column FAIL-count table; its row
            # totals are the same counts (check_ridgeline.py compares them with fail_counts).
            html(RG.validation_matrix(result))
            candidate = R._candidate(result, representative["plan_id"])
            st.subheader(R.md(T.TX_REPRESENTATIVE_HEADING.format(label=T.TX_REPRESENTATIVE,
                                                                 time=R.fmt_time(candidate["departure_time"]))))
            R._badge(T.STATUS_LABELS["INFEASIBLE"])
            st.markdown(f"**{T.TX_NOT_VALID}**")
            st.caption(T.TX_APP_REP_METHOD)
        st.subheader(T.TITLE_ALTERNATIVES)
        if report["alternatives"]:
            st.markdown("\n".join(f"- {R.md(a['text'])}" for a in report["alternatives"]))
        st.caption(T.TX_APP_ALT_NOTE)
        if representative is not None:
            html(RG.mission_validation(result))                          # MVP+: before the rule text
            R.render_rules(result, candidate, T.TX_REPRESENTATIVE)
        R.render_candidates(result)
        R.render_replan(result)


R.render_trip_plan = render_trip_plan
R.render_validation_plan = render_validation_plan
R.render_infeasible = render_infeasible


# ------------------------------------------------------------------ 3. Wide MVP+ (D13, app_wide.py)
def render_wide(backend, demo=None, mission: str = "column") -> None:
    """Copy of `page.render` (PG-1) with the wide composition; the changes are marked `# WIDE`.
    The calls, their order inside each zone and every text are the frozen ones; only where they are
    drawn changes: a header row, then Mission Input beside Trip Result. `mission` is where the input
    zone goes: "column" (the left column of the page) or "sidebar" (the native sidebar, which scrolls
    on its own, so the result stays at the top of the page after 規劃)."""
    from mtc_app import form as F, session as S

    st.set_page_config(page_title=T.TX_APP_TITLE, layout="wide",              # WIDE
                       initial_sidebar_state="expanded" if mission == "sidebar" else "auto")
    demo_date = None
    if demo is not None:
        demo_date = demo.current(st.session_state.get(S.DEMO_CASE)).preset.plan_date
    F.init_defaults(backend, demo, demo_date)
    notes = S.RunNotes()
    S.cancel_if_changed(F.current_values(), notes)

    mark, name, tags = st.columns([1, 18, 5], vertical_alignment="center")   # WIDE: header row
    with mark:
        html(RG.brand_logo())
    with name:
        st._rg_native_title(T.TX_APP_TITLE)                                  # (1), same text
    with tags:
        labels = st.container(horizontal=True)
    html(RG.brand_strip())
    if mission == "sidebar":                                                  # WIDE: two zones
        mission_col, result_col = st.sidebar, st.container()
    else:
        mission_col, result_col = st.columns([5, 7], gap="large")
    with mission_col:
        with st.container(border=mission != "sidebar"):                      # WIDE: Mission Input
            if demo is not None:
                page.render_demo_panel(demo)
            pace_version = page.render_profile(backend)                       # (2)
            st.header(T.LABEL_PLANNER)                                        # (3)
            slots = F.render_fields(backend, demo)
            values = F.current_values()
            progress = st.container()                                         # (4)
            page._checked(progress, S.cancel_if_profile_changed, pace_version, notes)
            if slots.plan_clicked:
                S.plan(backend, values, progress, notes, pace_version)
            clarify_area = st.empty()                                         # (5)
            S.render_clarification(clarify_area, progress, notes)
            route_area = st.empty()                                           # (6) WIDE: confirms the input
    with result_col:                                                          # WIDE: Trip Result
        stale_area = st.empty()                                               # (7)
        trip_tab, validation_tab = st.tabs(list(T.TAB_NAMES))                # (8)
        if S.stored(S.OUTCOME) is None:                                       # WIDE: idle art, no text
            with trip_tab:
                html(RG.idle_art())
        trip_slot, validation_slot = trip_tab.empty(), validation_tab.empty()

    reason = page._checked(progress, S.stale_reason, values, pace_version)
    outcome = S.stored(S.OUTCOME)
    page.render_outcome(outcome, backend, route_area, trip_slot, validation_slot, progress, demo)
    outcome = S.stored(S.OUTCOME)
    if reason is not None and S.stored(S.SUBMITTED) is not None:
        stale_area.warning(reason)

    F.show_errors(slots, tuple(notes.field_errors))
    with slots.by_field["free_text"]:
        for text in S.form_messages(outcome):
            st.error(text)
    result = page._result_of(outcome)
    if result is not None:
        origin = result["adopted_conditions"]["route_request"]["origin"]
        if isinstance(origin, dict) and origin.get("kind") == "start_anchor":
            slots.deadline_note.caption(T.TX_U9)
    with labels:
        page.badge(page.data_mode_label(result, values.snapshot))
        if backend.mode == "demo":
            page.badge(T.LABEL_SIMULATED)


def main(layout: str = "centered") -> None:                            # = app/demo.py
    failed = False
    try:
        backend = DemoBackend(st.session_state.get(session.DEMO_CASE))
        demo = page.DemoPanel.of(DemoBackend.cases())
        if layout in ("wide", "wide-sidebar"):
            render_wide(backend, demo=demo, mission="sidebar" if layout == "wide-sidebar" else "column")
        else:
            page.render(backend, demo=demo)
    except Exception:  # noqa: BLE001 - as app/demo.py
        failed = True
    if failed:
        st.error(T.TX_APP_INTERNAL)


if __name__ == "__main__":
    main()
