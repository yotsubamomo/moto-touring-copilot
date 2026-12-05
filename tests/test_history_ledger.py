"""ING-1 (Issue #79): the store's trip list format, the merge of a batch of uploads and the seed
entries (SPEC-ING v1, DD-ING-2, DD-ING-4, DD-ING-5, DD-ING-9, DD-ING-11).

Every trip id, hash and GPX here is synthetic: hashes are either repeated hexadecimal letters
("a" * 64) or the SHA-256 of synthetic GPX bytes built in memory (`tests/history_synthetic.py`,
10 deg N, 20 deg E, 2030). No real trip id, ride date or file is used.
"""
from __future__ import annotations

import dataclasses
import itertools
import json

import pytest

import history_synthetic as H
from moto_copilot.history import ledger as L
from moto_copilot.history.ledger import (ACCEPTED, MergePlan, MergeRefused, StoreFormatError, StoreState, TripEntry,
                                         dump_store, parse_store, plan_merge, seed_state)
from moto_copilot.history.reading import REASONS, UploadRead, read_upload

HA, HB, HC, HD, HE, HF = ("a" * 64, "b" * 64, "c" * 64, "d" * 64, "e" * 64, "f" * 64)
H0, H1, H2, H3 = ("0" * 64, "1" * 64, "2" * 64, "3" * 64)


def entry(trip_id="T001", trip_role="pace", content=HA, track=HB, origin="seed") -> dict:
    return {"trip_id": trip_id, "trip_role": trip_role, "content_sha256": content, "track_sha256": track,
            "origin": origin}


def document(*entries, pace_version="user-01", **changes) -> dict:
    value = {"format": "moto-history-store/1", "pace_version": pace_version,
             "trips": list(entries) if entries else [entry()]}
    value.update(changes)
    return value


def raw(doc) -> bytes:
    return json.dumps(doc).encode("utf-8")


def good_document() -> dict:
    return document(entry("T001", "pace", HA, HB), entry("T002", "holdout", HC, None),
                    entry("T003", "excluded", None, None), entry("T004", "pace", HD, HE, "upload"))


# ================================================================ AC(5) the format

def test_ac5_a_good_store_parses_and_dumps_to_fixed_bytes_that_read_back_the_same():
    state = parse_store(raw(good_document()))
    assert state.pace_version == "user-01"
    assert [e.trip_id for e in state.trips] == ["T001", "T002", "T003", "T004"]
    assert state.pace_trip_ids == ("T001", "T004")
    out = dump_store(state)
    assert parse_store(out) == state
    assert dump_store(parse_store(out)) == out
    assert out.endswith(b"\n") and b"\r" not in out
    text = out.decode("utf-8")
    assert text == json.dumps(good_document(), indent=2) + "\n"
    assert list(json.loads(text)) == ["format", "pace_version", "trips"]
    assert all(list(e) == list(L.ENTRY_KEYS) for e in json.loads(text)["trips"])


def test_ac5_an_empty_store_and_an_uppercase_seed_reserved_hash_read_back_the_same():
    empty = document(pace_version=None, trips=[])
    assert dump_store(parse_store(raw(empty))) == (json.dumps(empty, indent=2) + "\n").encode()
    upper = document(entry("T001", "pace", HA, HB), entry("T002", "excluded", "A1" * 32, None))
    state = parse_store(raw(upper))
    assert dump_store(state) == (json.dumps(upper, indent=2) + "\n").encode()


def test_ac5_the_dump_holds_only_the_closed_keys_and_no_name_path_time_or_coordinate():
    text = dump_store(parse_store(raw(good_document()))).decode("utf-8")
    text = text.replace("moto-history-store/1", "").replace("track_sha256", "")
    for absent in ("synthetic", ".gpx", "/", "\\", "2030", "lat", "lon", "time", "name", "path"):
        assert absent not in text, absent


def _bad(doc_or_bytes) -> str:
    data = doc_or_bytes if isinstance(doc_or_bytes, bytes) else raw(doc_or_bytes)
    with pytest.raises(StoreFormatError) as caught:
        parse_store(data)
    assert caught.value.__cause__ is None
    return caught.value.rule


def _with(entry_changes: dict, index: int = 0, **doc_changes) -> dict:
    doc = good_document()
    doc["trips"][index] = {**doc["trips"][index], **entry_changes}
    doc.update(doc_changes)
    return doc


def _without(key: str, index: int = 0) -> dict:
    doc = good_document()
    del doc["trips"][index][key]
    return doc


BAD_FORMAT = {
    # closed key sets
    "extra top-level key": (document(note="x"), "keys"),
    "missing top-level key": ({"format": "moto-history-store/1", "trips": []}, "keys"),
    "extra entry key": (_with({"source_file": "synthetic-1.gpx"}), "keys"),
    "missing entry key": (_without("origin"), "keys"),
    "missing entry hash key": (_without("track_sha256", 1), "keys"),
    "top level is a list": ([], "keys"),
    "entry is a list": (document(["T001"]), "keys"),
    "trips is an object": (document(trips={}), "type"),
    "wrong format name": (document(format="moto-history-store/2"), "format"),
    # trip id pattern and uniqueness
    "trip id too short": (_with({"trip_id": "T01"}), "trip_id"),
    "trip id too long": (_with({"trip_id": "T0001"}), "trip_id"),
    "trip id lower case": (_with({"trip_id": "t001"}), "trip_id"),
    "trip id with a letter": (_with({"trip_id": "T00a"}), "trip_id"),
    "trip id with a newline": (_with({"trip_id": "T001\n"}), "trip_id"),
    "trip id in full-width digits": (_with({"trip_id": "T００１"}), "trip_id"),
    "trip id is a number": (_with({"trip_id": 1}), "trip_id"),
    "duplicate trip id": (_with({"trip_id": "T001"}, 1), "duplicate_trip_id"),
    "unsorted trips": (document(entry("T002", "pace", HA, HB), entry("T001", "pace", HC, HD)), "order"),
    # role and origin
    "unknown role": (_with({"trip_role": "research"}), "trip_role"),
    "role in upper case": (_with({"trip_role": "Pace"}), "trip_role"),
    "role is null": (_with({"trip_role": None}), "trip_role"),
    "unknown origin": (_with({"origin": "manual"}), "origin"),
    "upload holdout": (_with({"origin": "upload"}, 1), "origin"),
    "upload excluded": (_with({"origin": "upload", "content_sha256": HF}, 2), "origin"),
    # hashes
    "pace without content hash": (_with({"content_sha256": None}), "hash"),
    "pace without track hash": (_with({"track_sha256": None}), "hash"),
    "upload with null hashes": (_with({"content_sha256": None, "track_sha256": None}, 3), "hash"),
    "pace hash in upper case": (_with({"content_sha256": "A" * 64}), "hash"),
    "pace hash of 63 characters": (_with({"track_sha256": "b" * 63}), "hash"),
    "pace hash not hexadecimal": (_with({"content_sha256": "g" * 64}), "hash"),
    "pace hash is a number": (_with({"content_sha256": 7}), "hash"),
    "holdout with a track hash": (_with({"track_sha256": HF}, 1), "hash"),
    "excluded with a track hash": (_with({"track_sha256": HF}, 2), "hash"),
    "holdout hash not hexadecimal": (_with({"content_sha256": "z" * 64}, 1), "hash"),
    "holdout hash of 65 characters": (_with({"content_sha256": "c" * 65}, 1), "hash"),
    "duplicate content hash pace and holdout": (_with({"content_sha256": HA}, 1), "duplicate_hash"),
    "duplicate content hash in another case": (_with({"content_sha256": HA.upper()}, 1), "duplicate_hash"),
    "duplicate pace content hash": (_with({"content_sha256": HA}, 3), "duplicate_hash"),
    "duplicate pace track hash": (_with({"track_sha256": HB}, 3), "duplicate_hash"),
    # pace version
    "pace version of one digit": (document(pace_version="user-1"), "pace_version"),
    "research pace version": (document(pace_version="research-01"), "pace_version"),
    "pace version with a suffix": (document(pace_version="user-01x"), "pace_version"),
    "pace version is a number": (document(pace_version=1), "pace_version"),
    "no pace version with pace trips": (document(pace_version=None), "pace_version_mismatch"),
    "pace version without pace trips": (document(entry("T001", "holdout", HC, None)), "pace_version_mismatch"),
    "pace version with no trip": (document(trips=[]), "pace_version_mismatch"),
}


@pytest.mark.parametrize("name", sorted(BAD_FORMAT))
def test_ac5_every_rule_refuses_the_whole_file(name):
    doc, rule = BAD_FORMAT[name]
    assert _bad(doc) == rule


BAD_BYTES = {
    "latin-1 bytes": ('{"format": "moto-history-store/1", "pace_version": null, "trips": [], "x": "é"}'
                      .encode("latin-1"), "encoding"),
    "utf-16": (json.dumps(document(pace_version=None, trips=[])).encode("utf-16"), "encoding"),
    "byte order mark": (b"\xef\xbb\xbf" + raw(document(pace_version=None, trips=[])), "json"),
    "not json": (b"format: moto-history-store/1", "json"),
    "empty": (b"", "json"),
    "trailing garbage": (raw(good_document()) + b" x", "json"),
    "nan": (b'{"format": "moto-history-store/1", "pace_version": NaN, "trips": []}', "json"),
    "duplicate top-level key": (b'{"format": "moto-history-store/1", "pace_version": null, "trips": [], '
                                b'"trips": []}', "duplicate_key"),
    "duplicate entry key": (raw(document(pace_version=None, trips=[]))[:-2]
                            + b'{"trip_id": "T001", "trip_id": "T002", "trip_role": "holdout", '
                              b'"content_sha256": null, "track_sha256": null, "origin": "seed"}]}', "duplicate_key"),
}


@pytest.mark.parametrize("name", sorted(BAD_BYTES))
def test_ac5_bytes_that_are_not_strict_utf8_json_are_refused(name):
    data, rule = BAD_BYTES[name]
    assert _bad(data) == rule


def test_ac5_the_duplicate_entry_key_case_is_otherwise_well_formed():
    data = BAD_BYTES["duplicate entry key"][0].replace(b'"trip_id": "T002", ', b"")
    assert parse_store(data).trips[0].trip_role == "holdout"


def test_ac5_the_input_must_be_bytes():
    with pytest.raises(TypeError):
        parse_store(raw(good_document()).decode("utf-8"))


def test_ac5_a_state_breaking_the_version_rule_cannot_be_dumped():
    state = StoreState(None, (TripEntry("T001", "pace", HA, HB, "seed"),))
    with pytest.raises(StoreFormatError) as caught:
        dump_store(state)
    assert caught.value.rule == "pace_version_mismatch"
    with pytest.raises(TypeError):
        dump_store({"pace_version": None, "trips": []})


def test_ac5_states_and_entries_check_their_rules_when_built():
    with pytest.raises(StoreFormatError):
        TripEntry("T001", "pace", None, HB, "upload")
    with pytest.raises(StoreFormatError) as caught:
        StoreState(None, ("T001",))
    assert caught.value.rule == "type"
    with pytest.raises(StoreFormatError):
        StoreState("user-01", (TripEntry("T002", "pace", HA, HB, "seed"), TripEntry("T001", "pace", HC, HD, "seed")))
    state = parse_store(raw(good_document()))
    with pytest.raises(dataclasses.FrozenInstanceError):
        state.pace_version = "user-02"
    assert dataclasses.replace(state, pace_version="user-02").pace_version == "user-02"
    with pytest.raises(StoreFormatError):
        dataclasses.replace(state, pace_version="user-2")


# ================================================================ AC(6) merge

@pytest.fixture(scope="module")
def uploads() -> dict[str, UploadRead]:
    """Synthetic uploads read once for all merge tests."""
    return {
        "A": read_upload(H.valid_gpx(1)),
        "A_pretty": read_upload(H.valid_gpx(1, style="pretty")),   # same track as A, other bytes
        "B": read_upload(H.valid_gpx(2)),
        "C": read_upload(H.valid_gpx(3)),
        "D": read_upload(H.valid_gpx(4)),
        "E": read_upload(H.valid_gpx(5)),
        "not_gpx": read_upload(b"not xml"),
        "too_short": read_upload(H.gpx_bytes(H.ride(3000.0, start=H.day(20)))),
        "no_timed_points": read_upload(H.gpx_bytes(H.ride(9000.0), with_time=False)),
        "too_large": read_upload(H.valid_gpx(6), max_bytes=100),
        # one more ride written three ways: same track, other bytes (CL-ING-1)
        "F": read_upload(H.valid_gpx(7)),
        "F_pretty": read_upload(H.valid_gpx(7, style="pretty")),
        "F_meta": read_upload(H.gpx_bytes(H.ride(9000.0, start=H.day(7), lon0=H.LON0 + 0.07), metadata=True)),
        # the bytes of E and A, refused for their size (CL-ING-2)
        "E_too_large": read_upload(H.valid_gpx(5), max_bytes=100),
        "A_too_large": read_upload(H.valid_gpx(1), max_bytes=100),
    }


def state_of(*entries, pace_version="auto") -> StoreState:
    trips = tuple(sorted(entries, key=lambda e: e.trip_id))
    if pace_version == "auto":
        pace_version = "user-03" if any(e.trip_role == "pace" for e in trips) else None
    return StoreState(pace_version, trips)


def pace(trip_id: str, read: UploadRead, origin="seed") -> TripEntry:
    return TripEntry(trip_id, "pace", read.content_sha256, read.track_sha256, origin)


EMPTY = StoreState(None, ())


def test_ac6_an_empty_list_numbers_accepted_uploads_from_t001_in_content_hash_order(uploads):
    reads = [uploads["C"], uploads["A"], uploads["B"]]
    plan = plan_merge(EMPTY, reads)
    assert plan.verdicts == (ACCEPTED,) * 3
    by_hash = sorted(reads, key=lambda r: r.content_sha256)
    expected = {r.content_sha256: f"T{n:03d}" for n, r in enumerate(by_hash, start=1)}
    assert {r.content_sha256: tid for r, tid in zip(reads, plan.trip_ids)} == expected
    assert [e.trip_id for e in plan.added] == ["T001", "T002", "T003"]
    assert all(e.trip_role == "pace" and e.origin == "upload" for e in plan.added)
    assert plan.state.trips == plan.added and plan.state.pace_version is None
    assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (3, 0, 0)
    assert plan.unreadable == {reason: 0 for reason in REASONS}


def test_ac6_byte_duplicates_in_the_batch_and_against_the_list_are_skipped(uploads):
    state = state_of(pace("T001", uploads["A"]))
    plan = plan_merge(state, [uploads["B"], uploads["A"], uploads["B"]])
    assert plan.verdicts == (ACCEPTED, "content", "content")
    assert plan.trip_ids == ("T002", None, None)
    assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (1, 2, 0)


def test_ac6_a_track_duplicate_with_other_bytes_is_skipped_against_the_list_and_the_batch(uploads):
    assert uploads["A"].content_sha256 != uploads["A_pretty"].content_sha256
    assert uploads["A"].track_sha256 == uploads["A_pretty"].track_sha256
    plan = plan_merge(state_of(pace("T001", uploads["A"])), [uploads["A_pretty"]])
    assert plan.verdicts == ("track",) and plan.added == ()
    plan = plan_merge(EMPTY, [uploads["A"], uploads["A_pretty"]])
    assert sorted(plan.verdicts) == sorted([ACCEPTED, "track"])
    assert [e.content_sha256 for e in plan.added] == [min(uploads["A"].content_sha256,
                                                          uploads["A_pretty"].content_sha256)]


@pytest.mark.parametrize("role", ["holdout", "excluded"])
def test_ac6_a_file_with_the_bytes_of_a_reserved_entry_is_skipped_and_never_becomes_pace(uploads, role):
    reserved = TripEntry("T002", role, uploads["C"].content_sha256, None, "seed")
    state = state_of(pace("T001", uploads["A"]), reserved)
    plan = plan_merge(state, [uploads["C"], uploads["B"], uploads["C"]])
    assert plan.verdicts == ("reserved", ACCEPTED, "reserved")
    assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (1, 2, 2)
    assert uploads["C"].content_sha256 not in {e.content_sha256 for e in plan.state.trips if e.trip_role == "pace"}
    assert plan.state.pace_trip_ids == ("T001", "T003")


def test_ac6_a_reserved_entry_hash_in_upper_case_is_still_matched(uploads):
    reserved = TripEntry("T002", "holdout", uploads["C"].content_sha256.upper(), None, "seed")
    plan = plan_merge(state_of(pace("T001", uploads["A"]), reserved), [uploads["C"]])
    assert plan.verdicts == ("reserved",) and plan.skipped_reserved == 1


def test_ac6_a_reserved_entry_with_a_null_hash_is_not_compared(uploads):
    state = state_of(pace("T001", uploads["A"]), TripEntry("T002", "holdout", None, None, "seed"),
                     TripEntry("T003", "excluded", None, None, "seed"))
    plan = plan_merge(state, [uploads["C"]])
    assert plan.verdicts == (ACCEPTED,) and plan.trip_ids == ("T004",)


def test_ac6_numbering_starts_after_the_largest_number_of_every_role(uploads):
    state = state_of(pace("T003", uploads["A"]), TripEntry("T007", "holdout", None, None, "seed"),
                     TripEntry("T005", "excluded", HF, None, "seed"))
    plan = plan_merge(state, [uploads["B"]])
    assert plan.trip_ids == ("T008",)
    state = state_of(TripEntry("T009", "excluded", None, None, "seed"), pace_version=None)
    assert plan_merge(state, [uploads["B"]]).trip_ids == ("T010",)


def test_ac6_existing_entries_keep_their_values_and_order(uploads):
    before = state_of(pace("T001", uploads["A"]), TripEntry("T002", "holdout", HC, None, "seed"),
                      TripEntry("T004", "excluded", None, None, "seed"), pace("T006", uploads["B"], "upload"))
    plan = plan_merge(before, [uploads["D"], uploads["C"], uploads["A"], uploads["B"]])
    assert plan.state.trips[:4] == before.trips
    assert plan.state.pace_version == before.pace_version
    assert [e.trip_id for e in plan.state.trips] == ["T001", "T002", "T004", "T006", "T007", "T008"]


def test_ac6_unreadable_uploads_are_not_added_and_are_counted_by_reason(uploads):
    reads = [uploads[name] for name in ("not_gpx", "too_short", "no_timed_points", "too_large")]
    reads.append(read_upload(b"another synthetic file that is not xml"))
    plan = plan_merge(EMPTY, reads)
    assert plan.verdicts == ("not_gpx", "too_short", "no_timed_points", "too_large", "not_gpx")
    assert plan.added == () and plan.state is EMPTY and plan.trip_ids == (None,) * 5
    assert plan.unreadable == {"too_large": 1, "not_gpx": 2, "no_timed_points": 1, "too_short": 1}
    assert list(plan.unreadable) == list(REASONS)
    assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (0, 0, 0)


def test_ac6_without_an_accepted_upload_the_state_is_unchanged(uploads):
    state = state_of(pace("T001", uploads["A"]))
    plan = plan_merge(state, [uploads["A"], uploads["A_pretty"], uploads["not_gpx"]])
    assert plan.state is state and plan.added == ()
    assert plan_merge(state, []).state is state


def test_ac6_every_order_of_one_batch_gives_the_same_hash_to_trip_id_mapping(uploads):
    """CL-ING-1: the batch holds an in-batch track duplicate with other bytes (F, F_pretty), a byte
    duplicate (C twice), a track duplicate of a listed pace trip (A_pretty), an unreadable file with
    the bytes of a holdout (E_too_large) and an unreadable file. All 40320 orders give the same
    hash -> trip_id mapping, the same accepted set and the same counts."""
    reserved = TripEntry("T004", "holdout", uploads["E"].content_sha256, None, "seed")
    state = state_of(pace("T002", uploads["A"]), reserved, TripEntry("T003", "excluded", None, None, "seed"))
    names = ("B", "C", "F", "F_pretty", "E_too_large", "A_pretty", "not_gpx")
    batch = [uploads[name] for name in names] + [uploads["C"]]
    mappings, accepted_sets, counts = set(), set(), set()
    for order in itertools.permutations(range(len(batch))):
        reads = [batch[i] for i in order]
        plan = plan_merge(state, reads)
        mappings.add(frozenset((r.content_sha256, t) for r, t in zip(reads, plan.trip_ids) if t is not None))
        accepted_sets.add(frozenset(r.content_sha256 for r, v in zip(reads, plan.verdicts) if v == ACCEPTED))
        counts.add((plan.n_added, plan.skipped, plan.skipped_reserved, tuple(plan.unreadable.items()),
                    tuple(sorted(plan.verdicts))))
        assert plan.state.trips[:3] == state.trips
    assert len(mappings) == 1 and len(accepted_sets) == 1 and len(counts) == 1
    (mapping,) = mappings
    smallest_f = min(uploads["F"].content_sha256, uploads["F_pretty"].content_sha256)
    ordered = sorted([uploads["B"].content_sha256, uploads["C"].content_sha256, smallest_f])
    assert dict(mapping) == {h: f"T{n:03d}" for n, h in enumerate(ordered, start=5)}
    assert accepted_sets == {frozenset(ordered)}
    assert counts == {(3, 4, 1, (("too_large", 0), ("not_gpx", 1), ("no_timed_points", 0), ("too_short", 0)),
                       tuple(sorted([ACCEPTED] * 3 + ["track", "reserved", "track", "content", "not_gpx"])))}


def test_ac6_the_same_files_renamed_or_reordered_later_do_not_change_existing_ids(uploads):
    first = plan_merge(EMPTY, [uploads["A"], uploads["B"]])
    state = dataclasses.replace(first.state, pace_version="user-01")
    again = plan_merge(state, [uploads["B"], uploads["A"], uploads["A_pretty"]])
    assert again.added == () and again.state is state
    later = plan_merge(state, [uploads["C"], uploads["B"]])
    assert later.state.trips[:2] == state.trips and later.trip_ids == ("T003", None)


def test_ac6_track_duplicates_inside_one_batch_keep_the_smallest_content_hash(uploads):
    """CL-ING-1: of uploads with the same track and other bytes in one batch, the one with the
    smallest `content_sha256` is accepted whatever the input order; the others are `track`.
    (Replaces `test_ac6_track_duplicates_inside_one_batch_keep_the_first_in_input_order`.)"""
    same = [uploads["F"], uploads["F_pretty"], uploads["F_meta"]]
    assert len({r.track_sha256 for r in same}) == 1 and len({r.content_sha256 for r in same}) == 3
    smallest = min(r.content_sha256 for r in same)
    for order in itertools.permutations(same):
        plan = plan_merge(EMPTY, list(order))
        assert [e.content_sha256 for e in plan.added] == [smallest] and plan.added[0].trip_id == "T001"
        assert plan.verdicts == tuple(ACCEPTED if r.content_sha256 == smallest else "track" for r in order)
        assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (1, 2, 0)
    for pair in ((uploads["A"], uploads["A_pretty"]), (uploads["A_pretty"], uploads["A"])):
        plan = plan_merge(EMPTY, list(pair))
        assert plan.added[0].content_sha256 == min(r.content_sha256 for r in pair)


@pytest.mark.parametrize("role", ["holdout", "excluded"])
def test_ac6_cl_ing_2_an_unreadable_file_with_reserved_bytes_is_reserved(uploads, role):
    reserved = TripEntry("T002", role, uploads["E"].content_sha256, None, "seed")
    state = state_of(pace("T001", uploads["A"]), reserved)
    assert uploads["E_too_large"].reason == "too_large"
    assert uploads["E_too_large"].content_sha256 == uploads["E"].content_sha256
    plan = plan_merge(state, [uploads["E_too_large"], uploads["B"]])
    assert plan.verdicts == ("reserved", ACCEPTED)
    assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (1, 1, 1)
    assert plan.unreadable == {reason: 0 for reason in REASONS}


def test_ac6_cl_ing_2_an_unreadable_file_with_the_bytes_of_a_listed_pace_trip_is_content(uploads):
    state = state_of(pace("T001", uploads["A"]))
    assert uploads["A_too_large"].reason == "too_large"
    plan = plan_merge(state, [uploads["A_too_large"]])
    assert plan.verdicts == ("content",) and plan.state is state
    assert (plan.skipped, plan.skipped_reserved, plan.unreadable["too_large"]) == (1, 0, 0)


def test_ac6_cl_ing_2_two_unreadable_files_with_the_same_bytes_give_a_reason_and_content(uploads):
    same = [read_upload(b"synthetic bytes that are not xml"), read_upload(b"synthetic bytes that are not xml")]
    other = uploads["too_short"]
    plan = plan_merge(EMPTY, [other, same[0], same[1]])
    assert plan.verdicts == ("too_short", "not_gpx", "content")   # a tie keeps the input position order
    assert plan.unreadable == {"too_large": 0, "not_gpx": 1, "no_timed_points": 0, "too_short": 1}
    assert (plan.n_added, plan.skipped, plan.skipped_reserved) == (0, 1, 0)
    plan = plan_merge(EMPTY, [same[1], other, same[0]])
    assert plan.verdicts == ("not_gpx", "too_short", "content")


def test_ac6_t999_is_the_last_number_and_an_overflowing_batch_is_refused_whole(uploads):
    state = state_of(TripEntry("T998", "excluded", None, None, "seed"), pace_version=None)
    assert plan_merge(state, [uploads["B"]]).trip_ids == ("T999",)
    with pytest.raises(MergeRefused) as caught:
        plan_merge(state, [uploads["B"], uploads["C"]])
    assert caught.value.reason == "trip_id_exhausted" and caught.value.__cause__ is None
    full = state_of(pace("T999", uploads["A"]))
    with pytest.raises(MergeRefused):
        plan_merge(full, [uploads["B"]])
    plan = plan_merge(full, [uploads["A"], uploads["A_pretty"], uploads["not_gpx"]])   # nothing to number
    assert plan.added == () and plan.state is full


def test_ac6_the_merged_state_with_its_new_version_dumps_and_reads_back(uploads):
    plan = plan_merge(state_of(pace("T001", uploads["A"])), [uploads["C"], uploads["B"]])
    out = dump_store(dataclasses.replace(plan.state, pace_version="user-04"))
    assert parse_store(out) == dataclasses.replace(plan.state, pace_version="user-04")


def test_ac6_plan_merge_needs_a_state_and_reads(uploads):
    with pytest.raises(TypeError):
        plan_merge(good_document(), [uploads["A"]])
    with pytest.raises(TypeError):
        plan_merge(EMPTY, [H.valid_gpx(1)])


# ================================================================ seed entries (DD-ING-11)

def manifest_entry(trip_id, role, content=None, track=None, **extra) -> dict:
    return {"trip_id": trip_id, "trip_role": role, "source_file": f"synthetic-{trip_id}.gpx",
            "content_sha256": content, "track_sha256": track, **extra}


def test_seed_maps_the_roles_keeps_the_trip_ids_and_ignores_other_keys():
    state = seed_state([manifest_entry("T005", "pace", HA, HB, role_status="confirmed"),
                        manifest_entry("T002", "holdout", HC),
                        manifest_entry("T009", "too_short_ride"),
                        manifest_entry("T001", "excluded", None),
                        manifest_entry("T003", "pace", HD, HE)])
    assert [(e.trip_id, e.trip_role, e.origin) for e in state.trips] == [
        ("T001", "excluded", "seed"), ("T002", "holdout", "seed"), ("T003", "pace", "seed"),
        ("T005", "pace", "seed"), ("T009", "excluded", "seed")]
    assert state.pace_version is None
    assert "synthetic" not in dump_store(dataclasses.replace(state, pace_version="user-01")).decode()


# CL-ING-12: only a `provisional` mark (any letter case, surrounding white space) or a value that is
# not text refuses; any other text, or no `role_status`, does not. The free texts are synthetic.
_NO_STATUS = object()
SYNTHETIC_STATUS_A = "synthetic: role assigned by a rule"
SYNTHETIC_STATUS_B = "synthetic: role kept from an earlier list"
ACCEPTED_STATUS = {"no-key": _NO_STATUS, "confirmed": "confirmed", "empty": "", "proposed": "proposed",
                   "Confirmed": "Confirmed", "synthetic-a": SYNTHETIC_STATUS_A, "synthetic-b": SYNTHETIC_STATUS_B}
REFUSED_STATUS = {"provisional": "provisional", "Provisional": "Provisional", "PROVISIONAL": "PROVISIONAL",
                  "spaced-provisional": " provisional\n", "null": None, "zero": 0, "true": True, "list": [],
                  "object": {}}


def _seed_entries(status_of) -> list[dict]:
    """The entries of `test_seed_maps_the_roles_keeps_the_trip_ids_and_ignores_other_keys`, each
    with the `role_status` that `status_of(trip_id)` gives (none for `_NO_STATUS`)."""
    entries = [manifest_entry("T005", "pace", HA, HB), manifest_entry("T002", "holdout", HC),
               manifest_entry("T009", "too_short_ride"), manifest_entry("T001", "excluded", None),
               manifest_entry("T003", "pace", HD, HE)]
    for item in entries:
        status = status_of(item["trip_id"])
        if status is not _NO_STATUS:
            item["role_status"] = status
    return entries


@pytest.mark.parametrize("name", list(ACCEPTED_STATUS))
def test_seed_accepts_any_role_status_text_other_than_provisional(name):
    status = ACCEPTED_STATUS[name]
    state = seed_state(_seed_entries(lambda trip_id: status))     # on every pace and non-pace entry
    assert [(e.trip_id, e.trip_role, e.origin) for e in state.trips] == [
        ("T001", "excluded", "seed"), ("T002", "holdout", "seed"), ("T003", "pace", "seed"),
        ("T005", "pace", "seed"), ("T009", "excluded", "seed")]
    assert state.pace_version is None


def test_seed_accepts_two_different_free_texts_in_one_list():
    texts = {"T005": SYNTHETIC_STATUS_A, "T002": SYNTHETIC_STATUS_B, "T009": SYNTHETIC_STATUS_A,
             "T001": SYNTHETIC_STATUS_B, "T003": SYNTHETIC_STATUS_B}
    state = seed_state(_seed_entries(texts.__getitem__))
    assert [(e.trip_id, e.trip_role) for e in state.trips] == [
        ("T001", "excluded"), ("T002", "holdout"), ("T003", "pace"), ("T005", "pace"), ("T009", "excluded")]


@pytest.mark.parametrize("where", ["pace", "holdout", "other-role"])
@pytest.mark.parametrize("name", list(REFUSED_STATUS))
def test_seed_refuses_a_provisional_or_non_text_role_status(name, where):
    status = REFUSED_STATUS[name]
    target = {"pace": "T003", "holdout": "T002", "other-role": "T009"}[where]
    entries = _seed_entries(lambda trip_id: status if trip_id == target else SYNTHETIC_STATUS_A)
    with pytest.raises(StoreFormatError) as caught:
        seed_state(entries)
    assert caught.value.rule == "role_status"


SEED_BAD = {
    "two pace files with the same bytes": ([manifest_entry("T001", "pace", HA, HB),
                                            manifest_entry("T002", "pace", HA, HC)], "duplicate_hash"),
    "two pace files with the same track": ([manifest_entry("T001", "pace", HA, HB),
                                            manifest_entry("T002", "pace", HC, HB)], "duplicate_hash"),
    "a pace file with the bytes of a holdout": ([manifest_entry("T001", "pace", HA, HB),
                                                 manifest_entry("T002", "holdout", HA)], "duplicate_hash"),
    "a pace entry without hashes": ([manifest_entry("T001", "pace")], "hash"),
    "a holdout with a track hash": ([manifest_entry("T001", "holdout", HA, HB)], "hash"),
    "a duplicate trip id": ([manifest_entry("T001", "pace", HA, HB), manifest_entry("T001", "holdout")],
                            "duplicate_trip_id"),
    "a bad trip id": ([manifest_entry("trip-1", "pace", HA, HB)], "trip_id"),
    "no role": ([{"trip_id": "T001"}], "trip_role"),
    "an entry that is not a mapping": ([["T001", "pace"]], "type"),
    "a single mapping instead of a list": (manifest_entry("T001", "pace", HA, HB), "type"),
}


@pytest.mark.parametrize("name", sorted(SEED_BAD))
def test_seed_refuses_entries_that_break_the_format(name):
    entries, rule = SEED_BAD[name]
    with pytest.raises(StoreFormatError) as caught:
        seed_state(entries)
    assert caught.value.rule == rule


# ================================================================ AC(8) messages and repr

MARK = "示範標記"


def test_ac8_format_errors_name_a_rule_and_no_value():
    data = raw(_with({"trip_id": f"T{MARK}", "content_sha256": HF + MARK}))
    with pytest.raises(StoreFormatError) as caught:
        parse_store(data)
    text = str(caught.value) + repr(caught.value)
    assert MARK not in text and HF not in text and "T" + MARK not in text
    assert caught.value.rule in L.RULES
    for name, (doc, _) in BAD_FORMAT.items():
        with pytest.raises(StoreFormatError) as caught:
            parse_store(raw(doc))
        message = str(caught.value)
        assert message == f"the history store trip list is not in the expected format (rule: {caught.value.rule})"
        for value in (HA, HB, HC, HD, HE, HF, "T001", "T004", "user-", "synthetic"):
            assert value not in message, (name, value)
    with pytest.raises(ValueError):
        StoreFormatError(MARK)
    with pytest.raises(ValueError):
        MergeRefused(MARK)


def test_ac8_reprs_hold_counts_only(uploads):
    state = state_of(pace("T001", uploads["A"]), TripEntry("T002", "holdout", HC, None, "seed"),
                     TripEntry("T003", "excluded", None, None, "seed"))
    plan = plan_merge(state, [uploads["B"], uploads["A"], uploads["not_gpx"], uploads["too_large"]])
    texts = [repr(state), repr(plan), repr(plan.added), repr(state.trips), repr(plan.state),
             repr(MergeRefused("trip_id_exhausted")), str(MergeRefused("trip_id_exhausted"))]
    joined = "\n".join(texts)
    for value in (uploads["A"].content_sha256, uploads["A"].track_sha256, uploads["B"].content_sha256,
                  uploads["B"].content_sha256[:12], HC, "T001", "T002", "T004", "user-03", "10.0", "2030"):
        assert value not in joined, value
    assert repr(state) == "StoreState(pace_version=set, pace=1, holdout=1, excluded=1, unknown_hash=1)"
    assert repr(plan) == ("MergePlan(inputs=4, added=1, skipped=1, skipped_reserved=0, too_large=1, not_gpx=1, "
                          "no_timed_points=0, too_short=0)")
    assert isinstance(plan, MergePlan)
