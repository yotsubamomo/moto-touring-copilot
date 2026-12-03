"""Synthetic history GPX for the history tests (SPEC-ING v1). Nothing here comes from ride data.

- Coordinates are invented values next to 10 deg N, 20 deg E (far from Taiwan), as in
  `tests/test_ingest_cli.py`: straight rides due east at a steady speed, one point per second.
- Times are invented moments in 2030.
- The bytes are built in memory when a test runs; no `.gpx` file is part of the repository. A test
  that needs a file writes it under `tmp_path` with a name that starts with `synthetic-`.
- Trip ids and hashes in the tests are invented or computed from these synthetic bytes.
"""
from __future__ import annotations

import datetime as dt
import math

from moto_copilot.ingest import TrackPoint
from moto_copilot.ingest.segments import EARTH_RADIUS_M

T0 = dt.datetime(2030, 4, 1, 1, 0, 0, tzinfo=dt.timezone.utc)
LAT0, LON0 = 10.0, 20.0
GPX11 = "http://www.topografix.com/GPX/1/1"
GPX10 = "http://www.topografix.com/GPX/1/0"


def _east(lat0: float, lon0: float, metres: float) -> tuple[float, float]:
    return lat0, lon0 + math.degrees(metres / (EARTH_RADIUS_M * math.cos(math.radians(lat0))))


def ride(metres: float = 9000.0, speed: float = 15.0, *, start: dt.datetime = T0, lat0: float = LAT0,
         lon0: float = LON0, stop_at_m: float | None = None, stop_s: int = 0) -> list[TrackPoint]:
    """A straight synthetic ride due east, one point per second.

    With `stop_at_m`, the rider stands still for `stop_s` seconds (one point per second at the same
    position) once that distance is reached.
    """
    points: list[TrackPoint] = []
    second, done, stopped = 0, 0.0, False
    while done <= metres:
        lat, lon = _east(lat0, lon0, done)
        points.append(TrackPoint(lat, lon, start + dt.timedelta(seconds=second)))
        second += 1
        if stop_at_m is not None and not stopped and done >= stop_at_m:
            for _ in range(stop_s):
                points.append(TrackPoint(lat, lon, start + dt.timedelta(seconds=second)))
                second += 1
            stopped = True
        done += speed
    return points


def day(n: int) -> dt.datetime:
    """The synthetic start time of ride number `n` (a different day for each)."""
    return T0 + dt.timedelta(days=n)


def _stamp(time: dt.datetime, style: str) -> str:
    utc = time.astimezone(dt.timezone.utc)
    text = utc.isoformat(timespec="milliseconds" if utc.microsecond else "seconds")
    return text.replace("+00:00", "Z") if style == "compact" else text


def gpx_bytes(points: list[TrackPoint], *, style: str = "compact", metadata: bool = False,
              namespace: str = GPX11, with_time: bool = True) -> bytes:
    """Synthetic GPX bytes for the given points.

    `compact` writes `lat` before `lon` on one line with "Z" times. `pretty` writes `lon` before
    `lat`, one element per line with indentation and "+00:00" times. Both write each coordinate as
    `repr(float)`, so the parsed points are the same whatever the style. `metadata` adds a
    `<metadata>` block with an invented name.
    """
    if style not in ("compact", "pretty"):
        raise ValueError(style)
    items = []
    for p in points:
        time = f"<time>{_stamp(p.time, style)}</time>" if with_time else ""
        if style == "compact":
            items.append(f'<trkpt lat="{p.lat!r}" lon="{p.lon!r}">{time}</trkpt>')
        else:
            items.append(f'      <trkpt lon="{p.lon!r}" lat="{p.lat!r}">\n        {time}\n      </trkpt>\n')
    head = '<?xml version="1.0" encoding="UTF-8"?>\n'
    meta = "<metadata><name>synthetic-ride</name><desc>invented for tests</desc></metadata>" if metadata else ""
    if style == "compact":
        body = f'<gpx version="1.1" creator="synthetic" xmlns="{namespace}">{meta}<trk><trkseg>{"".join(items)}</trkseg></trk></gpx>\n'
    else:
        body = (f'<gpx xmlns="{namespace}" creator="synthetic-pretty" version="1.1">\n  {meta}\n  <trk>\n'
                f'    <name>synthetic</name>\n    <trkseg>\n{"".join(items)}    </trkseg>\n  </trk>\n</gpx>\n')
    return (head + body).encode("utf-8")


def gpx_with_points(trkpts: str, *, namespace: str = GPX11) -> bytes:
    """GPX bytes around hand-written `<trkpt>` elements (for broken attributes or times)."""
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" xmlns="{namespace}">'
            f"<trk><trkseg>{trkpts}</trkseg></trk></gpx>\n").encode("utf-8")


def valid_gpx(n: int = 0, *, style: str = "compact", metres: float = 9000.0) -> bytes:
    """A usable synthetic GPX, different for each `n` (another day and another start position)."""
    return gpx_bytes(ride(metres, start=day(n), lon0=LON0 + 0.01 * n), style=style)


# ---------------------------------------------------------------- ING-2 additions (SPEC-ING v1 §6.2)

def curved_ride(metres: float, speed: float = 25.0, *, turn_deg_per_km: float = 0.0, start: dt.datetime = T0,
                lat0: float = LAT0, lon0: float = LON0, every_s: int = 1, stop_at_m: float | None = None,
                stop_s: int = 0) -> list[TrackPoint]:
    """A synthetic ride that turns at a steady rate (0: straight), one point every `every_s` seconds,
    with an optional stand-still of `stop_s` seconds (one point per second) once `stop_at_m` is reached.

    The heading changes by `turn_deg_per_km` per kilometre ridden, so the segments of one ride share
    one curvature and rides with other rates fall into other categories. An `every_s` above the
    `gap_s` of `IngestParams` makes every step a ridden recording gap: every segment is then
    `suspect` and none is a timed segment.
    """
    to_rad = 1.0 / EARTH_RADIUS_M
    points: list[TrackPoint] = []
    lat, lon, heading, done, second, stopped = lat0, lon0, 90.0, 0.0, 0, False
    step = speed * every_s
    while done <= metres:
        points.append(TrackPoint(lat, lon, start + dt.timedelta(seconds=second)))
        second += every_s
        if stop_at_m is not None and not stopped and done >= stop_at_m:
            for _ in range(stop_s):
                points.append(TrackPoint(lat, lon, start + dt.timedelta(seconds=second)))
                second += 1
            stopped = True
        heading += turn_deg_per_km * step / 1000.0
        lat += math.degrees(step * math.cos(math.radians(heading)) * to_rad)
        lon += math.degrees(step * math.sin(math.radians(heading)) * to_rad / math.cos(math.radians(lat)))
        done += step
    return points


def curved_gpx(n: int, metres: float = 9000.0, *, turn_deg_per_km: float = 0.0, style: str = "compact",
               **kwargs) -> bytes:
    """Synthetic GPX bytes of a `curved_ride`, different for each `n` (another day and start)."""
    return gpx_bytes(curved_ride(metres, turn_deg_per_km=turn_deg_per_km, start=day(n),
                                 lon0=LON0 + 0.01 * n, **kwargs), style=style)


def snapshot(folder) -> dict[str, bytes]:
    """Every file under `folder` (a `tmp_path` store), by its relative path, with its bytes."""
    from pathlib import Path
    root = Path(folder)
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*")) if path.is_file()}
