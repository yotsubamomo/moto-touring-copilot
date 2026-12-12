"""CR-02 MVP+ Wide (D13), variant: Mission Input in the native sidebar (`app_mvp.render_wide`).

Standalone; not part of the product. Run from this folder so that the theme applies:

    cd docs/cr/CR-02-art-direction/poc-streamlit
    ../../../../.venv/Scripts/python.exe -m streamlit run app_wide_sidebar.py --server.port 8514
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import app_mvp  # noqa: E402  (its module code applies the same run-time result copies)

app_mvp.main("wide-sidebar")
