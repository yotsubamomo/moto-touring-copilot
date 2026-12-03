"""The knowledge base file and its keyword search (SPEC-KB v1: DD-KB-1, DD-KB-2, DD-KB-3; KB-1).

The file is strict JSON in UTF-8 with no repeated key (DD-KB-2):

    {"format": "moto-kb/1", "kb_version": "KB-v<N>", "entries": [entry, ...]}
    entry = {"doc_id", "title", "locator", "source", "excerpt", "tags", "road_names"}
    source = {"publisher", "url", "retrieved"}

Every key set is closed. `load_kb(raw)` reads the bytes the caller has read; any departure from
the format rejects the whole file with a `KbError` whose message is fixed for the rule and carries
no value of the input (no partial result). The knowledge base's `version` is the SHA-256 of the
input bytes.

`search(kb, terms, limit=3)` is a keyword search and nothing more (AB-9; DD-KB-3): an entry's
score is the number of strings in its `tags` and `road_names` that are exactly equal to one of
`terms` (no tokenising, normalising or fuzzy matching); entries with score 0 are not returned; the
order is by score, high to low, and file order among equal scores; at most `limit` (1 to 3)
results. The same input gives the same result.

An entry is a summary of a public source, not a fact this project has verified (DD-KB-9). An
`excerpt` has no digit (Unicode category `Nd`, full-width digits included) and a `doc_id` has no
digit at all, so neither can be taken by rule 5 as a number.

This module imports only the standard library. It opens no file, makes no network request, reads
no environment variable and writes no log (DD-KB-1). Errors never chain the exception that caused
them and never show an input value; `repr` shows counts only.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from types import MappingProxyType

__all__ = [
    "CITATION_KEYS",
    "ENTRY_KEYS",
    "FORMAT",
    "KB_FILE_KEYS",
    "KB_MESSAGES",
    "SOURCE_KEYS",
    "KbEntry",
    "KbError",
    "KbExcerpt",
    "KbSource",
    "KnowledgeBase",
    "load_kb",
    "search",
]

FORMAT = "moto-kb/1"
"""The `format` value of a knowledge base file."""

KB_FILE_KEYS = frozenset(("format", "kb_version", "entries"))
ENTRY_KEYS = frozenset(("doc_id", "title", "locator", "source", "excerpt", "tags", "road_names"))
SOURCE_KEYS = frozenset(("publisher", "url", "retrieved"))
CITATION_KEYS = ("doc_id", "title", "locator")
"""The keys of a Citation (SPEC-001 4.10), in this order."""

ENTRIES_MIN, ENTRIES_MAX = 1, 60
TITLE_MAX = 60
LOCATOR_MAX = 200
EXCERPT_MAX = 120
TAGS_MAX = 12
ROAD_NAMES_MAX = 8
LIMIT_MIN, LIMIT_MAX = 1, 3

_DOC_ID = re.compile(r"KB(-[A-Z]{2,12}){1,4}")
_TAG = re.compile(r"[A-Za-z0-9_]{1,64}")
_KB_VERSION = re.compile(r"KB-v[1-9][0-9]*")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_HTTPS = "https://"

KB_MESSAGES = MappingProxyType({
    "not_utf8": "the knowledge base bytes are not UTF-8",
    "not_json": "the knowledge base bytes are not strict JSON",
    "duplicate_key": "the knowledge base has a repeated key",
    "file_keys": "the knowledge base must have exactly the keys format, kb_version and entries",
    "format": "the knowledge base format must be moto-kb/1",
    "kb_version": "kb_version must be KB-v followed by a positive integer",
    "version": "the knowledge base version must be 64 lowercase hex digits",
    "entries": "entries must be a list of 1 to 60 entries",
    "entry_keys": "an entry must have exactly the keys of the format",
    "doc_id": "an entry doc_id must match the doc_id pattern (no digit)",
    "duplicate_doc_id": "the doc_id values must be unique",
    "title": "an entry title must be 1 to 60 characters without control characters",
    "locator": "an entry locator must be null or 1 to 200 characters",
    "source_keys": "an entry source must have exactly the keys publisher, url and retrieved",
    "publisher": "a source publisher must be a non-empty string",
    "url": "a source url must start with https:// and name a location",
    "retrieved": "a source retrieved date must be a date written YYYY-MM-DD",
    "excerpt": "an entry excerpt must be 1 to 120 characters without control characters or digits",
    "tags": "an entry tags must be 0 to 12 distinct tags of 1 to 64 ASCII letters, digits or _",
    "road_names": "an entry road_names must be 0 to 8 distinct non-empty strings",
    "no_terms": "an entry must have at least one tag or road name",
    "citation": "a citation must have exactly doc_id, title and locator of its excerpt",
})
"""The fixed message of each rule (`KbError.rule`). No message carries an input value."""


class KbError(ValueError):
    """A knowledge base, entry or excerpt that does not follow DD-KB-2. `rule` names the rule; the
    message is `KB_MESSAGES[rule]` and never carries a value of the input."""

    def __init__(self, rule: str) -> None:
        super().__init__(KB_MESSAGES[rule])
        self.rule = rule


# ================================================================ field checks

def _has_control(text: str) -> bool:
    return any(unicodedata.category(ch) == "Cc" for ch in text)


def _has_digit(text: str) -> bool:
    return any(unicodedata.category(ch) == "Nd" for ch in text)


def _check_doc_id(value) -> str:
    if type(value) is not str or _DOC_ID.fullmatch(value) is None:
        raise KbError("doc_id")
    return value


def _check_title(value) -> str:
    if type(value) is not str or not 1 <= len(value) <= TITLE_MAX or _has_control(value):
        raise KbError("title")
    return value


def _check_locator(value):
    if value is None:
        return None
    if type(value) is not str or not 1 <= len(value) <= LOCATOR_MAX:
        raise KbError("locator")
    return value


def _check_excerpt(value) -> str:
    if (type(value) is not str or not 1 <= len(value) <= EXCERPT_MAX or _has_control(value)
            or _has_digit(value)):
        raise KbError("excerpt")
    return value


def _check_date(value) -> str:
    if type(value) is not str or _DATE.fullmatch(value) is None:
        raise KbError("retrieved")
    if not _is_calendar_date(value):
        raise KbError("retrieved")
    return value


def _is_calendar_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _string_list(value, *, max_items: int, rule: str, item_ok) -> tuple[str, ...]:
    if type(value) not in (list, tuple) or len(value) > max_items:
        raise KbError(rule)
    items = tuple(value)
    for item in items:
        if type(item) is not str or not item_ok(item):
            raise KbError(rule)
    if len(set(items)) != len(items):
        raise KbError(rule)
    return items


# ================================================================ objects

@dataclass(frozen=True, slots=True, repr=False)
class KbSource:
    """The public source of an entry: `publisher`, `url` (starts with `https://`) and the date it
    was `retrieved` (`YYYY-MM-DD`)."""

    publisher: str
    url: str
    retrieved: str

    def __post_init__(self) -> None:
        if type(self.publisher) is not str or not self.publisher:
            raise KbError("publisher")
        if (type(self.url) is not str or not self.url.startswith(_HTTPS)
                or len(self.url) == len(_HTTPS)):
            raise KbError("url")
        _check_date(self.retrieved)

    def __repr__(self) -> str:
        return "KbSource()"


@dataclass(frozen=True, slots=True, repr=False)
class KbEntry:
    """One entry of the knowledge base (DD-KB-2). `tags` and `road_names` become tuples and are
    not both empty."""

    doc_id: str
    title: str
    locator: str | None
    source: KbSource
    excerpt: str
    tags: tuple[str, ...]
    road_names: tuple[str, ...]

    def __post_init__(self) -> None:
        _check_doc_id(self.doc_id)
        _check_title(self.title)
        _check_locator(self.locator)
        if type(self.source) is not KbSource:
            raise KbError("source_keys")
        _check_excerpt(self.excerpt)
        tags = _string_list(self.tags, max_items=TAGS_MAX, rule="tags",
                            item_ok=lambda t: _TAG.fullmatch(t) is not None)
        roads = _string_list(self.road_names, max_items=ROAD_NAMES_MAX, rule="road_names",
                             item_ok=lambda r: r != "")
        if not tags and not roads:
            raise KbError("no_terms")
        object.__setattr__(self, "tags", tags)
        object.__setattr__(self, "road_names", roads)

    def __repr__(self) -> str:
        return f"KbEntry(tags={len(self.tags)}, road_names={len(self.road_names)})"


@dataclass(frozen=True, slots=True, repr=False)
class KnowledgeBase:
    """A knowledge base read by `load_kb`: `version` (SHA-256 of the file bytes), `kb_version`
    (`KB-v<N>`) and `entries` in file order (1 to 60, `doc_id` unique). `repr` shows the count
    only."""

    version: str
    kb_version: str
    entries: tuple[KbEntry, ...]

    def __post_init__(self) -> None:
        if type(self.version) is not str or _SHA256.fullmatch(self.version) is None:
            raise KbError("version")
        if type(self.kb_version) is not str or _KB_VERSION.fullmatch(self.kb_version) is None:
            raise KbError("kb_version")
        if type(self.entries) not in (list, tuple):
            raise KbError("entries")
        entries = tuple(self.entries)
        if not ENTRIES_MIN <= len(entries) <= ENTRIES_MAX:
            raise KbError("entries")
        if any(type(entry) is not KbEntry for entry in entries):
            raise KbError("entries")
        doc_ids = [entry.doc_id for entry in entries]
        if len(set(doc_ids)) != len(doc_ids):
            raise KbError("duplicate_doc_id")
        object.__setattr__(self, "entries", entries)

    def __repr__(self) -> str:
        return f"KnowledgeBase(entries={len(self.entries)})"


@dataclass(frozen=True, slots=True, repr=False)
class KbExcerpt:
    """One search result (DD-KB-3): the entry's `doc_id`, its `excerpt`, and its `citation`, the
    SPEC-001 4.10 Citation `{"doc_id", "title", "locator"}` as a read-only mapping (`dict(...)`
    gives the plain dict). Checked when built, so an excerpt made by hand follows the same rules
    as one from `search` (no digit in `excerpt`)."""

    doc_id: str
    excerpt: str
    citation: MappingProxyType = field(compare=True)

    def __post_init__(self) -> None:
        _check_doc_id(self.doc_id)
        _check_excerpt(self.excerpt)
        citation = self.citation
        if not isinstance(citation, (dict, MappingProxyType)) or set(citation) != set(CITATION_KEYS):
            raise KbError("citation")
        if citation["doc_id"] != self.doc_id:
            raise KbError("citation")
        _check_title(citation["title"])
        _check_locator(citation["locator"])
        object.__setattr__(self, "citation",
                           MappingProxyType({key: citation[key] for key in CITATION_KEYS}))

    def __hash__(self) -> int:
        return hash((self.doc_id, self.excerpt, tuple(self.citation.items())))

    def __repr__(self) -> str:
        return f"KbExcerpt(excerpt_chars={len(self.excerpt)})"


# ================================================================ load_kb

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
        raise KbError("not_utf8")
    rule = None
    try:
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except _RepeatedKey:
        rule = "duplicate_key"
    except (_Constant, json.JSONDecodeError, RecursionError, ValueError):
        rule = "not_json"
    raise KbError(rule)


def _entry(item) -> KbEntry:
    if type(item) is not dict or set(item) != ENTRY_KEYS:
        raise KbError("entry_keys")
    source = item["source"]
    if type(source) is not dict or set(source) != SOURCE_KEYS:
        raise KbError("source_keys")
    tags, roads = item["tags"], item["road_names"]
    if type(tags) is not list:
        raise KbError("tags")
    if type(roads) is not list:
        raise KbError("road_names")
    return KbEntry(doc_id=item["doc_id"], title=item["title"], locator=item["locator"],
                   source=KbSource(publisher=source["publisher"], url=source["url"],
                                   retrieved=source["retrieved"]),
                   excerpt=item["excerpt"], tags=tags, road_names=roads)


def load_kb(raw: bytes) -> KnowledgeBase:
    """Read a knowledge base file (DD-KB-2) from the bytes the caller has read. Any departure from
    the format raises `KbError` for the whole file; nothing is returned in part. `version` is the
    SHA-256 of `raw`."""
    if type(raw) is not bytes:
        raise TypeError("load_kb takes the file content as bytes")
    data = _strict_json(raw)
    if type(data) is not dict or set(data) != KB_FILE_KEYS:
        raise KbError("file_keys")
    if data["format"] != FORMAT or type(data["format"]) is not str:
        raise KbError("format")
    if type(data["kb_version"]) is not str or _KB_VERSION.fullmatch(data["kb_version"]) is None:
        raise KbError("kb_version")
    items = data["entries"]
    if type(items) is not list or not ENTRIES_MIN <= len(items) <= ENTRIES_MAX:
        raise KbError("entries")
    entries = tuple(_entry(item) for item in items)
    return KnowledgeBase(version=hashlib.sha256(raw).hexdigest(), kb_version=data["kb_version"],
                         entries=entries)


# ================================================================ search

def search(kb: KnowledgeBase, terms, *, limit: int = 3) -> tuple[KbExcerpt, ...]:
    """The keyword search of DD-KB-3. `terms` is a set (or frozenset) of strings. An entry's score
    is the number of strings in its `tags` and its `road_names` exactly equal to a term; an entry
    with score 0 is not returned. Results are ordered by score (high first), then by file order,
    and there are at most `limit` (1 to 3) of them. No hit gives `()`."""
    if type(kb) is not KnowledgeBase:
        raise TypeError("search takes a KnowledgeBase")
    if type(terms) not in (set, frozenset):
        raise TypeError("search terms must be a set of strings")
    if any(type(term) is not str for term in terms):
        raise TypeError("search terms must be a set of strings")
    if type(limit) is not int:
        raise TypeError("search limit must be an int")
    if not LIMIT_MIN <= limit <= LIMIT_MAX:
        raise ValueError("search limit must be 1 to 3")
    scored = []
    for index, entry in enumerate(kb.entries):
        score = (sum(1 for tag in entry.tags if tag in terms)
                 + sum(1 for name in entry.road_names if name in terms))
        if score > 0:
            scored.append((-score, index, entry))
    scored.sort(key=lambda item: (item[0], item[1]))
    return tuple(
        KbExcerpt(doc_id=entry.doc_id, excerpt=entry.excerpt,
                  citation={"doc_id": entry.doc_id, "title": entry.title,
                            "locator": entry.locator})
        for _, _, entry in scored[:limit])
