"""EDA + Experiment-1 figures."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from pipeline import load
ROOT = Path(__file__).resolve().parents[1]; FIG = ROOT / "reports" / "figures"
BLUE, ORANGE, GREEN, RED, GREY, PURPLE, TEAL = "#2a6fbb", "#e07b00", "#2a9d6f", "#c0392b", "#6b7280", "#7b5ea7", "#17808c"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})
df, feats = load()
GC = {"Ethanol": BLUE, "Ethylene": ORANGE, "Ammonia": GREEN, "Acetaldehyde": RED, "Acetone": PURPLE, "Toluene": TEAL}

# Fig 4: dataset composition + drift of the raw response
fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
ct = pd.crosstab(df.batch, df.gas); bot = np.zeros(len(ct))
for g in GC: ax[0].bar(ct.index, ct[g], bottom=bot, color=GC[g], label=g); bot += ct[g].values
ax[0].set_xlabel("Batch"); ax[0].set_ylabel("Samples"); ax[0].set_xticks(range(1, 11)); ax[0].legend(fontsize=7, frameon=False); ax[0].set_title("(a) Samples per batch and gas", loc="left", fontsize=9)
d = df[(df.gas == "Ethanol") & (df.conc_ppmv == 100)]
bp = [d[d.batch == b].s1_dR.values for b in range(1, 11)]
ax[1].boxplot([x if len(x) else [np.nan] for x in bp], positions=range(1, 11), widths=.6, medianprops=dict(color=RED), flierprops=dict(markersize=2))
ax[1].set_yscale("log"); ax[1].set_xlabel("Batch"); ax[1].set_ylabel("Sensor 1 response ΔR (a.u., log)"); ax[1].set_title("(b) Same stimulus (Ethanol, 100 ppmv), different batches", loc="left", fontsize=9)
Xs = StandardScaler().fit(df[df.batch == 1][feats]).transform(df[feats]); Z = PCA(2, random_state=0).fit(Xs[df.batch.values == 1]).transform(Xs)
sc = ax[2].scatter(Z[:, 0], Z[:, 1], c=df.batch, cmap="viridis", s=2, alpha=.5); ax[2].set_xlim(-60, 40) if False else None
ax[2].set_xlabel("PC1 (fitted on batch 1)"); ax[2].set_ylabel("PC2"); ax[2].set_title("(c) Input drift: all samples projected on batch-1 PCs", loc="left", fontsize=9)
lo, hi = np.percentile(Z, [1, 99], axis=0); ax[2].set_xlim(lo[0] * 1.3 if lo[0] < 0 else lo[0], hi[0] * 1.3); ax[2].set_ylim(lo[1] * 1.3, hi[1] * 1.3)
cb = plt.colorbar(sc, ax=ax[2]); cb.set_label("Batch")
fig.suptitle("Figure 4. UCI Dataset 270: composition and evidence of sensor drift", x=0.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .93)); fig.savefig(FIG / "fig_eda.png", dpi=200); plt.close(fig)

# Fig 5: Experiment 1
S = pd.read_csv(ROOT / "reports" / "exp1_summary.csv"); B = pd.read_csv(ROOT / "reports" / "exp1_by_batch.csv")
order = S[S["mode"] == "stale"].sort_values("nmae").model.tolist()
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.9), gridspec_kw=dict(width_ratios=[1, 1.15]))
x = np.arange(len(order)); w = .38
for i, (m, col, lab) in enumerate([("stale", RED, "Stale (batch-1 calibration)"), ("recalibrated", BLUE, "Recalibrated on previous batches")]):
    v = [S[(S["mode"] == m) & (S.model == k)].mae.values[0] for k in order]
    bars = ax[0].bar(x + (i - .5) * w, v, w, color=col, label=lab)
    for b_, vv in zip(bars, v): ax[0].text(b_.get_x() + b_.get_width() / 2, vv + 2, f"{vv:.0f}", ha="center", fontsize=7)
ax[0].set_xticks(x); ax[0].set_xticklabels([o.replace(" (", "\n(").replace("Gradient Boosting","Gradient\nBoosting").replace("Random Forest","Random\nForest") for o in order], fontsize=7); ax[0].set_ylabel("MAE (ppmv), batches 2-10 pooled"); ax[0].legend(frameon=False, fontsize=8)
ax[0].set_title("(a) Concentration error by model", loc="left", fontsize=9)
for m, ls in [("stale", "--"), ("recalibrated", "-")]:
    d = B[(B["mode"] == m) & (B.model == "Random Forest")]; ax[1].plot(d.batch, d.nmae, ls, marker="o", color=RED if m == "stale" else BLUE, label=f"Random Forest, {m}")
    d = B[(B["mode"] == m) & (B.model == "Ridge")]; ax[1].plot(d.batch, d.nmae, ls, marker="s", color=GREY, alpha=.7, label=f"Ridge, {m}")
ax[1].set_xlabel("Test batch"); ax[1].set_ylabel("Normalised MAE"); ax[1].legend(frameon=False, fontsize=7); ax[1].set_title("(b) Error per batch (normalised by gas scale)", loc="left", fontsize=9)
fig.suptitle("Figure 5. Experiment 1: concentration estimation under drift (chronological evaluation)", x=0.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .93)); fig.savefig(FIG / "fig_exp1.png", dpi=200); plt.close(fig)
print("eda ok")
