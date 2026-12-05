"""Draw figures/architecture.pdf (Fig. 1, full text width) for the paper draft.

Describes the system as built (DESIGN.md sections 3 and 8, baseline 058b19e). Layout helpers
follow aiot-classwork-DIC-4/ICEIB2027-IEEE/figures/make_architecture.py. Run from any folder:
    py -3 make_architecture.py
Writes architecture.pdf (for LaTeX) and architecture.png (preview) next to this file.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "pdf.fonttype": 42,  # embed TrueType fonts (IEEE PDF eXpress rejects Type 3)
    "ps.fonttype": 42,
})

W, H = 7.16, 3.05          # IEEE two-column text width, in inches
FS = 7.0
INK = "#222222"
MODULE_FILL = "#f2f2f2"
LLM_FILL = "#fde9d9"
GROUP_EDGE = "#555555"

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def box(x0, y0, x1, y1, fill="#ffffff", lw=0.8, ls="-", edge=INK, radius=0.05, z=1):
    ax.add_patch(FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fill, edgecolor=edge, linewidth=lw, linestyle=ls, zorder=z))


def num(x, y, n, r=0.075):
    ax.add_patch(Circle((x, y), r, facecolor=INK, edgecolor=INK, zorder=5))
    ax.text(x, y - 0.005, str(n), color="white", fontsize=FS - 1, fontweight="bold",
            ha="center", va="center", zorder=6)


def module(x0, y0, x1, y1, n, title, body, fill=MODULE_FILL):
    box(x0, y0, x1, y1, fill=fill)
    num(x0 + 0.13, y1 - 0.13, n)
    ax.text(x0 + 0.25, y1 - 0.13, title, fontsize=FS, fontweight="bold",
            ha="left", va="center", color=INK)
    ax.text((x0 + x1) / 2, (y0 + y1 - 0.22) / 2, body, fontsize=FS - 0.5,
            ha="center", va="center", color=INK, linespacing=1.25)


def unit(x0, y0, x1, y1, title, body, fill="#ffffff"):
    box(x0, y0, x1, y1, fill=fill, z=3)
    cx = (x0 + x1) / 2
    ax.text(cx, y1 - 0.09, title, fontsize=FS, fontweight="bold",
            ha="center", va="top", color=INK, zorder=4)
    ax.text(cx, (y0 + y1 - 0.2) / 2, body, fontsize=FS - 0.8,
            ha="center", va="center", color=INK, linespacing=1.2, zorder=4)


def arrow(p, q, both=False, rad=0.0, label=None, lpos=0.5, loff=(0, 0.07), lha="center"):
    style = "<|-|>" if both else "-|>"
    ax.add_patch(FancyArrowPatch(
        p, q, arrowstyle=style, mutation_scale=7, linewidth=0.8, color=INK,
        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0, zorder=2))
    if label:
        lx = p[0] + (q[0] - p[0]) * lpos + loff[0]
        ly = p[1] + (q[1] - p[1]) * lpos + loff[1]
        ax.text(lx, ly, label, fontsize=FS - 1, fontstyle="italic", ha=lha,
                va="center", color=INK, zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))


def poly(points, label=None, lxy=None, lha="left"):
    xs, ys = zip(*points[:-1])
    ax.plot(xs, ys, color=INK, linewidth=0.8, zorder=2, solid_capstyle="butt")
    arrow(points[-2], points[-1])
    if label:
        ax.text(*lxy, label, fontsize=FS - 1, fontstyle="italic", ha=lha, va="center",
                color=INK, zorder=4, bbox=dict(facecolor="white", edgecolor="none", pad=0.6))


# left column
module(0.05, 2.25, 1.25, 3.00, 1, "User & scenario", "Heavy-motorcycle\ntouring riders, Taiwan")
module(0.05, 1.20, 1.25, 2.00, 2, "Query input", "trip text + form;\nGPX upload (Profile)")

# center: planner, host program, validator
PX0, PY0, PX1, PY1 = 1.45, 1.10, 5.70, 3.00
box(PX0, PY0, PX1, PY1, fill="#fafafa", lw=0.9)
num(PX0 + 0.13, PY1 - 0.13, 3)
ax.text(PX0 + 0.25, PY1 - 0.13, "Planner & validator (single LLM)", fontsize=FS,
        fontweight="bold", ha="left", va="center", color=INK)
unit(1.60, 1.95, 2.85, 2.72, "Planner (LLM)", "Understand, Replan,\nExplain; asks once\nif input is missing",
     fill=LLM_FILL)
unit(3.10, 1.95, 4.25, 2.72, "Host program", "route, fixed-order\ntool calls, numbers\nfilled from tools")
unit(4.50, 1.95, 5.58, 2.72, "Validator", "no LLM; rules 1-5:\nPASS / FAIL /\nUNKNOWN")
ax.text((PX0 + PX1) / 2, 1.42,
        "every candidate departure (15-min grid) is evaluated; no plan $\\rightarrow$ replan "
        "(at most 2, breaks and fuel only)",
        fontsize=FS - 1, fontstyle="italic", ha="center", va="center", color=INK, zorder=4)

# right column
module(5.90, 1.20, 7.11, 2.00, 7, "Decision", "status, departure,\ntypical / safe ETAs,\nUNKNOWN items")
module(5.90, 2.25, 7.11, 3.00, 8, "Output", "Trip Result and\nValidation & Replanning\nscreens (Streamlit)")

# bottom band
BX0, BY0, BX1, BY1 = 1.45, 0.05, 5.70, 0.92
box(BX0, BY0, BX1, BY1, fill="none", lw=0.7, ls=(0, (3, 2)), edge=GROUP_EDGE)
module(1.55, 0.12, 2.85, 0.85, 4, "Data", "rider GPX, route snapshot,\nCWA, fuel stations,\nroad-event scenarios")
module(2.97, 0.12, 4.27, 0.85, 5, "Analytics", "deterministic tools:\nroute, pace & ETA,\nweather, dusk, fuel")
module(4.39, 0.12, 5.62, 0.85, 6, "Knowledge", "10 cited CWA notes,\nhighway gazetteer;\nexact-match retrieval")

# arrows
arrow((0.65, 2.25), (0.65, 2.00))                                   # 1 -> 2
poly([(1.25, 1.60), (1.40, 1.60), (1.40, 2.33), (1.60, 2.33)])      # 2 -> planner
arrow((2.85, 2.33), (3.10, 2.33))                                   # planner -> host
arrow((4.25, 2.33), (4.50, 2.33))                                   # host -> validator
poly([(5.04, 1.95), (5.04, 1.75), (2.22, 1.75), (2.22, 1.95)],
     label="no plan: replan", lxy=(3.62, 1.75), lha="center")        # validator -> planner
poly([(5.58, 2.33), (5.80, 2.33), (5.80, 1.60), (5.90, 1.60)],
     label="best", lxy=(5.80, 2.05), lha="center")                  # validator -> decision
arrow((6.505, 2.00), (6.505, 2.25))                                 # decision -> output
arrow((3.675, 1.10), (3.675, 0.92), both=True)                      # center <-> band
ax.text(3.75, 1.01, "tool calls, retrieval", fontsize=FS - 1, fontstyle="italic",
        ha="left", va="center", color=INK, zorder=4)

out = Path(__file__).resolve().parent
fig.savefig(out / "architecture.pdf")
fig.savefig(out / "architecture.png", dpi=200)
print("wrote", out / "architecture.pdf")
