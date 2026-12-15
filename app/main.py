"""The product entry point (SPEC-APP v1 DD-APP-1, BE-2, PG-5; APP-2; SPEC-CONF v1 DD-CONF-15 (1)).

`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` (HT-1) is v1: it provides none
of the product components, so 「規劃」 lists the missing ones (TX-APP-NOT-READY) and calls no backend.
With `-- --config <configuration file>` (DD-CONF-15 (1), CL-CONF-11) the page gets the backend that
`moto_copilot.product.backend.load_backend` makes from that configuration, with the key file
`ENTRY_ENV_FILE` (D-43); `st.cache_resource` keeps one backend per process and path (DD-CONF-14 (2)).
With `-- --default-text <text>` (D-95, W-DEFAULT-TEXT) the 行程描述 field (`mtc_app.form.K_TEXT`)
starts with that text: it is set before the page is drawn only while the session has no value for
the field yet, so it fills the field on the first load and never replaces what the rider typed.
Without it the field starts empty as before.
Only `--config` and `--default-text` are read (`parse_known_args`, other arguments are ignored);
this file reads no file and no environment variable itself (DD-APP-5), and the path is not shown on
the page.
Any exception of the page or of making the backend shows TX-APP-INTERNAL only; Streamlit's own
control exceptions are `BaseException` subclasses and pass through.
"""
from __future__ import annotations

import argparse

import streamlit as st

from moto_copilot.product.backend import ENTRY_ENV_FILE, load_backend
from mtc_app import backend, form, page, texts


def main() -> None:
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--config")
    parser.add_argument("--default-text")
    args = parser.parse_known_args()[0]
    config = args.config
    failed = False
    try:
        if config is None:
            chosen = backend.ProductBackend()                      # v1: nothing is ready
        else:
            chosen = st.cache_resource(load_backend)(config, env_file=ENTRY_ENV_FILE)
        if args.default_text is not None and form.K_TEXT not in st.session_state:
            st.session_state[form.K_TEXT] = args.default_text      # D-95: first load only
        page.render(chosen)
    except Exception:  # noqa: BLE001 - PG-5: nothing of the exception is shown or kept
        failed = True
    if failed:
        st.error(texts.TX_APP_INTERNAL)


main()
