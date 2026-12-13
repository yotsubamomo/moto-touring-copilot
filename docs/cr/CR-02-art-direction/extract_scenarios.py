"""CR-02 art direction: extract the S-01 and S-06 view models from the synthetic demo backend.

Runs the demo cases `feasible-attached` (S-01) and `replan-infeasible` (S-06) through
`moto_copilot.planner.run.start_plan` exactly as `app/demo.py` would, then formats every value with
the product's own formatters (`fmt_time`, `fmt_km`, `fmt_liters`, `fmt_pct`, `margin_text`). Nothing
is computed here that the product does not compute; the mockups only re-arrange these values.

Synthetic data only: the demo backend reads no file under `data/`, calls no API and opens no
network connection. Writes `scenarios.json` next to this file.

    .venv/Scripts/python.exe -X utf8 docs/cr/CR-02-art-direction/extract_scenarios.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "app"), str(ROOT / "src")]

from mtc_app.results import margin_text  # noqa: E402
from mtc_demo import fixtures  # noqa: E402
from mtc_demo.backend import DemoBackend  # noqa: E402
from mtc_demo.cases import case_by_id  # noqa: E402
from moto_copilot.plan import fmt_km, fmt_liters, fmt_pct, fmt_time  # noqa: E402
from moto_copilot.planner.form import PlanForm  # noqa: E402
import moto_copilot.planner.run as run  # noqa: E402

CASES = {"S-01": "feasible-attached", "S-06": "replan-infeasible"}
RULE_NAMES = {1: "日照與期限", 2: "油量", 3: "天氣", 4: "路況", 5: "可追溯"}
KIND = {"start": "起點", "turnaround": "折返點", "end": "終點"}
LEG = {"start": "去程", "turnaround": "去程", "end": "回程"}
SOURCE_TYPES = {"local_derived": "本地衍生資料", "local_config": "本地設定檔", "snapshot": "資料快照",
                "simulated": "模擬", "live_api": "真實 API"}
CLOCK = datetime(2026, 11, 21, 20, 0, tzinfo=fixtures.PLUS8)


def _plan(case_id: str) -> dict:
    case = case_by_id(case_id)
    p = case.preset
    at = lambda t: datetime.combine(p.plan_date, t, tzinfo=fixtures.PLUS8)  # noqa: E731
    form = PlanForm(plan_date=p.plan_date, earliest_departure=at(p.earliest_departure),
                    latest_arrival=at(p.latest_arrival), start_fuel_pct=p.start_fuel_pct,
                    trip_type=p.trip_type, free_text=p.free_text, target_gpx_ref=None,
                    target_gpx_turnaround_km=None, data_mode="snapshot")
    backend = DemoBackend(case_id, clock=lambda: CLOCK)
    outcome = run.start_plan(form, backend.new_context(request_id="cr02", now=CLOCK))
    return outcome.result, backend


def _rules(cand: dict) -> list[dict]:
    return [{"id": r["rule_id"], "name": RULE_NAMES[r["rule_id"]], "result": r["result"],
             "reason": r["reason"], "evidence": r["evidence_ids"],
             "guidance": r["manual_check_guidance"]} for r in cand["rule_results"]]


def _fuel(cand: dict) -> list[dict]:
    rows = []
    for cp in cand["fuel_plan"]["checkpoints"]:
        a, b = cp["arrival_typ"], cp["arrival_safe"]
        rows.append({"name": KIND[cp["kind"]], "leg": LEG[cp["kind"]],
                     "window": "—" if a is None else f"{fmt_time(a)}–{fmt_time(b)}",
                     "pct": fmt_pct(cp["fuel_on_arrival_pct"]), "l": fmt_liters(cp["fuel_on_arrival_l"]),
                     "pct_value": cp["fuel_on_arrival_pct"], "refuel": cp["refuel_planned"]})
    return rows


def view(label: str, case_id: str) -> dict:
    r, backend = _plan(case_id)
    cands = r["candidates"]
    last = max(c["round_index"] for c in cands)
    final = [c for c in cands if c["round_index"] == last]
    adopted = r["adopted_conditions"]
    req = adopted["route_request"]
    route = r["route"]
    stops = [req["origin"]["name"]] + [v["name"] for v in req["via"]] + [req["destination"]["name"]]
    profile = backend.profile_summary()
    vm = {
        "id": label, "case_id": case_id, "result_kind": r["result_kind"],
        "date": adopted["plan_date"], "earliest": fmt_time(adopted["earliest_departure"]),
        "deadline": fmt_time(adopted["latest_arrival"]), "fuel_start": fmt_pct(adopted["start_fuel_pct"]),
        "trip_type": "來回" if req["trip_type"] == "round_trip" else "單向",
        "stops": stops, "km": fmt_km(route["distance_m"]), "roads": list(dict.fromkeys(route["road_names"])),
        "leg_diff_pct": route["leg_length_diff_pct"], "coverage_pct": route["ridden_share_pct"],
        "freeway_check": route["freeway_check"], "snapshot_at": "2026-11-20 09:00",
        "dusk": fmt_time(fixtures.dusk_input().civil_dusk),
        "breaks": [{"after": b["after_checkpoint_id"], "min": b["duration_s"] // 60, "origin": b["origin"]}
                   for b in adopted["breaks"]],
        "step_min": r["evaluation"]["step_min"], "n_candidates": r["evaluation"]["candidates_total"],
        "grid": [{"dep": fmt_time(c["departure_time"]), "safe": fmt_time(c["eta_safe_end"]),
                  "status": c["plan_status"], "rules": [x["result"] for x in c["rule_results"]],
                  "margin": margin_text(c["time_margin_s"])} for c in final],
        "rounds": [{"round": x["round_index"], "change": x["change_summary"] or "—",
                    "evaluated": x["candidates_evaluated"], "best": x["best_status"]}
                   for x in r["replan_rounds"]],
        # The demo screen marks every evidence row 「模擬」 and shows the source type beside it.
        "evidence": [{"id": e["evidence_id"], "source": e["source"],
                      "type": SOURCE_TYPES.get(e["source_type"], e["source_type"]),
                      "version": e.get("version") or "—"} for e in r["evidence"]],
        "profile": {"trips": profile.trips if hasattr(profile, "trips") else None},
    }
    if r["recommended_plan_id"]:
        rec = next(c for c in cands if c["plan_id"] == r["recommended_plan_id"])
        vm.update(status="FEASIBLE", depart=fmt_time(rec["departure_time"]), typ=fmt_time(rec["eta_typ_end"]),
                  safe=fmt_time(rec["eta_safe_end"]), limit=fmt_time(rec["time_limit"]),
                  margin=margin_text(rec["time_margin_s"]), rules=_rules(rec), fuel=_fuel(rec),
                  reserve_l=fmt_liters(rec["fuel_plan"]["reserve_l"]), reserve_pct=rec["fuel_plan"]["reserve_pct"],
                  rule5={"result": r["explanation"]["rule5"]["result"]}, explanation=r["explanation"]["text"])
    else:
        rep_id = r["infeasibility_report"]["representative"]["plan_id"]
        rep = next(c for c in cands if c["plan_id"] == rep_id)
        rpt = r["infeasibility_report"]
        vm.update(status="INFEASIBLE", depart=None, typ=None, safe=None, margin=None,
                  limit=fmt_time(rep["time_limit"]), rep_depart=fmt_time(rep["departure_time"]),
                  rep_safe=fmt_time(rep["eta_safe_end"]), rules=_rules(rep), fuel=None,
                  reserve_l=fmt_liters(rep["fuel_plan"]["reserve_l"]), reserve_pct=rep["fuel_plan"]["reserve_pct"],
                  summary=rpt["summary"], fail_counts=rpt["fail_counts"],
                  alternatives=[a["text"] for a in rpt["alternatives"]], rule5=None, explanation=None)
    return vm


def profile_view() -> dict:
    backend = DemoBackend("feasible-attached", clock=lambda: CLOCK)
    s = backend.profile_summary()
    return json.loads(json.dumps(s, default=lambda o: {k: getattr(o, k) for k in getattr(o, "__slots__", ())}
                                 or getattr(o, "__dict__", repr(o)), ensure_ascii=False))


if __name__ == "__main__":
    out = {label: view(label, cid) for label, cid in CASES.items()}
    for vm in out.values():
        vm.pop("profile", None)
    out["profile"] = profile_view()
    (HERE / "scenarios.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", HERE / "scenarios.json")
