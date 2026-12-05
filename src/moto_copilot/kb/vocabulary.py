"""The product vocabulary file (SPEC-KB v1: DD-KB-1, DD-KB-4; KB-1).

The file is strict JSON in UTF-8 with no repeated key (DD-KB-4):

    {"format": "moto-vocabulary/1", "vocabulary_version": "VOCAB-v<N>",
     "sources": [{"name", "url", "retrieved"}, ...], "options": [option, ...]}
    option = {"ref_id", "kind", "name", "aliases", "entries"}

Every key set is closed, so a coordinate key (`lat`, `lon` and the like) anywhere is refused: the
vocabulary holds codes, names, aliases and road entries only (the anchors' coordinates belong to
SPEC-CONF CONF-2). An option has the keys and values of the `options` of `E2-VOCAB-v1.json`; it is
built into a `planner.profile.PlaceOption`, and the options into a `PlaceVocabulary`, which checks
PD-VOC, CL-PLN-12 and CL-PLN-13 (3) itself: this module does not repeat those rules. `sources`
(1 to 10) are the hand-collected public sources of the vocabulary (`DESIGN.md` §7).

`load_vocabulary(raw)` reads the bytes the caller has read; any departure from the format rejects
the whole file with a `VocabularyError` whose message is fixed for the rule and carries no value of
the input. Its `version` is the SHA-256 of the input bytes.

This module imports only the standard library and `moto_copilot.planner.profile` (DD-KB-1). It
opens no file, makes no network request, reads no environment variable and writes no log. Errors
never chain the exception that caused them; `repr` shows counts only.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date
from types import MappingProxyType

from ..planner.profile import PlaceOption, PlaceVocabulary

__all__ = [
    "FORMAT",
    "OPTION_KEYS",
    "SOURCE_KEYS",
    "VOCABULARY_FILE_KEYS",
    "VOCABULARY_MESSAGES",
    "LoadedVocabulary",
    "VocabularyError",
    "VocabularySource",
    "load_vocabulary",
]

FORMAT = "moto-vocabulary/1"
"""The `format` value of a vocabulary file."""

VOCABULARY_FILE_KEYS = frozenset(("format", "vocabulary_version", "sources", "options"))
SOURCE_KEYS = frozenset(("name", "url", "retrieved"))
OPTION_KEYS = frozenset(("ref_id", "kind", "name", "aliases", "entries"))
"""The keys of an option: those of `E2-VOCAB-v1.json`'s options."""

SOURCES_MIN, SOURCES_MAX = 1, 10

_VOCABULARY_VERSION = re.compile(r"VOCAB-v[1-9][0-9]*")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_HTTPS = "https://"

VOCABULARY_MESSAGES = MappingProxyType({
    "not_utf8": "the vocabulary bytes are not UTF-8",
    "not_json": "the vocabulary bytes are not strict JSON",
    "duplicate_key": "the vocabulary has a repeated key",
    "file_keys": "the vocabulary must have exactly the keys format, vocabulary_version, sources "
                 "and options",
    "format": "the vocabulary format must be moto-vocabulary/1",
    "vocabulary_version": "vocabulary_version must be VOCAB-v followed by a positive integer",
    "version": "the vocabulary version must be 64 lowercase hex digits",
    "sources": "sources must be a list of 1 to 10 sources",
    "source_keys": "a source must have exactly the keys name, url and retrieved",
    "source_name": "a source name must be a non-empty string",
    "url": "a source url must start with https:// and name a location",
    "retrieved": "a source retrieved date must be a date written YYYY-MM-DD",
    "options": "options must be a list",
    "option_keys": "an option must have exactly the keys ref_id, kind, name, aliases and entries",
    "place_vocabulary": "the options do not form a valid PlaceVocabulary (PD-VOC, CL-PLN-12, "
                        "CL-PLN-13)",
    "vocabulary": "the vocabulary must be a PlaceVocabulary",
})
"""The fixed message of each rule (`VocabularyError.rule`). No message carries an input value."""


class VocabularyError(ValueError):
    """A vocabulary file that does not follow DD-KB-4. `rule` names the rule; the message is
    `VOCABULARY_MESSAGES[rule]` and never carries a value of the input."""

    def __init__(self, rule: str) -> None:
        super().__init__(VOCABULARY_MESSAGES[rule])
        self.rule = rule


def _is_calendar_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


@dataclass(frozen=True, slots=True, repr=False)
class VocabularySource:
    """A public source of the vocabulary: `name`, `url` (starts with `https://`) and the date it
    was `retrieved` (`YYYY-MM-DD`)."""

    name: str
    url: str
    retrieved: str

    def __post_init__(self) -> None:
        if type(self.name) is not str or not self.name:
            raise VocabularyError("source_name")
        if (type(self.url) is not str or not self.url.startswith(_HTTPS)
                or len(self.url) == len(_HTTPS)):
            raise VocabularyError("url")
        if type(self.retrieved) is not str or _DATE.fullmatch(self.retrieved) is None:
            raise VocabularyError("retrieved")
        if not _is_calendar_date(self.retrieved):
            raise VocabularyError("retrieved")

    def __repr__(self) -> str:
        return "VocabularySource()"


@dataclass(frozen=True, slots=True, repr=False)
class LoadedVocabulary:
    """A vocabulary read by `load_vocabulary`: `version` (SHA-256 of the file bytes),
    `vocabulary_version` (`VOCAB-v<N>`), `sources` (1 to 10) and the `PlaceVocabulary`. `repr`
    shows counts only."""

    version: str
    vocabulary_version: str
    sources: tuple[VocabularySource, ...]
    vocabulary: PlaceVocabulary

    def __post_init__(self) -> None:
        if type(self.version) is not str or _SHA256.fullmatch(self.version) is None:
            raise VocabularyError("version")
        if (type(self.vocabulary_version) is not str
                or _VOCABULARY_VERSION.fullmatch(self.vocabulary_version) is None):
            raise VocabularyError("vocabulary_version")
        if type(self.sources) not in (list, tuple):
            raise VocabularyError("sources")
        sources = tuple(self.sources)
        if (not SOURCES_MIN <= len(sources) <= SOURCES_MAX
                or any(type(source) is not VocabularySource for source in sources)):
            raise VocabularyError("sources")
        if type(self.vocabulary) is not PlaceVocabulary:
            raise VocabularyError("vocabulary")
        object.__setattr__(self, "sources", sources)

    def __repr__(self) -> str:
        return (f"LoadedVocabulary(sources={len(self.sources)}, "
                f"options={len(self.vocabulary.options)})")


class _RepeatedKey(Exception):
    pass


class _Constant(Exception):
    pass


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise _RepeatedKey
        out[key] = value
    return out


def _reject_constant(_text: str):
    raise _Constant  # NaN, Infinity, -Infinity


def _strict_json(raw: bytes):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is None:
        raise VocabularyError("not_utf8")
    rule = None
    try:
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except _RepeatedKey:
        rule = "duplicate_key"
    except (_Constant, json.JSONDecodeError, RecursionError, ValueError):
        rule = "not_json"
    raise VocabularyError(rule)


def _source(item) -> VocabularySource:
    if type(item) is not dict or set(item) != SOURCE_KEYS:
        raise VocabularyError("source_keys")
    return VocabularySource(name=item["name"], url=item["url"], retrieved=item["retrieved"])


def _vocabulary(items) -> PlaceVocabulary:
    """The options as a PlaceVocabulary. The key sets are checked here; every value rule (types,
    kinds, codes, the reserved code, distinct names, fixed option texts) is PlaceOption's and
    PlaceVocabulary's, whose rejection becomes `place_vocabulary`."""
    for item in items:
        if type(item) is not dict or set(item) != OPTION_KEYS:
            raise VocabularyError("option_keys")
    try:
        vocabulary = PlaceVocabulary(tuple(
            PlaceOption(ref_id=item["ref_id"], kind=item["kind"], name=item["name"],
                        aliases=item["aliases"], entries=item["entries"])
            for item in items))
    except (TypeError, ValueError):
        vocabulary = None
    if vocabulary is None:
        raise VocabularyError("place_vocabulary")
    return vocabulary


def load_vocabulary(raw: bytes) -> LoadedVocabulary:
    """Read a vocabulary file (DD-KB-4) from the bytes the caller has read. Any departure from the
    format raises `VocabularyError` for the whole file; nothing is returned in part. `version` is
    the SHA-256 of `raw`."""
    if type(raw) is not bytes:
        raise TypeError("load_vocabulary takes the file content as bytes")
    data = _strict_json(raw)
    if type(data) is not dict or set(data) != VOCABULARY_FILE_KEYS:
        raise VocabularyError("file_keys")
    if type(data["format"]) is not str or data["format"] != FORMAT:
        raise VocabularyError("format")
    version_text = data["vocabulary_version"]
    if type(version_text) is not str or _VOCABULARY_VERSION.fullmatch(version_text) is None:
        raise VocabularyError("vocabulary_version")
    sources = data["sources"]
    if type(sources) is not list or not SOURCES_MIN <= len(sources) <= SOURCES_MAX:
        raise VocabularyError("sources")
    loaded_sources = tuple(_source(item) for item in sources)
    options = data["options"]
    if type(options) is not list:
        raise VocabularyError("options")
    return LoadedVocabulary(version=hashlib.sha256(raw).hexdigest(),
                            vocabulary_version=version_text, sources=loaded_sources,
                            vocabulary=_vocabulary(options))
