"""Regression test for the Streamlit theme in ``.streamlit/config.toml``.

UI Delta Review (2026-11-20) finding: the primary button used Streamlit's
default primary colour instead of the G3 Design System blue ``#1E40AF``
(``docs/ui/UI_DESIGN.md`` section 3, row 主要按鈕). The fix sets only
``theme.primaryColor``; status badge colours (green/yellow/red/gray named
colours) must stay at their defaults, so no other theme key is allowed.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

CONFIG_FILE = Path(__file__).resolve().parents[1] / ".streamlit" / "config.toml"


def test_theme_sets_only_the_g3_primary_colour_and_keeps_other_settings():
    config = tomllib.loads(CONFIG_FILE.read_text(encoding="utf-8"))

    assert config["theme"] == {"primaryColor": "#1E40AF"}
    assert config["browser"] == {"gatherUsageStats": False}
    assert config["client"] == {"toolbarMode": "viewer"}
    assert config["server"] == {"headless": True, "address": "localhost"}
    assert set(config) == {"browser", "client", "server", "theme"}
