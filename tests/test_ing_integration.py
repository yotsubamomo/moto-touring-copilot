"""SPEC-ING v1 SING-AC2, the integration test of Ticket ING-4 (Issue #89; CL-ING-11).

One test function runs the steps (a) to (f) of SING-AC2 in order. (a) to (d) and (f) use one
history store and one AppTest session of `page.render` with the test backend `StoreBackend` of
`tests/app_support.py`; the state is never rebuilt between them. (e) builds a second store with
`seed_store` (a synthetic trip manifest, a synthetic GPX folder and a reserved-hash file with one
synthetic holdout entry) and uploads through a second AppTest.

Everything is synthetic: the stores, the GPX folder, the manifest and the reserved-hash file are
written under `tmp_path` (never a folder of the repository or under `data/`); every GPX is built in
memory by `tests/history_synthetic.py` (coordinates next to 10 deg N, 20 deg E, times in 2030) and
every upload or file name starts with `synthetic-`; no `.gpx` file is read from or added to the
repository. Planning is the demo backend's (synthetic inputs, scripted Planner replies). The test
runs under the network guard and the `anthropic.Anthropic` construction counter of
`tests/app_support.py` (E-4): no network, no API, no LLM, no environment variable.

The expected summary of (b) is computed from the three uploaded files directly (`ingest` with the
default `IngestParams`, `pace.build_pace_table(..., min_segments=30)`, `profile_summary_from`); it is
never taken from `store.current()`. The verdict of every upload is read from the `UpdateResult` that
`ProfileStore.update` returns (a spy that only records it), so that the kind of a skipped file
(`content`, `reserved`) is checked, not only the count on the page.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
from pathlib import Path

import pytest

import history_synthetic as H
from app_support import (
    APP_TIMEOUT,
    PLUS8,
    STUB,
    StoreBackend,
    apptest_socketpair,
    no_network_no_llm,
    stub_test,
    walk,
)
from moto_copilot.history.ledger import StoreState, parse_store
from moto_copilot.history.store import ProfileStore, seed_store
from moto_copilot.ingest import IngestParams, build_rows, read_gpx, to_public
from moto_copilot.pace import build_pace_table, load_pace_table
from moto_copilot.plan import fmt_km
from moto_copilot.plan.tables import CATEGORY_NAMES
from moto_copilot.planner import run as RUN

import mtc_app.backend as BE
import mtc_app.page as P
import mtc_app.session as S
import mtc_app.texts as T
import mtc_demo.backend as DB
from mtc_demo.backend import DemoBackend

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

NOW = dt.datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
GPX_MIME = "application/gpx+xml"
CASE_ID = "feasible-attached"
MIN_SEGMENTS = 30
E_STUB_KEY = "ing4-e-backend"
E_SCRIPT = (
    "from app_support import STUB\n"
    "from mtc_app import page\n"
    f"page.render(STUB[{E_STUB_KEY!r}], demo=STUB.get({E_STUB_KEY + '-demo'!r}))\n"
)

# Synthetic rides (history_synthetic: 10 deg N, 20 deg E, 2030). Different lengths and turn rates,
# so that the three files of (b) are readable, distinct and fall into more than one category.
FILES_B = [H.curved_gpx(1, 9000.0), H.curved_gpx(2, 9000.0, turn_deg_per_km=200.0), H.curved_gpx(3, 12000.0)]
FILE_D = H.curved_gpx(4, 10000.0, turn_deg_per_km=80.0)
FILE_F = H.curved_gpx(5, 9000.0, turn_deg_per_km=40.0)
E_PACE = {"synthetic-e-pace-a.gpx": H.curved_gpx(11, 9000.0),
          "synthetic-e-pace-b.gpx": H.curved_gpx(12, 9000.0, turn_deg_per_km=200.0)}
E_HOLDOUT = H.curved_gpx(13, 10000.0)
E_TRIPS = [
    {"trip_id": "T001", "source_file": "synthetic-e-pace-a.gpx", "trip_role": "pace", "role_status": "confirmed"},
    {"trip_id": "T002", "source_file": "synthetic-e-holdout.gpx", "trip_role": "holdout", "role_status": "confirmed"},
    {"trip_id": "T003", "source_file": "synthetic-e-pace-b.gpx", "trip_role": "pace", "role_status": "confirmed"},
]
E_HOLDOUT_ID = "T002"


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for the test; the demo's clock is fixed; `STUB` is emptied before and after."""
    monkeypatch.setattr(DB, "_default_clock", lambda: NOW)
    STUB.clear()
    yield
    STUB.clear()


# ================================================================ helpers (synthetic only)

class CountingBackend(StoreBackend):
    """`StoreBackend` counting its `new_context` calls (an update plans nothing)."""

    def __init__(self, store, **kwargs):
        super().__init__(store, **kwargs)
        self.contexts = 0

    def new_context(self, *, request_id, now):
        self.contexts += 1
        return super().new_context(request_id=request_id, now=now)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def state_of(folder: Path) -> StoreState:
    return parse_store((folder / "store.json").read_bytes())


def trip_map(state: StoreState) -> list[tuple]:
    return [(e.trip_id, e.trip_role, e.content_sha256, e.track_sha256, e.origin) for e in state.trips]


def names_in(folder: Path) -> set[str]:
    return {p.name for p in folder.iterdir()}


def kind(node) -> str:
    return type(node).__name__


def value(node):
    try:
        found = node.value
    except Exception:  # noqa: BLE001 - a node without a value
        return None
    return found if isinstance(found, str) else None


def texts_of(at, kind_name: str) -> list[str]:
    return [value(n) for n in walk(at._tree) if kind(n) == kind_name]


def profile_expander(at):
    found = [e for e in at.expander if e.label == T.TX_PROFILE_TITLE]
    assert len(found) == 1
    return found[0]


def inside_profile(at, kind_name: str) -> list:
    return [value(n) for n in walk(profile_expander(at)) if kind(n) == kind_name]


def stale_warnings(at) -> list[str]:
    head = T.TX_APP_STALE.split("{")[0]
    return [t for t in texts_of(at, "Warning") if t and t.startswith(head)]


def upload_and_press(at, datas: list[bytes], names: list[str]):
    assert len(names) == len(datas) and all(n.startswith("synthetic-") for n in names)
    uploaders = list(at.file_uploader)
    assert len(uploaders) == 1
    uploaders[0].set_value([(name, data, GPX_MIME) for name, data in zip(names, datas)]).run()
    assert not at.exception
    at.button(key=P.K_PROFILE_UPDATE).click().run()
    assert not at.exception
    return at


def assert_summary_shown(at, summary) -> None:
    """The three metrics and the category table of the Profile block are those of `summary`."""
    metrics = [(m.label, m.value) for m in at.metric]
    km = T.LABEL_NONE if summary.total_km is None else fmt_km(summary.total_km * 1000)
    assert metrics == [(T.LABEL_METRIC_TRIPS, str(summary.n_trips)),
                       (T.LABEL_METRIC_SEGMENTS, str(summary.n_segments)), (T.LABEL_METRIC_KM, km)]
    tables = [t for t in walk(profile_expander(at)) if kind(t) == "Table"]
    assert len(tables) == 1
    frame = tables[0].value
    assert list(frame.columns) == [T.LABEL_COL_CATEGORY, T.LABEL_COL_SEGMENTS, T.LABEL_COL_TRIPS,
                                   T.LABEL_COL_ENOUGH]
    shown = [[str(v) for v in row] for row in frame.itertuples(index=False)]
    expected = [[CATEGORY_NAMES[c.category], str(c.n_segments),
                 T.LABEL_NONE if c.n_trips is None else str(c.n_trips),
                 T.LABEL_ENOUGH if c.sufficient else T.LABEL_NOT_ENOUGH] for c in summary.categories]
    assert shown == expected


def expected_summary(datas: list[bytes], pace_version: str):
    """(b): the summary computed directly from the files, never from the store.

    Trip ids follow DD-ING-5 (accepted files numbered in increasing `content_sha256` order from
    T001 in an empty store); the public rows use the default `IngestParams`; the table is
    `pace.build_pace_table(..., min_segments=30)` and the summary BE-4's `profile_summary_from`.
    """
    ordered = sorted(datas, key=sha256)
    trip_ids = [f"T{n:03d}" for n in range(1, len(ordered) + 1)]
    rows: list[dict] = []
    for trip_id, data in zip(trip_ids, ordered):
        points, _ = read_gpx(io.BytesIO(data))
        private, _ = build_rows(points, trip_id=trip_id, trip_role="pace", route_id=None, params=IngestParams())
        assert private
        rows += to_public(private)
    header, categories = build_pace_table(rows, trip_ids, pace_version=pace_version, min_segments=MIN_SEGMENTS,
                                          built_at=NOW)
    summary = BE.profile_summary_from(header, categories, rows)
    return summary, dict(zip(trip_ids, (sha256(d) for d in ordered)))


@pytest.fixture
def plan_calls(monkeypatch):
    seen = {"start_plan": 0, "continue_plan": 0}
    start, cont = RUN.start_plan, RUN.continue_plan

    def start_plan(form, ctx):
        seen["start_plan"] += 1
        return start(form, ctx)

    def continue_plan(pending, answers, ctx):
        seen["continue_plan"] += 1
        return cont(pending, answers, ctx)

    monkeypatch.setattr(RUN, "start_plan", start_plan)
    monkeypatch.setattr(RUN, "continue_plan", continue_plan)
    yield seen


@pytest.fixture
def update_results(monkeypatch):
    """Every `UpdateResult` that `ProfileStore.update` returns, in call order (a spy only)."""
    seen = []
    real = ProfileStore.update

    def update(self, datas, *, now):
        result = real(self, datas, now=now)
        seen.append(result)
        return result

    monkeypatch.setattr(ProfileStore, "update", update)
    yield seen


# ================================================================ SING-AC2 (a) to (f)

def test_sing_ac2_the_upload_sequence_through_the_page(tmp_path, plan_calls, update_results):
    demo_panel = P.DemoPanel.of([c for c in DemoBackend.cases() if c.case_id == CASE_ID])

    # ---------------------------------------------------------------- (a) an empty store -> TX_U6_NO_GPX
    folder = tmp_path / "synthetic-store"
    folder.mkdir()
    store = ProfileStore.create(folder)
    backend = CountingBackend(store, case_id=CASE_ID)
    STUB["backend"] = backend
    STUB["demo"] = demo_panel
    at = stub_test().run()
    assert not at.exception
    assert state_of(folder).pace_version is None and state_of(folder).trips == ()
    assert profile_expander(at).proto.expanded is True
    assert inside_profile(at, "Info")[:1] == [T.TX_U6_NO_GPX]
    assert len(at.metric) == 0

    # ---------------------------------------------------------------- (b) 3 readable, distinct files -> user-01
    assert len({sha256(d) for d in FILES_B}) == 3
    upload_and_press(at, FILES_B, [f"synthetic-b-{i}.gpx" for i in range(3)])
    assert len(update_results) == 1
    result_b = update_results[-1]
    assert result_b.verdicts == ("accepted",) * 3 and result_b.added == 3 and result_b.skipped == 0
    text_b = "處理結果：新增 3 個；略過 0 個內容重複的。"
    assert T.ing_result(3, 0, ()) == text_b
    assert text_b in texts_of(at, "Info")
    state_b = state_of(folder)
    assert state_b.pace_version == "user-01"
    assert BE.read_profile(store).pace_version == "user-01"             # the summary's version
    assert names_in(folder / "pace") == {"user-01.json"}
    summary_b, hashes_b = expected_summary(FILES_B, "user-01")
    assert summary_b.pace_version == "user-01" and summary_b.n_trips == 3
    assert {e.trip_id: e.content_sha256 for e in state_b.trips} == hashes_b
    assert all(e.trip_role == "pace" and e.origin == "upload" for e in state_b.trips)
    assert_summary_shown(at, summary_b)

    # ---------------------------------------------------------------- (c) the same bytes, other names -> nothing new
    before_c = H.snapshot(folder)
    upload_and_press(at, FILES_B, [f"synthetic-renamed-{i}.gpx" for i in range(3)])
    assert len(update_results) == 2
    result_c = update_results[-1]
    assert result_c.verdicts == ("content",) * 3
    assert (result_c.added, result_c.skipped, result_c.skipped_reserved, result_c.pace_version) == (0, 3, 0, None)
    text_c = "處理結果：新增 0 個；略過 3 個內容重複的。個人配速表沒有變更。"
    assert T.ing_result(0, 3, ()) == text_c
    assert text_c in texts_of(at, "Info")
    state_c = state_of(folder)
    assert trip_map(state_c) == trip_map(state_b)
    assert state_c.pace_version == "user-01"
    assert names_in(folder / "pace") == {"user-01.json"}
    assert H.snapshot(folder) == before_c
    assert_summary_shown(at, summary_b)

    # ---------------------------------------------------------------- (d) 1 new file -> user-02, the next trip id
    assert sha256(FILE_D) not in hashes_b.values()
    upload_and_press(at, [FILE_D], ["synthetic-d-0.gpx"])
    assert len(update_results) == 3
    result_d = update_results[-1]
    assert result_d.verdicts == ("accepted",) and result_d.added == 1 and result_d.pace_version == "user-02"
    text_d = "處理結果：新增 1 個；略過 0 個內容重複的。"
    assert T.ing_result(1, 0, ()) == text_d
    assert text_d in texts_of(at, "Info")
    state_d = state_of(folder)
    assert state_d.pace_version == "user-02"
    new_id = f"T{max(int(e.trip_id[1:]) for e in state_c.trips) + 1:03d}"
    assert new_id == "T004"
    assert trip_map(state_d)[:-1] == trip_map(state_c)                  # the trip ids that were there
    assert trip_map(state_d)[-1][:3] == (new_id, "pace", sha256(FILE_D))
    assert names_in(folder / "pace") == {"user-01.json", "user-02.json"}
    assert [m.value for m in at.metric][:1] == ["4"]

    # ---------------------------------------------------------------- (e) seed with a reserved entry; its bytes are skipped
    e_root = tmp_path / "synthetic-e"
    e_root.mkdir()
    e_gpx = e_root / "synthetic-e-gpx"
    e_gpx.mkdir()
    for name, data in {**E_PACE, "synthetic-e-holdout.gpx": E_HOLDOUT}.items():
        (e_gpx / name).write_bytes(data)
    e_manifest = e_root / "synthetic-e-manifest.json"
    e_manifest.write_text(json.dumps({"trips": E_TRIPS}), encoding="utf-8")
    e_reserved = e_root / "synthetic-e-reserved.json"
    e_reserved.write_text(json.dumps({"format": "moto-reserved-hashes/1",
                                      "entries": [{"trip_id": E_HOLDOUT_ID, "content_sha256": sha256(E_HOLDOUT)}]}),
                          encoding="utf-8")
    e_folder = e_root / "synthetic-e-store"
    e_folder.mkdir()
    e_store = seed_store(e_folder, trip_manifest=e_manifest, gpx_dir=e_gpx, reserved_hashes=e_reserved, now=NOW)
    e_state = state_of(e_folder)
    assert e_state.pace_version == "user-01"
    assert [(e.trip_id, e.trip_role, e.content_sha256) for e in e_state.trips if e.trip_role != "pace"] == [
        (E_HOLDOUT_ID, "holdout", sha256(E_HOLDOUT))]
    from streamlit.testing.v1 import AppTest

    STUB[E_STUB_KEY] = StoreBackend(e_store, case_id=CASE_ID)
    STUB[E_STUB_KEY + "-demo"] = demo_panel
    at_e = AppTest.from_string(E_SCRIPT, default_timeout=APP_TIMEOUT).run()
    assert not at_e.exception
    before_e = H.snapshot(e_folder)
    upload_and_press(at_e, [E_HOLDOUT], ["synthetic-e-0.gpx"])
    assert len(update_results) == 4
    result_e = update_results[-1]
    assert result_e.verdicts == ("reserved",)
    assert (result_e.added, result_e.skipped, result_e.skipped_reserved, result_e.pace_version) == (0, 1, 1, None)
    text_e = "處理結果：新增 0 個；略過 1 個內容重複的。個人配速表沒有變更。"
    assert T.ing_result(0, 1, ()) == text_e
    assert text_e in texts_of(at_e, "Info")
    assert state_of(e_folder).pace_version == "user-01"
    assert names_in(e_folder / "pace") == {"user-01.json"}
    assert H.snapshot(e_folder) == before_e
    header_e, _ = load_pace_table(e_folder / "pace" / "user-01.json")
    pace_ids_e = sorted(t["trip_id"] for t in E_TRIPS if t["trip_role"] == "pace")
    assert E_HOLDOUT_ID not in header_e["trip_ids"] and header_e["trip_ids"] == pace_ids_e
    assert [m.value for m in at_e.metric][:1] == [str(len(pace_ids_e))]   # the trips of the summary
    assert BE.read_profile(e_store).summary.n_trips == len(pace_ids_e)
    # the first session and its store were not touched by (e)
    assert STUB["backend"] is backend and trip_map(state_of(folder)) == trip_map(state_d)

    # ---------------------------------------------------------------- (f) a plan, then 1 new file -> stale, no planning
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key="mtc-button-plan").click().run()
    assert not at.exception
    result = at.session_state[S.OUTCOME]
    assert isinstance(result, RUN.PlanOutcome)
    assert at.session_state[S.RESULT_PACE] == "user-02"                 # the version stored with the plan
    assert stale_warnings(at) == []                                      # the result is current
    counts = (plan_calls["start_plan"], plan_calls["continue_plan"], backend.contexts)
    assert counts[0] == 1
    tabs_before = [value(n) for n in walk(at.tabs[0])]
    upload_and_press(at, [FILE_F], ["synthetic-f-0.gpx"])
    assert len(update_results) == 5
    assert update_results[-1].verdicts == ("accepted",) and update_results[-1].pace_version == "user-03"
    assert state_of(folder).pace_version == "user-03"
    assert (plan_calls["start_plan"], plan_calls["continue_plan"], backend.contexts) == counts
    assert stale_warnings(at) == [T.TX_APP_STALE.format(reason=T.TX_ING_STALE_PROFILE)]
    assert at.session_state[S.OUTCOME] is result                        # the old result is still shown
    assert [value(n) for n in walk(at.tabs[0])] == tabs_before
