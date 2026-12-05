"""The Planner's API key (SPEC-CONF DD-CONF-14 (1); CONF-5; D-43).

`load_api_key(env_file)` makes sure `ANTHROPIC_API_KEY` is in this process's environment:

- it is already set (not empty) -> True, and `env_file` is not opened;
- otherwise `env_file` is read as UTF-8 and only the line `ANTHROPIC_API_KEY=...` is used: its value,
  with the spaces around it and one layer of quotes taken off, is put into this process's
  environment (the same rule as the reviewed `load_api_key` of the C3 live check, copied here, not
  imported: `product` does not import `experiments`, DD-CONF-1). No other variable of the file is
  read into the environment or kept;
- a missing file, a file that cannot be read or is not UTF-8, or an empty value -> False.

The value is never returned, printed, written to a file or a log, or put in an error message; the
result is only whether a key is now set. `env_file` is the caller's: the formal entry gives the
acceptor's untracked `.env` of the repository root (Q-CONF-1 = (A), D-43); tests give a file under
their own temporary folder. No other environment variable is read or written here.
"""
from __future__ import annotations

import os
from pathlib import Path

__all__ = ["API_KEY_NAME", "load_api_key"]

API_KEY_NAME = "ANTHROPIC_API_KEY"


def load_api_key(env_file: Path) -> bool:
    """DD-CONF-14 (1) (see the module text). True when `ANTHROPIC_API_KEY` is set afterwards."""
    if os.environ.get(API_KEY_NAME):
        return True
    path = Path(env_file)
    if not path.is_file():
        return False
    lines: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        lines = []
    for line in lines:
        key, sep, value = line.strip().partition("=")
        if sep and key.strip() == API_KEY_NAME and value.strip():
            os.environ[API_KEY_NAME] = value.strip().strip('"').strip("'")
    return bool(os.environ.get(API_KEY_NAME))
