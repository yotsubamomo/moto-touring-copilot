"""SPEC-ING v1 ING-3 (Issue #81): the Profile block's upload and update (DD-ING-12, DD-ING-13).

Headless Streamlit AppTest of `app/main.py`, `app/demo.py` and of the page with the test backend
`StoreBackend` of `tests/app_support.py`, whose history store is a folder under `tmp_path` (no server
is started; no folder of the repository or under `data/` is used). Every GPX is synthetic and built
in memory by `tests/history_synthetic.py`; the upload names are `synthetic-...`; no `.gpx` file is
read from or added to the repository. Planning is the demo backend's (synthetic inputs, scripted
Planner replies). Every test runs under the network guard and the `anthropic.Anthropic`
construction counter of `tests/app_support.py` (E-4): no network, no API, no LLM.
"""
from __future__ import annotations

import ast
import builtins
import dataclasses
import io
import os
import re
from datetime import datetime
from pathlib import Path

import pytest

import history_synthetic as H
from app_support import (
    APP_DIR,
    PLUS8,
    ROOT,
    STUB,
    StoreBackend,
    app_test,
    apptest_socketpair,
    assert_committed_lf,
    no_network_no_llm,
    page_strings,
    stub_test,
    walk,
)
from moto_copilot.history.ledger import StoreState, TripEntry, dump_store, parse_store
from moto_copilot.history.reading import REASONS
from moto_copilot.history.store import ProfileStore, StoreBusy, StoreInconsistent, UpdateRefused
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

NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
MARKER = "ZQX-ING3-SECRET"
GPX_MIME = "application/gpx+xml"
JUNK = b"synthetic bytes that are not a GPX file"
MTC_APP_DIR = APP_DIR / "mtc_app"
CHANGED_APP_FILES = [MTC_APP_DIR / name for name in ("backend.py", "page.py", "session.py", "texts.py")] + [
    APP_DIR / "mtc_demo" / "backend.py"]
RECORD = ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-ing.md"


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for every test of this module; the demo's clock is fixed; `STUB` is emptied."""
    monkeypatch.setattr(DB, "_default_clock", lambda: NOW)
    STUB.clear()
    yield
    STUB.clear()


# ================================================================ helpers

def ride(n: int) -> bytes:
    """A usable synthetic ride of 9 km (about 5 timed segments)."""
    return H.curved_gpx(n, 9000.0)


def sparse(n: int) -> bytes:
    """A synthetic ride recorded every 20 s: no timed segment."""
    return H.curved_gpx(n, 9000.0, every_s=20)


def new_store(tmp_path) -> ProfileStore:
    folder = tmp_path / "synthetic-store"
    folder.mkdir()
    return ProfileStore.create(folder)


def folder_of(store: ProfileStore) -> Path:
    return store._dir


def state_of(store: ProfileStore) -> StoreState:
    return parse_store((folder_of(store) / "store.json").read_bytes())


class CountingBackend(StoreBackend):
    """`StoreBackend` counting its `new_context` calls (CR-P6: an update plans nothing)."""

    def __init__(self, store, **kwargs):
        super().__init__(store, **kwargs)
        self.contexts = 0

    def new_context(self, *, request_id, now):
        self.contexts += 1
        return super().new_context(request_id=request_id, now=now)


def store_at(store, case_id: str = "feasible-attached"):
    """The page with a store backend; the demo panel holds only `case_id` (its preset)."""
    backend = CountingBackend(store, case_id=case_id)
    STUB["backend"] = backend
    STUB["demo"] = P.DemoPanel.of([c for c in DemoBackend.cases() if c.case_id == case_id])
    at = stub_test().run()
    assert not at.exception
    return at


def load_and_plan(at):
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key="mtc-button-plan").click().run()
    assert not at.exception
    return at


def upload(at, datas: list[bytes]):
    names = [f"synthetic-{i}.gpx" for i in range(len(datas))]
    uploaders = [u for u in at.file_uploader]
    assert len(uploaders) == 1
    uploaders[0].set_value([(name, data, GPX_MIME) for name, data in zip(names, datas)]).run()
    assert not at.exception
    return at


def press(at):
    at.button(key=P.K_PROFILE_UPDATE).click().run()
    assert not at.exception
    return at


def get(at, key):
    return at.session_state[key] if key in at.session_state else None


def kind(node) -> str:
    return type(node).__name__


def value(node):
    try:
        found = node.value
    except Exception:  # noqa: BLE001 - a node without a value
        return None
    return found if isinstance(found, str) else None


def nodes(at) -> list:
    return list(walk(at._tree))


def profile_expander(at):
    found = [e for e in at.expander if e.label == T.TX_PROFILE_TITLE]
    assert len(found) == 1
    return found[0]


def inside_profile(at, kind_name: str | None = None) -> list:
    return [value(n) for n in walk(profile_expander(at)) if kind_name is None or kind(n) == kind_name]


def texts_of(at, kind_name: str) -> list[str]:
    return [value(n) for n in nodes(at) if kind(n) == kind_name]


def statuses(at) -> list:
    return [n for n in nodes(at) if kind(n) == "Status"]


def stale_warnings(at) -> list[str]:
    head = T.TX_APP_STALE.split("{")[0]
    return [t for t in texts_of(at, "Warning") if t and t.startswith(head)]


def update_calls(monkeypatch) -> list:
    """Counts `ProfileStore.update` calls; the data passed are kept as their count only."""
    seen = []
    real = ProfileStore.update

    def update(self, datas, *, now):
        seen.append((len(datas), now))
        return real(self, datas, now=now)

    monkeypatch.setattr(ProfileStore, "update", update)
    return seen


@pytest.fixture
def calls(monkeypatch):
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


def _values(item, depth: int = 0):
    """Every value inside a session value (containers and dataclasses, recursively)."""
    assert depth < 30
    yield item
    if isinstance(item, dict):
        for k, v in item.items():
            yield from _values(k, depth + 1)
            yield from _values(v, depth + 1)
    elif isinstance(item, (list, tuple, set, frozenset)):
        for v in item:
            yield from _values(v, depth + 1)
    elif dataclasses.is_dataclass(item) and not isinstance(item, type):
        for field in dataclasses.fields(item):
            yield from _values(getattr(item, field.name), depth + 1)


def assert_clean_session(at) -> None:
    """AC(3): no `bytes`, no `UploadedFile` and no file name in any session value."""
    state = dict(at.session_state.items())
    inner = at.session_state._state._state
    for name in ("_old_state", "_new_session_state"):
        state.update({f"{name}:{k}": v for k, v in getattr(inner, name).items()})
    assert state
    for key, item in state.items():
        for v in _values(item):
            assert not isinstance(v, (bytes, bytearray, memoryview)), key
            assert "UploadedFile" not in type(v).__name__, key
            if isinstance(v, str):
                assert "synthetic-" not in v and ".gpx" not in v.lower(), key


def summary_of(store) -> BE.ProfileSummary:
    current = store.current()
    return BE.profile_summary_from(current.header, current.categories, current.rows)


def assert_summary_shown(at, summary) -> None:
    metrics = [(m.label, m.value) for m in at.metric]
    km = T.LABEL_NONE if summary.total_km is None else fmt_km(summary.total_km * 1000)
    assert metrics == [(T.LABEL_METRIC_TRIPS, str(summary.n_trips)),
                       (T.LABEL_METRIC_SEGMENTS, str(summary.n_segments)), (T.LABEL_METRIC_KM, km)]
    tables = [t for t in walk(profile_expander(at)) if kind(t) == "Table"]
    assert len(tables) == 1
    frame = tables[0].value
    shown = [[str(v) for v in row] for row in frame.itertuples(index=False)]
    expected = [[CATEGORY_NAMES[c.category], str(c.n_segments),
                 T.LABEL_NONE if c.n_trips is None else str(c.n_trips),
                 T.LABEL_ENOUGH if c.sufficient else T.LABEL_NOT_ENOUGH] for c in summary.categories]
    assert list(frame.columns) == [T.LABEL_COL_CATEGORY, T.LABEL_COL_SEGMENTS, T.LABEL_COL_TRIPS,
                                   T.LABEL_COL_ENOUGH]
    assert shown == expected


# ================================================================ AC(1) the product entry

def test_ac1_the_product_entry_has_no_store_no_upload_and_opens_no_file(monkeypatch):
    assert BE.ProductBackend().profile_store() is None
    at = app_test("main.py").run()
    assert not at.exception
    opened = []
    for owner, name in ((builtins, "open"), (io, "open"), (os, "open")):
        real = getattr(owner, name)

        def counting(*args, _real=real, **kwargs):
            opened.append(1)
            return _real(*args, **kwargs)

        monkeypatch.setattr(owner, name, counting)
    at.run()
    monkeypatch.undo()
    assert not at.exception
    assert opened == []
    inside = inside_profile(at)
    assert T.TX_APP_PROFILE_NOT_SET in inside                                # PF-3
    assert inside_profile(at, "Caption")[:1] == [T.TX_ING_NO_STORE]
    assert T.TX_APP_PROFILE_UPLOAD_PENDING not in page_strings(at)
    assert at.get("file_uploader") == []
    assert [b for b in at.button if b.label == T.TX_ING_UPDATE_BUTTON] == []
    assert statuses(at) == []


# ================================================================ AC(2) the demo entry

@pytest.mark.parametrize("case_id", [None, "coverage-zero"])
def test_ac2_the_demo_entry_has_no_upload_and_its_summary_is_unchanged(case_id):
    assert DemoBackend(case_id).profile_store() is None
    at = app_test("demo.py").run()
    if case_id is not None:
        at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
        at.button(key=P.K_DEMO_LOAD).click().run()
    assert not at.exception
    assert T.TX_ING_DEMO_NO_UPLOAD in inside_profile(at, "Caption")
    assert T.TX_ING_NO_STORE not in page_strings(at)
    assert at.get("file_uploader") == []
    assert [b for b in at.button if b.label == T.TX_ING_UPDATE_BUTTON] == []
    summary = DemoBackend(case_id).profile_summary()
    assert_summary_shown(at, summary)
    badges = [value(n) for n in nodes(at) if kind(n) == "Markdown" and "-badge[" in (value(n) or "")]
    assert ":violet-badge[模擬]" in badges


# ================================================================ AC(3) the upload and the update

def test_ac3_the_upload_element_takes_several_gpx_files(tmp_path):
    at = store_at(new_store(tmp_path))
    uploader = at.file_uploader[0]
    assert uploader.accept_multiple_files and uploader.allowed_type == [".gpx"]
    assert uploader.label == T.TX_ING_UPLOAD_LABEL and uploader.key == "mtc-profile-upload-0"
    assert [kind(n) for n in walk(profile_expander(at))].count("FileUploader") == 1
    assert [b.label for b in walk(profile_expander(at)) if kind(b) == "Button"] == [T.TX_ING_UPDATE_BUTTON]
    assert T.TX_U7 in inside_profile(at, "Caption")


def test_ac3_a_press_without_a_file_warns_and_does_not_update(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    seen = update_calls(monkeypatch)
    before = H.snapshot(folder_of(store))
    at = press(store_at(store))
    assert seen == []
    assert T.TX_ING_NONE_SELECTED in texts_of(at, "Warning")
    assert statuses(at) == []
    assert H.snapshot(folder_of(store)) == before
    assert at.file_uploader[0].key == "mtc-profile-upload-0"               # nothing to clear


def test_ac3_three_files_one_duplicate_one_unreadable(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    seen = update_calls(monkeypatch)
    at = upload(store_at(store), [ride(1), ride(1), JUNK])
    assert len(at.file_uploader[0].value) == 3
    with pytest.raises(AssertionError):
        assert_clean_session(at)                                            # the scan sees the files
    press(at)
    assert len(seen) == 1 and seen[0][0] == 3 and seen[0][1].tzinfo is not None
    # st.status with the steps, under the Profile block
    found = statuses(at)
    assert len(found) == 1
    status = found[0]
    assert status.label == T.TX_ING_STATUS_DONE and status.state == "complete"
    assert [value(n) for n in walk(status) if kind(n) == "Markdown"] == list(T.TX_ING_STEPS)
    order = nodes(at)
    assert order.index(status) > order.index(profile_expander(at))
    assert order.index(status) < [i for i, n in enumerate(order) if kind(n) == "Header"][0]
    # TX-ING-RESULT, word for word, as st.warning
    text = "處理結果：新增 1 個；略過 1 個內容重複的；1 個無法讀取（原因：不是可讀取的 GPX 檔）。"
    assert T.ing_result(1, 1, (("not_gpx", 1),)) == text
    assert text in texts_of(at, "Warning") and text not in texts_of(at, "Info")
    # the summary is the store's (BE-4 of the current table)
    assert_summary_shown(at, summary_of(store))
    # the element is empty again under a new key, and the session holds no file
    assert [(u.key, u.value) for u in at.file_uploader] == [("mtc-profile-upload-1", [])]
    assert "mtc-profile-upload-0" not in at.session_state
    assert_clean_session(at)
    at.run()                                                                # a later run shows the same
    assert not at.exception and statuses(at) == [] and text in texts_of(at, "Warning")
    assert_clean_session(at)


def test_ac3_a_result_without_an_unreadable_file_is_info(tmp_path):
    store = new_store(tmp_path)
    at = press(upload(store_at(store), [ride(1), ride(2)]))
    text = T.ing_result(2, 0, ())
    assert text == "處理結果：新增 2 個；略過 0 個內容重複的。"
    assert text in texts_of(at, "Info") and text not in texts_of(at, "Warning")
    assert statuses(at)[0].label == T.TX_ING_STATUS_DONE


def test_ac3_the_result_text_follows_the_reasons_order_and_the_unchanged_sentence():
    every = tuple((reason, n) for n, reason in enumerate(REASONS, start=1))
    text = T.ing_result(0, 2, every)
    assert text == ("處理結果：新增 0 個；略過 2 個內容重複的；1 個無法讀取（原因：檔案超過 50 MB）；"
                    "2 個無法讀取（原因：不是可讀取的 GPX 檔）；3 個無法讀取（原因：檔案中沒有帶時間的軌跡點）；"
                    "4 個無法讀取（原因：裁掉起點與終點附近的路段之後太短，沒有可用的路段）。個人配速表沒有變更。")


def test_ac3_update_profile_reports_counts_only(tmp_path):
    store = new_store(tmp_path)
    report = BE.update_profile(store, [ride(1), ride(1), JUNK, sparse(2)], now=NOW)
    assert report.refusal is None and report.changed is True
    assert (report.added, report.skipped) == (2, 1)
    assert report.unreadable == (("not_gpx", 1),)
    assert repr(report) == "ProfileUpdate(added=2, skipped=1, unreadable=1, changed=True, refusal=None)"
    again = BE.update_profile(store, [ride(1)], now=NOW)
    assert (again.added, again.skipped, again.changed) == (0, 1, False)
    with pytest.raises(ValueError):
        BE.ProfileUpdate(refusal="not-a-refusal")


# ================================================================ AC(4) a store without a pace table

def test_ac4_a_store_without_a_table_is_open_and_shows_u6_no_gpx(tmp_path):
    at = store_at(new_store(tmp_path))
    assert profile_expander(at).proto.expanded is True
    assert inside_profile(at, "Info")[:1] == [T.TX_U6_NO_GPX]
    assert len(at.metric) == 0
    assert T.TX_APP_PROFILE_NOT_SET not in page_strings(at)


def test_ac4_a_store_with_a_table_is_closed(tmp_path):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    at = store_at(store)
    assert profile_expander(at).proto.expanded is False
    assert_summary_shown(at, summary_of(store))


# ================================================================ AC(5) refusals and a store that cannot be read

def _seed_exhausted(store) -> None:
    state = state_of(store)
    (folder_of(store) / "store.json").write_bytes(dump_store(dataclasses.replace(
        state, trips=state.trips + (TripEntry("T998", "holdout", None, None, "seed"),))))


def _tamper_gpx(store) -> None:
    target = sorted((folder_of(store) / "gpx").iterdir())[0]
    target.write_bytes(target.read_bytes() + b" ")


@pytest.mark.parametrize("case", ["busy", "inconsistent", "no_timed_segment", "trip_id_exhausted"])
def test_ac5_a_refused_update_shows_its_text_and_the_store_is_unchanged(tmp_path, case):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    datas = [ride(2)]
    if case == "inconsistent":
        _tamper_gpx(store)
    elif case == "no_timed_segment":
        store = ProfileStore.create(_empty(tmp_path / "synthetic-empty"))
        datas = [sparse(1)]
    elif case == "trip_id_exhausted":
        _seed_exhausted(store)
        datas = [ride(2), ride(3)]
    at = upload(store_at(store), datas)
    if case == "busy":
        (folder_of(store) / "store.lock").write_bytes(b"")
    before = H.snapshot(folder_of(store))
    press(at)
    expected = {"busy": T.TX_ING_BUSY, "inconsistent": T.TX_ING_INCONSISTENT,
                "no_timed_segment": T.TX_ING_NO_TIMED, "trip_id_exhausted": T.TX_ING_FULL}[case]
    assert expected in texts_of(at, "Warning")
    assert H.snapshot(folder_of(store)) == before
    status = statuses(at)[0]
    assert status.label == T.TX_ING_STATUS_UNCHANGED and status.state == "error"
    assert not any(t and t.startswith(T.TX_ING_RESULT_HEAD) for t in texts_of(at, "Warning") + texts_of(at, "Info"))
    assert at.file_uploader[0].value == [] and at.file_uploader[0].key == "mtc-profile-upload-1"
    assert_clean_session(at)


def _empty(folder: Path) -> Path:
    folder.mkdir()
    return folder


def test_ac5_invalid_rows_shows_its_text_and_the_store_and_the_result_are_unchanged(tmp_path, monkeypatch):
    """CL-ING-8: `invalid_rows` is refused like the other two reasons (TX-ING-INVALID-ROWS)."""
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    at = load_and_plan(store_at(store))
    result = at.session_state[S.OUTCOME]

    def refused(self, datas, *, now):
        raise UpdateRefused("invalid_rows")

    monkeypatch.setattr(ProfileStore, "update", refused)
    upload(at, [ride(2)])
    before = H.snapshot(folder_of(store))
    press(at)
    assert T.TX_ING_INVALID_ROWS in texts_of(at, "Warning")
    assert T.TX_APP_INTERNAL not in page_strings(at)
    assert H.snapshot(folder_of(store)) == before
    status = statuses(at)[0]
    assert status.label == T.TX_ING_STATUS_UNCHANGED and status.state == "error"
    assert at.session_state[S.OUTCOME] is result and stale_warnings(at) == []


def test_ac5_a_busy_store_shows_busy_in_the_profile_block(tmp_path):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    (folder_of(store) / "store.lock").write_bytes(b"")
    before = H.snapshot(folder_of(store))
    at = store_at(store)
    assert inside_profile(at, "Warning")[:1] == [T.TX_ING_BUSY]
    assert len(at.metric) == 0
    assert H.snapshot(folder_of(store)) == before


def test_ac5_an_inconsistent_store_shows_its_text_and_no_summary(tmp_path):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    rows = sorted((folder_of(store) / "rows").iterdir())[0]
    rows.write_bytes(rows.read_bytes().replace(b'"derived_segments"', b'"derived_segment"'))
    before = H.snapshot(folder_of(store))
    at = store_at(store)
    assert inside_profile(at, "Warning")[:1] == [T.TX_ING_INCONSISTENT]
    assert len(at.metric) == 0 and profile_expander(at).proto.expanded is True
    assert H.snapshot(folder_of(store)) == before


@pytest.mark.parametrize("error, code", [(StoreBusy(), "busy"), (StoreInconsistent("gpx"), "inconsistent")]
                         + [(UpdateRefused(reason), reason) for reason in ("no_timed_segment", "trip_id_exhausted",
                                                                            "invalid_rows")])
def test_ac5_update_profile_maps_each_refusal(tmp_path, monkeypatch, error, code):
    store = new_store(tmp_path)

    def refused(self, datas, *, now):
        raise error

    monkeypatch.setattr(ProfileStore, "update", refused)
    report = BE.update_profile(store, [ride(1)], now=NOW)
    assert report == BE.ProfileUpdate(refusal=code)
    assert code in BE.UPDATE_REFUSALS


def test_ac5_read_profile_maps_busy_and_inconsistent(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    assert BE.read_profile(store) == BE.ProfileRead(None)
    for error, code in ((StoreBusy(), "busy"), (StoreInconsistent("rows"), "inconsistent")):
        def raising(self, _error=error):
            raise _error

        monkeypatch.setattr(ProfileStore, "current", raising)
        assert BE.read_profile(store) == BE.ProfileRead(None, code)
    monkeypatch.setattr(ProfileStore, "current", lambda self: (_ for _ in ()).throw(RuntimeError(MARKER)))
    with pytest.raises(RuntimeError):
        BE.read_profile(store)                                              # the page catches it (AC(7))


# ================================================================ AC(6) CR-P6

def test_ac6_an_update_after_a_plan_makes_the_result_stale_and_plans_nothing(tmp_path, calls):
    store = new_store(tmp_path)
    at = load_and_plan(store_at(store))
    backend = STUB["backend"]
    result = at.session_state[S.OUTCOME]
    assert result is not None and stale_warnings(at) == []
    assert at.session_state[S.RESULT_PACE] is None
    counts = (calls["start_plan"], calls["continue_plan"], backend.contexts)
    assert counts[0] == 1
    tabs_before = [value(n) for n in walk(at.tabs[0])]
    press(upload(at, [ride(1)]))
    assert (calls["start_plan"], calls["continue_plan"], backend.contexts) == counts
    assert stale_warnings(at) == [T.TX_APP_STALE.format(reason=T.TX_ING_STALE_PROFILE)]
    assert at.session_state[S.OUTCOME] is result                            # the old result stays
    assert [value(n) for n in walk(at.tabs[0])] == tabs_before
    assert at.session_state[S.RESULT_PACE] is None
    # with a changed field too, the Profile reason comes first
    at.text_area[0].set_value(at.text_area[0].value + "。").run()
    warnings = stale_warnings(at)
    assert len(warnings) == 1
    reason = warnings[0][len(T.TX_APP_STALE.split("{")[0]):]
    assert reason.startswith(T.TX_ING_STALE_PROFILE) and len(reason) > len(T.TX_ING_STALE_PROFILE)


def test_ac6_a_plan_after_an_update_stores_the_new_version_and_is_current(tmp_path, calls):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    at = load_and_plan(store_at(store))
    assert at.session_state[S.RESULT_PACE] == state_of(store).pace_version == "user-01"
    assert stale_warnings(at) == []
    press(upload(at, [ride(2)]))
    assert state_of(store).pace_version == "user-02"
    assert stale_warnings(at) == [T.TX_APP_STALE.format(reason=T.TX_ING_STALE_PROFILE)]
    at.button(key="mtc-button-plan").click().run()
    assert at.session_state[S.RESULT_PACE] == "user-02" and stale_warnings(at) == []
    assert calls["start_plan"] == 2


def test_ac6_only_duplicates_give_no_stale_notice(tmp_path, calls):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    at = load_and_plan(store_at(store))
    result = at.session_state[S.OUTCOME]
    before = H.snapshot(folder_of(store))
    press(upload(at, [ride(1)]))
    assert H.snapshot(folder_of(store)) == before
    assert stale_warnings(at) == []
    assert at.session_state[S.OUTCOME] is result
    text = "處理結果：新增 0 個；略過 1 個內容重複的。個人配速表沒有變更。"
    assert T.ing_result(0, 1, ()) == text and text in texts_of(at, "Info")
    assert statuses(at)[0].label == T.TX_ING_STATUS_UNCHANGED and statuses(at)[0].state == "complete"
    assert calls["start_plan"] == 1


def test_ac6_an_update_cancels_a_pending_clarification(tmp_path, calls):
    store = new_store(tmp_path)
    at = load_and_plan(store_at(store, "one-round-several-questions"))
    assert S.PENDING in at.session_state
    assert [b for b in at.button if (b.key or "").startswith(S.CLARIFY_KEY_PREFIX)]
    press(upload(at, [ride(1)]))
    assert S.PENDING not in at.session_state and get(at, S.OUTCOME) is None
    warnings = texts_of(at, "Warning")
    assert T.TX_ING_CLARIFY_CANCELLED in warnings                          # CL-ING-9
    assert T.TX_APP_CLARIFY_CANCELLED not in warnings
    assert [b for b in at.button if (b.key or "").startswith(S.CLARIFY_KEY_PREFIX)] == []
    assert calls["continue_plan"] == 0 and calls["start_plan"] == 1


def test_ac6_a_changed_field_and_an_update_in_one_run_show_only_the_ss7_text(tmp_path, calls):
    """CL-ING-9: when SS-7 also holds in the same run, only TX-APP-CLARIFY-CANCELLED is shown."""
    store = new_store(tmp_path)
    at = load_and_plan(store_at(store, "one-round-several-questions"))
    assert S.PENDING in at.session_state
    upload(at, [ride(1)])
    assert S.PENDING in at.session_state
    at.text_area[0].set_value(at.text_area[0].value + "。")
    press(at)
    assert state_of(store).pace_version == "user-01"                        # the update did run
    assert S.PENDING not in at.session_state
    warnings = texts_of(at, "Warning")
    assert T.TX_APP_CLARIFY_CANCELLED in warnings and T.TX_ING_CLARIFY_CANCELLED not in warnings
    assert calls["continue_plan"] == 0


def test_ac6_a_store_that_cannot_be_read_counts_as_changed(tmp_path, calls):
    """Fail closed (CL-ING-10): while the summary cannot be read, its version is unknown, so a
    result is marked stale with TX-ING-STALE-UNREADABLE and kept; when it can be read again and the
    version is the stored one, the result is current again."""
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    at = load_and_plan(store_at(store))
    result = at.session_state[S.OUTCOME]
    lock = folder_of(store) / "store.lock"
    lock.write_bytes(b"")
    at.run()
    assert inside_profile(at, "Warning")[:1] == [T.TX_ING_BUSY]
    assert stale_warnings(at) == [T.TX_APP_STALE.format(reason=T.TX_ING_STALE_UNREADABLE)]
    assert at.session_state[S.OUTCOME] is result
    at.text_area[0].set_value(at.text_area[0].value + "。").run()          # the Profile reason first
    reason = stale_warnings(at)[0][len(T.TX_APP_STALE.split("{")[0]):]
    assert reason.startswith(T.TX_ING_STALE_UNREADABLE) and len(reason) > len(T.TX_ING_STALE_UNREADABLE)
    assert T.TX_ING_STALE_PROFILE not in reason
    lock.unlink()
    at.text_area[0].set_value(at.text_area[0].value[:-1]).run()
    assert stale_warnings(at) == [] and at.session_state[S.OUTCOME] is result
    assert calls["start_plan"] == 1


def test_ac6_a_store_that_cannot_be_read_cancels_a_pending_clarification(tmp_path, calls):
    """CL-ING-9, CL-ING-10: an unknown version also cancels a pending clarification."""
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    at = load_and_plan(store_at(store, "one-round-several-questions"))
    assert S.PENDING in at.session_state
    (folder_of(store) / "store.lock").write_bytes(b"")
    at.run()
    assert S.PENDING not in at.session_state
    assert T.TX_ING_CLARIFY_CANCELLED in texts_of(at, "Warning")
    assert calls["continue_plan"] == 0


def test_ac6_the_session_constants(tmp_path):
    assert S.RESULT_PACE in S.RESULT_KEYS
    assert S.PROFILE_RESULT == "mtc-profile-result"
    assert S.reply_key("r-1") == S.CLARIFY_KEY_PREFIX + "r-1" + S.CLARIFY_REPLY_SUFFIX


# ================================================================ AC(7) TI-APP-ERR-2

def _assert_internal_only(at) -> None:
    everything = page_strings(at)
    assert T.TX_APP_INTERNAL in texts_of(at, "Error")
    assert MARKER not in everything and "RuntimeError" not in everything and "Traceback" not in everything
    assert get(at, S.OUTCOME) is None and S.SUBMITTED not in [k for k, v in at.session_state.items()
                                                                       if v is not None]
    assert stale_warnings(at) == []
    assert [value(n) for n in walk(at.tabs[0]) if kind(n) == "Info"] == [T.TX_APP_IDLE]


def test_ac7_an_exception_of_the_update_shows_the_internal_error_only(tmp_path, monkeypatch, calls):
    store = new_store(tmp_path)
    at = load_and_plan(store_at(store))

    def failing(self, datas, *, now):
        raise RuntimeError(MARKER)

    monkeypatch.setattr(ProfileStore, "update", failing)
    press(upload(at, [ride(1)]))
    _assert_internal_only(at)
    assert statuses(at) == []
    assert at.file_uploader[0].value == []
    assert calls["start_plan"] == 1


def test_ac7_an_exception_of_the_summary_after_an_update(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    at = load_and_plan(store_at(store))
    real_update, real_summary = ProfileStore.update, BE.summary_from_store
    updated = []

    def update(self, datas, *, now):
        result = real_update(self, datas, now=now)
        updated.append(1)
        return result

    def summary(store_):
        if updated:
            raise RuntimeError(MARKER)
        return real_summary(store_)

    monkeypatch.setattr(ProfileStore, "update", update)
    monkeypatch.setattr(BE, "summary_from_store", summary)
    press(upload(at, [ride(1)]))
    assert updated == [1] and state_of(store).pace_version == "user-01"
    _assert_internal_only(at)
    assert inside_profile(at, "Error") == [T.TX_APP_INTERNAL]
    assert len(at.metric) == 0


def test_ac7_an_exception_of_the_stale_check(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    at = load_and_plan(store_at(store))

    def failing(values, pace_version=None):
        raise RuntimeError(MARKER)

    monkeypatch.setattr(S, "stale_reason", failing)
    press(upload(at, [ride(1)]))
    _assert_internal_only(at)


def test_ac7_an_exception_of_the_first_summary_read(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    store.update([ride(1)], now=NOW)
    monkeypatch.setattr(BE, "summary_from_store", lambda store_: (_ for _ in ()).throw(RuntimeError(MARKER)))
    at = store_at(store)
    assert inside_profile(at, "Error") == [T.TX_APP_INTERNAL]
    assert MARKER not in page_strings(at)


# ================================================================ AC(8) CL-APP-13

def _calls_named(tree, attribute: str) -> list[ast.Call]:
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == attribute]


def test_ac8_the_update_button_has_no_callback():
    tree = ast.parse((MTC_APP_DIR / "page.py").read_text(encoding="utf-8"))
    buttons = [c for c in _calls_named(tree, "button")
               if c.args and ast.unparse(c.args[0]) == "T.TX_ING_UPDATE_BUTTON"]
    assert len(buttons) == 1
    assert {k.arg for k in buttons[0].keywords} == {"key"}
    uploaders = _calls_named(tree, "file_uploader")
    assert len(uploaders) == 1
    assert {k.arg for k in uploaders[0].keywords} == {"type", "accept_multiple_files", "key"}
    on = [k.arg for c in _calls_named(tree, "button") + uploaders for k in c.keywords if k.arg.startswith("on_")]
    assert on == ["on_click"]                                               # the demo load button (PG-4) only


# ================================================================ AC(9) names and wording

def test_ac9_the_file_names_are_only_in_the_upload_element(tmp_path):
    store = new_store(tmp_path)
    at = upload(store_at(store), [ride(1), JUNK])
    holders = {kind(n) for n in nodes(at) if any("synthetic-" in s for s in _strings(n))}
    assert holders <= {"FileUploader", "Expander", "Block", "ElementTree", "SpecialBlock"}
    leaves = [n for n in nodes(at) if not getattr(n, "children", None) and any("synthetic-" in s for s in _strings(n))]
    assert [kind(n) for n in leaves] == ["FileUploader"]
    press(at)
    assert "synthetic-" not in page_strings(at)
    assert ".gpx" not in "".join(s for n in nodes(at) if kind(n) != "FileUploader" for s in _strings(n)).lower()


def _strings(node) -> list[str]:
    found = []
    for name in ("label", "value", "body"):
        try:
            v = getattr(node, name)
        except Exception:  # noqa: BLE001
            continue
        if isinstance(v, str):
            found.append(v)
        elif isinstance(v, list):
            found.extend(str(x) for x in v)
    proto = getattr(node, "proto", None)
    if proto is not None:
        found.append(str(proto))
    return found


FORBIDDEN_CLAIMS = ("只在你的電腦", "不會離開", "不寫入磁碟", "只留在記憶體", "只留在", "只在記憶體", "這台電腦",
                    "本機", "P90", "百分位", "已驗證", "警特報")


def _ing_texts() -> list[str]:
    found = []
    for name in dir(T):
        if name.startswith("TX_ING_"):
            item = getattr(T, name)
            if isinstance(item, str):
                found.append(item)
            elif isinstance(item, tuple):
                found.extend(item)
            else:
                found.extend(item.values())
    return found


def test_ac9_the_new_texts_make_no_privacy_claim():
    texts = _ing_texts() + [T.TX_U7]
    assert len(texts) > 25
    for text in texts:
        for claim in FORBIDDEN_CLAIMS:
            assert claim not in text, (claim, text)


# ================================================================ AC(10) imports

def _imported(path: Path) -> set[str]:
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(("." * node.level) + node.module)
    return names


def test_ac10_only_the_backend_imports_the_history_package():
    importing = sorted(str(p.relative_to(APP_DIR)).replace(os.sep, "/") for p in APP_DIR.rglob("*.py")
                       if any(n.startswith("moto_copilot.history") or n.endswith(".history")
                              or ".history." in n for n in _imported(p)))
    assert importing == ["mtc_app/backend.py"]


# ================================================================ DD-ING-13, word for word

def test_dd_ing_13_the_texts_are_word_for_word_the_record():
    line = [s for s in RECORD.read_text(encoding="utf-8").splitlines() if s.startswith("| DD-ING-13 |")]
    assert len(line) == 1
    record = line[0]
    single = [T.TX_ING_UPLOAD_LABEL, T.TX_ING_UPDATE_BUTTON, T.TX_ING_NONE_SELECTED, T.TX_ING_STATUS_RUNNING,
              T.TX_ING_STATUS_DONE, T.TX_ING_STATUS_UNCHANGED, T.TX_ING_RESULT_HEAD, T.TX_ING_RESULT_SEPARATOR,
              T.TX_ING_RESULT_END, T.TX_ING_RESULT_ADDED, T.TX_ING_RESULT_SKIPPED, T.TX_ING_RESULT_UNCHANGED,
              T.TX_ING_NO_TIMED, T.TX_ING_FULL, T.TX_ING_BUSY, T.TX_ING_INCONSISTENT, T.TX_ING_NO_STORE,
              T.TX_ING_DEMO_NO_UPLOAD, T.TX_ING_STALE_PROFILE] + list(T.TX_ING_STEPS) + list(T.TX_ING_REASONS.values())
    for text in single:
        assert f"「{text}」" in record, text
    assert T.TX_ING_RESULT_UNREADABLE.replace("{reason}", "{原因}") in record
    assert tuple(T.TX_ING_REASONS) == REASONS
    # §18 (CL-ING-8 to CL-ING-10): each text is a code span of its own row
    rows = {s.split("|")[1].strip(): s for s in RECORD.read_text(encoding="utf-8").splitlines()
            if s.startswith("| CL-ING-")}
    for row, text, name in (("CL-ING-8", T.TX_ING_INVALID_ROWS, "TX-ING-INVALID-ROWS"),
                            ("CL-ING-9", T.TX_ING_CLARIFY_CANCELLED, "TX-ING-CLARIFY-CANCELLED"),
                            ("CL-ING-10", T.TX_ING_STALE_UNREADABLE, "TX-ING-STALE-UNREADABLE")):
        assert f"{name}：`{text}`" in rows[row], name
    assert sum(1 for s in rows.values() if "TX-ING-INVALID-ROWS：`" in s) == 1
    assert "TX_APP_PROFILE_UPLOAD_PENDING" not in (MTC_APP_DIR / "page.py").read_text(encoding="utf-8")


# ================================================================ the test backend and the files

def test_the_store_backend_is_synthetic_and_counts_only(tmp_path):
    store = new_store(tmp_path)
    backend = StoreBackend(store)
    assert repr(backend) == "StoreBackend()" and backend.mode == "demo"
    assert backend.profile_store() is store and backend.profile_summary() is None
    assert backend.now() < backend.now()
    assert BE.profile_store_of(backend) is store and BE.profile_store_of(DemoBackend()) is None
    assert BE.profile_store_of(object()) is None
    assert repr(BE.ProfileRead(None, "busy")) == "ProfileRead(has_summary=False, problem='busy')"


@pytest.mark.parametrize("path", CHANGED_APP_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)],
                         ids=lambda p: p.name)
def test_the_committed_bytes_are_lf(path):
    assert_committed_lf(path)
