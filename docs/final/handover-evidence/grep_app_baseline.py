"""A-1(c), A-3(a): git grep on the MVP+ baseline for the Presentation Module and the app/ boundary.

usage: py -3 docs/final/handover-evidence/grep_app_baseline.py [rev]   (default 85a5c5a)
Reads only committed blobs of src/, app/, tests/, pyproject.toml and .streamlit/ through git; nothing else.
"""
import subprocess
import sys

REV = sys.argv[1] if len(sys.argv) > 1 else "85a5c5a"


def run(title, *args, keep=None):
    p = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    out = p.stdout.rstrip()
    if keep:
        out = "\n".join(l for l in out.splitlines() if keep(l))
    print(f"## {title}\n$ git {' '.join(args)}" + (" (only added or removed import lines shown)" if keep else ""))
    print(f"exit {p.returncode}")
    print(out or "(no output)")
    print()


run("code identical to the B4 backend", "diff", "--stat", "058b19e", REV, "--", "src", "pyproject.toml")
run("files changed by MVP+ in the code area", "diff", "--name-only", "058b19e", REV, "--", "src", "app", "tests", "pyproject.toml", ".streamlit")
run("working tree code equals the baseline", "diff", "--name-only", REV, "HEAD", "--", "src", "app", "tests", "pyproject.toml", ".streamlit", "experiments")
run("visual.py functions", "grep", "-n", "-E", r"^def [a-z_]+\(", REV, "--", "app/mtc_app/visual.py")
run("only visual.py calls st.html", "grep", "-n", r"st\.html(", REV, "--", "app")
run("no other raw HTML or script paths in app/", "grep", "-n", "-E", r"unsafe_allow_html|components\.v1|<script", REV, "--", "app")
run("who imports visual", "grep", "-n", "-E", r"from \. import visual|import visual", REV, "--", "app")
run("product backend imported only by the formal entry", "grep", "-n", r"moto_copilot\.product", REV, "--", "app")
run("no API, transport or spend names in app/", "grep", "-n", "-E", r"SpendAuthorization|AnthropicTransport|ValhallaClient|http_transport|anthropic", REV, "--", "app")
run("imports added by MVP+ in page/results/texts", "diff", "-U0", "058b19e", REV, "--", "app/mtc_app/page.py", "app/mtc_app/results.py", "app/mtc_app/texts.py",
    keep=lambda l: l.startswith("+++") or (l[:1] in "+-" and not l.startswith("---") and "import " in l))
