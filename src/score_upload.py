"""Score a user-supplied CSV for sensor drift / reliability.

Two levels of evidence (be honest about which one you have):
  1. Reference-free shift check: how far the sensor responses of each later window are from the baseline period.
     Detects sudden jumps / dead sensors; cannot prove slow drift (our experiments: weak correlation with true error).
  2. Reference-based check (needs some reference values): fit a model on the baseline period, predict later rows,
     compare with the reference where available -> normalised MAE per window vs tolerance tau -> recommendation.
"""
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor


def score(df, sensor_cols, ref_col=None, env_cols=(), time_col=None, baseline_frac=0.3, window=None, tau=None, min_ref=6):
    d = df.copy()
    if time_col and time_col in d:
        d[time_col] = pd.to_datetime(d[time_col], errors="coerce"); d = d.sort_values(time_col)
    d = d.reset_index(drop=True)
    feats = list(sensor_cols) + list(env_cols)
    d = d.dropna(subset=list(sensor_cols)).reset_index(drop=True)
    n = len(d)
    if n < 40: raise ValueError("Need at least 40 rows.")
    nb = max(int(n * baseline_frac), 20)
    window = window or max(10, (n - nb) // 10)
    out = {"n_rows": n, "n_baseline": nb, "window": window, "span": None}
    if time_col and d[time_col].notna().all():
        out["span"] = str(d[time_col].iloc[-1] - d[time_col].iloc[0])
    base = d.iloc[:nb]; mu = base[list(sensor_cols)].mean(); sd = base[list(sensor_cols)].std().replace(0, np.nan).fillna(1)
    rows = []
    for k, s in enumerate(range(nb, n, window)):
        w = d.iloc[s:s + window]
        if len(w) < max(5, window // 2): continue
        z = ((w[list(sensor_cols)].mean() - mu) / sd).abs()
        rows.append({"window": k, "start": int(s), "shift_z_max": float(z.max()), "worst_sensor": z.idxmax()})
    W = pd.DataFrame(rows)
    out["has_reference"] = False
    if ref_col and ref_col in d and d[ref_col].notna().sum() >= 0:
        has = d[ref_col].notna()
        tr = base[base[ref_col].notna()]
        if len(tr) >= 30 and has.iloc[nb:].sum() >= min_ref:
            m = RandomForestRegressor(n_estimators=100, min_samples_leaf=2, max_features=0.33, random_state=0, n_jobs=-1).fit(tr[feats], tr[ref_col])
            scale = float(np.median(np.abs(tr[ref_col])) or 1.0)
            # tolerance: 95th pct of out-of-bag-free proxy = error on the last third of baseline (model fit on the first two thirds)
            if tau is None:
                cut = int(len(tr) * 2 / 3); m2 = RandomForestRegressor(n_estimators=100, min_samples_leaf=2, max_features=0.33, random_state=0, n_jobs=-1).fit(tr[feats].iloc[:cut], tr[ref_col].iloc[:cut])
                e = np.abs(m2.predict(tr[feats].iloc[cut:]) - tr[ref_col].iloc[cut:].values) / scale
                tau = float(np.quantile(e, 0.95)) if len(e) else None
            errs = []
            for r in rows:
                w = d.iloc[r["start"]:r["start"] + window]; wr = w[w[ref_col].notna()]
                errs.append((float(np.mean(np.abs(m.predict(wr[feats]) - wr[ref_col].values)) / scale), len(wr)) if len(wr) >= 3 else (np.nan, len(wr)))
            W["nmae"] = [e[0] for e in errs]; W["n_ref"] = [e[1] for e in errs]
            out.update(has_reference=True, tau=tau, scale=scale)
    def rec(r):
        if out["has_reference"] and not np.isnan(r.get("nmae", np.nan)):
            return "recalibrate" if r["nmae"] > out["tau"] else ("monitor" if r["nmae"] > 0.8 * out["tau"] else "continue")
        if out["has_reference"]: return "verify (too few reference values in this window)"
        return "verify (shift only)" if r["shift_z_max"] > 3 else "continue (no reference: cannot confirm)"
    if len(W): W["recommendation"] = W.apply(rec, axis=1)
    out["windows"] = W
    return out
