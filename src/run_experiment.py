"""Full chronological evaluation. Produces results/*.json|csv used by the report, figures and dashboard."""
import json, pickle, itertools, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, precision_recall_fscore_support
from config import *
from pipeline import load, make_windows, observed_error
from risk import *
from policy import *

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "reports"; OUT.mkdir(exist_ok=True)
df, feats = load(); df = make_windows(df)
C = pickle.load(open(ROOT / "models" / f"cache{SUFFIX}.pkl", "rb")); T, bw = C["T"], C["bw"]; win_n = C["win_n"]
E = T["E"]; nwin = T["nwin"]
def wr(b0, b1): w = np.where((bw >= b0) & (bw <= b1))[0]; return int(w[0]), int(w[-1])

OBS_CACHE = {}
def get_obs(frac, seed):
    k = (frac, seed)
    if k not in OBS_CACHE: OBS_CACHE[k] = observed_error(df, T, frac, seed)
    return OBS_CACHE[k]
def obs_pack(seed):
    (o_r, n_r), (o_m, n_m) = get_obs(REF_FRAC_ROUTINE, seed), get_obs(REF_FRAC_MONITOR, 1000 + seed)
    return dict(R=o_r, M=o_m), dict(R=n_r, M=n_m)

def mean_boot(vals_by_start, nb=2000, seed=1):
    v = np.asarray(vals_by_start, float); rng = np.random.RandomState(seed)
    bs = [v[rng.randint(0, len(v), len(v))].mean() for _ in range(nb)]
    return float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))

def run_split(name, tau_q=TAU_Q, cost_scen=None, verbose=True, traces_only=None):
    sp = SPLITS[name]; tr, va, te = wr(*sp["train"]), wr(*sp["val"]), wr(*sp["test"])
    fresh = np.array([E[k - 1, k] for k in range(max(tr[0], 1), tr[1] + 1)])
    tau = float(np.percentile(fresh, tau_q))      # fixed from TRAINING period only
    R = dict(split=name, tau=tau, tau_q=tau_q, windows=dict(train=tr, val=va, test=te), fresh_median_train=float(np.median(fresh)))
    # ---------------- risk models (train period only) ----------------
    Xs, ys = [], []
    for sd in (100, 101, 102):
        o, n = get_obs(REF_FRAC_ROUTINE, sd); X, y, _ = build_rows(T, o, n, tr[0], tr[1], tau); Xs.append(X); ys.append(y)
    Xtr, ytr = np.vstack(Xs), np.concatenate(ys)
    R["train_rows"], R["train_prev"] = int(len(ytr)), float(ytr.mean())
    variants = {"full": ("hgb", None), "logistic": ("logit", None),
                "no_obs": ("hgb", cols_without("obs")), "no_labelfree": ("hgb", cols_without("uncertainty", "shift")),
                "no_age": ("hgb", cols_without("age")), "no_uncertainty": ("hgb", cols_without("uncertainty")),
                "no_shift": ("hgb", cols_without("shift"))}
    models = {k: make_model(kind, cols).fit(Xtr, ytr) for k, (kind, cols) in variants.items()}
    if traces_only is not None:      # fast path: rebuild traces from already-tuned configs (no grid search)
        memo0 = {}
        def risk0(x):
            v = feat_vector(x.hist, x.age); kk = v.tobytes()
            if kk not in memo0: memo0[kk] = float(models["full"].proba(v)[0])
            return memo0[kk]
        shv = np.concatenate([T["SH"][c, c + 1:va[1] + 1] for c in range(max(va[0] - 1, 0), va[1])])
        def build(g, cfg):
            if g.startswith("A."): return FixedInterval(int(cfg.split("=")[1]))
            if g.startswith("B."):
                q = [x for x in np.quantile(shv, [.5, .6, .7, .8, .9, .95]) if f"thr={x:.2f}" == cfg][0]; return RawShiftThreshold(q)
            if g.startswith("C."):
                kk, mm = [float(p.split("=")[1]) for p in cfg.split(",")]; return ErrorThreshold(kk, int(mm))
            if g.startswith("D."):
                d_ = dict(p.split("=") for p in cfg.split(",")); return Proposed(risk0, float(d_["thR"]), float(d_["thV"]), int(d_["m"]))
            return NoRecal()
        traces = {}; s0 = list(range(max(te[0] - 1, 0), te[1] - 10, 4))[0]; OB, NR = obs_pack(0)
        for g in ["A. Fixed interval", "B. Raw-response threshold", "C. Error threshold (reactive)", "D. Reliability-aware (proposed)", "Never recalibrate"]:
            cfg = traces_only[g]; r_ = simulate(build(g, cfg), T, OB, NR, tau, s0, te[1], win_n=win_n, trace=True); traces[g] = dict(cfg=cfg, trace=r_["trace"], s0=s0)
        return traces
    # ---------------- risk-model evaluation on frozen trajectories (val & test) ----------------
    def eval_rows(rng_, models_, seeds=range(5)):
        res = {}
        for k, m in models_.items():
            ap, br, f1, pr, rc, apo = [], [], [], [], [], []
            for sd in seeds:
                o, n = get_obs(REF_FRAC_ROUTINE, sd); X, y, mt = build_rows(T, o, n, rng_[0], rng_[1], tau)
                p = m.proba(X); ap.append(average_precision_score(y, p)); br.append(brier_score_loss(y, p))
                cur = E[mt[:, 0], mt[:, 1]] <= tau       # onset subset: error currently within tolerance
                apo.append(average_precision_score(y[cur], p[cur]) if y[cur].sum() > 0 else np.nan); prev_o = float(y[cur].mean()); n_o = int(cur.sum())
                a, b, c_, _ = precision_recall_fscore_support(y, p >= 0.5, average="binary", zero_division=0)
                pr.append(a); rc.append(b); f1.append(c_)
            res[k] = dict(pr_auc_onset=float(np.nanmean(apo)), prevalence_onset=prev_o, n_onset=n_o, pr_auc=float(np.mean(ap)), brier=float(np.mean(br)), precision=float(np.mean(pr)), recall=float(np.mean(rc)), f1=float(np.mean(f1)), prevalence=float(y.mean()), n=int(len(y)))
        return res
    R["risk_val"], R["risk_test"] = eval_rows(va, models), eval_rows(te, models)
    # simple predictors for context: observed-error-above-tau and age-only
    base = {}
    for nm, fn in {"reactive: last observed error > tau": lambda X: np.nan_to_num(X[:, 1] > tau, nan=0).astype(float),
                   "age only (windows since calibration)": lambda X: X[:, 0] / X[:, 0].max()}.items():
        ap, br, apo = [], [], []
        for sd in range(5):
            o, n = get_obs(REF_FRAC_ROUTINE, sd); X, y, mt_ = build_rows(T, o, n, te[0], te[1], tau); p = fn(X)
            ap.append(average_precision_score(y, p)); br.append(brier_score_loss(y, np.clip(p, 0, 1)))
            cur = E[mt_[:, 0], mt_[:, 1]] <= tau; apo.append(average_precision_score(y[cur], p[cur]) if y[cur].sum() > 0 else np.nan)
        base[nm] = dict(pr_auc=float(np.mean(ap)), brier=float(np.mean(br)), pr_auc_onset=float(np.nanmean(apo)))
    R["risk_test_baselines"] = base
    # lead time on test frozen trajectories (alert threshold 0.5)
    leads, miss = [], 0
    for sd in range(5):
        o, n = get_obs(REF_FRAC_ROUTINE, sd)
        for c in range(max(te[0] - 1, 0), te[1] - 2):
            ks = [k for k in range(c + 1, te[1] + 1) if E[c, k] > tau]
            if not ks or ks[0] <= c + 1: continue
            kstar = ks[0]; hist = []; alert = None
            for k in range(c + 1, kstar):
                hist.append((o[c, k], n[c, k], T["SP"][c, k], T["DI"][c, k], T["SH"][c, k]))
                if models["full"].proba(feat_vector(hist, k - c))[0] >= 0.5: alert = k; break
            if alert is None: miss += 1
            else: leads.append(kstar - alert)
    R["lead"] = dict(n_cross=len(leads) + miss, detected=len(leads), median_lead_windows=float(np.median(leads)) if leads else None, mean_lead_windows=float(np.mean(leads)) if leads else None)
    # ---------------- policy simulation ----------------
    memo = {}
    def mk_risk(key):
        m = models[key]
        def f(x):
            v = feat_vector(x.hist, x.age); kk = (key, v.tobytes())
            if kk not in memo: memo[kk] = float(m.proba(v)[0])
            return memo[kk]
        return f
    def starts(rng_): return list(range(max(rng_[0] - 1, 0), rng_[1] - 10, 4))
    def run_cfg(policy, rng_, seeds=range(5), trace=False):
        out = []
        for s0 in starts(rng_):
            row = []
            for sd in seeds:
                OB, NR = obs_pack(sd); row.append(simulate(policy, T, OB, NR, tau, s0, rng_[1], win_n=win_n, trace=trace))
            out.append(row)
        return out                                   # [start][seed] -> dict
    def counts(res):
        keys = ["recal_per100", "verifies", "monitors", "oot_frac", "unnecessary", "n_recal", "mean_err", "n"]
        per_start = []
        for row in res: per_start.append({k: float(np.mean([r[k] for r in row])) for k in keys})
        return per_start
    def cost_of(c, sc):
        n = c["n"]; return (c["n_recal"] * sc["recal"] + c["verifies"] * sc["verify"] + c["monitors"] * sc["monitor"] + c["oot_frac"] * n * sc["oot"]) / n
    grids = {
        "A. Fixed interval": [(f"N={N}", (lambda N=N: FixedInterval(N))) for N in (2, 3, 5, 8, 12, 20, 30)],
        "B. Raw-response threshold": [(f"thr={q:.2f}", (lambda q=q: RawShiftThreshold(q))) for q in np.quantile(np.concatenate([T["SH"][c, c + 1:va[1] + 1] for c in range(max(va[0] - 1, 0), va[1])]), [.5, .6, .7, .8, .9, .95])],
        "C. Error threshold (reactive)": [(f"k={k},m={m}", (lambda k=k, m=m: ErrorThreshold(k, m))) for k in (0.8, 1.0, 1.25, 1.5) for m in (1, 2)],
        "D. Reliability-aware (proposed)": [(f"thR={a},thV={b},m={m}", (lambda a=a, b=b, m=m: Proposed(mk_risk("full"), a, b, m)))
                                           for a in (.5, .6, .7, .8, .9, .95) for b in (.15, .3, .45, .6, .75, 1.01) for m in (1, 2, 3) if b < a or b > 1],
        "Never recalibrate": [("-", NoRecal)], "Recalibrate every window": [("-", EveryWindow)],
    }
    abl = {f"D-{k}": [(f"thR={a},thV={b},m={m}", (lambda a=a, b=b, m=m, k=k: Proposed(mk_risk(k), a, b, m)))
                       for a in (.5, .7, .9, .95) for b in (.15, .3, .6, 1.01) for m in (1, 2, 3) if b < a or b > 1] for k in ("logistic", "no_obs", "no_labelfree", "no_age", "no_uncertainty", "no_shift")}
    abl["D-no_verify_persist"] = [(f"thR={a}", (lambda a=a: Proposed(mk_risk("full"), a, a, 1, use_verify=False, use_persist=False))) for a in (.3, .4, .5, .6, .7, .8, .9)]
    allg = {**grids, **abl}
    val_c, te_c = {}, {}
    t0 = time.time()
    for g, cfgs in allg.items():
        val_c[g] = {nm: counts(run_cfg(f(), va)) for nm, f in cfgs}
        te_c[g] = {nm: counts(run_cfg(f(), te)) for nm, f in cfgs}
        if verbose: print(f"  [{name}] {g}: {len(cfgs)} cfgs, {time.time()-t0:.0f}s", flush=True)
    def pick(g, sc):
        best = min(val_c[g], key=lambda nm: (np.mean([cost_of(c, sc) for c in val_c[g][nm]]), np.mean([c["recal_per100"] for c in val_c[g][nm]])))
        return best
    scen_grid = [dict(recal=r, verify=COSTS["verify"] * r / 10, monitor=COSTS["monitor"] * r / 10, oot=o) for r in (5, 10, 20) for o in (0.5, 1, 2, 4)]
    tab = []
    for sc in scen_grid:
        for g in allg:
            nm = pick(g, sc); cs = te_c[g][nm]; per_start = [cost_of(c, sc) for c in cs]
            m, lo, hi = mean_boot(per_start)
            tab.append(dict(split=name, c_recal=sc["recal"], c_oot=sc["oot"], policy=g, config=nm, cost=m, ci_lo=lo, ci_hi=hi,
                            recal_per100=float(np.mean([c["recal_per100"] for c in cs])), oot_pct=100 * float(np.mean([c["oot_frac"] for c in cs])),
                            verifies_per100=100 * float(np.mean([c["verifies"] / c["n"] for c in cs])),
                            unnecessary_pct=100 * float(np.sum([c["unnecessary"] for c in cs]) / max(np.sum([c["n_recal"] for c in cs]), 1e-9)),
                            mean_err=float(np.mean([c["mean_err"] for c in cs]))))
    R["policy_table"] = tab
    # paired difference proposed vs best baseline (base scenario)
    sc0 = dict(COSTS)
    base_names = [g for g in grids if g[0] in "ABC"]
    bests = {g: pick(g, sc0) for g in base_names}; best_base = min(base_names, key=lambda g: np.mean([cost_of(c, sc0) for c in te_c[g][bests[g]]]))
    dn = pick("D. Reliability-aware (proposed)", sc0)
    diff = [cost_of(a, sc0) - cost_of(b, sc0) for a, b in zip(te_c["D. Reliability-aware (proposed)"][dn], te_c[best_base][bests[best_base]])]
    R["paired"] = dict(best_baseline=best_base, mean_diff=mean_boot(diff), proposed_cfg=dn, baseline_cfg=bests[best_base])
    # base-scenario traces for dashboard / figures (first test start, seed 0)
    traces = {}
    s0 = starts(te)[0]
    for g in base_names + ["D. Reliability-aware (proposed)", "Never recalibrate"]:
        nm = pick(g, sc0); f = dict(allg[g])[nm]; OB, NR = obs_pack(0)
        r = simulate(f(), T, OB, NR, tau, s0, te[1], win_n=win_n, trace=True); traces[g] = dict(cfg=nm, trace=r["trace"], s0=s0)
    R["traces"] = traces
    # val picks (for transparency)
    R["tuned_on_val"] = {g: pick(g, sc0) for g in allg}
    return R

if __name__ == "__main__":
    splits = sys.argv[1:] or ["A", "B"]
    allR = {}
    for s in splits:
        allR[s] = run_split(s)
    # tolerance sensitivity (split A, base costs): re-fit everything with different tau multipliers
    sens = []
    for tm in (90, 95, 99):
        Rt = run_split("A", tau_q=tm, verbose=False) if "A" in splits else None
        if Rt:
            for r in Rt["policy_table"]:
                if r["c_recal"] == 10 and r["c_oot"] == 2: sens.append(dict(tau_q=tm, tau=Rt["tau"], **r))
    allR["tau_sensitivity"] = sens
    json.dump(allR, open(OUT / f"results{SUFFIX}.json", "w"), indent=1, default=float)
    print("saved")
