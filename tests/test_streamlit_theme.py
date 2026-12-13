"""Regression test for the Streamlit theme in ``.streamlit/config.toml``.

UI Delta Review (2026-11-20) finding: the primary button used Streamlit's
default primary colour instead of the G3 Design System blue ``#1E40AF``
(``docs/ui/UI_DESIGN.md`` section 3, row 主要按鈕). The fix set only
``theme.primaryColor``.

CR-02 MVP+ (SPEC-APP v1.1, derivation-spec-app §14.7) replaces the whole
``[theme]`` table with the Ridgeline theme: item for item the ``[theme]``
table of ``docs/cr/CR-02-art-direction/poc-streamlit/.streamlit/config.toml``
(dark, primary colour ``#A24B0E``), with no ``fontFaces`` and no URL. The
``[browser]``, ``[client]`` and ``[server]`` tables are unchanged. The
contrast of its colours is checked in ``tests/test_app_visual.py`` (AC-9).
"""

from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT / ".streamlit" / "config.toml"
POC_CONFIG_FILE = ROOT / "docs" / "cr" / "CR-02-art-direction" / "poc-streamlit" / ".streamlit" / "config.toml"


def test_theme_is_the_ridgeline_table_and_keeps_other_settings():
    config = tomllib.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    poc = tomllib.loads(POC_CONFIG_FILE.read_text(encoding="utf-8"))

    assert config["theme"] == poc["theme"]
    assert config["theme"]["base"] == "dark" and config["theme"]["primaryColor"] == "#A24B0E"
    assert len(config["theme"]) == 41
    assert config["browser"] == {"gatherUsageStats": False}
    assert config["client"] == {"toolbarMode": "viewer"}
    assert config["server"] == {"headless": True, "address": "localhost"}
    assert set(config) == {"browser", "client", "server", "theme"}


def test_theme_has_no_font_faces_and_no_url():
    text = CONFIG_FILE.read_text(encoding="utf-8")
    config = tomllib.loads(text)

    assert "fontFaces" not in config["theme"] and "fontFaces" not in text
    for value in config["theme"].values():
        for item in value if isinstance(value, list) else [value]:
            assert "://" not in str(item) and "url(" not in str(item).lower(), item
    assert "http" not in text.lower() and "url(" not in text.lower()
