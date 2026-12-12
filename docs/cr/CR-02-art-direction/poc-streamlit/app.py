"""CR-02 art direction: feasibility proof of concept A's signature components in Streamlit.

Standalone; not part of the product and not under `app/`. It runs the synthetic demo backend for
S-01 and S-06 (through `extract_scenarios.view`, the same adapter the mockups use), then draws three
signature components with `st.html` (sanitised by DOMPurify, no JavaScript, no external resource)
inside the product's current `layout="centered"`. Everything below them stays native.

Run from this folder so that its `.streamlit/config.toml` (the dark theme) applies:

    cd docs/cr/CR-02-art-direction/poc-streamlit
    ../../../../.venv/Scripts/python.exe -m streamlit run app.py --server.port 8511
"""
from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import concepts as C  # noqa: E402
from extract_scenarios import view  # noqa: E402

st.set_page_config(page_title="CR-02 PoC・Ridgeline", layout="centered")

# Only concept A's rules, plus the sizes of the centered layout (about 704 px of content).
_CSS = (HERE.parent / "concepts.css").read_text(encoding="utf-8")
_START = _CSS.index(".c-a{")
A_CSS = _CSS[_START:_CSS.index("/* ======", _START)]
EMBED = """
.c-a.mtc{background:transparent;font-size:15px}
.c-a.mtc .a-hero{padding:16px 16px 14px}
.c-a.mtc .a-hero-g{grid-template-columns:minmax(0,1fr) 250px;gap:8px;margin-top:6px}
.c-a.mtc .a-big{font-size:84px}
.c-a.mtc .a-metrics b{font-size:22px}
.c-a.mtc .a-panel{margin-top:0}
.c-a.mtc .a-lights{grid-template-columns:repeat(5,minmax(0,1fr))}
.c-a.mtc .a-light-t{font-size:14px}
.c-a.mtc .a-mast{padding:12px 14px;border:1px solid var(--a-line)}
"""
STYLE = f"<style>{A_CSS}{EMBED}</style>"


@st.cache_data(show_spinner=False)
def view_model(label: str) -> dict:
    """The adapter: plan result of the demo case -> the values the components draw."""
    case = {"S-01": "feasible-attached", "S-06": "replan-infeasible"}[label]
    return view(label, case)


# st.html sanitises with DOMPurify, which removes inline <svg> (checked in this PoC: the dial and the
# timeline disappeared). An <img> with an SVG data URI is kept, so every drawing is turned into a
# self-contained image: the concept's colour variables and rules go inside the SVG's own <style>.
_VARS = ";".join(d for d in A_CSS[A_CSS.index("{") + 1:A_CSS.index("}")].split(";") if d.strip().startswith("--"))
SVG_STYLE = "svg{" + _VARS + "}" + A_CSS[A_CSS.index("}") + 1:].replace(".c-a ", "")
_SVG = re.compile(r"<svg\b(.*?)>(.*?)</svg>", re.S)


def _as_img(m: re.Match) -> str:
    attrs, body = m.group(1), m.group(2)
    label = re.search(r'aria-label="([^"]*)"', attrs)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg"{attrs}><style>{SVG_STYLE}</style>{body}</svg>')
    width = re.search(r'\swidth="(\d+)"', attrs)
    size = f'width="{width.group(1)}"' if width else 'style="width:100%;height:auto;display:block"'
    alt = label.group(1) if label else ""
    cls = re.search(r'class="([^"]*)"', attrs)
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (f'<img alt="{alt}" class="{cls.group(1) if cls else ""}" {size} '
            f'src="data:image/svg+xml;base64,{data}">')


def block(inner: str) -> None:
    st.html(f'{STYLE}<div class="c-a mtc">{_SVG.sub(_as_img, inner)}</div>')


block(f'<header class="a-mast">{C.a_contours(700, 70)}<div class="a-brand">{C.a_logo()}<div>'
      f'<div class="a-word">MOTO TOURING COPILOT</div><div class="a-sub">重機旅遊規劃顧問・RIDGELINE</div></div></div>'
      f'<div class="a-mast-r"><span class="a-pill sim">模擬</span></div></header>')

label = st.segmented_control("示範情境（模擬）", ["S-01", "S-06"], default="S-01")
vm = view_model(label or "S-01")
feas = vm["status"] == "FEASIBLE"

# ---------------------------------------------------------------- 1. Departure Clock
if feas:
    hero = (f'<div class="a-eyebrow">DEPARTURE CLOCK・最晚的可行出發時間</div><div class="a-big">{vm["depart"]}</div>'
            f'<div class="a-metrics"><div><span>典型抵達</span><b>{vm["typ"]}</b></div><div><span>保守抵達</span><b>{vm["safe"]}</b></div>'
            f'<div><span>時間餘裕</span><b>{vm["margin"]}</b></div><div><span>時間限制</span><b>{vm["limit"]}</b></div></div>')
else:
    hero = (f'<div class="a-eyebrow">DEPARTURE CLOCK・沒有可行的出發時間</div><div class="a-big ng thin">––:––</div>'
            f'<div class="a-verdict">{C.E(vm["summary"])}</div><div class="a-rep"><span>代表性失敗候選</span>'
            f'<b>{vm["rep_depart"]} 出發</b><em>這不是有效的建議</em></div>')
status = (f'<div class="a-status {"ok" if feas else "ng"}"><span>{"✓" if feas else "×"}</span>'
          f'{vm["status"]} {C.STATUS_TEXT[vm["status"]]}</div>')
block(f'<section class="a-hero">{status}<div class="a-hero-g"><div>{hero}</div><div class="a-dialbox">{C.a_dial(vm)}'
      f'<div class="a-dial-cap">{vm["n_candidates"]} 個候選・每 {vm["step_min"]} 分鐘</div></div></div></section>')

# ---------------------------------------------------------------- 2. Daylight Window
block(f'<section class="a-panel"><div class="a-eyebrow">DAYLIGHT WINDOW・日照與期限</div>{C.a_daylight(vm, 700)}'
      f'<p class="a-foot">民用暮光 {vm["dusk"]} 是示範的合成資料（EV-DUSK）。</p></section>')

# ---------------------------------------------------------------- 3. Mission Validation
block(f'<section class="a-panel"><div class="a-eyebrow">MISSION VALIDATION・'
      f'{"推薦的候選（" + vm["depart"] + " 出發）" if feas else "代表性失敗候選（" + vm["rep_depart"] + " 出發）"}</div>'
      f'{C.a_lights(vm)}{"" if feas else C.a_failbars(vm)}</section>')

# ---------------------------------------------------------------- everything else stays native
trip, validation = st.tabs(["Trip Result", "Validation & Replanning"])
with trip:
    st.caption(f'{vm["trip_type"]}，{" → ".join(vm["stops"])}・{vm["km"]} 公里')
    if vm["fuel"]:
        st.dataframe(pd.DataFrame([{"檢查點": f["name"], "去程／回程": f["leg"], "抵達時段": f["window"],
                                    "抵達時剩餘油量": f'{f["pct"]}%（{f["l"]} 公升）'} for f in vm["fuel"]]),
                     hide_index=True)
with validation:
    for r in vm["rules"]:
        color = {"PASS": "green", "FAIL": "red", "UNKNOWN": "gray"}[r["result"]]
        st.badge(f'規則 {r["id"]} {r["name"]}：{r["result"]}', color=color)
        st.write(r["reason"])
    st.dataframe(pd.DataFrame([{"輪次": x["round"], "結構化的變更": x["change"], "評估的候選數": x["evaluated"],
                                "最佳狀態": x["best"]} for x in vm["rounds"]]), hide_index=True)
