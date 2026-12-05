"""Reading one uploaded history GPX file from its bytes (SPEC-ING v1, DD-ING-2, DD-ING-3, DD-ING-10).

`read_upload(data)` decides, in this order, whether the bytes are usable:

1. more than `max_bytes` (default `MAX_FILE_BYTES`, 50 MiB)        -> `too_large` (not parsed);
2. `ingest.read_gpx` cannot read them (XML or attribute errors)      -> `not_gpx`;
3. no point carries a time                                           -> `no_timed_points`;
4. `ingest.build_rows` gives no row after trimming both ends         -> `too_short`.

A refused file keeps only its `content_sha256` and its reason: no point, no row and no
`track_sha256` (no partial result). An accepted file carries its timed points, its public rows
(`ingest.to_public`, without `start_time`) built with the placeholder `trip_id` "T000" and the
default `IngestParams`, and both de-duplication keys.

The two keys (DD-ING-2): `content_sha256` is the SHA-256 of the bytes; `track_sha256` is the
SHA-256 of the timed points in file order, one line `f"{lat:.6f},{lon:.6f},{timestamp:.3f}\\n"`
per point, so the same ride written out with other bytes (attribute order, white space, metadata)
has the same `track_sha256`.

Nothing here opens a file, reads an environment variable, makes a network request or writes a log.
Error messages and `repr` hold no input value, hash, coordinate or time.
"""
from __future__ import annotations

import hashlib
import io
import math
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from dataclasses import dataclass

from ..ingest import IngestParams, TrackPoint, build_rows, read_gpx, to_public
from ..ingest.segments import TAIPEI, TripReport, clean_points, trim_ends

MAX_FILE_BYTES = 50 * 1024 * 1024
"""The largest upload that is parsed (DD-ING-3). An MVP setting, not checked against real files."""

REASONS = ("too_large", "not_gpx", "no_timed_points", "too_short")
"""The reason codes of an unreadable upload, in the fixed order of DD-ING-3."""

PLACEHOLDER_TRIP_ID = "T000"
"""The `trip_id` the rows of a read upload carry; the store numbers accepted trips itself."""

_PARSE_ERRORS = (ET.ParseError, ValueError, KeyError, LookupError)


def _as_bytes(data) -> bytes:
    if isinstance(data, bytes):
        return data
    if isinstance(data, bytearray):
        return bytes(data)
    raise TypeError("the upload must be given as bytes")


def content_sha256(data: bytes) -> str:
    """The SHA-256 of the uploaded bytes, as 64 lower-case hexadecimal characters."""
    return hashlib.sha256(_as_bytes(data)).hexdigest()


def track_sha256(points: Sequence[TrackPoint]) -> str:
    """The SHA-256 of the timed points in the given order (DD-ING-2)."""
    digest = hashlib.sha256()
    for point in points:
        digest.update(f"{point.lat:.6f},{point.lon:.6f},{point.time.timestamp():.3f}\n".encode("utf-8"))
    return digest.hexdigest()


def trimmed_track(points: Sequence[TrackPoint]) -> list[TrackPoint]:
    """The track after `ingest`'s cleaning and the trim of both ends, with the default `IngestParams`.

    Every kept point stays, the ones recorded while standing still included; nothing is thinned out
    (DD-ING-10). A pure function: the input is not changed.
    """
    params = IngestParams()
    kept, _ = clean_points(list(points), params, TripReport())
    start, end = trim_ends(kept, params.trim_m)
    return kept[start:end]


@dataclass(frozen=True, repr=False)
class UploadRead:
    """What `read_upload` found in one uploaded file (DD-ING-3).

    `reason` is None for a usable file, otherwise one of `REASONS`; a refused file has no
    `track_sha256`, no point and no row. `rows` are the public rows (no `start_time`) with the
    placeholder `trip_id`. The `repr` holds only whether each hash is present, the reason code and
    the counts.
    """

    content_sha256: str
    track_sha256: str | None
    reason: str | None
    points: tuple[TrackPoint, ...] = ()
    rows: tuple[dict, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "points", tuple(self.points))
        object.__setattr__(self, "rows", tuple(self.rows))
        if not _is_sha256(self.content_sha256):
            raise ValueError("an upload read needs the SHA-256 of its bytes")
        if self.reason is None:
            if not _is_sha256(self.track_sha256) or not self.points or not self.rows:
                raise ValueError("a usable upload needs its track hash, its points and its rows")
        elif self.reason in REASONS:
            if self.track_sha256 is not None or self.points or self.rows:
                raise ValueError("a refused upload keeps no partial result")
        else:
            raise ValueError("unknown reason code for an upload")

    @property
    def readable(self) -> bool:
        return self.reason is None

    def __repr__(self) -> str:
        return (f"UploadRead(content_sha256={'present' if self.content_sha256 else 'absent'}, "
                f"track_sha256={'present' if self.track_sha256 else 'absent'}, reason={self.reason!r}, "
                f"points={len(self.points)}, rows={len(self.rows)})")


def _is_sha256(value) -> bool:
    return (isinstance(value, str) and len(value) == 64
            and all(c in "0123456789abcdef" for c in value))


def _usable(points: list[TrackPoint]) -> bool:
    """Every coordinate is a finite number and every time can be written out and hashed."""
    for point in points:
        if not (math.isfinite(point.lat) and math.isfinite(point.lon)):
            return False
        try:
            point.time.timestamp()
            point.time.astimezone(TAIPEI)
        except (OverflowError, ValueError):
            return False
    return True


def read_upload(data: bytes, *, max_bytes: int = MAX_FILE_BYTES) -> UploadRead:
    """Read one uploaded GPX file from its bytes (DD-ING-3). Never raises for unusable content."""
    data = _as_bytes(data)
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes < 0:
        raise ValueError("max_bytes must be a whole number of bytes")
    digest = content_sha256(data)
    if len(data) > max_bytes:
        return UploadRead(digest, None, "too_large")
    try:
        points, _ = read_gpx(io.BytesIO(data))
    except _PARSE_ERRORS:
        return UploadRead(digest, None, "not_gpx")
    if not _usable(points):
        return UploadRead(digest, None, "not_gpx")
    if not points:
        return UploadRead(digest, None, "no_timed_points")
    private_rows, _ = build_rows(points, trip_id=PLACEHOLDER_TRIP_ID, trip_role="pace", route_id=None)
    if not private_rows:
        return UploadRead(digest, None, "too_short")
    return UploadRead(digest, track_sha256(points), None, tuple(points), tuple(to_public(private_rows)))
