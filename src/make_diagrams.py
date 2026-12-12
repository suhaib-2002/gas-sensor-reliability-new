"""Architecture / decision-flow / evaluation-protocol diagrams (matplotlib, consistent palette)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
FIG = Path(__file__).resolve().parents[1] / "reports" / "figures"; FIG.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, GREEN, RED, GREY, PURPLE, TEAL = "#2a6fbb", "#e07b00", "#2a9d6f", "#c0392b", "#6b7280", "#7b5ea7", "#17808c"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

def box(ax, x, y, w, h, text, fc, ec=None, fs=8.5, tc="white", bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec or fc, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", linespacing=1.25)
def arrow(ax, p, q, color=GREY, style="-|>", rad=0.0, lw=1.4, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=12, color=color, lw=lw, connectionstyle=f"arc3,rad={rad}", linestyle=ls))
def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, 14); ax.set_ylim(0, h * 14 / w); ax.axis("off")
    ax.set_title(title, fontsize=11, fontweight="bold", loc="left", color="#1f2937"); return fig, ax

# ---------- Figure 1: architecture
fig, ax = canvas(11, 5.6, "Figure 1. Architecture of the reliability-aware recalibration framework")
ax.set_ylim(0.5, 6.9)
box(ax, 0.2, 5.2, 3.0, 1.3, "DATA LAYER\nUCI Dataset 270\n(+ optional lab CSV)", GREY)
box(ax, 3.8, 5.2, 2.8, 1.3, "Validation &\nchronological windows\n(100 samples)", BLUE)
box(ax, 7.2, 5.2, 2.8, 1.3, "Feature engineering\nresponse, shift,\nrolling stats, age", BLUE)
box(ax, 10.6, 5.2, 3.2, 1.3, "Concentration model\nper-gas Random Forest\n(+ Ridge shadow)", TEAL)
box(ax, 10.6, 3.2, 3.2, 1.3, "Error tracker\nnormalised error vs\nsparse reference checks", TEAL)
box(ax, 7.2, 3.2, 2.8, 1.3, "Label-free signals\ntree spread, model\ndisagreement, shift", PURPLE)
box(ax, 3.8, 3.2, 2.8, 1.3, "Future-risk model\nP(error > tau within H)\nGradient boosting", ORANGE)
box(ax, 0.2, 3.2, 3.0, 1.3, "Decision engine\ncontinue / monitor /\nverify / recalibrate", RED)
box(ax, 0.2, 1.1, 3.0, 1.3, "Dashboard\nStreamlit: history, risk,\nstatus, explanation", GREEN)
box(ax, 3.8, 1.1, 6.2, 1.3, "Evaluation harness\nchronological splits, baselines A-C,\nablations, cost sensitivity", GREEN)
box(ax, 10.6, 1.1, 3.2, 1.3, "Reference checks\n(known concentration)", GREY)
for p, q in [((3.2, 5.85), (3.8, 5.85)), ((6.6, 5.85), (7.2, 5.85)), ((10.0, 5.85), (10.6, 5.85)), ((12.2, 5.2), (12.2, 4.5)),
             ((10.6, 3.85), (10.0, 3.85)), ((7.2, 3.85), (6.6, 3.85)), ((3.8, 3.85), (3.2, 3.85)), ((1.7, 3.2), (1.7, 2.4))]:
    arrow(ax, p, q)
arrow(ax, (8.6, 5.2), (8.6, 4.5), PURPLE); arrow(ax, (12.2, 2.4), (12.2, 3.2), GREY)
arrow(ax, (5.0, 3.2), (5.0, 2.4), GREEN, style="<|-|>")
ax.text(0.2, 0.65, "Verification and recalibration campaigns need reference measurements; a recalibration refits the deployed concentration model.", fontsize=8, color=GREY)
fig.savefig(FIG / "fig_architecture.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 2: decision policy flow
fig, ax = canvas(11, 6.2, "Figure 2. Decision policy applied after every monitoring window")
ax.set_ylim(0.3, 6.5)
box(ax, 4.2, 5.2, 5.6, 0.85, "New window observed\n(sparse reference + label-free signals)", BLUE)
box(ax, 4.2, 3.85, 5.6, 0.85, "Estimate risk  p = P(error > tau within H)", ORANGE)
arrow(ax, (7, 5.2), (7, 4.7))
box(ax, 0.2, 2.2, 3.0, 1.15, "p >= theta_R (m windows)\nor verified error > tau", RED, fs=8)
box(ax, 3.7, 2.2, 3.0, 1.15, "theta_V <= p < theta_R\nor too few reference data", ORANGE, fs=8)
box(ax, 7.2, 2.2, 3.0, 1.15, "theta_V/2 <= p < theta_V", BLUE, fs=8)
box(ax, 10.7, 2.2, 3.1, 1.15, "p < theta_V/2", GREEN, fs=8)
for x, c in [(1.7, RED), (5.2, ORANGE), (8.7, BLUE), (12.25, GREEN)]: arrow(ax, (7, 3.85), (x, 3.35), c)
box(ax, 0.2, 0.6, 3.0, 1.0, "RECALIBRATE\nreference campaign", RED); box(ax, 3.7, 0.6, 3.0, 1.0, "VERIFY\nfull reference check", ORANGE)
box(ax, 7.2, 0.6, 3.0, 1.0, "MONITOR\nmore reference sampling", BLUE); box(ax, 10.7, 0.6, 3.1, 1.0, "CONTINUE", GREEN)
for x, c in [(1.7, RED), (5.2, ORANGE), (8.7, BLUE), (12.25, GREEN)]: arrow(ax, (x, 2.2), (x, 1.6), c)
arrow(ax, (3.7, 1.1), (3.2, 1.1), GREY, ls="--")
ax.text(3.45, 0.35, "verified error > tau -> recalibrate", fontsize=7.5, color=GREY, ha="center")
fig.savefig(FIG / "fig_decision_flow.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 3: chronological evaluation protocol
fig, ax = canvas(11, 4.4, "Figure 3. Chronological evaluation protocol (Split A shown; Split B moves the cut points earlier)")
ax.set_ylim(0.2, 4.4)
b = [(1, 445), (2, 1244), (3, 1586), (4, 161), (5, 197), (6, 2300), (7, 3613), (8, 294), (9, 470), (10, 3600)]
x = 0.3; W = 13.4; tot = len(b)
for i, (bid, n) in enumerate(b):
    col = BLUE if bid <= 6 else ORANGE if bid <= 8 else RED
    box(ax, x + i * W / tot, 2.7, W / tot - 0.08, 0.9, f"B{bid}", col, fs=9)
ax.text(0.3, 3.85, "Batches in acquisition order  ->", fontsize=8.5, color=GREY)
for (a, z, lab, col) in [(0, 6, "TRAIN\nfit risk model, tolerance tau, error scales", BLUE), (6, 8, "VALIDATION\ntune thresholds\n& baselines", ORANGE), (8, 10, "TEST (locked)\nnever used for\nfitting or tuning", RED)]:
    ax.add_patch(FancyBboxPatch((0.3 + a * W / tot, 1.2), (z - a) * W / tot - 0.08, 1.2, boxstyle="round,pad=0.02", fc="none", ec=col, lw=2))
    ax.text(0.3 + (a + z) / 2 * W / tot - 0.04, 1.8, lab, ha="center", va="center", fontsize=8.5, color=col, fontweight="bold")
ax.text(0.3, 0.45, "Policies are simulated forward from several start windows; each start begins with a freshly calibrated model.\nNo scaling, feature selection or threshold tuning uses test information.", fontsize=8, color=GREY)
fig.savefig(FIG / "fig_protocol.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("diagrams ok")
