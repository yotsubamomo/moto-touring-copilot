"""The minimal domain knowledge base and the product vocabulary file (SPEC-KB v1, G-KB).

- `moto_copilot.kb.store`: the knowledge base file (`moto-kb/1`, DD-KB-2), its reading
  (`load_kb`) and the exact-match keyword search with citations (`search`, DD-KB-3).
- `moto_copilot.kb.vocabulary`: the product vocabulary file (`moto-vocabulary/1`, DD-KB-4),
  read into a `planner.profile.PlaceVocabulary` (`load_vocabulary`).

This package imports neither submodule (DD-KB-1): import the one you need. `planner` imports only
`kb.store`, never `kb.vocabulary`. Nothing in `kb` opens a file, makes a network request, reads an
environment variable or writes a log: the caller reads the file and passes its bytes.
"""

__all__ = []
