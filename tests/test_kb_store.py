"""KB-1 (Issue #77): the knowledge base file, its reading and the keyword search (SPEC-KB v1,
DD-KB-1, DD-KB-2, DD-KB-3).

Every entry, title, excerpt, URL and road name here is invented for the tests: `KB-DEMO-...`
codes, `https://example.invalid/...` URLs and road names that start with 「示範」. No real place,
coordinate, trip or ride date.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from types import MappingProxyType

import jsonschema
import pytest

from moto_copilot.kb import store as S
from moto_copilot.kb.store import KbEntry, KbError, KbExcerpt, KbSource, KnowledgeBase, load_kb, search
from moto_copilot.plan import schema as plan_schema

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
KB_DIR = SRC_DIR / "moto_copilot" / "kb"

MARK = "示範標記"
"""A marker put into offending values: it must never appear in an error message or a repr."""


def entry(doc_id="KB-DEMO-RAIN", **changes) -> dict:
    value = {
        "doc_id": doc_id,
        "title": "示範降雨機率說明",
        "locator": "示範章節",
        "source": {"publisher": "示範機關", "url": "https://example.invalid/rain",
                   "retrieved": "2026-12-01"},
        "excerpt": "降雨機率是預報時段內出現可量測降雨的機會，不是官方警特報。",
        "tags": ["rule_3_FAIL", "R3_DEMO_CODE"],
        "road_names": ["示範公路甲"],
    }
    value.update(changes)
    return value


def kb_doc(*entries, **changes) -> dict:
    value = {"format": "moto-kb/1", "kb_version": "KB-v1",
             "entries": list(entries) if entries else [entry()]}
    value.update(changes)
    return value


def raw(doc) -> bytes:
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def four_entries() -> dict:
    return kb_doc(
        entry("KB-DEMO-ALPHA", tags=["rule_1_PASS"], road_names=["示範公路甲"]),
        entry("KB-DEMO-BETA", tags=["rule_1_PASS", "trip_round"], road_names=["示範公路乙"]),
        entry("KB-DEMO-GAMMA", tags=["status_FEASIBLE"], road_names=["示範公路甲"], locator=None),
        entry("KB-DEMO-DELTA", tags=["rule_1_PASS", "trip_round"], road_names=["示範公路甲"]),
    )


def assert_fixed_error(err: KbError, rule: str, *values) -> None:
    """AC(6): the message is the fixed text of the rule, carries none of the values and no marker,
    and no exception is chained."""
    assert err.rule == rule
    assert str(err) == S.KB_MESSAGES[rule]
    for text in (str(err), repr(err)):
        assert MARK not in text
        for value in values:
            assert str(value) not in text
    assert err.__cause__ is None and err.__context__ is None


# ================================================================ AC(1) a valid file

def test_ac1_a_valid_synthetic_kb_reads_and_its_version_is_the_sha256_of_the_bytes():
    doc = four_entries()
    data = raw(doc)
    kb = load_kb(data)
    assert type(kb) is KnowledgeBase
    assert kb.version == hashlib.sha256(data).hexdigest()
    assert kb.kb_version == "KB-v1"
    assert [e.doc_id for e in kb.entries] == ["KB-DEMO-ALPHA", "KB-DEMO-BETA", "KB-DEMO-GAMMA",
                                              "KB-DEMO-DELTA"]
    first = kb.entries[0]
    assert type(first) is KbEntry and type(first.source) is KbSource
    assert first.title == "示範降雨機率說明" and first.locator == "示範章節"
    assert first.source.publisher == "示範機關"
    assert first.source.url == "https://example.invalid/rain"
    assert first.source.retrieved == "2026-12-01"
    assert first.excerpt == entry()["excerpt"]
    assert first.tags == ("rule_1_PASS",) and first.road_names == ("示範公路甲",)
    assert kb.entries[2].locator is None
    assert type(kb.entries) is tuple


def test_ac1_the_version_follows_the_bytes_not_the_content():
    doc = four_entries()
    compact = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    spaced = json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8")
    a, b = load_kb(compact), load_kb(spaced)
    assert a.entries == b.entries
    assert a.version == hashlib.sha256(compact).hexdigest() != b.version == hashlib.sha256(spaced).hexdigest()


def test_ac1_the_bounds_that_are_allowed_read():
    doc = kb_doc(*[entry("KB-" + "-".join(["AB"] * 1) + "-" + chr(65 + i // 26) + chr(65 + i % 26),
                         tags=[f"tag_{n}" for n in range(12)],
                         road_names=[f"示範公路{n}" for n in "甲乙丙丁戊己庚辛"],
                         title="題" * 60, excerpt="摘" * 120, locator="位" * 200)
                   for i in range(60)])
    kb = load_kb(raw(doc))
    assert len(kb.entries) == 60
    only_tags = load_kb(raw(kb_doc(entry(road_names=[]))))
    only_roads = load_kb(raw(kb_doc(entry(tags=[]))))
    assert only_tags.entries[0].road_names == () and only_roads.entries[0].tags == ()
    longest = load_kb(raw(kb_doc(entry("KB-ABCDEFGHIJKL-AB-CD-EF"))))
    assert longest.entries[0].doc_id == "KB-ABCDEFGHIJKL-AB-CD-EF"
    assert load_kb(raw(kb_doc(kb_version="KB-v12"))).kb_version == "KB-v12"


def test_ac1_load_kb_takes_bytes_only():
    for value in (raw(kb_doc()).decode("utf-8"), bytearray(raw(kb_doc())), None):
        with pytest.raises(TypeError):
            load_kb(value)


# ================================================================ AC(2) every rejection

def _replace_entry(**changes):
    return raw(kb_doc(entry(**changes)))


def _source(**changes):
    value = entry()["source"]
    value.update(changes)
    return value


def _without(mapping: dict, key: str) -> dict:
    value = dict(mapping)
    del value[key]
    return value


REJECTED = [
    # strict JSON and UTF-8
    ("not utf-8", b'{"format": "moto-kb/1", "kb_version": "KB-v1", "entries": [\xff]}', "not_utf8"),
    ("utf-16", raw(kb_doc()).decode("utf-8").encode("utf-16"), "not_utf8"),
    ("bom", b"\xef\xbb\xbf" + raw(kb_doc()), "not_json"),
    ("not json", b"{format: moto-kb/1}", "not_json"),
    ("trailing text", raw(kb_doc()) + b" x", "not_json"),
    ("empty", b"", "not_json"),
    ("nan", raw(kb_doc()).replace(b'"KB-v1"', b"NaN"), "not_json"),
    ("infinity", raw(kb_doc()).replace(b'"KB-v1"', b"Infinity"), "not_json"),
    ("repeated top key", b'{"format": "moto-kb/1", "format": "moto-kb/1", "kb_version": "KB-v1", '
                         b'"entries": []}', "duplicate_key"),
    ("repeated entry key", raw(kb_doc()).replace(b'"title": ', b'"title": "x", "title": ', 1),
     "duplicate_key"),
    ("repeated source key", raw(kb_doc()).replace(b'"publisher": ', b'"publisher": "x", "publisher": ', 1),
     "duplicate_key"),
    # the file's keys and values
    ("top is a list", raw([kb_doc()]), "file_keys"),
    ("extra top key", raw(kb_doc(extra=MARK)), "file_keys"),
    ("missing format", raw(_without(kb_doc(), "format")), "file_keys"),
    ("missing kb_version", raw(_without(kb_doc(), "kb_version")), "file_keys"),
    ("missing entries", raw(_without(kb_doc(), "entries")), "file_keys"),
    ("coordinate key on top", raw(kb_doc(lat=0.0)), "file_keys"),
    ("other format", raw(kb_doc(format="moto-kb/2")), "format"),
    ("format not a string", raw(kb_doc(format=["moto-kb/1"])), "format"),
    ("kb_version without v", raw(kb_doc(kb_version="KB-1")), "kb_version"),
    ("kb_version zero", raw(kb_doc(kb_version="KB-v0")), "kb_version"),
    ("kb_version leading zero", raw(kb_doc(kb_version="KB-v01")), "kb_version"),
    ("kb_version newline", raw(kb_doc(kb_version="KB-v1\n")), "kb_version"),
    ("kb_version full-width digit", raw(kb_doc(kb_version="KB-v１")), "kb_version"),
    ("kb_version number", raw(kb_doc(kb_version=1)), "kb_version"),
    ("no entries", raw(kb_doc(entries=[])), "entries"),
    ("entries not a list", raw(kb_doc(entries={"a": entry()})), "entries"),
    ("61 entries", raw(kb_doc(*[entry("KB-AB-" + chr(65 + i // 26) + chr(65 + i % 26)) for i in range(61)])),
     "entries"),
    # an entry's keys
    ("entry not an object", raw(kb_doc(entries=["KB-DEMO-RAIN"])), "entry_keys"),
    ("extra entry key", _replace_entry(note=MARK), "entry_keys"),
    ("coordinate key in an entry", _replace_entry(lat=0.0, lon=0.0), "entry_keys"),
    *[(f"missing {key}", raw(kb_doc(_without(entry(), key))), "entry_keys") for key in sorted(S.ENTRY_KEYS)],
    # doc_id
    ("doc_id ascii digit", _replace_entry(doc_id="KB-DEMO-A1"), "doc_id"),
    ("doc_id only digits", _replace_entry(doc_id="KB-12"), "doc_id"),
    ("doc_id full-width digit", _replace_entry(doc_id="KB-DEMO-AB１"), "doc_id"),
    ("doc_id lower case", _replace_entry(doc_id="KB-demo"), "doc_id"),
    ("doc_id one letter part", _replace_entry(doc_id="KB-A"), "doc_id"),
    ("doc_id 13 letter part", _replace_entry(doc_id="KB-ABCDEFGHIJKLM"), "doc_id"),
    ("doc_id five parts", _replace_entry(doc_id="KB-AB-CD-EF-GH-IJ"), "doc_id"),
    ("doc_id no part", _replace_entry(doc_id="KB"), "doc_id"),
    ("doc_id other prefix", _replace_entry(doc_id="KX-DEMO"), "doc_id"),
    ("doc_id trailing newline", _replace_entry(doc_id="KB-DEMO\n"), "doc_id"),
    ("doc_id full-width letters", _replace_entry(doc_id="KB-ＤＥＭＯ"), "doc_id"),
    ("doc_id not a string", _replace_entry(doc_id=None), "doc_id"),
    ("repeated doc_id", raw(kb_doc(entry("KB-DEMO-SAME"), entry("KB-DEMO-SAME", title="示範另一筆"))),
     "duplicate_doc_id"),
    # title
    ("empty title", _replace_entry(title=""), "title"),
    ("61 character title", _replace_entry(title=MARK + "題" * (61 - len(MARK))), "title"),
    ("title with a newline", _replace_entry(title=MARK + "\n"), "title"),
    ("title with a tab", _replace_entry(title=MARK + "\t"), "title"),
    ("title with DEL", _replace_entry(title=MARK + "\x7f"), "title"),
    ("title with a C1 control", _replace_entry(title=MARK + "\x85"), "title"),
    ("title not a string", _replace_entry(title=["示範"]), "title"),
    # locator
    ("empty locator", _replace_entry(locator=""), "locator"),
    ("201 character locator", _replace_entry(locator=MARK + "位" * (201 - len(MARK))), "locator"),
    ("locator a number", _replace_entry(locator=3), "locator"),
    # source
    ("source not an object", _replace_entry(source="https://example.invalid/x"), "source_keys"),
    ("extra source key", _replace_entry(source=_source(note=MARK)), "source_keys"),
    ("coordinate key in a source", _replace_entry(source=_source(lat=0.0)), "source_keys"),
    *[(f"missing source {key}", _replace_entry(source=_without(_source(), key)), "source_keys")
      for key in sorted(S.SOURCE_KEYS)],
    ("empty publisher", _replace_entry(source=_source(publisher="")), "publisher"),
    ("publisher not a string", _replace_entry(source=_source(publisher=None)), "publisher"),
    ("http url", _replace_entry(source=_source(url="http://example.invalid/" + MARK)), "url"),
    ("no scheme", _replace_entry(source=_source(url="example.invalid/" + MARK)), "url"),
    ("upper-case scheme", _replace_entry(source=_source(url="HTTPS://example.invalid/" + MARK)), "url"),
    ("scheme only", _replace_entry(source=_source(url="https://")), "url"),
    ("leading space", _replace_entry(source=_source(url=" https://example.invalid/" + MARK)), "url"),
    ("url not a string", _replace_entry(source=_source(url=None)), "url"),
    ("date with slashes", _replace_entry(source=_source(retrieved="2026/12/01")), "retrieved"),
    ("date without padding", _replace_entry(source=_source(retrieved="2026-2-3")), "retrieved"),
    ("date not on the calendar", _replace_entry(source=_source(retrieved="2026-02-30")), "retrieved"),
    ("date with a time", _replace_entry(source=_source(retrieved="2026-12-01T08:00")), "retrieved"),
    ("date full-width digits", _replace_entry(source=_source(retrieved="２０２６-１２-０１")), "retrieved"),
    ("date compact", _replace_entry(source=_source(retrieved="20261201")), "retrieved"),
    ("date not a string", _replace_entry(source=_source(retrieved=20261201)), "retrieved"),
    # excerpt
    ("excerpt ascii digit", _replace_entry(excerpt=MARK + "降雨機率7成"), "excerpt"),
    ("excerpt full-width digit", _replace_entry(excerpt=MARK + "降雨機率７成"), "excerpt"),
    ("excerpt arabic-indic digit", _replace_entry(excerpt=MARK + "降雨機率٧"), "excerpt"),
    ("excerpt devanagari digit", _replace_entry(excerpt=MARK + "降雨機率७"), "excerpt"),
    ("empty excerpt", _replace_entry(excerpt=""), "excerpt"),
    ("121 character excerpt", _replace_entry(excerpt=MARK + "摘" * (121 - len(MARK))), "excerpt"),
    ("excerpt with a newline", _replace_entry(excerpt=MARK + "\n摘要"), "excerpt"),
    ("excerpt with NUL", _replace_entry(excerpt=MARK + "\x00"), "excerpt"),
    ("excerpt not a string", _replace_entry(excerpt={"text": MARK}), "excerpt"),
    # tags
    ("tags not a list", _replace_entry(tags="rule_3_FAIL"), "tags"),
    ("13 tags", _replace_entry(tags=[f"tag_{n}" for n in range(13)]), "tags"),
    ("repeated tag", _replace_entry(tags=["rule_3_FAIL", "rule_3_FAIL"]), "tags"),
    ("empty tag", _replace_entry(tags=[""]), "tags"),
    ("65 character tag", _replace_entry(tags=["t" * 65]), "tags"),
    ("tag with a hyphen", _replace_entry(tags=["rule-3"]), "tags"),
    ("tag with a space", _replace_entry(tags=["rule 3"]), "tags"),
    ("tag non-ascii letters", _replace_entry(tags=[MARK]), "tags"),
    ("tag full-width letters", _replace_entry(tags=["ｒｕｌｅ"]), "tags"),
    ("tag trailing newline", _replace_entry(tags=["rule_3_FAIL\n"]), "tags"),
    ("tag not a string", _replace_entry(tags=[3]), "tags"),
    # road_names
    ("road_names not a list", _replace_entry(road_names="示範公路甲"), "road_names"),
    ("9 road names", _replace_entry(road_names=[f"示範公路{n}" for n in "甲乙丙丁戊己庚辛壬"]), "road_names"),
    ("repeated road name", _replace_entry(road_names=["示範公路甲", "示範公路甲"]), "road_names"),
    ("empty road name", _replace_entry(road_names=[""]), "road_names"),
    ("road name not a string", _replace_entry(road_names=[None]), "road_names"),
    # at least one term
    ("no tag and no road name", _replace_entry(tags=[], road_names=[]), "no_terms"),
]


@pytest.mark.parametrize("data, rule", [(d, r) for _, d, r in REJECTED], ids=[c for c, _, _ in REJECTED])
def test_ac2_each_rule_rejects_the_whole_file_with_a_fixed_message(data, rule):
    with pytest.raises(KbError) as caught:
        load_kb(data)
    assert_fixed_error(caught.value, rule)


def test_ac2_the_rejection_cases_cover_every_rule():
    rules = {rule for _, _, rule in REJECTED}
    assert rules == set(S.KB_MESSAGES) - {"version", "citation"}  # those two: built objects only


def test_ac2_a_bad_last_entry_rejects_the_file_and_returns_nothing_in_part():
    good = [entry(f"KB-DEMO-{name}") for name in ("ONE", "TWO", "THREE")]
    doc = kb_doc(*good, entry("KB-DEMO-FOUR", excerpt="第4筆"))
    result = None
    with pytest.raises(KbError) as caught:
        result = load_kb(raw(doc))
    assert result is None
    assert caught.value.rule == "excerpt"


def test_ac2_the_first_rule_broken_in_file_order_is_reported():
    doc = kb_doc(entry("KB-DEMO-ONE", title=""), entry("KB-DEMO-TWO", excerpt="1"))
    with pytest.raises(KbError) as caught:
        load_kb(raw(doc))
    assert caught.value.rule == "title"


def test_ac2_kb_error_is_a_value_error():
    assert issubclass(KbError, ValueError)


# ================================================================ AC(3) search

def test_ac3_a_hit_needs_an_exactly_equal_string():
    kb = load_kb(raw(kb_doc(entry("KB-DEMO-RAIN", tags=["rule_3_FAIL"], road_names=["示範公路甲"]))))
    assert [x.doc_id for x in search(kb, {"rule_3_FAIL"})] == ["KB-DEMO-RAIN"]
    assert [x.doc_id for x in search(kb, {"示範公路甲"})] == ["KB-DEMO-RAIN"]
    for miss in ("rule_3_fail", "RULE_3_FAIL", "Rule_3_FAIL", "rule_3_FAI", "rule_3", "rule_3_FAILED",
                 " rule_3_FAIL", "rule_3_FAIL ", "rule_3_FAIL\n", "ｒｕｌｅ_３_ＦＡＩＬ", "rule_3_ＦAIL",
                 "示範公路", "公路甲", "示範公路甲一段", "示範公路 甲", "示範公路甲 ", "示範"):
        assert search(kb, {miss}) == (), miss


def test_ac3_no_unicode_normalisation():
    import unicodedata
    composed = "示範Café路"
    decomposed = unicodedata.normalize("NFD", composed)
    assert composed != decomposed
    kb = load_kb(raw(kb_doc(entry(tags=[], road_names=[composed]))))
    assert len(search(kb, {composed})) == 1
    assert search(kb, {decomposed}) == ()
    compat = "示範公路Ａ"
    kb2 = load_kb(raw(kb_doc(entry(tags=[], road_names=[compat]))))
    assert search(kb2, {unicodedata.normalize("NFKC", compat)}) == ()


def test_ac3_order_is_by_score_then_by_file_order():
    kb = load_kb(raw(four_entries()))
    # ALPHA 1+1, BETA 2+0, GAMMA 0+1, DELTA 2+1
    hits = search(kb, {"rule_1_PASS", "trip_round", "示範公路甲"})
    assert [x.doc_id for x in hits] == ["KB-DEMO-DELTA", "KB-DEMO-ALPHA", "KB-DEMO-BETA"]
    # equal scores keep file order
    tied = search(kb, {"rule_1_PASS"})
    assert [x.doc_id for x in tied] == ["KB-DEMO-ALPHA", "KB-DEMO-BETA", "KB-DEMO-DELTA"]
    tied_roads = search(kb, {"示範公路甲"})
    assert [x.doc_id for x in tied_roads] == ["KB-DEMO-ALPHA", "KB-DEMO-GAMMA", "KB-DEMO-DELTA"]


def test_ac3_a_later_entry_with_a_higher_score_comes_first():
    kb = load_kb(raw(kb_doc(entry("KB-DEMO-FIRST", tags=["trip_round"], road_names=[]),
                            entry("KB-DEMO-LAST", tags=["trip_round", "rule_2_FAIL"], road_names=[]))))
    assert [x.doc_id for x in search(kb, {"trip_round", "rule_2_FAIL"})] == ["KB-DEMO-LAST", "KB-DEMO-FIRST"]


def test_ac3_tags_and_road_names_both_count():
    kb = load_kb(raw(kb_doc(entry("KB-DEMO-TAG", tags=["trip_round", "rule_4_PASS"], road_names=["示範公路乙"]),
                            entry("KB-DEMO-MIX", tags=["trip_round"], road_names=["示範公路甲"]))))
    terms = {"trip_round", "示範公路甲"}
    assert [x.doc_id for x in search(kb, terms)] == ["KB-DEMO-MIX", "KB-DEMO-TAG"]


def test_ac3_a_string_in_both_tags_and_road_names_counts_twice():
    kb = load_kb(raw(kb_doc(entry("KB-DEMO-ONE", tags=["rule_1_PASS", "trip_round"], road_names=[]),
                            entry("KB-DEMO-TWO", tags=["Demo_Road"], road_names=["Demo_Road"]))))
    hits = search(kb, {"rule_1_PASS", "Demo_Road"})
    assert [x.doc_id for x in hits] == ["KB-DEMO-TWO", "KB-DEMO-ONE"]


def test_ac3_limit_bounds():
    kb = load_kb(raw(four_entries()))
    terms = {"rule_1_PASS", "status_FEASIBLE"}  # all four entries hit
    assert len(search(kb, terms)) == 3  # the default limit
    assert [len(search(kb, terms, limit=n)) for n in (1, 2, 3)] == [1, 2, 3]
    assert search(kb, terms, limit=1)[0].doc_id == "KB-DEMO-ALPHA"
    for bad in (0, 4, -1, 60):
        with pytest.raises(ValueError):
            search(kb, terms, limit=bad)
    for bad in (True, 2.0, "2", None):
        with pytest.raises(TypeError):
            search(kb, terms, limit=bad)
    with pytest.raises(TypeError):
        search(kb, terms, 2)  # keyword only


def test_ac3_fewer_hits_than_the_limit():
    kb = load_kb(raw(four_entries()))
    assert [x.doc_id for x in search(kb, {"status_FEASIBLE"}, limit=3)] == ["KB-DEMO-GAMMA"]


def test_ac3_no_hit_gives_an_empty_tuple():
    kb = load_kb(raw(four_entries()))
    for terms in (set(), frozenset(), {"rule_5_FAIL"}, {"示範公路丙", "trip_one_way"}):
        result = search(kb, terms)
        assert result == () and type(result) is tuple


def test_ac3_the_result_carries_the_excerpt_and_the_spec_001_citation():
    kb = load_kb(raw(four_entries()))
    hits = search(kb, {"status_FEASIBLE", "trip_round"})
    assert all(type(x) is KbExcerpt for x in hits)
    first = hits[0]
    entry_by_id = {e.doc_id: e for e in kb.entries}
    for x in hits:
        e = entry_by_id[x.doc_id]
        assert x.excerpt == e.excerpt
        assert dict(x.citation) == {"doc_id": e.doc_id, "title": e.title, "locator": e.locator}
        assert list(x.citation) == ["doc_id", "title", "locator"]
        jsonschema.Draft202012Validator(plan_schema.CITATION).validate(dict(x.citation))
    gamma = [x for x in hits if x.doc_id == "KB-DEMO-GAMMA"][0]
    assert gamma.citation["locator"] is None
    with pytest.raises(TypeError):
        first.citation["title"] = "x"  # read-only
    with pytest.raises(AttributeError):
        first.excerpt = "x"  # frozen


def test_ac3_search_does_not_change_the_kb_or_the_terms():
    kb = load_kb(raw(four_entries()))
    before = copy.deepcopy([(e.doc_id, e.tags, e.road_names) for e in kb.entries])
    terms = {"rule_1_PASS", "示範公路甲"}
    search(kb, terms)
    assert [(e.doc_id, e.tags, e.road_names) for e in kb.entries] == before
    assert terms == {"rule_1_PASS", "示範公路甲"}


def test_ac3_deterministic_in_the_process():
    kb = load_kb(raw(four_entries()))
    words = ["rule_1_PASS", "trip_round", "示範公路甲", "status_FEASIBLE", "示範公路乙"]
    first = search(kb, set(words))
    for order in (words, list(reversed(words)), sorted(words)):
        assert search(kb, set(order)) == first
        assert search(kb, frozenset(order)) == first
    assert [search(kb, set(words)) for _ in range(5)] == [first] * 5


def test_ac3_deterministic_across_hash_seeds():
    """Set iteration order depends on PYTHONHASHSEED; the result must not."""
    doc = four_entries()
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "from moto_copilot.kb.store import load_kb, search\n"
            "kb = load_kb(sys.stdin.buffer.read())\n"
            "hits = search(kb, {'rule_1_PASS', 'trip_round', '示範公路甲', 'status_FEASIBLE'}, limit=3)\n"
            "print(json.dumps([[h.doc_id, dict(h.citation)] for h in hits], ensure_ascii=True))\n")
    outputs = set()
    for seed in ("0", "1", "12345", "random"):
        env = {**os.environ, "PYTHONHASHSEED": seed}
        done = subprocess.run([sys.executable, "-c", code], input=raw(doc), capture_output=True,
                              check=True, cwd=str(SRC_DIR), env=env)
        outputs.add(done.stdout)
    assert len(outputs) == 1
    assert [h[0] for h in json.loads(outputs.pop())] == ["KB-DEMO-DELTA", "KB-DEMO-ALPHA", "KB-DEMO-BETA"]


def test_ac3_argument_types():
    kb = load_kb(raw(four_entries()))
    for terms in (["rule_1_PASS"], ("rule_1_PASS",), "rule_1_PASS", {"rule_1_PASS": 1}, None):
        with pytest.raises(TypeError):
            search(kb, terms)
    for terms in ({"rule_1_PASS", 1}, {None}, {b"rule_1_PASS"}):
        with pytest.raises(TypeError):
            search(kb, terms)

    class Sub(str):
        pass

    with pytest.raises(TypeError):
        search(kb, {Sub("rule_1_PASS")})
    with pytest.raises(TypeError):
        search(four_entries(), {"rule_1_PASS"})


# ================================================================ built objects

def test_a_kb_excerpt_made_by_hand_follows_the_same_rules():
    citation = {"doc_id": "KB-DEMO-HAND", "title": "示範標題", "locator": None}
    ok = KbExcerpt("KB-DEMO-HAND", "示範摘要", citation)
    assert dict(ok.citation) == citation and type(ok.citation) is MappingProxyType
    citation["title"] = "changed"
    assert ok.citation["title"] == "示範標題"  # copied, not shared
    assert hash(ok) == hash(KbExcerpt("KB-DEMO-HAND", "示範摘要", dict(ok.citation)))
    cases = [
        ("doc_id", ("KB-DEMO-H1", "示範摘要", {"doc_id": "KB-DEMO-H1", "title": "示範", "locator": None})),
        ("excerpt", ("KB-DEMO-HAND", "示範摘要3", {**ok.citation})),
        ("excerpt", ("KB-DEMO-HAND", "", {**ok.citation})),
        ("citation", ("KB-DEMO-HAND", "示範摘要", {"doc_id": "KB-DEMO-OTHER", "title": "示範", "locator": None})),
        ("citation", ("KB-DEMO-HAND", "示範摘要", {"doc_id": "KB-DEMO-HAND", "title": "示範"})),
        ("citation", ("KB-DEMO-HAND", "示範摘要", {**ok.citation, "url": "https://example.invalid/"})),
        ("citation", ("KB-DEMO-HAND", "示範摘要", [("doc_id", "KB-DEMO-HAND")])),
        ("title", ("KB-DEMO-HAND", "示範摘要", {**ok.citation, "title": ""})),
        ("locator", ("KB-DEMO-HAND", "示範摘要", {**ok.citation, "locator": ""})),
    ]
    for rule, args in cases:
        with pytest.raises(KbError) as caught:
            KbExcerpt(*args)
        assert caught.value.rule == rule, args


def test_a_knowledge_base_made_by_hand_is_checked():
    kb = load_kb(raw(four_entries()))
    again = KnowledgeBase(kb.version, kb.kb_version, list(kb.entries))
    assert again == kb and type(again.entries) is tuple
    cases = [
        ("version", ("X" * 64, "KB-v1", kb.entries)),
        ("version", (kb.version.upper(), "KB-v1", kb.entries)),
        ("kb_version", (kb.version, "KB-1", kb.entries)),
        ("entries", (kb.version, "KB-v1", ())),
        ("entries", (kb.version, "KB-v1", kb.entries * 16)),
        ("entries", (kb.version, "KB-v1", ({"doc_id": "KB-DEMO"},))),
        ("entries", (kb.version, "KB-v1", "entries")),
        ("duplicate_doc_id", (kb.version, "KB-v1", kb.entries[:1] * 2)),
    ]
    for rule, args in cases:
        with pytest.raises(KbError) as caught:
            KnowledgeBase(*args)
        assert caught.value.rule == rule, rule


def test_a_kb_entry_needs_a_kb_source():
    e = load_kb(raw(kb_doc())).entries[0]
    with pytest.raises(KbError) as caught:
        KbEntry(e.doc_id, e.title, e.locator, {"publisher": "示範", "url": "https://example.invalid/",
                                                "retrieved": "2026-12-01"}, e.excerpt, e.tags, e.road_names)
    assert caught.value.rule == "source_keys"


# ================================================================ AC(6) messages and repr

def test_ac6_messages_are_fixed_and_carry_no_value():
    for rule, message in S.KB_MESSAGES.items():
        assert KbError(rule).args == (message,)
        assert "{" not in message and "%" not in message
    for _, data, rule in REJECTED:
        with pytest.raises(KbError) as caught:
            load_kb(data)
        assert_fixed_error(caught.value, rule)


def test_ac6_values_in_rejected_entries_do_not_appear_in_the_message():
    secrets = {
        "title": "示範秘密標題\n",
        "excerpt": "示範秘密摘要9",
        "locator": "",
        "doc_id": "KB-SECRETVALUEX1",
    }
    for key, value in secrets.items():
        with pytest.raises(KbError) as caught:
            load_kb(_replace_entry(**{key: value}))
        assert_fixed_error(caught.value, key, value.strip() or "SECRET-UNUSED")
    with pytest.raises(KbError) as caught:
        load_kb(_replace_entry(source=_source(url="http://example.invalid/secret-path-xyz")))
    assert_fixed_error(caught.value, "url", "secret-path-xyz", "example.invalid")


def test_ac6_repr_shows_counts_only():
    kb = load_kb(raw(four_entries()))
    assert repr(kb) == "KnowledgeBase(entries=4)" == str(kb)
    e = kb.entries[1]
    assert repr(e) == "KbEntry(tags=2, road_names=1)"
    assert repr(e.source) == "KbSource()"
    hit = search(kb, {"trip_round"})[0]
    assert repr(hit) == f"KbExcerpt(excerpt_chars={len(hit.excerpt)})"
    texts = repr(kb) + repr(list(kb.entries)) + repr(hit) + repr(e.source)
    for value in ("KB-DEMO", "示範", "example.invalid", "2026", "rule_1_PASS", kb.version, "KB-v1"):
        assert value not in texts, value


# ================================================================ AC(5) imports and no I/O

def _imports(path: Path) -> list[tuple[int, str]]:
    """(level, absolute-or-relative module name) of every import statement in the file."""
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found += [(0, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found.append((node.level, node.module or ""))
    return found


def test_ac5_store_imports_only_the_standard_library_by_ast():
    found = _imports(KB_DIR / "store.py")
    assert found
    for level, name in found:
        assert level == 0, name
        assert name.split(".")[0] in sys.stdlib_module_names, name
        assert name.split(".")[0] not in ("logging", "http", "urllib", "socket", "ssl", "os", "io",
                                          "pathlib", "subprocess", "shutil", "tempfile"), name


def test_ac5_the_package_init_has_only_a_docstring_and_an_empty_all():
    tree = ast.parse((KB_DIR / "__init__.py").read_text(encoding="utf-8"))
    assert len(tree.body) == 2
    assert isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant)
    assign = tree.body[1]
    assert isinstance(assign, ast.Assign) and [t.id for t in assign.targets] == ["__all__"]
    assert isinstance(assign.value, ast.List) and assign.value.elts == []


@pytest.mark.parametrize("name", ["__init__.py", "store.py", "vocabulary.py"])
def test_ac5_no_file_environment_network_or_log_use_by_ast(name):
    tree = ast.parse((KB_DIR / name).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("open", "print", "exec", "eval", "compile", "__import__",
                                        "input", "breakpoint"), (name, node.func.id)
        if isinstance(node, ast.Attribute):
            assert node.attr not in ("environ", "getenv", "putenv", "read_bytes", "read_text",
                                     "write_bytes", "write_text", "urlopen", "getLogger"), (name, node.attr)


def _fresh_import(statement: str) -> tuple[list[str], list[str]]:
    """One fresh `python -I` child: (every module in `sys.modules` after the statement, the modules
    the statement itself loaded). The package is not installed, so the child puts `src` on
    `sys.path` itself; `-I` leaves neither the script directory nor the current directory on it."""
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


def _fresh_modules(statement: str) -> list[str]:
    return _fresh_import(statement)[0]


FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib.request",
             "socket", "ssl", "logging", "moto_copilot.planner.llm", "experiments")


def _loaded(modules: list[str], name: str) -> bool:
    return any(m == name or m.startswith(name + ".") for m in modules)


def test_ac5_python_isolated_store_closure_is_the_standard_library():
    modules, new = _fresh_import("import moto_copilot.kb.store")
    assert "moto_copilot.kb.store" in new
    ours = [m for m in modules if m.split(".")[0] == "moto_copilot"]
    assert sorted(ours) == ["moto_copilot", "moto_copilot.kb", "moto_copilot.kb.store"]
    others = [m for m in new if m.split(".")[0] not in sys.stdlib_module_names
              and m.split(".")[0] != "moto_copilot"]
    assert others == [], others
    for name in FORBIDDEN:
        assert not _loaded(modules, name), name


def test_ac5_python_isolated_the_package_loads_no_submodule():
    modules = _fresh_modules("import moto_copilot.kb")
    assert "moto_copilot.kb" in modules
    assert "moto_copilot.kb.store" not in modules and "moto_copilot.kb.vocabulary" not in modules


def test_ac5_no_planner_module_imports_kb_vocabulary():
    """DD-KB-1: `planner` may import `kb.store` only, never `kb.vocabulary` (no cycle)."""
    planner = SRC_DIR / "moto_copilot" / "planner"
    paths = sorted(planner.rglob("*.py"))
    assert paths
    for path in paths:
        package = list(path.relative_to(SRC_DIR).with_suffix("").parts)[:-1]  # the module's package
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            targets = []
            if isinstance(node, ast.Import):
                targets = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = package[:len(package) - node.level + 1] if node.level else []
                module = ".".join(base + ([node.module] if node.module else []))
                targets = [module] + [f"{module}.{alias.name}" for alias in node.names]
            for target in targets:
                assert not (target == "moto_copilot.kb.vocabulary"
                            or target.startswith("moto_copilot.kb.vocabulary.")), (path.name, target)


# ================================================================ line endings

def _git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, cwd=str(ROOT))


@pytest.mark.parametrize("path", ["src/moto_copilot/kb/__init__.py", "src/moto_copilot/kb/store.py",
                                  "src/moto_copilot/kb/vocabulary.py", "tests/test_kb_store.py",
                                  "tests/test_kb_vocabulary.py"])
def test_lf_line_endings(path):
    """The committed bytes are LF. A tracked file's index entry is `i/lf` and its blob has no CR; a
    file not tracked yet must be LF in the working tree; the working tree may only add CRLF."""
    working = (ROOT / path).read_bytes()
    assert b"\r" not in working.replace(b"\r\n", b"\n")
    tracked = _git("ls-files", "--error-unmatch", "--", path)
    if tracked.returncode != 0:
        assert b"\r" not in working
        return
    eol = _git("ls-files", "--eol", "--", path)
    assert eol.returncode == 0 and eol.stdout.split()[0] == b"i/lf", eol.stdout
    blob = _git("show", f":{path}")
    assert blob.returncode == 0 and blob.stdout and b"\r" not in blob.stdout
