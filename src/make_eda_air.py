"""EDA figure for the UCI Air Quality dataset."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data_air import load_air
FIG = Path(__file__).resolve().parents[1] / "reports" / "figures"
BLUE, ORANGE, GREEN, RED, GREY, PURPLE, TEAL = "#2a6fbb", "#e07b00", "#2a9d6f", "#c0392b", "#6b7280", "#7b5ea7", "#17808c"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})
df, feats = load_air(); b = df[df.gas_id == 2].copy()
fig, ax = plt.subplots(1, 3, figsize=(13.5, 3.8))
ax[0].plot(b.dt, b.conc_ppmv, color=GREY, lw=.6, label="reference benzene (µg/m³)"); a2 = ax[0].twinx(); a2.plot(b.dt, b["PT08.S2(NMHC)"], color=BLUE, lw=.5, alpha=.7); a2.set_ylabel("sensor S2 response", color=BLUE); a2.grid(False)
ax[0].set_ylabel("benzene reference (µg/m³)"); ax[0].set_title("(a) Reference vs low-cost sensor over 13 months", loc="left", fontsize=9); ax[0].tick_params(axis="x", rotation=30)
for m, col in [(1, BLUE), (4, TEAL), (7, ORANGE), (10, RED), (13, PURPLE)]:
    d = b[b.batch == m]; ax[1].scatter(d["PT08.S2(NMHC)"], d.conc_ppmv, s=3, alpha=.4, color=col, label=f"month {m}")
ax[1].set_xlabel("sensor S2 response"); ax[1].set_ylabel("benzene reference (µg/m³)"); ax[1].legend(fontsize=7, frameon=False, markerscale=3); ax[1].set_title("(b) Same sensor, different months", loc="left", fontsize=9)
mo = b.groupby("batch").agg(T=("T", "mean"), RH=("RH", "mean")); ax[2].plot(mo.index, mo["T"], "o-", color=RED, label="temperature (°C)"); a3 = ax[2].twinx(); a3.plot(mo.index, mo.RH, "s-", color=BLUE, label="RH (%)"); a3.grid(False)
ax[2].set_xlabel("Month (1 = Mar-2004)"); ax[2].set_ylabel("temperature (°C)", color=RED); a3.set_ylabel("relative humidity (%)", color=BLUE); ax[2].set_title("(c) Environmental conditions", loc="left", fontsize=9)
fig.suptitle("Figure 14. UCI Air Quality dataset: low-cost sensors with co-located reference analyser, temperature and humidity", x=.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .92)); fig.savefig(FIG / "fig_eda_air.png", dpi=200); plt.close(fig); print("ok")

# Experiment 1 on air quality (model comparison, normalised error, with/without environment)
import pandas as pd
S = pd.read_csv(FIG.parent / "exp1_summary_air.csv")
order = S[S["mode"] == "recalibrated"].sort_values("nmae").model.tolist()
fig, ax = plt.subplots(figsize=(11, 3.8)); x = np.arange(len(order)); w = .38
for i, (m, col, lab) in enumerate([("stale", RED, "Stale (March-2004 calibration only)"), ("recalibrated", BLUE, "Recalibrated on most recent earlier data")]):
    v = [S[(S["mode"] == m) & (S.model == k)].nmae.values[0] for k in order]; bars = ax.bar(x + (i - .5) * w, v, w, color=col, label=lab)
    for b_, vv in zip(bars, v): ax.text(b_.get_x() + b_.get_width() / 2, vv + .01, f"{vv:.2f}", ha="center", fontsize=7)
ax.set_xticks(x); ax.set_xticklabels([o.replace(" (", "\n(").replace(", no T/RH", "\nno T/RH") for o in order], fontsize=7); ax.set_ylabel("Normalised MAE, months 2-14 pooled"); ax.legend(frameon=False, fontsize=8)
ax.set_title("Figure 15. Air Quality: concentration estimation (4 reference targets), chronological evaluation", loc="left", fontsize=10, fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "fig_exp1_air.png", dpi=200); plt.close(fig); print("exp1 air ok")
