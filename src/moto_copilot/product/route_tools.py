"""The product's route-bound tools (SPEC-CONF DD-CONF-11; CONF-3).

The product knows the route only after UNDERSTAND, so it gives `planner.run.PlanContext` the
`route_tools` of DD-CONF-10: `ProductRouteTools(components)` is called by `planner.run` once, after
the route is resolved and before it is prepared, and returns the `planner.types.RouteTools` of that
route. For one `(resolved, form)`:

1. The route's segments: `routes.segment_route(resolved.route, category_scheme)` with the
   `category_scheme` of the current pace table (`Components.pace_inputs()`, which fails closed when
   the table changed after the readiness check), and their townships `routes.towns.map_segments`.
2. Dusk (rule 1): `planner.weather.dusk_for_route(dusk table, dusk_county_names(areas, route
   records), form.plan_date, data_mode="snapshot")`. The dusk table is a file, so its data is always
   `snapshot`, whatever the form's data mode.
3. Fuel stations (rule 2): `sources.stations.station_inputs(stations snapshot, form.plan_date,
   evidence=True)`.
4. Road events (rule 4): with a configured scenario file `sources.road_events.events_for(scenario,
   route_id, form.plan_date)`; without one `sources.road_events.no_source()` (rule 4 is UNKNOWN and
   the plan status is at most `CONDITIONAL`, DESIGN.md 4.2).
5. Rule 3: `planner.rule3_provider.build_rule3_input(forecast, segment towns, forecast_evidence=
   EV-FORECAST, area_evidence=EV-AREA)` with `EV-FORECAST = make_forecast_evidence(forecast,
   source_type="snapshot")` and `EV-AREA` of the township file: source `AREA_SOURCE`, source type
   `snapshot`, `snapshot_at` the file's retrieval date at 00:00 (+08:00), version the file's SHA-256
   and the coverage text `plan.texts.TX_EV_AREA_COVERAGE`. Townships or periods the forecast does not
   cover are UNKNOWN through the existing provider (`R3_AREA_UNMAPPED`, `R3_OUT_OF_COVERAGE`, ...);
   no value is filled in (NFR4; a route over two counties is UNKNOWN in the same way, D-31).

`placeholder_tools()` gives the four placeholders the product puts in the `PlanContext` before the
route is known (DD-CONF-11 (6)): `sources.dusk.no_source()`, a `StationInputs` without stations,
`sources.road_events.no_source()` and a `Rule3Input` whose `evaluate` raises a fixed-message error the
moment it is called. `planner.run` replaces all four before `prepare_route` or any evaluation runs.

This is deterministic code: no language model takes part, and it is not the PLANNER_ACQUIRE of
Algorithm 1 line 08. Nothing here writes a file, opens a network connection, reads an environment
variable, logs or prints. Every error leaves as a fixed-message error with no chained exception and
no coordinate, township name, county name, code or path in it; a component that is not ready is an
error too (fail closed: never a default value).
"""
from __future__ import annotations

from ..plan.texts import TX_EV_AREA_COVERAGE
from ..planner.form import PlanForm
from ..planner.rule3_provider import build_rule3_input, make_forecast_evidence
from ..planner.types import ResolvedRoute, RouteTools, Rule3Input, StationInputs
from ..planner.weather import dusk_county_names, dusk_for_route
from ..routes.segmenting import segment_route
from ..routes.towns import TownAreas, map_segments
from ..sources import dusk as _dusk
from ..sources import road_events as _road_events
from ..sources import stations as _stations
from .components import Components

__all__ = [
    "AREA_SOURCE",
    "PLACEHOLDER_RULE3",
    "PLACEHOLDER_STATIONS_VERSION",
    "ROUTE_TOOLS_FAILED",
    "ProductRouteTools",
    "placeholder_tools",
]

AREA_SOURCE = "內政部國土測繪中心 鄉鎮市區界線（1140318 版）"
"""DD-CONF-11 (5): the `source` of the product's `EV-AREA` (the same text as E2)."""

ROUTE_TOOLS_FAILED = "the route tools could not be built for this route (DD-CONF-11)"
PLACEHOLDER_RULE3 = "the rule 3 placeholder was used before the route tools were bound (DD-CONF-11 (6))"
PLACEHOLDER_STATIONS_VERSION = "placeholder-before-route"
_AREA_EVIDENCE_ID = "EV-AREA"
_AREA_SOURCE_TYPE = "snapshot"  # CL-WX-10
_DUSK_DATA_MODE = "snapshot"   # DD-CONF-11 (2): the dusk table is a file
_KINDS = (TypeError, ValueError, LookupError)  # kept builtin kinds of a failure; otherwise RuntimeError


# ================================================================ the placeholders (DD-CONF-11 (6))

def _placeholder_evaluate(context):
    raise RuntimeError(PLACEHOLDER_RULE3)


def placeholder_tools() -> RouteTools:
    """The four `PlanContext` tool inputs before the route is known (DD-CONF-11 (6)). Each one has no
    value and no Evidence; the rule 3 one raises a fixed-message RuntimeError when it is evaluated.
    `planner.run` replaces them through `ProductRouteTools` before they could be used."""
    return RouteTools(dusk=_dusk.no_source(),
                      stations=StationInputs((), PLACEHOLDER_STATIONS_VERSION, {}, None),
                      road_events=_road_events.no_source(),
                      rule3=Rule3Input(_placeholder_evaluate, None))


# ================================================================ EV-AREA

def _area_evidence(areas: TownAreas) -> dict:
    """DD-CONF-11 (5): `EV-AREA` of the township file the segment towns were made with."""
    retrieved = areas.source.get("retrieved")
    if type(retrieved) is not str:
        raise ValueError(ROUTE_TOOLS_FAILED)
    return {"evidence_id": _AREA_EVIDENCE_ID, "source": AREA_SOURCE, "source_type": _AREA_SOURCE_TYPE,
            "fetched_at": None, "snapshot_at": f"{retrieved}T00:00:00+08:00", "built_at": None,
            "version": areas.version, "coverage": TX_EV_AREA_COVERAGE, "simulated": False}


# ================================================================ the route tools (DD-CONF-11)

class ProductRouteTools:
    """DD-CONF-11: the product's `PlanContext.route_tools` (see the module text). Built on one
    `Components`; the `repr` shows nothing of it."""

    __slots__ = ("_components",)

    def __init__(self, components: Components) -> None:
        if type(components) is not Components:
            raise TypeError("ProductRouteTools takes the product's Components")
        self._components = components

    def __repr__(self) -> str:
        return "ProductRouteTools()"

    def __call__(self, resolved: ResolvedRoute, form: PlanForm) -> RouteTools:
        """The `RouteTools` of `resolved` for `form` (DD-CONF-11 (1) to (5)). Any failure, a component
        that is not ready included, is a fixed-message error of the same builtin kind (RuntimeError
        otherwise) with no chained exception."""
        if type(resolved) is not ResolvedRoute:
            raise TypeError("ProductRouteTools takes a planner.types.ResolvedRoute")
        if type(form) is not PlanForm:
            raise TypeError("ProductRouteTools takes a planner.form.PlanForm")
        failed, kind, tools = False, RuntimeError, None
        try:
            tools = self._build(resolved, form)
        except Exception as error:  # noqa: BLE001 - replaced below, outside the handler (no chain)
            failed = True
            kind = next((k for k in _KINDS if isinstance(error, k)), RuntimeError)
        if failed:
            raise _fixed_error(kind)
        return tools

    def _build(self, resolved: ResolvedRoute, form: PlanForm) -> RouteTools:
        c = self._components
        forecast, areas, table, stations = c.forecast, c.town_areas, c.dusk_table, c.stations_snapshot
        if forecast is None or areas is None or table is None or stations is None:
            raise RuntimeError(ROUTE_TOOLS_FAILED)     # rule3 or sources not ready: fail closed
        header = c.pace_inputs().header               # the current table (fails closed if it changed)
        route = resolved.route
        segmented = segment_route(route, header["category_scheme"])
        segment_towns = map_segments(segmented, areas)
        dusk = dusk_for_route(table, dusk_county_names(areas, segmented.segments), form.plan_date,
                              data_mode=_DUSK_DATA_MODE)
        station_inputs = _stations.station_inputs(stations, form.plan_date, evidence=True)
        scenario = c.road_events
        if scenario is not None:
            road = _road_events.events_for(scenario, route.route_id, form.plan_date)
        else:
            road = _road_events.no_source()
        rule3 = build_rule3_input(forecast, segment_towns,
                                  forecast_evidence=make_forecast_evidence(forecast, source_type="snapshot"),
                                  area_evidence=_area_evidence(areas))
        return RouteTools(dusk=dusk, stations=station_inputs, road_events=road, rule3=rule3)


def _fixed_error(kind) -> Exception:
    """A new error of `kind` with the fixed message (made outside any handler: no chain)."""
    return kind(ROUTE_TOOLS_FAILED)
