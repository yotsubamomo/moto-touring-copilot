"""The demo entry point (SPEC-APP v1 DD-APP-1, DM-6, PG-4, PG-5; APP-2).

`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` (HT-1). Everything on this
page is synthetic and every Planner reply is a prewritten script (marked 「模擬」 throughout); the
results show how the program handles these inputs and are not a real trip, not a language model's
behaviour and not an experiment result. The `DemoBackend` is made at every run from the session's
demo case (PG-4). Any exception of the page shows TX-APP-INTERNAL only; Streamlit's own control
exceptions are `BaseException` subclasses and pass through.
"""
from __future__ import annotations

import streamlit as st

from mtc_app import page, session, texts
from mtc_demo.backend import DemoBackend


def main() -> None:
    failed = False
    try:
        backend = DemoBackend(st.session_state.get(session.DEMO_CASE))
        page.render(backend, demo=page.DemoPanel.of(DemoBackend.cases()))
    except Exception:  # noqa: BLE001 - PG-5: nothing of the exception is shown or kept
        failed = True
    if failed:
        st.error(texts.TX_APP_INTERNAL)


main()
