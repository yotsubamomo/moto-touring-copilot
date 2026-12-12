"""The presentation of a plan result (SPEC-APP v1 RS-1 to RS-19; APP-3).

`render_plan_result(result, result_meta, *, mode, route_area, trip_tab, validation_tab)` draws one
PlanResult (`run.PlanOutcome.result`) in the route area (PG-1 item 6) and the two tabs. It reads only
the fields SPEC-001 section 8 lists for each block and formats every time, distance and percentage
with `plan.display` (NFR1, DD-APP-4); it decides nothing about the plan. `result_meta` is
`backend.margin_basis()` of that plan (SS-2); `mode` is `backend.mode` (RS-11 only).

RS-1, by `result_kind`:
- `plan`: the route block (RS-3); Trip Result in the order of UI_CR01_DELTA section 8 (RS-4, RS-6,
  RS-12, RS-13, RS-14, RS-11); Validation & Replanning: the rule results of the recommended
  candidate (RS-15), the final output check (RS-18), all candidates (RS-16), the replanning record
  (RS-17).
- `infeasible`: the route block; RS-7 in both tabs.
- `route_error`: RS-8 in place of the route block; no route block, no status, no distance.
- `evaluation_failed`, `output_validation_error`: the route block; RS-9 or RS-10.
Only `plan` and `infeasible` show a plan status label (R-PLN-APP-3, the H-4 display chain). Any other
`result_kind`, or a value the tables here do not know, raises; the page then shows TX-APP-INTERNAL
only (ER-1) and keeps nothing.

Never shown and never read here (RS-19): `rule5_log` (with `untraceable_values`), `status_origin`,
`reason_code`, `evaluation.failure`, `replan_rounds[].changes` (only `change_summary`),
`adopted_conditions.free_text` and `route.engine_time_s`; no coordinate exists in a result.

Texts of the result are shown as they are; because Streamlit reads markdown in these elements, every
text of the result is escaped (`md`) so that it is shown literally. No file, log, network or session
state is used here.

SPEC-CONF v1 (CONF-4): `render_weather(candidate, trip_type)` is DD-CONF-12, which replaces RS-14: the
recommended candidate's WeatherSegments in two groups by `in_rule3_range`, one row for each run of
adjacent segments whose period, length, rain probability and class are the same (Q-CONF-3 = (A),
D-42); every cell is the formatted field, never an average or a maximum, and a null is UNKNOWN, never
「低降雨機率」. The route block of a `routing` route ends with TX-CONF-OSM (DD-CONF-13 (2)).

SPEC-CONF v1 (CONF-5): `render_plan_result` also takes `entry_name` (the backend's `place_name`, or
None) and `snapshot_only` (keywords with defaults; the demo entry passes neither). A road with an
entry is 「{road}（進入端：{entry name}）」 (TX-CONF-ENTRY, #41 C-3, DD-CONF-15 (7)) when
`entry_name(entry_ref_id)` gives a name, otherwise v1's TX-ENTRY with the code. With
`snapshot_only`, a `snapshot_missing` route error is followed by TX-CONF-SNAPSHOT-ONLY (DD-CONF-9;
the route error's own text of `plan/texts.py` is shown as it is).
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

import streamlit as st

from moto_copilot.plan import fmt_date, fmt_km, fmt_liters, fmt_minutes, fmt_pct, fmt_pct1, fmt_time
from moto_copilot.plan.tables import (
    CHECKPOINT_KIND_LABELS,
    DEADLINE_LABELS,
    REASON_CLASSES,
    SOURCE_TIME_FIELDS,
    TRIP_TYPE_LABELS,
)
from moto_copilot.plan.texts import (
    CONFLICT_FIELD_LABELS,
    TX_COVERAGE_NULL,
    TX_COVERAGE_POSITIVE,
    TX_COVERAGE_ZERO,
    TX_DEFAULT_MARGIN,
    TX_ETA_NOTE,
    TX_EVALUATION_FAILED,
    TX_FORECAST_PERIOD_NOTE,
    TX_LEG_LENGTH_DIFF,
    TX_OPT_OUTBOUND,
    TX_OUTBOUND_HIGH_RAIN,
    TX_OPT_RETURN,
    TX_REST_POLICY,
    TX_RIGHT_OF_WAY_GPX_OR_TRIP,
    TX_RIGHT_OF_WAY_ROUTING,
    checkpoint_label,
)

from . import texts as T
from . import visual

NONE = T.LABEL_NONE
PLAN_STATUSES = ("FEASIBLE", "CONDITIONAL")
RULE_IDS = (1, 2, 3, 4)
_MD_SPECIAL = re.compile(r"([\\`*_{}\[\]<>()#+\-.!|$~:&=^\"'])")


_BACKSLASH = chr(92)   # the markdown escape character (built so, not written as a backslash literal)


def md(text: str) -> str:
    """A text of the result, escaped so that Streamlit's markdown shows it literally: every ASCII
    punctuation character gets a backslash (CommonMark backslash escapes); a newline is a space."""
    if not isinstance(text, str):
        raise TypeError("a text of the result must be a str")
    return _MD_SPECIAL.sub(lambda m: _BACKSLASH + m.group(1), text).replace("\n", " ")


def badge_md(spec: tuple[str, str]) -> str:
    label, color = spec
    return f":{color}-badge[{label}]"


def _badge(spec: tuple[str, str]) -> None:
    label, color = spec
    st.badge(label, color=color)


def _time_or_none(value) -> str:
    return NONE if value is None else fmt_time(value)


def margin_text(seconds) -> str:
    """CL-APP-16: `time_margin_s` ≥ 0 is 「{fmt_minutes} 分」; < 0 (a candidate whose conservative arrival
    is after its time limit) is 「-{fmt_minutes(−s + 59)} 分」, the overrun rounded up; None is 「—」.
    DF-2 itself is unchanged; a value that is not an int fails closed."""
    if seconds is None:
        return NONE
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("time_margin_s must be an int or None")
    if seconds < 0:
        return T.TX_MARGIN_NEGATIVE.format(minutes=fmt_minutes(-seconds + 59))
    return T.TX_MARGIN.format(minutes=fmt_minutes(seconds))


_PLUS8 = timezone(timedelta(hours=8))


def _date_and_time(value: str) -> str:
    """TX-APP-SNAPSHOT-AT: the time with its date (DF-7 and DF-1, both in +08:00)."""
    moment = datetime.fromisoformat(value)
    return f"{fmt_date(moment.astimezone(_PLUS8).date())} {fmt_time(value)}"


# ================================================================ lookups (only fields of the result)

def recommended(result: dict) -> dict:
    return _candidate(result, result["recommended_plan_id"])


def _candidate(result: dict, plan_id) -> dict:
    found = [c for c in result["candidates"] if c["plan_id"] == plan_id]
    if len(found) != 1:
        raise ValueError("the result does not have exactly one candidate with that plan_id")
    return found[0]


def last_round(result: dict) -> list[dict]:
    """RS-16: the candidates of the last round (largest `round_index`), by departure time."""
    candidates = result["candidates"]
    if not candidates:
        return []
    top = max(c["round_index"] for c in candidates)
    return sorted((c for c in candidates if c["round_index"] == top), key=lambda c: c["departure_time"])


def _evidence(result: dict) -> dict:
    return {row["evidence_id"]: row for row in result["evidence"]}


def _evidence_time(row: dict) -> str:
    """RS-11: the time field of SOURCE_TIME_FIELDS that has a value, as DF-1; none is 「—」."""
    values = [row.get(field) for field in SOURCE_TIME_FIELDS if row.get(field) is not None]
    if len(values) > 1:
        raise ValueError("an evidence row has more than one time field")
    return fmt_time(values[0]) if values else NONE


def _place_name(place, entry_name=None) -> str:
    """A PlaceRef's name; a road with its entry (RS-3, RS-12; see the worklog for the entry): the
    entry's name from `entry_name` when it has one (DD-CONF-15 (7)), otherwise its code (v1)."""
    if place is None:
        return NONE
    name = place["name"]
    entry = place.get("entry_ref_id")
    if place.get("kind") == "road" and entry is not None:
        named = entry_name(entry) if entry_name is not None else None
        if type(named) is str and named:
            return T.TX_CONF_ENTRY.format(name=name, entry=named)
        return T.TX_ENTRY.format(name=name, entry=entry)
    return name


def _kinds(result: dict) -> dict:
    """The checkpoint kinds the result states: the fuel plans of every candidate and the route's
    turnaround (only fields of the result, no other source)."""
    kinds = {}
    for candidate in result["candidates"]:
        for checkpoint in candidate["fuel_plan"]["checkpoints"]:
            kinds[checkpoint["checkpoint_id"]] = checkpoint["kind"]
    route = result.get("route")
    if route is not None and route.get("turnaround_checkpoint_id") is not None:
        kinds[route["turnaround_checkpoint_id"]] = "turnaround"
    return kinds


def _break_label(item: dict, kinds: dict) -> str:
    """RS-12 (CL-APP-7): the TX-CPLABEL of a break's checkpoint. A refuel stop is at a
    `fuel_station`; a rider's own break (`free_text`, `clarification`) is at a `waypoint` or the
    turnaround (SPEC-001 4.1 rules 2 and 5). A break whose kind the result does not state is
    TX-APP-CP-UNKNOWN (CL-APP-15); no kind is guessed."""
    cid = item["after_checkpoint_id"]
    if item["purpose"] == "refuel":
        return checkpoint_label(None, "fuel_station", cid)
    kind = kinds.get(cid)
    if kind is None and item["origin"] in ("free_text", "clarification"):
        kind = "waypoint"
    if kind is None:
        return T.TX_APP_CP_UNKNOWN.format(checkpoint_id=cid)
    return checkpoint_label(None, kind, cid)


# ================================================================ RS-3, RS-5, RS-8

def snapshot_label_time(result: dict) -> tuple[bool, str | None]:
    """RS-5: whether the 「資料快照」 label is shown, and the snapshot time with its date."""
    route = result["route"]
    if route is None or route["route_source"] != "routing":
        return False, None
    conditions = result["adopted_conditions"]
    row = _evidence(result).get(route["route_evidence_id"])
    snapshot_at = row.get("snapshot_at") if row is not None else None
    mode = conditions["data_mode"]
    if mode == "snapshot":
        shown = True
    elif mode == "live":
        shown = snapshot_at is not None and (
            datetime.fromisoformat(snapshot_at) < datetime.fromisoformat(conditions["requested_at"]))
    else:
        raise ValueError("the result has a data mode the page does not know")
    if not shown:
        return False, None
    return True, None if snapshot_at is None else _date_and_time(snapshot_at)


def route_names(result: dict, entry_name=None) -> str:
    """RS-3: the trip type and the names of the origin, via and destination."""
    request = result["adopted_conditions"]["route_request"]
    route = result["route"]
    if route["route_source"] == "target_gpx":
        places = T.ROUTE_SOURCE_LABELS["target_gpx"]
    else:
        names = [_place_name(request["origin"], entry_name)]
        names += [_place_name(p, entry_name) for p in request["via"]]
        names.append(_place_name(request["destination"], entry_name))
        places = T.TX_ROUTE_ARROW.join(names)
    return T.TX_ROUTE_SUMMARY_SEPARATOR.join((TRIP_TYPE_LABELS[route["trip_type"]], places))


def render_route_block(result: dict, area, entry_name=None) -> None:
    """RS-3 (DELTA §6): no engine time, no coordinate, no code but `snapshot_id`'s label."""
    route = result["route"]
    with area.container(border=True):
        st.markdown(md(route_names(result, entry_name)))
        st.metric(T.LABEL_DISTANCE, fmt_km(route["distance_m"]))
        if route["road_names"]:
            st.markdown(f"**{T.LABEL_ROAD_NAMES}**")
            st.markdown("\n".join(f"- {md(name)}" for name in route["road_names"]))
        labels = st.container(horizontal=True)
        with labels:
            st.badge(T.ROUTE_SOURCE_LABELS[route["route_source"]], color="gray")
            shown, at = snapshot_label_time(result)
            if shown:
                _badge(T.LABEL_SNAPSHOT)
        if shown and at is not None:
            st.caption(md(T.TX_APP_SNAPSHOT_AT.format(time=at)))
        if route["leg_length_diff_flag"] is True:
            st.info(md(TX_LEG_LENGTH_DIFF.format(leg_length_diff_pct=fmt_pct1(route["leg_length_diff_pct"]))))
        if route["route_source"] == "routing":
            st.caption(md(TX_RIGHT_OF_WAY_ROUTING))
            st.caption(T.TX_CONF_OSM)                 # DD-CONF-13 (2): last in the block
        else:
            st.caption(md(TX_RIGHT_OF_WAY_GPX_OR_TRIP))


def render_route_error(result: dict, area, snapshot_only: bool = False) -> None:
    """RS-8 (DELTA §7.1): the message and 「可以怎麼做」 with the actions, as they are; with
    `snapshot_only`, TX-CONF-SNAPSHOT-ONLY after a `snapshot_missing` error (DD-CONF-9)."""
    error = result["route_error"]
    with area.container():
        st.error(md(error["message"]))
        st.markdown(f"**{T.TX_WHAT_TO_DO}**")
        st.markdown("\n".join(f"- {md(action)}" for action in error["actions"]))
        if snapshot_only and error["code"] == "snapshot_missing":
            st.caption(T.TX_CONF_SNAPSHOT_ONLY)


# ================================================================ RS-4, RS-6

def route_summary(result: dict) -> str:
    """RS-4: trip type, distance and the first three road names without repeats."""
    route = result["route"]
    parts = [TRIP_TYPE_LABELS[route["trip_type"]], T.TX_ROUTE_SUMMARY_KM.format(km=fmt_km(route["distance_m"]))]
    roads = list(dict.fromkeys(route["road_names"]))[:T.TX_ROUTE_SUMMARY_ROADS]
    if roads:
        parts.append(T.TX_LIST_SEPARATOR.join(roads))
    return T.TX_ROUTE_SUMMARY_SEPARATOR.join(parts)


def coverage_text(route: dict) -> str:
    """RS-4 (CR-C8): the coverage sentence of `ridden_share_pct`."""
    share = route["ridden_share_pct"]
    if share is None:
        return TX_COVERAGE_NULL
    if isinstance(share, bool) or not isinstance(share, (int, float)) or share < 0:
        raise ValueError("ridden_share_pct is not a share")
    if share == 0:
        return TX_COVERAGE_ZERO
    return TX_COVERAGE_POSITIVE.format(ridden_share_pct=fmt_pct(share))


def unknown_rules(candidate: dict) -> list[dict]:
    return [r for r in candidate["rule_results"] if r["result"] == "UNKNOWN"]


def render_explanation(result: dict) -> None:
    """RS-6 with CL-APP-2: `text` (the template), then `planner_text` only when `attached`."""
    explanation = result["explanation"]
    st.subheader(T.TITLE_EXPLANATION)
    st.markdown(md(explanation["text"]))
    status = explanation["planner_text_status"]
    if status == "attached":
        st.markdown(md(explanation["planner_text"]))
        st.caption(T.TX_PLANNER_SUPPLEMENT)
    elif status not in ("rejected", "not_generated"):
        raise ValueError("planner_text_status is not one of SPEC-001 4.10")
    if explanation["citations"]:
        st.markdown(f"**{T.LABEL_CITATIONS}**")
        lines = []
        for citation in explanation["citations"]:
            locator = citation.get("locator")
            text = citation["title"] if locator is None else T.TX_LIST_SEPARATOR.join((citation["title"], locator))
            lines.append(f"- {md(text)}")
        st.markdown("\n".join(lines))


def render_trip_plan(result: dict, result_meta, mode: str, entry_name=None) -> None:
    """RS-4: Trip Result of a `plan`, in the order of UI_CR01_DELTA section 8."""
    candidate = recommended(result)
    status = candidate["plan_status"]
    if status not in PLAN_STATUSES:
        raise ValueError("a plan's recommended candidate is not FEASIBLE or CONDITIONAL")
    if result["evaluation"]["completed"] is not True:
        raise ValueError("a plan's evaluation is not completed")
    _badge(T.STATUS_LABELS[status])
    if status == "CONDITIONAL":
        unknown = unknown_rules(candidate)
        lines = [f"**{md(T.TX_CHECK_TITLE.format(n=len(unknown)))}**", ""]
        lines += [f"{i}. {md(T.TX_ITEM.format(label=T.RULE_NAMES[r['rule_id']], value=r['manual_check_guidance']))}"
                  for i, r in enumerate(unknown, start=1)]
        st.warning("\n".join(lines))
        st.caption(T.TX_APP_SELF_CHECK)
    dial, numbers = st.columns([10, 9], vertical_alignment="center")   # SPEC-APP v1.1 §14.3
    with dial:
        visual.render_departure_clock(result)
    with numbers:
        top, bottom = st.columns(2), st.columns(2)
    cards = [top[0], top[1], bottom[0], bottom[1]]                     # the same four cards, 2×2
    cards[0].metric(T.TX_APP_CARD_DEPART, fmt_time(candidate["departure_time"]))
    cards[1].metric(T.LABEL_CARD_TYP, _time_or_none(candidate["eta_typ_end"]))
    cards[2].metric(T.LABEL_CARD_SAFE, _time_or_none(candidate["eta_safe_end"]))
    cards[3].metric(T.LABEL_CARD_MARGIN, margin_text(candidate["time_margin_s"]))
    if result["route"]["trip_type"] == "round_trip":
        cards[1].caption(T.TX_APP_ROUND_ARRIVAL)
        cards[2].caption(T.TX_APP_ROUND_ARRIVAL)
    st.caption(md(TX_ETA_NOTE))
    if result_meta == "default":
        st.caption(md(TX_DEFAULT_MARGIN))
    visual.render_daylight_window(result)
    st.markdown(md(route_summary(result)))
    st.info(md(coverage_text(result["route"])))
    render_explanation(result)
    render_conditions(result, entry_name)
    render_fuel(result, candidate)
    render_weather(candidate, result["route"]["trip_type"])
    render_sources(result, mode)


# ================================================================ RS-11, RS-12, RS-13, RS-14

def condition_rows(result: dict, entry_name=None) -> list[tuple[str, str]]:
    """RS-12 (CL-APP-7): the structured adopted conditions; never `free_text` (RS-19)."""
    conditions = result["adopted_conditions"]
    request = conditions["route_request"]
    trip = request["trip_type"]
    route = result.get("route")
    kinds = _kinds(result)
    breaks = [(T.TX_BREAK_REFUEL if b["purpose"] == "refuel" else T.TX_BREAK_REST).format(
        label=_break_label(b, kinds), minutes=fmt_minutes(b["duration_s"])) for b in conditions["breaks"]]
    refuels = [checkpoint_label(None, "fuel_station", stop["checkpoint_id"]) for stop in conditions["refuel_stops"]]
    via = [_place_name(p, entry_name) for p in request["via"]]
    return [
        (CONFLICT_FIELD_LABELS["plan_date"], fmt_date(conditions["plan_date"])),
        (CONFLICT_FIELD_LABELS["earliest_departure"], fmt_time(conditions["earliest_departure"])),
        (DEADLINE_LABELS[trip] if trip is not None else T.TX_DEADLINE_UNSET_LABEL,
         fmt_time(conditions["latest_arrival"])),
        (CONFLICT_FIELD_LABELS["start_fuel_pct"], T.TX_PCT.format(pct=fmt_pct(conditions["start_fuel_pct"]))),
        (CONFLICT_FIELD_LABELS["trip_type"], NONE if trip is None else TRIP_TYPE_LABELS[trip]),
        (CHECKPOINT_KIND_LABELS["start"], _place_name(request["origin"], entry_name)),
        (T.LABEL_ROW_DESTINATION, _place_name(request["destination"], entry_name)),
        (CHECKPOINT_KIND_LABELS["waypoint"], T.TX_LIST_SEPARATOR.join(via) if via else NONE),
        (T.LABEL_ROW_ROUTE_SOURCE, NONE if route is None else T.ROUTE_SOURCE_LABELS[route["route_source"]]),
        (T.LABEL_ROW_REST_POLICY, TX_REST_POLICY[conditions["rest_policy"]]),
        (T.LABEL_ROW_BREAKS, T.TX_LIST_SEPARATOR.join(breaks) if breaks else T.TX_NO_BREAK),
        (T.LABEL_ROW_REFUELS, T.TX_LIST_SEPARATOR.join(refuels) if refuels else T.TX_NO_REFUEL),
        (T.LABEL_ROW_DATA_MODE, T.DATA_MODE_VALUES[conditions["data_mode"]]),
    ]


def render_conditions(result: dict, entry_name=None) -> None:
    """RS-12: each conflict message (as it is) above the table."""
    st.subheader(T.TITLE_CONDITIONS)
    for conflict in result["adopted_conditions"]["conflicts"]:
        st.info(md(conflict["message"]))
    st.table([[md(name), md(value)] for name, value in condition_rows(result, entry_name)],
             hide_header=True)


def fuel_rows(result: dict, candidate: dict) -> list[dict]:
    """RS-13 (CL-APP-4): the fuel plan's checkpoints in their order (travel order)."""
    checkpoints = candidate["fuel_plan"]["checkpoints"]
    round_trip = result["route"]["trip_type"] == "round_trip"
    turn = None
    if round_trip:
        found = [i for i, c in enumerate(checkpoints) if c["checkpoint_id"] == result["route"]["turnaround_checkpoint_id"]]
        if len(found) != 1:
            raise ValueError("a round trip's fuel plan does not hold its turnaround once")
        turn = found[0]
    rows = []
    for index, checkpoint in enumerate(checkpoints):
        row = {T.LABEL_FUEL_CHECKPOINT: checkpoint_label(None, checkpoint["kind"], checkpoint["checkpoint_id"])}
        if round_trip:
            row[T.LABEL_FUEL_LEG] = TX_OPT_OUTBOUND if index <= turn else TX_OPT_RETURN
        typ, safe = checkpoint["arrival_typ"], checkpoint["arrival_safe"]
        row[T.LABEL_FUEL_WINDOW] = (NONE if typ is None or safe is None
                                    else T.TX_FUEL_WINDOW.format(typ=fmt_time(typ), safe=fmt_time(safe)))
        pct, liters = checkpoint["fuel_on_arrival_pct"], checkpoint["fuel_on_arrival_l"]
        left = NONE if pct is None else T.TX_PCT.format(pct=fmt_pct(pct))
        if pct is not None and liters is not None:
            left += T.TX_FUEL_LITERS.format(liters=fmt_liters(liters))
        row[T.LABEL_FUEL_LEFT] = left
        row[T.LABEL_FUEL_REFUEL] = T.TX_REFUEL_YES if checkpoint["refuel_planned"] is True else T.TX_REFUEL_NO
        row[T.LABEL_FUEL_STATUS] = T.TX_APP_STATION[checkpoint["station_status"]]
        rows.append(row)
    return rows


def render_fuel(result: dict, candidate: dict) -> None:
    st.subheader(T.TITLE_FUEL)
    reserve = candidate["fuel_plan"]["reserve_pct"]
    if reserve is not None:
        st.caption(md(T.TX_FUEL_CAPTION.format(reserve_pct=fmt_pct(reserve))))
    st.table([{md(k): md(v) for k, v in row.items()} for row in fuel_rows(result, candidate)], hide_index=True)


# DD-CONF-12 (1): the two groups by `in_rule3_range` (false, true) for each trip type.
WEATHER_GROUPS = {
    "round_trip": (TX_OPT_OUTBOUND, T.TX_WX_GROUP_RETURN),
    "one_way": (T.TX_WX_GROUP_OUTSIDE, T.TX_WX_GROUP_LAST),
}
# DD-CONF-12 (2), D-42: the fields whose values must all be the same for adjacent segments to share a row.
_WX_SAME = ("forecast_period_start", "forecast_period_end", "forecast_resolution_h", "pop_pct", "pop_class")


def weather_runs(weather: list) -> list[list[dict]]:
    """DD-CONF-12 (2), Q-CONF-3 = (A) (D-42): the segments in order, each run being adjacent segments
    (consecutive `seg_index`) with the same `in_rule3_range` and the same values of `_WX_SAME`."""
    runs: list[list[dict]] = []
    for seg in weather:
        if not isinstance(seg["in_rule3_range"], bool):
            raise ValueError("in_rule3_range is not a bool")
        last = runs[-1][-1] if runs else None
        if (last is not None and seg["seg_index"] == last["seg_index"] + 1
                and seg["in_rule3_range"] is last["in_rule3_range"]
                and all(seg[field] == last[field] for field in _WX_SAME)):
            runs[-1].append(seg)
        else:
            runs.append([seg])
    return runs


def _time_range(start, end) -> str:
    return T.TX_WX_RANGE.format(start=fmt_time(start), end=fmt_time(end))


def weather_row(run: list[dict]) -> dict:
    """DD-CONF-12 (2): one row of the weather table; every cell is the formatted field of the run's
    segments (the run shares every value but the arrival times), never an average or a maximum. A null
    rain probability, class or period is UNKNOWN, never 「低降雨機率」 (H-4)."""
    first, last = run[0], run[-1]
    a, b = first["seg_index"] + 1, last["seg_index"] + 1
    typ, safe = first["arrival_typ"], last["arrival_safe"]
    start, end, hours = first["forecast_period_start"], first["forecast_period_end"], first["forecast_resolution_h"]
    pct, cls = first["pop_pct"], first["pop_class"]
    if (pct is None) != (cls is None):
        raise ValueError("pop_pct and pop_class are not both null or both set")
    if hours is not None and (isinstance(hours, bool) or not isinstance(hours, int) or hours < 1):
        raise ValueError("forecast_resolution_h is not a positive int")
    return {
        T.LABEL_WX_SEGMENT: T.TX_WX_SEGMENT_ONE.format(a=a) if a == b else T.TX_WX_SEGMENT_RANGE.format(a=a, b=b),
        T.LABEL_WX_ARRIVAL: NONE if typ is None or safe is None else _time_range(typ, safe),
        T.LABEL_WX_PERIOD: T.TX_WX_UNKNOWN if start is None or end is None else _time_range(start, end),
        T.LABEL_WX_LENGTH: NONE if hours is None else T.TX_WX_HOURS.format(h=hours),
        T.LABEL_WX_POP: T.TX_WX_UNKNOWN if pct is None else T.TX_PCT.format(pct=fmt_pct(pct)),
        T.LABEL_WX_CLASS: T.TX_WX_UNKNOWN if cls is None else T.TX_WX_CLASSES[cls],
    }


def weather_groups(candidate: dict, trip_type: str) -> list[tuple[str, list[list[dict]]]]:
    """DD-CONF-12 (1): (group name, runs) for the groups that have segments, outside rule 3's range
    first. An unknown trip type or segments out of order fail closed."""
    if trip_type not in WEATHER_GROUPS:
        raise ValueError("the route has a trip type the weather table does not know")
    weather = candidate["weather"]
    if [seg["seg_index"] for seg in weather] != list(range(len(weather))):
        raise ValueError("the weather segments are not 0 to n - 1 in order")
    runs = weather_runs(weather)
    groups = []
    for in_range, name in zip((False, True), WEATHER_GROUPS[trip_type]):
        mine = [run for run in runs if run[0]["in_rule3_range"] is in_range]
        if mine:
            groups.append((name, mine))
    return groups


def render_weather(candidate: dict, trip_type: str) -> None:
    """DD-CONF-12 (replaces RS-14): no segments → TX-APP-WEATHER-NONE only (as before); otherwise the
    group tables, the high rain probability badge and caption, the outbound sentence of a round trip,
    TX_FORECAST_PERIOD_NOTE when a probability is shown and always TX-CONF-HORIZON."""
    st.subheader(T.TITLE_WEATHER)
    weather = candidate["weather"]
    if not weather:
        st.info(T.TX_APP_WEATHER_NONE)
        return
    high = []
    for name, runs in weather_groups(candidate, trip_type):
        rows = [weather_row(run) for run in runs]
        st.markdown(f"**{md(name)}**")
        st.dataframe(rows, hide_index=True)
        high += [row[T.LABEL_WX_SEGMENT] for run, row in zip(runs, rows) if run[0]["pop_class"] == "HIGH_ALERT"]
    if high:
        badges = st.container(horizontal=True)
        with badges:
            st.badge(T.TX_WX_HIGH_LABEL, color="yellow")
            st.markdown(md(T.TX_LIST_SEPARATOR.join(high)))
        st.caption(T.TX_WX_HIGH_CAPTION + T.TX_WX_HIGH_NOTE)   # DD-CONF-12 (3): the two sentences
    if trip_type == "round_trip" and any(seg["pop_class"] == "HIGH_ALERT" and seg["in_rule3_range"] is False
                                         for seg in weather):
        st.warning(md(TX_OUTBOUND_HIGH_RAIN))
    if any(seg["pop_pct"] is not None for seg in weather):
        st.caption(md(TX_FORECAST_PERIOD_NOTE))
    st.caption(T.TX_CONF_HORIZON)


def source_type_cell(row: dict, mode: str) -> str:
    """RS-11: the type label; in the demo entry every row is 「模擬」 with the result's type beside it;
    otherwise the label of `source_type` (「模擬」 when `simulated` is true)."""
    stated = T.SOURCE_TYPE_LABELS[row["source_type"]]
    if mode == "demo":
        return f"{badge_md(T.LABEL_SIMULATED)} {md(stated[0])}"
    if mode != "product":
        raise ValueError("the backend mode is not product or demo")
    return badge_md(T.LABEL_SIMULATED if row["simulated"] is True else stated)


def render_sources(result: dict, mode: str) -> None:
    st.subheader(T.TITLE_SOURCES)
    if mode == "demo":
        st.caption(T.TX_SOURCES_DEMO_CAPTION)
    rows = [{T.LABEL_EV_ID: md(row["evidence_id"]), T.LABEL_EV_SOURCE: md(row["source"]),
             T.LABEL_EV_TYPE: source_type_cell(row, mode), T.LABEL_EV_TIME: md(_evidence_time(row)),
             T.LABEL_EV_VERSION: NONE if row["version"] is None else md(row["version"]),
             T.LABEL_EV_COVERAGE: md(row["coverage"])} for row in result["evidence"]]
    if rows:
        st.table(rows, hide_index=True)


# ================================================================ RS-15 to RS-18

def render_rule(result: dict, rule: dict) -> None:
    """RS-15: one rule (1 to 4) in a bordered container; `reason_code` is never shown."""
    evidence = _evidence(result)
    with st.container(border=True):
        head = st.container(horizontal=True)
        with head:
            st.markdown(f"**{T.RULE_NAMES[rule['rule_id']]}**")
            _badge(T.STATUS_LABELS[rule["result"]])
        st.markdown(md(rule["reason"]))
        if rule["result"] == "UNKNOWN":
            sources = [T.TX_SOURCE_AND_TIME_ITEM.format(source=evidence[e]["source"], time=_evidence_time(evidence[e]))
                       for e in rule["evidence_ids"]]
            items = (
                (T.LABEL_MISSING_ITEM, T.TX_ITEM.format(label=T.RULE_NAMES[rule["rule_id"]], value=rule["reason"])),
                (T.LABEL_REASON, T.TX_ITEM.format(label=REASON_CLASSES[rule["reason_class"]], value=rule["reason"])),
                (T.LABEL_SOURCE_AND_TIME, T.TX_LIST_SEPARATOR.join(sources) if sources else T.TX_APP_NO_SOURCE),
                (T.LABEL_GUIDANCE, rule["manual_check_guidance"]),
            )
            for label, value in items:
                st.markdown(f"**{label}**：{md(value)}")
            st.caption(T.TX_APP_SELF_CHECK)


def render_rules(result: dict, candidate: dict, which: str) -> None:
    rules = {r["rule_id"]: r for r in candidate["rule_results"]}
    if sorted(rules) != list(RULE_IDS) or len(candidate["rule_results"]) != len(RULE_IDS):
        raise ValueError("a candidate does not have one result for each of rules 1 to 4")
    st.subheader(md(T.TX_RULES_HEADING.format(which=which, time=fmt_time(candidate["departure_time"]))))
    for rule_id in RULE_IDS:
        render_rule(result, rules[rule_id])


def render_final_check(result: dict) -> None:
    """RS-18: rule 5 once, for a `plan` only."""
    rule5 = result["explanation"]["rule5"]
    if rule5["rule_id"] != 5:
        raise ValueError("explanation.rule5 is not rule 5")
    st.subheader(T.TITLE_FINAL)
    with st.container(border=True):
        head = st.container(horizontal=True)
        with head:
            st.markdown(f"**{T.RULE_NAMES[5]}**")
            _badge(T.STATUS_LABELS[rule5["result"]])


def candidate_rows(result: dict) -> list[dict]:
    """RS-16: the last round's candidates by departure time, read only."""
    tags = {}
    if result["recommended_plan_id"] is not None:
        tags[result["recommended_plan_id"]] = T.TX_TAG_RECOMMENDED
    report = result.get("infeasibility_report")
    if report is not None and report["representative"] is not None:
        tags[report["representative"]["plan_id"]] = T.TX_REPRESENTATIVE
    rows = []
    for c in last_round(result):
        issues = [T.TX_CAND_ISSUE.format(rule_id=r["rule_id"], result=r["result"])
                  for r in sorted(c["rule_results"], key=lambda r: r["rule_id"]) if r["result"] != "PASS"]
        rows.append({
            T.LABEL_CAND_DEPART: fmt_time(c["departure_time"]),
            T.LABEL_CARD_TYP: _time_or_none(c["eta_typ_end"]),
            T.LABEL_CARD_SAFE: _time_or_none(c["eta_safe_end"]),
            T.LABEL_CARD_MARGIN: margin_text(c["time_margin_s"]),
            T.LABEL_CAND_STATUS: T.STATUS_LABELS[c["plan_status"]][0],
            T.LABEL_CAND_ISSUES: T.TX_LIST_SEPARATOR.join(issues) if issues else NONE,
            T.LABEL_CAND_TAG: tags.get(c["plan_id"], ""),
        })
    return rows


def render_candidates(result: dict) -> None:
    with st.expander(T.TITLE_CANDIDATES):
        st.caption(T.TX_CANDIDATES_CAPTION)
        rows = candidate_rows(result)
        if rows:
            st.dataframe(rows, hide_index=True)


def replan_rows(result: dict) -> list[dict]:
    """RS-17: round, `change_summary` (「—」 for round 0), candidates evaluated, best status."""
    rows = []
    for r in result["replan_rounds"]:
        best = r["best_status"]
        best_text = T.TX_NO_CANDIDATES if best == "NO_CANDIDATES" else T.STATUS_LABELS[best][0]
        if best not in ("FEASIBLE", "CONDITIONAL", "INFEASIBLE", "NO_CANDIDATES"):
            raise ValueError("best_status is not one of SPEC-001 4.9")
        summary = r["change_summary"]
        rows.append({T.LABEL_ROUND: str(r["round_index"]),
                     T.LABEL_ROUND_CHANGES: NONE if r["round_index"] == 0 or summary is None else summary,
                     T.LABEL_ROUND_EVALUATED: str(r["candidates_evaluated"]),
                     T.LABEL_ROUND_BEST: best_text})
    return rows


def render_replan(result: dict) -> None:
    st.subheader(T.TITLE_REPLAN)
    st.caption(T.TX_REPLAN_CAPTION)
    rows = replan_rows(result)
    st.table([{k: md(v) for k, v in row.items()} for row in rows], hide_index=True)
    rounds = result["replan_rounds"]
    if rounds and rounds[-1]["stop_reason"] is not None:
        st.caption(T.TX_APP_STOP[rounds[-1]["stop_reason"]])


def render_validation_plan(result: dict) -> None:
    visual.render_mission_validation(result)                           # SPEC-APP v1.1 §14.4
    visual.render_validation_matrix(result)
    render_rules(result, recommended(result), T.TX_RECOMMENDED_CANDIDATE)
    render_final_check(result)
    render_candidates(result)
    render_replan(result)


# ================================================================ RS-7, RS-9, RS-10

def render_infeasible(result: dict, mode: str, trip_tab, validation_tab, entry_name=None) -> None:
    """RS-7 (CR-D1, CR-D2)."""
    report = result["infeasibility_report"]
    if result["evaluation"]["completed"] is not True or result["recommended_plan_id"] is not None:
        raise ValueError("an infeasible result must be completed and have no recommendation")
    with trip_tab:
        _badge(T.STATUS_LABELS["INFEASIBLE"])
        st.error(md(report["summary"]))
        visual.render_departure_clock(result)                          # SPEC-APP v1.1 §14.4
        visual.render_daylight_window(result)
        st.caption(T.TX_APP_INF_POINTER)
        render_conditions(result, entry_name)
        render_sources(result, mode)
    with validation_tab:
        st.error(T.TX_INF_SUMMARY_LABEL + md(report["summary"]))
        representative = report["representative"]
        if representative is not None:
            # D12: the Validation Matrix replaces the FAIL counts' caption and table; each row's FAIL
            # count is `fail_counts` (it is drawn from the rule results; the test compares the two).
            visual.render_validation_matrix(result)
            candidate = _candidate(result, representative["plan_id"])
            st.subheader(md(T.TX_REPRESENTATIVE_HEADING.format(label=T.TX_REPRESENTATIVE,
                                                                time=fmt_time(candidate["departure_time"]))))
            _badge(T.STATUS_LABELS["INFEASIBLE"])
            st.markdown(f"**{T.TX_NOT_VALID}**")
            st.caption(T.TX_APP_REP_METHOD)
        st.subheader(T.TITLE_ALTERNATIVES)
        if report["alternatives"]:
            st.markdown("\n".join(f"- {md(a['text'])}" for a in report["alternatives"]))
        st.caption(T.TX_APP_ALT_NOTE)
        if representative is not None:
            visual.render_mission_validation(result)
            render_rules(result, candidate, T.TX_REPRESENTATIVE)
        render_candidates(result)
        render_replan(result)


def render_failed(result: dict, mode: str, text: str, trip_tab, validation_tab, entry_name=None) -> None:
    """RS-9, RS-10: the message in both tabs; Trip Result also the conditions and the evidence."""
    with trip_tab:
        st.error(text)
        render_conditions(result, entry_name)
        render_sources(result, mode)
    with validation_tab:
        st.error(text)


# ================================================================ RS-1

def render_plan_result(result: dict, result_meta, *, mode: str, route_area, trip_tab, validation_tab,
                       entry_name=None, snapshot_only: bool = False) -> None:
    """RS-1 (see the module text)."""
    kind = result["result_kind"]
    if kind == "route_error":
        render_route_error(result, route_area, snapshot_only)
        with trip_tab:
            st.info(T.TX_NO_ROUTE)
            render_conditions(result, entry_name)
        with validation_tab:
            st.info(T.TX_NO_ROUTE)
        return
    if kind not in ("plan", "infeasible", "evaluation_failed", "output_validation_error"):
        raise ValueError("the result has a result_kind the page does not know")
    render_route_block(result, route_area, entry_name)
    if kind == "plan":
        with trip_tab:
            render_trip_plan(result, result_meta, mode, entry_name)
        with validation_tab:
            render_validation_plan(result)
    elif kind == "infeasible":
        render_infeasible(result, mode, trip_tab, validation_tab, entry_name)
    elif kind == "evaluation_failed":
        render_failed(result, mode, md(TX_EVALUATION_FAILED), trip_tab, validation_tab, entry_name)
    else:
        render_failed(result, mode, T.TX_APP_OUTPUT_ERROR, trip_tab, validation_tab, entry_name)
