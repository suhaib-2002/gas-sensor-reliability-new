import json, pickle
from config import SUFFIX
OFF = 0 if SUFFIX == '' else 4
N6, N7, N8, N9 = 6 + OFF, 7 + OFF, 8 + OFF, 9 + OFF
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]; FIG = ROOT / "reports" / "figures"
BLUE, ORANGE, GREEN, RED, GREY, PURPLE, TEAL = "#2a6fbb", "#e07b00", "#2a9d6f", "#c0392b", "#6b7280", "#7b5ea7", "#17808c"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})
R = json.load(open(ROOT / "reports" / f"results{SUFFIX}.json")); C = pickle.load(open(ROOT / "models" / f"cache{SUFFIX}.pkl", "rb")); E = C["T"]["E"]; bw = C["bw"]
PC = {"A. Fixed interval": GREY, "B. Raw-response threshold": PURPLE, "C. Error threshold (reactive)": TEAL, "D. Reliability-aware (proposed)": ORANGE, "Never recalibrate": RED}
SHORT = {"A. Fixed interval": "A Fixed\ninterval", "B. Raw-response threshold": "B Raw-resp.\nthreshold", "C. Error threshold (reactive)": "C Error thr.\n(reactive)", "D. Reliability-aware (proposed)": "D Proposed", "Never recalibrate": "Never\nrecalibrate"}

def shade(ax, n):
    for b in range(1, int(bw.max()) + 1):
        w = np.where(bw == b)[0]
        if b % 2 == 0: ax.axvspan(w[0] - .5, w[-1] + .5, color="#000", alpha=.04)
    ax.set_xlim(0, n - 1)

# Fig 6: drift of error of frozen models
fig, ax = plt.subplots(figsize=(11.5, 3.9)); tau = R["A"]["tau"]; n = len(bw)
for c, col in zip([5, 20, 40, 60, 80, 100], [BLUE, TEAL, GREEN, ORANGE, PURPLE, RED]):
    k = np.arange(c + 1, n); ax.plot(k, E[c, c + 1:], color=col, lw=1.4, label=f"calibrated at window {c} (batch {bw[c]})"); ax.plot([c], [0.02], "^", color=col, ms=7)
ax.axhline(tau, color="k", ls="--", lw=1); ax.text(n - 1, tau * 1.03, f"tolerance τ = {tau:.2f}", ha="right", fontsize=8)
shade(ax, n); ax.set_xlabel("Monitoring window (shaded bands: alternate batches)"); ax.set_ylabel("Normalised MAE of frozen model"); ax.set_ylim(0, 1.6); ax.legend(frameon=False, fontsize=7.5, ncol=2, loc="upper left")
ax.set_title(f"Figure {N6}. Error of a frozen concentration model grows irregularly after calibration (Random Forest, Split A tolerance)", loc="left", fontsize=10, fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / f"fig_error_drift{SUFFIX}.png", dpi=200); plt.close(fig)

# Fig 7: risk model
fig, ax = plt.subplots(1, 2, figsize=(12, 3.9), sharey=True)
names = [("full", "Full\n(HGB)"), ("logistic", "Logistic"), ("no_obs", "−ref.\nerror"), ("no_labelfree", "−label-free"), ("no_age", "−age"), ("no_uncertainty", "−uncert."), ("no_shift", "−shift")]
for a, sp in zip(ax, "AB"):
    r = R[sp]; v = [r["risk_test"][k]["pr_auc_onset"] for k, _ in names] + [r["risk_test_baselines"]["reactive: last observed error > tau"]["pr_auc_onset"], r["risk_test_baselines"]["age only (windows since calibration)"]["pr_auc_onset"]]
    lab = [l for _, l in names] + ["Last obs.\nerror > τ", "Age\nonly"]; cols = [ORANGE] + [BLUE] * 6 + [GREY, GREY]
    a.bar(range(len(v)), v, color=cols)
    for i, x in enumerate(v): a.text(i, x + .01, f"{x:.2f}", ha="center", fontsize=7)
    a.axhline(r["risk_test"]["full"]["prevalence_onset"], color=RED, ls="--", lw=1); a.text(-.4, r["risk_test"]["full"]["prevalence_onset"] - .035, "chance = prevalence", ha="left", fontsize=7, color=RED)
    a.set_xticks(range(len(v))); a.set_xticklabels(lab, fontsize=7); a.set_title(f"Split {sp}: test windows {r['windows']['test'][0]}-{r['windows']['test'][1]}", loc="left", fontsize=9)
ax[0].set_ylabel("PR-AUC, onset subset (test)")
fig.suptitle(f"Figure {N7}. Predicting tolerance exceedance within H=3 windows when error is currently within tolerance", x=.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .92)); fig.savefig(FIG / f"fig_risk{SUFFIX}.png", dpi=200); plt.close(fig)

# Fig 8: policy costs (base scenario) + winner map
fig, ax = plt.subplots(1, 3, figsize=(14, 4), gridspec_kw=dict(width_ratios=[1.2, 1.2, 1.2]))
for a, sp in zip(ax[:2], "AB"):
    t = pd.DataFrame(R[sp]["policy_table"]); t = t[(t.c_recal == 10) & (t.c_oot == 2) & t.policy.isin(PC)]
    for i, p in enumerate(PC):
        row = t[t.policy == p].iloc[0]; a.bar(i, row.cost, color=PC[p]); a.errorbar(i, row.cost, yerr=[[row.cost - row.ci_lo], [row.ci_hi - row.cost]], color="k", capsize=3, lw=1)
        a.text(i, row.ci_hi + .03, f"{row.cost:.2f}", ha="center", fontsize=7.5)
    a.set_xticks(range(len(PC))); a.set_xticklabels([SHORT[p] for p in PC], fontsize=7); a.set_title(f"Split {sp}: simulated cost per window (95% CI over start points)", loc="left", fontsize=8.5); a.set_ylim(0, 1.7)
ax[0].set_ylabel("Cost per window (relative units)")
t = pd.DataFrame(R["A"]["policy_table"]); t = t[t.policy.isin(PC)]
piv = t.pivot_table(index="c_recal", columns="c_oot", values="cost", aggfunc="first")
win = t.loc[t.groupby(["c_recal", "c_oot"]).cost.idxmin()].set_index(["c_recal", "c_oot"]).policy
cm = {p: i for i, p in enumerate(PC)}; M = np.array([[cm[win[(cr, co)]] for co in [0.5, 1, 2, 4]] for cr in [5, 10, 20]])
from matplotlib.colors import ListedColormap
ax[2].imshow(M, cmap=ListedColormap(list(PC.values())), vmin=-.5, vmax=4.5, aspect="auto")
for i, cr in enumerate([5, 10, 20]):
    for j, co in enumerate([0.5, 1, 2, 4]): ax[2].text(j, i, SHORT[win[(cr, co)]].split("\n")[0], ha="center", va="center", color="white", fontsize=8, fontweight="bold")
ax[2].set_xticks(range(4)); ax[2].set_xticklabels([0.5, 1, 2, 4]); ax[2].set_yticks(range(3)); ax[2].set_yticklabels([5, 10, 20]); ax[2].grid(False)
ax[2].set_xlabel("cost per out-of-tolerance window"); ax[2].set_ylabel("cost of one recalibration"); ax[2].set_title("Split A: lowest-cost policy by cost scenario", loc="left", fontsize=8.5)
fig.suptitle(f"Figure {N8}. Policy comparison on held-out test batches (thresholds tuned on validation only; costs are simulated)", x=.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .92)); fig.savefig(FIG / f"fig_policy{SUFFIX}.png", dpi=200); plt.close(fig)

# Fig 9: test-period traces
fig, axs = plt.subplots(3, 1, figsize=(11.5, 6.6), sharex=True)
for a, g in zip(axs, ["C. Error threshold (reactive)", "D. Reliability-aware (proposed)", "Never recalibrate"]):
    tr = pd.DataFrame(R["A"]["traces"][g]["trace"]); a.plot(tr.t, tr.E, color=PC[g], lw=1.6); a.axhline(tau, color="k", ls="--", lw=1)
    rc = tr[tr.action == "recalibrate"]; a.plot(rc.t, rc.E, "v", color="k", ms=8, label="recalibrate")
    a.fill_between(tr.t, tau, tr.E, where=tr.E > tau, color=RED, alpha=.2)
    a.set_title(f"{g}  [{R['A']['traces'][g]['cfg']}]   recalibrations: {len(rc)}, windows above τ: {(tr.E > tau).sum()}/{len(tr)}", loc="left", fontsize=8.5); a.set_ylabel("error"); a.legend(frameon=False, fontsize=7, loc="upper left")
axs[-1].set_xlabel("Monitoring window (test period, Split A, seed 0)")
fig.suptitle(f"Figure {N9}. Test-period behaviour: true error of the deployed model (red = above tolerance)", x=.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig(FIG / f"fig_traces{SUFFIX}.png", dpi=200); plt.close(fig)
print("ok")
