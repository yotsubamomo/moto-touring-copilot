"""The product: the formal entry's configuration, components, route resolution and Planner (SPEC-CONF).

The modules of this package (DD-CONF-1): `files`, `config`, `components` (CONF-1), `resolver`
(CONF-2), `route_tools` (CONF-3), `keys`, `backend` (CONF-5) and `__main__` (CONF-6). Each is
imported by its own name; importing this package loads none of them.

Imports (DD-CONF-1): the standard library and these parts of `moto_copilot`: `plan`, `planner`
(of `planner.llm` only `budget`, `transport` and `steps`), `routing` (`valhalla` and
`http_transport` only for CONF-7), `routes`, `sources` (not `cwa`), `kb`, `history` and `pace`.
Nothing of `experiments` or `app`, no `logging`, and `anthropic` never directly (only through
`AnthropicTransport`, which loads it late). `planner`, `validator`, `history`, `kb`, `sources`,
`routes` and `routing` never import this package; in `app/` only `app/main.py` does.

The product has no default path: every file and folder it reads is given by the caller.
"""

__all__ = []
