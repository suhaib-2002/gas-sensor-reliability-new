"""Bar chart of the SensEURCity fresh / stale / recalibrated errors (from reports/results_senseur.json)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
r = json.load(open(root / "reports" / "results_senseur.json"))
fig, axes = plt.subplots(1, 3, figsize=(11, 3.4))
for ax, t in zip(axes, ["NO2", "CO", "NO"]):
    m = r[t]["median"]
    ax.bar(["fresh", "stale", "recal"], [m["fresh"], m["stale"], m["recal"]], color=["#4c78a8", "#e45756", "#54a24b"])
    ax.axhline(r[t]["tau"], color="k", ls="--", lw=1)
    ax.set_title(f"{t}: median nMAE (10 units)\ndashed = tolerance τ")
fig.tight_layout()
fig.savefig(root / "reports" / "figures" / "fig_senseur.png", dpi=160)
