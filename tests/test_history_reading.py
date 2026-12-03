"""ING-1 (Issue #79): reading one uploaded history GPX from its bytes, the two de-duplication keys
and the trimmed track (SPEC-ING v1, DD-ING-1, DD-ING-2, DD-ING-3, DD-ING-10), and the import and
no-I/O limits of `history.reading` and `history.ledger` (AC(7)).

All GPX bytes are synthetic and built in memory (`tests/history_synthetic.py`): coordinates next to
10 deg N, 20 deg E and times in 2030. No `.gpx` file is read from or added to the repository.
"""
from __future__ import annotations

import ast
import dataclasses
import datetime as dt
import hashlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import history_synthetic as H
from moto_copilot.contracts import validate_derived_segments
from moto_copilot.ingest import IngestParams, TrackPoint, build_rows, moving_path, read_gpx, to_public
from moto_copilot.ingest.segments import TripReport, clean_points, trim_ends
from moto_copilot.history import reading as R
from moto_copilot.history.reading import (MAX_FILE_BYTES, REASONS, UploadRead, content_sha256, read_upload,
                                          track_sha256, trimmed_track)

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
HISTORY_DIR = SRC_DIR / "moto_copilot" / "history"


def _refused(read: UploadRead, reason: str) -> None:
    """A refused read keeps only its content hash and reason: no partial result (AC(3))."""
    assert read.reason == reason
    assert read.track_sha256 is None and read.points == () and read.rows == ()
    assert not read.readable


# ================================================================ AC(1) the two keys

@pytest.mark.parametrize("data", [b"", b"x", H.valid_gpx(0), bytes(range(256)) * 3])
def test_ac1_content_sha256_is_hashlib_sha256_of_the_bytes(data):
    assert content_sha256(data) == hashlib.sha256(data).hexdigest()
    assert read_upload(data).content_sha256 == hashlib.sha256(data).hexdigest()
    assert content_sha256(bytearray(data)) == hashlib.sha256(data).hexdigest()


def test_ac1_track_sha256_is_the_sha256_of_the_fixed_lines():
    points = [TrackPoint(10.1234564, 20.0000004, dt.datetime(2030, 4, 1, 1, 0, 0, 250000, tzinfo=dt.timezone.utc)),
              TrackPoint(-10.5, 20.25, dt.datetime(2030, 4, 1, 9, 0, 1, tzinfo=dt.timezone(dt.timedelta(hours=8))))]
    lines = "".join(f"{p.lat:.6f},{p.lon:.6f},{p.time.timestamp():.3f}\n" for p in points)
    assert lines == "10.123456,20.000000,1901235600.250\n-10.500000,20.250000,1901235601.000\n"
    assert track_sha256(points) == hashlib.sha256(lines.encode("utf-8")).hexdigest()


def test_ac1_the_same_points_written_with_other_bytes_have_the_same_track_and_another_content():
    points = H.ride(9000.0, start=H.day(3))
    variants = [H.gpx_bytes(points), H.gpx_bytes(points, style="pretty"),
                H.gpx_bytes(points, metadata=True), H.gpx_bytes(points, style="pretty", metadata=True)]
    assert len(set(variants)) == 4                      # attribute order, white space, metadata differ
    reads = [read_upload(data) for data in variants]
    assert all(read.reason is None for read in reads)
    assert len({read.content_sha256 for read in reads}) == 4
    assert {read.track_sha256 for read in reads} == {track_sha256(points)}


@pytest.mark.parametrize("change", ["lat", "lon", "time"])
def test_ac1_a_change_at_the_sixth_decimal_or_in_time_changes_the_track(change):
    points = H.ride(9000.0, start=H.day(4))
    index = len(points) // 2
    p = points[index]
    changed = list(points)
    if change == "lat":
        changed[index] = TrackPoint(p.lat + 1e-6, p.lon, p.time)
    elif change == "lon":
        changed[index] = TrackPoint(p.lat, p.lon + 1e-6, p.time)
    else:
        changed[index] = TrackPoint(p.lat, p.lon, p.time + dt.timedelta(milliseconds=1))
    base, other = read_upload(H.gpx_bytes(points)), read_upload(H.gpx_bytes(changed))
    assert base.reason is None and other.reason is None
    assert base.track_sha256 != other.track_sha256
    assert base.content_sha256 != other.content_sha256


def test_ac1_a_change_below_the_sixth_decimal_keeps_the_track():
    points = H.ride(9000.0, start=H.day(5))
    index = len(points) // 2
    p = points[index]
    changed = list(points)
    changed[index] = TrackPoint(p.lat + 1e-9, p.lon, p.time)
    assert track_sha256(points) == track_sha256(changed)
    assert read_upload(H.gpx_bytes(points)).track_sha256 == read_upload(H.gpx_bytes(changed)).track_sha256


# ================================================================ AC(2) a usable file

def test_ac2_a_valid_synthetic_gpx_gives_public_rows_that_pass_the_contract():
    data = H.valid_gpx(1)
    read = read_upload(data)
    assert read.reason is None and read.readable
    assert read.rows and all("start_time" not in row for row in read.rows)
    assert validate_derived_segments(list(read.rows), "public") == []
    points, _ = read_gpx(io.BytesIO(data))
    assert list(read.points) == points
    private, _ = build_rows(points, trip_id="T000", trip_role="pace", route_id=None, params=IngestParams())
    assert list(read.rows) == to_public(private)
    assert {row["trip_id"] for row in read.rows} == {R.PLACEHOLDER_TRIP_ID}
    assert {row["trip_role"] for row in read.rows} == {"pace"}
    assert read.track_sha256 == track_sha256(points)


def test_ac2_the_read_is_frozen():
    read = read_upload(H.valid_gpx(2))
    with pytest.raises(dataclasses.FrozenInstanceError):
        read.reason = "too_short"
    assert isinstance(read.points, tuple) and isinstance(read.rows, tuple)


# ================================================================ AC(3) the four reasons

def test_ac3_reasons_are_the_four_codes_in_order():
    assert REASONS == ("too_large", "not_gpx", "no_timed_points", "too_short")
    assert MAX_FILE_BYTES == 50 * 1024 * 1024


def test_ac3_too_large_is_one_byte_over_the_limit_and_is_not_parsed(monkeypatch):
    data = H.valid_gpx(6)
    calls = []
    real = R.read_gpx
    monkeypatch.setattr(R, "read_gpx", lambda source: calls.append(1) or real(source))
    _refused(read_upload(data, max_bytes=len(data) - 1), "too_large")
    assert calls == []
    assert read_upload(data, max_bytes=len(data)).reason is None      # exactly at the limit is read
    assert calls == [1]


def test_ac3_the_default_limit_boundary(monkeypatch):
    calls = []
    real = R.read_gpx
    monkeypatch.setattr(R, "read_gpx", lambda source: calls.append(1) or real(source))
    over = read_upload(b" " * (MAX_FILE_BYTES + 1))
    _refused(over, "too_large")
    assert over.content_sha256 == hashlib.sha256(b" " * (MAX_FILE_BYTES + 1)).hexdigest()
    assert calls == []
    _refused(read_upload(b" " * MAX_FILE_BYTES), "not_gpx")             # not too large: parsed and refused
    assert calls == [1]


TIMED = "<time>2030-04-01T01:00:00Z</time>"
NOT_GPX = {
    "not xml": b"this is not xml",
    "empty": b"",
    "unclosed": b'<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk>',
    "unknown encoding": b'<?xml version="1.0" encoding="x-unknown-encoding"?><gpx/>',
    "missing lat": H.gpx_with_points(f'<trkpt lon="20.0">{TIMED}</trkpt>'),
    "missing lon": H.gpx_with_points(f'<trkpt lat="10.0">{TIMED}</trkpt>'),
    "non-numeric lat": H.gpx_with_points(f'<trkpt lat="ten" lon="20.0">{TIMED}</trkpt>'),
    "empty lon": H.gpx_with_points(f'<trkpt lat="10.0" lon="">{TIMED}</trkpt>'),
    "nan lat": H.gpx_with_points(f'<trkpt lat="nan" lon="20.0">{TIMED}</trkpt>'),
    "infinite lon": H.gpx_with_points(f'<trkpt lat="10.0" lon="inf">{TIMED}</trkpt>'),
    "bad time": H.gpx_with_points('<trkpt lat="10.0" lon="20.0"><time>sometime in 2030</time></trkpt>'),
    "time past year 9999": H.gpx_with_points(
        '<trkpt lat="10.0" lon="20.0"><time>9999-12-31T23:59:59-01:00</time></trkpt>'),
}


@pytest.mark.parametrize("name", sorted(NOT_GPX))
def test_ac3_not_gpx(name):
    _refused(read_upload(NOT_GPX[name]), "not_gpx")


def test_ac3_a_broken_point_anywhere_refuses_the_whole_file():
    good = H.gpx_bytes(H.ride(9000.0, start=H.day(7))).decode("utf-8")
    broken = good.replace("</trkseg>", f'<trkpt lat="x" lon="20.0">{TIMED}</trkpt></trkseg>')
    _refused(read_upload(broken.encode("utf-8")), "not_gpx")


NO_TIMED = {
    "gpx 1.0 with times": H.gpx_bytes(H.ride(9000.0), namespace=H.GPX10),
    "points without time": H.gpx_bytes(H.ride(9000.0), with_time=False),
    "no track point": H.gpx_with_points(""),
    "empty time": H.gpx_with_points('<trkpt lat="10.0" lon="20.0"><time></time></trkpt>'),
}


@pytest.mark.parametrize("name", sorted(NO_TIMED))
def test_ac3_no_timed_points(name):
    _refused(read_upload(NO_TIMED[name]), "no_timed_points")


@pytest.mark.parametrize("metres", [0.0, 1000.0, 3000.0, 4500.0])
def test_ac3_too_short_after_trimming(metres):
    _refused(read_upload(H.gpx_bytes(H.ride(metres, start=H.day(8)))), "too_short")


def test_ac3_a_refused_read_cannot_carry_a_partial_result():
    digest = hashlib.sha256(b"x").hexdigest()
    point = H.ride(100.0)[0]
    with pytest.raises(ValueError):
        UploadRead(digest, digest, "too_short")
    with pytest.raises(ValueError):
        UploadRead(digest, None, "not_gpx", (point,))
    with pytest.raises(ValueError):
        UploadRead(digest, None, "unknown")
    with pytest.raises(ValueError):
        UploadRead(digest, None, None)


def test_ac3_the_input_must_be_bytes_and_the_limit_a_whole_number():
    with pytest.raises(TypeError):
        read_upload("<gpx/>")
    with pytest.raises(TypeError):
        read_upload(5)
    for bad in (-1, 1.5, True, None):
        with pytest.raises(ValueError):
            read_upload(b"x", max_bytes=bad)


# ================================================================ AC(4) trimmed_track

def test_ac4_trimmed_track_is_the_slice_after_clean_points_and_trim_ends_with_stops_kept():
    points = H.ride(9000.0, start=H.day(9), stop_at_m=4500.0, stop_s=120)
    jump = len(points) // 3                       # a GPS jump: dropped by clean_points
    p = points[jump]
    points[jump] = TrackPoint(p.lat + 0.05, p.lon, p.time)
    original = list(points)
    params = IngestParams()
    kept, _ = clean_points(list(points), params, TripReport())
    start, end = trim_ends(kept, params.trim_m)
    track = trimmed_track(points)
    assert track == kept[start:end]
    assert points == original                     # the input is not changed
    assert len(kept) == len(points) - 1           # the jump is gone
    standing = sum(1 for a, b in zip(track, track[1:]) if (a.lat, a.lon) == (b.lat, b.lon))
    assert standing >= 120                        # the points recorded while standing still stay
    assert len(track) > len(moving_path(points))  # not thinned out like the moving path
    assert trimmed_track(tuple(points)) == track


def test_ac4_trimmed_track_of_a_short_ride_is_empty():
    assert trimmed_track(H.ride(3000.0)) == []
    assert trimmed_track([]) == []


# ================================================================ AC(8) repr and messages

def test_ac8_the_repr_holds_no_hash_coordinate_or_time():
    data = H.valid_gpx(10)
    read = read_upload(data)
    text = repr(read)
    for value in (read.content_sha256, read.track_sha256, read.content_sha256[:8], read.track_sha256[:8],
                  "10.0", "20.", "2030", "T000", "lat", "lon"):
        assert value not in text, value
    assert text == "UploadRead(content_sha256=present, track_sha256=present, reason=None, points=601, rows=5)"
    refused = read_upload(b"not xml")
    assert repr(refused) == ("UploadRead(content_sha256=present, track_sha256=absent, reason='not_gpx', "
                             "points=0, rows=0)")
    assert refused.content_sha256 not in repr(refused)


def test_ac8_errors_hold_no_input_value():
    marker = "示範標記"
    for call in (lambda: read_upload(marker), lambda: content_sha256(marker)):
        with pytest.raises(TypeError) as caught:
            call()
        assert marker not in str(caught.value) and caught.value.__cause__ is None


# ================================================================ AC(7) imports and no I/O

def _imports(path: Path) -> list[tuple[int, str]]:
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found += [(0, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found.append((node.level, node.module or ""))
    return found


def _absolute(level: int, name: str) -> str:
    """The absolute module of an import in `moto_copilot.history.<module>`."""
    if level == 0:
        return name
    package = ["moto_copilot", "history"][:3 - level]
    return ".".join(package + ([name] if name else []))


ALLOWED_OURS = ("moto_copilot.ingest", "moto_copilot.contracts", "moto_copilot.history")
FORBIDDEN_TOP = ("logging", "http", "urllib", "socket", "ssl", "os", "subprocess", "shutil", "tempfile",
                 "pathlib", "requests", "httpx", "anthropic", "openai", "streamlit")


@pytest.mark.parametrize("name", ["reading.py", "ledger.py"])
def test_ac7_imports_by_ast_are_the_standard_library_ingest_contracts_and_history(name):
    found = _imports(HISTORY_DIR / name)
    assert found
    for level, module in found:
        target = _absolute(level, module)
        top = target.split(".")[0]
        if top == "moto_copilot":
            assert target.startswith(ALLOWED_OURS), target
        else:
            assert top in sys.stdlib_module_names, target
        assert top not in FORBIDDEN_TOP, target
        for banned in ("moto_copilot.planner", "moto_copilot.app", "moto_copilot.kb", "moto_copilot.validator",
                       "moto_copilot.routing", "moto_copilot.routes", "moto_copilot.sources", "moto_copilot.pace"):
            assert not target.startswith(banned), target


def test_ac7_the_package_init_has_only_a_docstring_and_an_empty_all():
    tree = ast.parse((HISTORY_DIR / "__init__.py").read_text(encoding="utf-8"))
    assert len(tree.body) == 2
    assert isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant)
    assign = tree.body[1]
    assert isinstance(assign, ast.Assign) and [t.id for t in assign.targets] == ["__all__"]
    assert isinstance(assign.value, ast.List) and assign.value.elts == []


@pytest.mark.parametrize("name", ["__init__.py", "reading.py", "ledger.py"])
def test_ac7_no_file_environment_network_or_log_use_by_ast(name):
    tree = ast.parse((HISTORY_DIR / name).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("open", "print", "exec", "eval", "compile", "__import__",
                                        "input", "breakpoint"), (name, node.func.id)
        if isinstance(node, ast.Attribute):
            assert node.attr not in ("environ", "getenv", "putenv", "read_bytes", "read_text", "write_bytes",
                                     "write_text", "urlopen", "getLogger", "open", "remove", "unlink",
                                     "replace", "mkdir", "stat"), (name, node.attr)


def _fresh_import(statement: str) -> tuple[list[str], list[str]]:
    """One fresh `python -I` child: every module in `sys.modules` after the statement, and the modules
    the statement loaded. `-I` leaves neither the script directory nor the current directory on the
    path; the child puts `src` on it itself (the package is not installed)."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "before = set(sys.modules)\n"
            f"{statement}\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules),"
            " 'new': sorted(set(sys.modules) - before)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                          check=True, cwd=str(SRC_DIR))
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    return report["modules"], report["new"]


FORBIDDEN_LOADED = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib.request",
                    "socket", "ssl", "logging", "streamlit", "moto_copilot.planner", "moto_copilot.app",
                    "moto_copilot.kb", "moto_copilot.pace", "moto_copilot.validator", "moto_copilot.routing",
                    "moto_copilot.routes", "moto_copilot.sources", "experiments", "app")


def _loaded(modules: list[str], name: str) -> bool:
    return any(m == name or m.startswith(name + ".") for m in modules)


@pytest.mark.parametrize("module", ["moto_copilot.history.reading", "moto_copilot.history.ledger"])
def test_ac7_python_isolated_closure_is_the_standard_library_ingest_and_history(module):
    modules, new = _fresh_import(f"import {module}")
    assert module in new
    ours = sorted(m for m in modules if m.split(".")[0] == "moto_copilot")
    assert all(m == "moto_copilot" or m.startswith(ALLOWED_OURS) for m in ours), ours
    assert "moto_copilot.ingest.__main__" not in ours
    others = [m for m in new if m.split(".")[0] not in sys.stdlib_module_names and m.split(".")[0] != "moto_copilot"]
    assert others == [], others                   # no third-party package at all
    for name in FORBIDDEN_LOADED:
        assert not _loaded(modules, name), name


def test_ac7_python_isolated_the_package_loads_no_submodule():
    modules, _ = _fresh_import("import moto_copilot.history")
    assert "moto_copilot.history" in modules
    assert "moto_copilot.history.reading" not in modules and "moto_copilot.history.ledger" not in modules


_OPENED: list | None = None


def _audit(event: str, args: tuple) -> None:
    if _OPENED is not None and event in ("open", "os.listdir", "os.scandir", "socket.connect",
                                         "socket.getaddrinfo", "subprocess.Popen"):
        _OPENED.append(event)


sys.addaudithook(_audit)


class _EnvironWatch:
    """Counts reads of `os.environ` (and so `os.getenv`) while it is active."""

    def __init__(self, monkeypatch):
        self.count = 0
        cls = type(os.environ)
        for name in ("__getitem__", "get", "__contains__", "__iter__", "keys", "items", "copy"):
            real = getattr(cls, name)

            def spy(*args, _real=real, **kwargs):
                self.count += 1
                return _real(*args, **kwargs)

            monkeypatch.setattr(cls, name, spy)


def test_ac7_running_every_function_opens_no_file_and_reads_no_environment_variable(monkeypatch):
    from moto_copilot.history import ledger as L

    datas = [H.valid_gpx(11), H.valid_gpx(11, style="pretty"), H.valid_gpx(12), b"not xml",
             H.gpx_bytes(H.ride(3000.0)), H.gpx_bytes(H.ride(9000.0), with_time=False)]
    store = L.dump_store(L.StoreState("user-01", (L.TripEntry("T001", "pace", "a" * 64, "b" * 64, "seed"),)))
    global _OPENED
    watch = _EnvironWatch(monkeypatch)
    _OPENED = []
    try:
        reads = [read_upload(data) for data in datas] + [read_upload(datas[0], max_bytes=10)]
        track = trimmed_track(reads[0].points)
        state = L.parse_store(store)
        plan = L.plan_merge(state, reads)
        out = L.dump_store(dataclasses.replace(plan.state, pace_version="user-02"))
        seeded = L.seed_state([{"trip_id": "T001", "trip_role": "pace", "role_status": "confirmed",
                                "content_sha256": "c" * 64, "track_sha256": "d" * 64}])
        text = repr(reads) + repr(plan) + repr(state) + repr(seeded)
    finally:
        opened, _OPENED = _OPENED, None
        environ_reads = watch.count
    assert opened == [] and environ_reads == 0
    assert track and out and text
    assert [read.reason for read in reads] == [None, None, None, "not_gpx", "too_short", "no_timed_points",
                                               "too_large"]


def test_ac7_the_watchers_see_an_open_and_an_environment_read(tmp_path, monkeypatch):
    """The two watchers above do notice the events they look for."""
    global _OPENED
    watch = _EnvironWatch(monkeypatch)
    _OPENED = []
    try:
        (tmp_path / "synthetic-probe.txt").write_bytes(b"x")
        os.environ.get("PATH")
    finally:
        opened, _OPENED = _OPENED, None
    assert "open" in opened and watch.count >= 1
