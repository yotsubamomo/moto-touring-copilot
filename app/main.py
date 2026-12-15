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
D-96 (W-DEFAULT-FIELDS) adds, in the same way, `--default-date YYYY-MM-DD` (計畫日期),
`--default-earliest HH:MM` and `--default-deadline HH:MM` (the two times), `--default-fuel <number>`
(出發油量; a value FI-2 accepts: 0 to 100 with at most one decimal place), `--default-trip-type`
(`單向` or `來回`, exactly one of `mtc_app.form.TRIP_OPTIONS`) and `--default-snapshot on|off`
(Snapshot Mode; not set when the backend fixes it, `form.snapshot_fixed`). Each one is set only
while the session has no value for its field yet; a value in another form is ignored (the field
starts as before) and raises nothing. The target route GPX path is never prefilled. Prefilling
plans nothing: a plan starts only with 「規劃」.
Only `--config` and the `--default-*` arguments are read (`parse_known_args`, other arguments are
ignored, none is abbreviated); this file reads no file and no environment variable itself
(DD-APP-5), and the path is not shown on the page.
Any exception of the page or of making the backend shows TX-APP-INTERNAL only; Streamlit's own
control exceptions are `BaseException` subclasses and pass through.
"""
from __future__ import annotations

import argparse

import streamlit as st

from moto_copilot.product.backend import ENTRY_ENV_FILE, load_backend
from mtc_app import backend, form, page, texts


def main() -> None:
    import re
    from datetime import datetime

    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--config")
    for name in ("text", "date", "earliest", "deadline", "fuel", "trip-type", "snapshot"):
        parser.add_argument("--default-" + name)
    args = parser.parse_known_args()[0]
    config = args.config

    def as_date(text):
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None:
            return None
        return datetime.strptime(text, "%Y-%m-%d").date()           # an impossible date raises

    def as_clock(text):
        if re.fullmatch(r"[0-9]{1,2}:[0-9]{2}", text) is None:
            return None
        return datetime.strptime(text, "%H:%M").time()               # 24:00, 17:60 raise

    def as_fuel(text):
        if re.fullmatch(r"[0-9]{1,3}(\.[0-9]+)?", text) is None or not form.fuel_is_valid(float(text)):
            return None
        return float(text)

    def prefill(key, text, parse) -> None:
        """D-95, D-96: a given value goes into its field only while the session has none for it; a
        value in another form is left out (None), so the field starts as before."""
        if text is None or key in st.session_state:
            return
        value = None
        try:
            value = parse(text)
        except Exception:  # noqa: BLE001 - D-96: a value in another form is left out
            value = None
        if value is not None:
            st.session_state[key] = value                              # first load only

    failed = False
    try:
        if config is None:
            chosen = backend.ProductBackend()                      # v1: nothing is ready
        else:
            chosen = st.cache_resource(load_backend)(config, env_file=ENTRY_ENV_FILE)
        prefill(form.K_TEXT, args.default_text, str)
        prefill(form.K_DATE, args.default_date, as_date)
        prefill(form.K_EARLIEST, args.default_earliest, as_clock)
        prefill(form.K_DEADLINE, args.default_deadline, as_clock)
        prefill(form.K_FUEL, args.default_fuel, as_fuel)
        prefill(form.K_TRIP, args.default_trip_type, lambda text: text if text in form.TRIP_OPTIONS else None)
        if not form.snapshot_fixed(chosen, None):                  # DD-CONF-9: a fixed switch is kept
            prefill(form.K_SNAPSHOT, args.default_snapshot,
                    lambda text: {"on": True, "off": False}.get(text.lower()))
        page.render(chosen)
    except Exception:  # noqa: BLE001 - PG-5: nothing of the exception is shown or kept
        failed = True
    if failed:
        st.error(texts.TX_APP_INTERNAL)


main()