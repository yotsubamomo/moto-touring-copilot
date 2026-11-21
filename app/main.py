"""The product entry point (SPEC-APP v1 DD-APP-1, BE-2, PG-5; APP-2).

`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` (HT-1). v1 provides none of
the product components, so 「規劃」 lists the missing ones (TX-APP-NOT-READY) and calls no backend.
Any exception of the page shows TX-APP-INTERNAL only; Streamlit's own control exceptions are
`BaseException` subclasses and pass through.
"""
from __future__ import annotations

import streamlit as st

from mtc_app import page, texts
from mtc_app.backend import ProductBackend


def main() -> None:
    failed = False
    try:
        page.render(ProductBackend())
    except Exception:  # noqa: BLE001 - PG-5: nothing of the exception is shown or kept
        failed = True
    if failed:
        st.error(texts.TX_APP_INTERNAL)


main()
