"""KB-1 (Issue #77): the product vocabulary file and its reading (SPEC-KB v1, DD-KB-1, DD-KB-4).

Every place, road, code and URL here is invented for the tests: names that start with 「示範」,
`LM-DEMO-...`/`RD-DEMO-...` codes and `https://example.invalid/...` URLs. No coordinate.
"""
from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.kb import vocabulary as V
from moto_copilot.kb.vocabulary import LoadedVocabulary, VocabularyError, VocabularySource, load_vocabulary
from moto_copilot.plan import texts
from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
KB_DIR = SRC_DIR / "moto_copilot" / "kb"

MARK = "示範標記"


def landmark(ref_id="LM-DEMO-A", name="示範湖", aliases=()) -> dict:
    return {"ref_id": ref_id, "kind": "landmark", "name": name, "aliases": list(aliases), "entries": []}


def road(ref_id="RD-DEMO-1", name="示範公路甲", entries=None, aliases=("示範甲線",)) -> dict:
    if entries is None:
        entries = [[f"{ref_id}-A", "示範湖"], [f"{ref_id}-B", "示範山"]]
    return {"ref_id": ref_id, "kind": "road", "name": name, "aliases": list(aliases), "entries": entries}


def source(**changes) -> dict:
    value = {"name": "示範公路資料", "url": "https://example.invalid/roads", "retrieved": "2026-12-01"}
    value.update(changes)
    return value


def vocab_doc(options=None, **changes) -> dict:
    value = {"format": "moto-vocabulary/1", "vocabulary_version": "VOCAB-v1", "sources": [source()],
             "options": options if options is not None
             else [landmark(), landmark("LM-DEMO-B", "示範山", ("示範高山",)), road()]}
    value.update(changes)
    return value


def raw(doc) -> bytes:
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def _without(mapping: dict, key: str) -> dict:
    value = dict(mapping)
    del value[key]
    return value


def assert_fixed_error(err: VocabularyError, rule: str) -> None:
    assert err.rule == rule
    assert str(err) == V.VOCABULARY_MESSAGES[rule]
    assert MARK not in str(err) and MARK not in repr(err)
    assert err.__cause__ is None and err.__context__ is None


# ================================================================ AC(4) a valid file

def test_ac4_a_valid_synthetic_vocabulary_reads_into_a_place_vocabulary():
    data = raw(vocab_doc())
    loaded = load_vocabulary(data)
    assert type(loaded) is LoadedVocabulary
    assert loaded.version == hashlib.sha256(data).hexdigest()
    assert loaded.vocabulary_version == "VOCAB-v1"
    assert type(loaded.vocabulary) is PlaceVocabulary
    expected = PlaceVocabulary((
        PlaceOption("LM-DEMO-A", "landmark", "示範湖"),
        PlaceOption("LM-DEMO-B", "landmark", "示範山", ("示範高山",)),
        PlaceOption("RD-DEMO-1", "road", "示範公路甲", ("示範甲線",),
                    (("RD-DEMO-1-A", "示範湖"), ("RD-DEMO-1-B", "示範山"))),
    ))
    assert loaded.vocabulary == expected
    assert loaded.vocabulary.all_ref_ids() == {"LM-DEMO-A", "LM-DEMO-B", "RD-DEMO-1", "RD-DEMO-1-A",
                                               "RD-DEMO-1-B"}
    assert loaded.vocabulary.get("RD-DEMO-1").entry_name("RD-DEMO-1-B") == "示範山"
    assert type(loaded.sources) is tuple and len(loaded.sources) == 1
    only = loaded.sources[0]
    assert type(only) is VocabularySource
    assert (only.name, only.url, only.retrieved) == ("示範公路資料", "https://example.invalid/roads", "2026-12-01")


def test_ac4_the_version_follows_the_bytes():
    doc = vocab_doc()
    a = json.dumps(doc, ensure_ascii=False).encode("utf-8")
    b = json.dumps(doc, ensure_ascii=False, indent=1).encode("utf-8")
    la, lb = load_vocabulary(a), load_vocabulary(b)
    assert la.vocabulary == lb.vocabulary
    assert la.version == hashlib.sha256(a).hexdigest() != lb.version == hashlib.sha256(b).hexdigest()


def test_ac4_the_option_keys_are_the_e2_vocabulary_keys():
    assert V.OPTION_KEYS == {"ref_id", "kind", "name", "aliases", "entries"}
    assert V.VOCABULARY_FILE_KEYS == {"format", "vocabulary_version", "sources", "options"}
    assert V.SOURCE_KEYS == {"name", "url", "retrieved"}


def test_ac4_sources_bounds_that_are_allowed():
    for count in (1, 10):
        sources = [source(name=f"示範出處{'甲乙丙丁戊己庚辛壬癸'[n]}") for n in range(count)]
        assert len(load_vocabulary(raw(vocab_doc(sources=sources))).sources) == count
    assert load_vocabulary(raw(vocab_doc(vocabulary_version="VOCAB-v23"))).vocabulary_version == "VOCAB-v23"


def test_ac4_an_empty_option_list_is_what_place_vocabulary_accepts():
    loaded = load_vocabulary(raw(vocab_doc(options=[])))
    assert loaded.vocabulary.options == ()


def test_ac4_load_vocabulary_takes_bytes_only():
    for value in (raw(vocab_doc()).decode("utf-8"), bytearray(raw(vocab_doc())), None):
        with pytest.raises(TypeError):
            load_vocabulary(value)


# ================================================================ AC(4) PD-VOC, CL-PLN-12, CL-PLN-13 (3)

PLACE_VOCABULARY_VIOLATIONS = [
    ("repeated option ref_id", [landmark(), landmark("LM-DEMO-A", "示範山")]),
    ("entry ref_id equals an option ref_id", [landmark(), road(entries=[["LM-DEMO-A", "示範湖"]])]),
    ("entry ref_id repeated across roads", [road(), road("RD-DEMO-2", "示範公路乙",
                                                         entries=[["RD-DEMO-1-A", "示範湖"]])]),
    ("reserved code as option ref_id (CL-PLN-12)", [landmark("turnaround", "示範湖")]),
    ("reserved code as entry ref_id (CL-PLN-12)", [road(entries=[["turnaround", "示範湖"]])]),
    ("repeated place name (CL-PLN-13)", [landmark(), landmark("LM-DEMO-B", "示範湖")]),
    ("road named like a landmark (CL-PLN-13)", [landmark("LM-DEMO-A", "示範公路甲"), road()]),
    ("repeated entry name in one road (CL-PLN-13)", [road(entries=[["RD-DEMO-1-A", "示範湖"],
                                                                   ["RD-DEMO-1-B", "示範湖"]])]),
    *[(f"place name equals the fixed option text {text}", [landmark(name=text)])
      for text in (texts.TX_OPT_TURNAROUND, texts.TX_OPT_NO_BREAK, texts.TX_OPT_OUTBOUND,
                   texts.TX_OPT_RETURN, texts.TX_OPT_ONE, texts.TX_OPT_ROUND)],
    ("entry name equals a fixed option text", [road(entries=[["RD-DEMO-1-A", texts.TX_OPT_TURNAROUND]])]),
    ("start_anchor kind in the vocabulary", [{**landmark(), "kind": "start_anchor"}]),
    ("unknown kind", [{**landmark(), "kind": "city"}]),
    ("road without entries", [road(entries=[])]),
    ("landmark with entries", [{**landmark(), "entries": [["LM-DEMO-A-X", "示範湖岸"]]}]),
    ("entry of three items", [road(entries=[["RD-DEMO-1-A", "示範湖", "x"]])]),
    ("entry not a list", [road(entries=["RD-DEMO-1-A"])]),
    ("empty name", [landmark(name="")]),
    ("empty alias", [landmark(aliases=[""])]),
    ("aliases a string", [{**landmark(), "aliases": "示範別名"}]),
    ("entries an object", [{**road(), "entries": {"RD-DEMO-1-A": "示範湖"}}]),
    ("ref_id with a control character", [landmark("LM-DEMO\n", "示範湖")]),
    ("ref_id longer than 64", [landmark("L" * 65, "示範湖")]),
    ("ref_id a number", [landmark(7, "示範湖")]),
    ("name a number", [landmark(name=7)]),
]


def _as_python(options):
    """The same options built as PlaceOption objects, as `PlaceVocabulary` would receive them."""
    return tuple(PlaceOption(o["ref_id"], o["kind"], o["name"], o["aliases"], o["entries"]) for o in options)


@pytest.mark.parametrize("options", [o for _, o in PLACE_VOCABULARY_VIOLATIONS],
                         ids=[c for c, _ in PLACE_VOCABULARY_VIOLATIONS])
def test_ac4_place_vocabulary_rejects_each_violation_and_the_file_is_refused(options):
    with pytest.raises((TypeError, ValueError)):
        PlaceVocabulary(_as_python(options))  # the rule is PlaceVocabulary's / PlaceOption's
    with pytest.raises(VocabularyError) as caught:
        load_vocabulary(raw(vocab_doc(options=options)))
    assert_fixed_error(caught.value, "place_vocabulary")


def test_ac4_the_loader_delegates_the_value_rules_to_place_vocabulary(monkeypatch):
    """The loader builds a PlaceVocabulary from PlaceOption objects and adds no rule of its own on
    their values: with PlaceVocabulary replaced by a recorder, a file whose options break
    CL-PLN-13 reaches it unchanged."""
    seen = []

    class Recorder:
        def __init__(self, options):
            seen.append(options)
            raise ValueError("recorded")

    monkeypatch.setattr(V, "PlaceVocabulary", Recorder)
    options = [landmark(), landmark("LM-DEMO-B", "示範湖")]
    with pytest.raises(VocabularyError):
        load_vocabulary(raw(vocab_doc(options=options)))
    assert seen == [_as_python(options)]


# ================================================================ AC(4) closed keys, coordinates, sources

COORDINATE_KEYS = ("lat", "lon", "lng", "latitude", "longitude", "coordinates", "coord", "geometry",
                   "location", "point", "x", "y")

REJECTED = [
    # strict JSON and UTF-8
    ("not utf-8", b'{"format": "moto-vocabulary/1", "options": [\xfe]}', "not_utf8"),
    ("bom", b"\xef\xbb\xbf" + raw(vocab_doc()), "not_json"),
    ("not json", b"[format]", "not_json"),
    ("nan", raw(vocab_doc()).replace(b'"VOCAB-v1"', b"NaN"), "not_json"),
    ("repeated top key", raw(vocab_doc()).replace(b'"format": ', b'"format": "x", "format": ', 1), "duplicate_key"),
    ("repeated option key", raw(vocab_doc()).replace(b'"kind": ', b'"kind": "road", "kind": ', 1), "duplicate_key"),
    ("repeated source key", raw(vocab_doc()).replace(b'"url": ', b'"url": "x", "url": ', 1), "duplicate_key"),
    # top
    ("top is a list", raw([vocab_doc()]), "file_keys"),
    ("extra top key", raw(vocab_doc(note=MARK)), "file_keys"),
    *[(f"missing {key}", raw(_without(vocab_doc(), key)), "file_keys") for key in sorted(V.VOCABULARY_FILE_KEYS)],
    *[(f"top coordinate key {key}", raw(vocab_doc(**{key: 0.0})), "file_keys") for key in COORDINATE_KEYS],
    ("anchors on top", raw(vocab_doc(anchors=[{"ref_id": "LM-DEMO-A", "lat": 0.0, "lon": 0.0}])), "file_keys"),
    ("other format", raw(vocab_doc(format="moto-vocabulary/2")), "format"),
    ("kb format", raw(vocab_doc(format="moto-kb/1")), "format"),
    ("format not a string", raw(vocab_doc(format=1)), "format"),
    ("version without v", raw(vocab_doc(vocabulary_version="VOCAB-1")), "vocabulary_version"),
    ("version zero", raw(vocab_doc(vocabulary_version="VOCAB-v0")), "vocabulary_version"),
    ("version e2 name", raw(vocab_doc(vocabulary_version="E2-VOCAB-v1")), "vocabulary_version"),
    ("version newline", raw(vocab_doc(vocabulary_version="VOCAB-v1\n")), "vocabulary_version"),
    ("version not a string", raw(vocab_doc(vocabulary_version=None)), "vocabulary_version"),
    # sources
    ("no source", raw(vocab_doc(sources=[])), "sources"),
    ("11 sources", raw(vocab_doc(sources=[source() for _ in range(11)])), "sources"),
    ("sources an object", raw(vocab_doc(sources=source())), "sources"),
    ("source not an object", raw(vocab_doc(sources=["https://example.invalid/"])), "source_keys"),
    ("extra source key", raw(vocab_doc(sources=[source(note=MARK)])), "source_keys"),
    *[(f"source coordinate key {key}", raw(vocab_doc(sources=[source(**{key: 0.0})])), "source_keys")
      for key in ("lat", "lon")],
    *[(f"missing source {key}", raw(vocab_doc(sources=[_without(source(), key)])), "source_keys")
      for key in sorted(V.SOURCE_KEYS)],
    ("empty source name", raw(vocab_doc(sources=[source(name="")])), "source_name"),
    ("source name a number", raw(vocab_doc(sources=[source(name=3)])), "source_name"),
    ("http source url", raw(vocab_doc(sources=[source(url="http://example.invalid/" + MARK)])), "url"),
    ("scheme only", raw(vocab_doc(sources=[source(url="https://")])), "url"),
    ("url not a string", raw(vocab_doc(sources=[source(url=None)])), "url"),
    ("date with slashes", raw(vocab_doc(sources=[source(retrieved="2026/12/01")])), "retrieved"),
    ("date not on the calendar", raw(vocab_doc(sources=[source(retrieved="2026-13-01")])), "retrieved"),
    ("date full-width", raw(vocab_doc(sources=[source(retrieved="２０２６-１２-０１")])), "retrieved"),
    # options
    ("options an object", raw(vocab_doc(options={"LM-DEMO-A": landmark()})), "options"),
    ("option not an object", raw(vocab_doc(options=["LM-DEMO-A"])), "option_keys"),
    ("extra option key", raw(vocab_doc(options=[{**landmark(), "note": MARK}])), "option_keys"),
    *[(f"option coordinate key {key}", raw(vocab_doc(options=[{**landmark(), key: 0.0}])), "option_keys")
      for key in COORDINATE_KEYS],
    ("option lat and lon", raw(vocab_doc(options=[{**landmark(), "lat": 0.0, "lon": 0.0}])), "option_keys"),
    ("road with lat and lon", raw(vocab_doc(options=[landmark(), {**road(), "lat": 0.0, "lon": 0.0}])),
     "option_keys"),
    *[(f"missing option {key}", raw(vocab_doc(options=[_without(landmark(), key)])), "option_keys")
      for key in sorted(V.OPTION_KEYS)],
]


@pytest.mark.parametrize("data, rule", [(d, r) for _, d, r in REJECTED], ids=[c for c, _, _ in REJECTED])
def test_ac4_each_rule_rejects_the_whole_file_with_a_fixed_message(data, rule):
    with pytest.raises(VocabularyError) as caught:
        load_vocabulary(data)
    assert_fixed_error(caught.value, rule)


def test_ac4_the_rejection_cases_cover_every_file_rule():
    rules = {rule for _, _, rule in REJECTED} | {"place_vocabulary"}
    assert rules == set(V.VOCABULARY_MESSAGES) - {"version", "vocabulary"}  # built objects only


def test_ac4_a_coordinate_inside_an_entry_pair_is_refused_too():
    options = [road(entries=[["RD-DEMO-1-A", "示範湖", 0.0, 0.0]])]
    with pytest.raises(VocabularyError) as caught:
        load_vocabulary(raw(vocab_doc(options=options)))
    assert caught.value.rule == "place_vocabulary"


def test_ac4_vocabulary_error_is_a_value_error():
    assert issubclass(VocabularyError, ValueError)


def test_a_loaded_vocabulary_made_by_hand_is_checked():
    loaded = load_vocabulary(raw(vocab_doc()))
    assert LoadedVocabulary(loaded.version, loaded.vocabulary_version, list(loaded.sources),
                            loaded.vocabulary) == loaded
    cases = [
        ("version", ("0" * 63, "VOCAB-v1", loaded.sources, loaded.vocabulary)),
        ("vocabulary_version", (loaded.version, "VOCAB-1", loaded.sources, loaded.vocabulary)),
        ("sources", (loaded.version, "VOCAB-v1", (), loaded.vocabulary)),
        ("sources", (loaded.version, "VOCAB-v1", loaded.sources * 11, loaded.vocabulary)),
        ("sources", (loaded.version, "VOCAB-v1", (source(),), loaded.vocabulary)),
        ("sources", (loaded.version, "VOCAB-v1", "sources", loaded.vocabulary)),
        ("vocabulary", (loaded.version, "VOCAB-v1", loaded.sources, loaded.vocabulary.options)),
    ]
    for rule, args in cases:
        with pytest.raises(VocabularyError) as caught:
            LoadedVocabulary(*args)
        assert caught.value.rule == rule, rule


# ================================================================ AC(6) messages and repr

def test_ac6_messages_are_fixed_and_carry_no_value():
    for rule, message in V.VOCABULARY_MESSAGES.items():
        assert VocabularyError(rule).args == (message,)
        assert "{" not in message and "%" not in message
    secret_options = [landmark("LM-SECRET-CODE", "示範秘密地名"), landmark("LM-SECRET-TWO", "示範秘密地名")]
    with pytest.raises(VocabularyError) as caught:
        load_vocabulary(raw(vocab_doc(options=secret_options)))
    for value in ("LM-SECRET", "示範秘密地名"):
        assert value not in str(caught.value) and value not in repr(caught.value)
    with pytest.raises(VocabularyError) as caught:
        load_vocabulary(raw(vocab_doc(sources=[source(url="http://example.invalid/secret-path-xyz")])))
    assert "secret-path-xyz" not in str(caught.value) and "example.invalid" not in str(caught.value)


def test_ac6_repr_shows_counts_only():
    loaded = load_vocabulary(raw(vocab_doc()))
    assert repr(loaded) == "LoadedVocabulary(sources=1, options=3)" == str(loaded)
    assert repr(loaded.sources[0]) == "VocabularySource()"
    text = repr(loaded) + repr(loaded.sources)
    for value in ("示範", "LM-DEMO", "example.invalid", "2026", "VOCAB-v1", loaded.version):
        assert value not in text, value


# ================================================================ AC(5) imports

def test_ac5_vocabulary_imports_only_the_standard_library_and_planner_profile_by_ast():
    found = []
    for node in ast.walk(ast.parse((KB_DIR / "vocabulary.py").read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found += [(0, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found.append((node.level, node.module or ""))
    ours = [(level, name) for level, name in found if level or name.split(".")[0] == "moto_copilot"]
    assert ours == [(2, "planner.profile")]  # moto_copilot.kb -> ..planner.profile
    for level, name in found:
        if not level:
            assert name.split(".")[0] in sys.stdlib_module_names, name
            assert name.split(".")[0] not in ("logging", "http", "urllib", "socket", "ssl", "os", "io",
                                              "pathlib", "subprocess"), name


def _fresh(code_lines: str) -> dict:
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n" + code_lines +
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                          check=True, cwd=str(SRC_DIR))
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    return report


FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib.request",
             "socket", "ssl", "logging", "moto_copilot.planner.llm", "experiments", "moto_copilot.kb.store")


def test_ac5_python_isolated_vocabulary_adds_only_itself_to_the_profile_closure():
    """In one child: the modules that `import moto_copilot.kb.vocabulary` loads after
    `moto_copilot.planner.profile` is loaded are the `kb` package, the module itself and standard
    library modules."""
    done = subprocess.run(
        [sys.executable, "-I", "-c",
         "import json, sys\n"
         f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
         "import moto_copilot.planner.profile\n"
         "profile_closure = set(sys.modules)\n"
         "import moto_copilot.kb.vocabulary\n"
         "print(json.dumps({'isolated': sys.flags.isolated,"
         " 'added': sorted(set(sys.modules) - profile_closure), 'all': sorted(sys.modules)}))\n"],
        capture_output=True, text=True, check=True, cwd=str(SRC_DIR))
    result = json.loads(done.stdout)
    assert result["isolated"] == 1
    non_stdlib = [m for m in result["added"] if m.split(".")[0] not in sys.stdlib_module_names]
    assert sorted(non_stdlib) == ["moto_copilot.kb", "moto_copilot.kb.vocabulary"]
    for name in FORBIDDEN:
        assert not any(m == name or m.startswith(name + ".") for m in result["all"]), name


def test_ac5_python_isolated_vocabulary_alone_is_within_the_profile_closure():
    profile_alone = set(_fresh("import moto_copilot.planner.profile\n")["modules"])
    vocabulary_alone = set(_fresh("import moto_copilot.kb.vocabulary\n")["modules"])
    extra = {m for m in vocabulary_alone - profile_alone if m.split(".")[0] not in sys.stdlib_module_names}
    assert extra == {"moto_copilot.kb", "moto_copilot.kb.vocabulary"}
    for name in FORBIDDEN:
        assert not any(m == name or m.startswith(name + ".") for m in vocabulary_alone), name
