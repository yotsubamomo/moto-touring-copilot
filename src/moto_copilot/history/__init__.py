"""The rider's history GPX: upload reading, the trip list and its merge rules (SPEC-ING v1, G-ING).

- `moto_copilot.history.reading`: reading one uploaded file from its bytes (`read_upload`, the four
  reason codes in `REASONS`), the two de-duplication keys (`content_sha256`, `track_sha256`) and the
  cleaned and trimmed track (`trimmed_track`) (DD-ING-2, DD-ING-3, DD-ING-10).
- `moto_copilot.history.ledger`: the closed format of the store's trip list (`parse_store`,
  `dump_store`, DD-ING-4), the merge of a batch of uploads into it (`plan_merge`, DD-ING-5) and the
  check of seed entries (`seed_state`, DD-ING-11).

This package imports neither submodule (DD-ING-1): import the one you need. Nothing in `reading` or
`ledger` opens a file, makes a network request, reads an environment variable or writes a log: the
caller passes the bytes and receives bytes.
"""

__all__ = []
