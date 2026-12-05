"""The EXPLAIN step with knowledge base excerpts (SPEC-KB v1 DD-KB-6 (3); SPEC-KB v1.1 DD-KB-7;
Algorithm 1 line 23).

`planner.llm.steps` uses these three constants only when the EXPLAIN input has at least one
knowledge base excerpt; with none it uses `planner.llm.prompts` unchanged, so what is sent without
a knowledge base is bit for bit what was sent before SPEC-KB (DD-KB-6 (3)). `prompts.py` is not
changed (E2's frozen prompts, R-S1).

- `EXPLAIN_KB_SYSTEM` (DD-KB-7): the role and the common rules of `prompts.py`, the EXPLAIN rule
  list of `prompts.EXPLAIN_SYSTEM` word for word (every 「- 」 rule), the knowledge base rules of
  DD-KB-7 as further 「- 」 rules, and the full text of `EXPLAIN_KB_OUTPUT_SCHEMA`. The EXPLAIN
  part is taken from `prompts.EXPLAIN_SYSTEM` itself, not copied, so there is one text of it.
- `EXPLAIN_KB_INPUT_SCHEMA`: the LM-9 EXPLAIN input fields plus `kb_excerpts`, 1 to 3 closed
  `{doc_id, excerpt}` objects (the LM-6 whitelist of this step: no title, locator, source or URL
  is sent).
- `EXPLAIN_KB_OUTPUT_SCHEMA`: `{text, cited_doc_ids}`; `cited_doc_ids` has 0 to 3 distinct strings
  of the DD-KB-2 `doc_id` form. Whether each one is the code of an excerpt that was sent is checked
  by `steps` (DD-KB-6 (4)), not by the schema.

The excerpts are summaries of public sources, not facts this project verified (DD-KB-9). Whether a
real model follows this prompt is shown only by runs with the real API, which are recorded in the
governance records and not in this module; results with a scripted transport show what the program
does with those replies only. In memory only: no file, no log, no environment variable (DD-PLN-4).
"""
from __future__ import annotations

import copy

from . import _fixed, prompts

__all__ = ["EXPLAIN_KB_INPUT_SCHEMA", "EXPLAIN_KB_OUTPUT_SCHEMA", "EXPLAIN_KB_SYSTEM"]

_DOC_ID_PATTERN = "^KB(-[A-Z]{2,12}){1,4}$"
"""DD-KB-2's `doc_id` form (`kb.store` checks it with a full match; so do `planner.types` and
`steps`, which compare each cited code with the codes that were sent)."""
_EXCERPT_MAX = 120

_KB_RULES = (
    "- kb_excerpts 是知識庫的摘要，每筆有 doc_id。",
    "- 說明中使用某筆摘要的內容時，把它的 doc_id 放進 cited_doc_ids；沒有使用就不放。",
    "- 只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。",
    "- 不得寫出 kb_excerpts 以外的知識或出處。",
    "- text 中不寫 doc_id。",
    "- 說明 unknown_rules 中的規則時，若 kb_excerpts 中有與該規則相關的摘要（摘要說明的是該規則的資料或原因），要在說明中使用相關摘要的內容（可以改寫，但不加入摘要以外的內容），並把用到的摘要的 doc_id 放進 cited_doc_ids；沒有相關的摘要時不必使用。",
)
"""DD-KB-7's added rules (SPEC-KB v1.1), sentence by sentence, each as a 「- 」 rule; the last one is the rule added in v1.1."""

EXPLAIN_KB_INPUT_SCHEMA = copy.deepcopy(prompts.EXPLAIN_INPUT_SCHEMA)
EXPLAIN_KB_INPUT_SCHEMA["properties"]["kb_excerpts"] = {
    "type": "array", "minItems": 1, "maxItems": 3,
    "items": prompts._object({"doc_id": {"type": "string", "pattern": _DOC_ID_PATTERN},
                              "excerpt": {"type": "string", "minLength": 1, "maxLength": _EXCERPT_MAX}}),
}
EXPLAIN_KB_INPUT_SCHEMA["required"] = list(EXPLAIN_KB_INPUT_SCHEMA["required"]) + ["kb_excerpts"]
"""DD-KB-6 (3): the LM-9 EXPLAIN input plus `kb_excerpts: [{"doc_id", "excerpt"}]` (1 to 3)."""

EXPLAIN_KB_OUTPUT_SCHEMA = prompts._object({
    "text": copy.deepcopy(prompts.EXPLAIN_OUTPUT_SCHEMA["properties"]["text"]),
    "cited_doc_ids": {"type": "array", "maxItems": 3, "uniqueItems": True,
                      "items": {"type": "string", "pattern": _DOC_ID_PATTERN}},
})
"""DD-KB-6 (3): `{text, cited_doc_ids}`."""


def _explain_parts() -> tuple[str, str, str]:
    """The role, the common rules and the EXPLAIN rule list of `prompts.EXPLAIN_SYSTEM` (its four
    parts are joined by a blank line; the fourth is its output schema)."""
    parts = prompts.EXPLAIN_SYSTEM.split("\n\n")
    if (len(parts) != 4 or parts[0] != prompts._ROLE or parts[1] != prompts._COMMON_RULES
            or not parts[3].startswith("輸出的 JSON Schema：\n")):
        raise _fixed(RuntimeError, "prompts.EXPLAIN_SYSTEM does not have the expected parts")
    return parts[0], parts[1], parts[2]


_ROLE_TEXT, _COMMON_TEXT, _EXPLAIN_RULES = _explain_parts()

EXPLAIN_KB_SYSTEM = "\n\n".join([
    _ROLE_TEXT,
    _COMMON_TEXT,
    _EXPLAIN_RULES + "\n" + "\n".join(_KB_RULES),
    "輸出的 JSON Schema：\n" + prompts._schema_text(EXPLAIN_KB_OUTPUT_SCHEMA),
])
"""DD-KB-7 (see the module text)."""
