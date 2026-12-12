"""Experiment 3 - SensEURCity (Antwerp): calibrate at the first co-location, deploy for ~8 months without reference,
verify at the second co-location.  Per unit and per target (NO2, CO, NO):

  fresh        : model calibrated on the first 28 days of co-location 1, tested on the rest of co-location 1
  stale        : the same model tested on co-location 2 (after the deployment period), days 15+
  recalibrated : model re-fitted on the first 14 days of co-location 2, tested on days 15+
Tolerance tau = 95th percentile of 72-hour-window normalised error of the 'fresh' model over all units (pre-declared rule).
Also: how many reference hours does a 'verify' check need to classify a unit correctly, and do label-free indicators
(input shift, model disagreement) track the error?"""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "data" / "raw_senseur"
FEATS = ["NO2_B43F_P1", "NO_B4_P1", "CO_A4_P1", "SHT31TE", "SHT31HE", "Absolute_humidity"]   # the release has no O3 sensor signal (flag only)
TARGETS = {"NO2": "Ref.NO2", "CO": "Ref.CO_ppm", "NO": "Ref.NO"}
CAL_H, RECAL_H, WIN_H = 28 * 24, 14 * 24, 72
rng = np.random.RandomState(0)

md = pd.read_csv(RAW / "antwerp_dates_selected.csv").set_index("ASEs")
for c in ["First_Col_Start", "First_Col_End", "Second_Col_Start", "Second_Col_End"]: md[c] = pd.to_datetime(md[c], utc=True)

def load_unit(u):
    d = pd.read_csv(RAW / "hourly" / f"Antwerp_{u}_hourly.csv", parse_dates=["hour"]); d["hour"] = pd.to_datetime(d.hour, utc=True)
    return d[d["Location.ID"] == "ANT_REF_R801"].dropna(subset=FEATS).reset_index(drop=True)

def fit(X, y):
    return (RandomForestRegressor(100, min_samples_leaf=3, max_features=0.5, random_state=0, n_jobs=-1).fit(X, y),
            make_pipeline(StandardScaler(), Ridge(1.0)).fit(X, y))

def win_err(t, err, scale):
    w = ((t - t.min()) / pd.Timedelta(hours=WIN_H)).astype(int)
    return pd.Series(err / scale).groupby(w.values).agg(["mean", "size"]).query("size >= 12")["mean"]

res = {}; per_unit = []
for tname, ref in TARGETS.items():
    rows = []; fresh_w = []
    for u in md.index.astype(str):
        try: d = load_unit(u)
        except FileNotFoundError: continue
        d = d.dropna(subset=[ref])
        p1 = d[(d.hour >= md.loc[u, "First_Col_Start"]) & (d.hour <= md.loc[u, "First_Col_End"])]
        p3 = d[(d.hour >= md.loc[u, "Second_Col_Start"]) & (d.hour <= md.loc[u, "Second_Col_End"])]
        if len(p1) < CAL_H + 200 or len(p3) < RECAL_H + 200: continue
        cal, fresh = p1.iloc[:CAL_H], p1.iloc[CAL_H:]
        t0 = p3.hour.min(); rec = p3[p3.hour < t0 + pd.Timedelta(hours=RECAL_H)]; test3 = p3[p3.hour >= t0 + pd.Timedelta(hours=RECAL_H)]
        scale = float(p1[ref].median())
        rf, rd = fit(cal[FEATS].values, cal[ref].values); rf2, rd2 = fit(rec[FEATS].values, rec[ref].values)
        e = {}
        for nm, dd, m_rf, m_rd in [("fresh", fresh, rf, rd), ("stale", test3, rf, rd), ("recal", test3, rf2, rd2)]:
            pr, pd_ = m_rf.predict(dd[FEATS].values), m_rd.predict(dd[FEATS].values)
            e[nm] = dict(rf=np.abs(pr - dd[ref].values), ridge=np.abs(pd_ - dd[ref].values), dis=np.abs(pr - pd_) / scale)
        mu, sd = cal[FEATS].mean().values, cal[FEATS].std().values + 1e-9
        shift = np.median(np.abs((test3[FEATS].values - mu) / sd), axis=1)
        wf = win_err(fresh.hour, e["fresh"]["rf"], scale); fresh_w.append(wf.values)
        rows.append(dict(unit=u, target=tname, scale=scale, n_cal=len(cal), n_fresh=len(fresh), n_rec=len(rec), n_test3=len(test3),
                         days_between=(t0 - cal.hour.max()).days,
                         mae_fresh=e["fresh"]["rf"].mean(), mae_stale=e["stale"]["rf"].mean(), mae_recal=e["recal"]["rf"].mean(),
                         mae_fresh_ridge=e["fresh"]["ridge"].mean(), mae_stale_ridge=e["stale"]["ridge"].mean(), mae_recal_ridge=e["recal"]["ridge"].mean(),
                         shift=float(shift.mean()), disagree=float(e["stale"]["dis"].mean()),
                         _e=e, _t3=test3, _rec=rec, _ref=ref, _shift_series=shift))
    tau = float(np.percentile(np.concatenate(fresh_w), 95))
    # window-level error of stale / recal and exceedance
    for r in rows:
        sc = r["scale"]
        ws = win_err(r["_t3"].hour, r["_e"]["stale"]["rf"], sc); wr = win_err(r["_t3"].hour, r["_e"]["recal"]["rf"], sc); wf = win_err(r["_t3"].hour, r["_e"]["fresh"]["rf"][:0], sc) if False else None
        r["nmae_fresh"], r["nmae_stale"], r["nmae_recal"] = r["mae_fresh"] / sc, r["mae_stale"] / sc, r["mae_recal"] / sc
        r["win_exceed_stale"], r["win_exceed_recal"] = float((ws > tau).mean()), float((wr > tau).mean())
        r["needs_recal"] = bool(ws.median() > tau)
    # verification-sample-size analysis: n random reference hours from the first 14 days of co-location 2
    ver = {}
    for n in (6, 12, 24, 48, 96, 168):
        agree, est_err = [], []
        for r in rows:
            sc = r["scale"]; rec = r["_rec"]; truth = r["needs_recal"]
            rf = None
            # error of the (stale) calibration-1 model on the verification hours
            m_rf, _ = fit(load_unit(r["unit"]).dropna(subset=[r["_ref"]]).pipe(lambda d: d[(d.hour >= md.loc[r["unit"], "First_Col_Start"]) & (d.hour <= md.loc[r["unit"], "First_Col_End"])]).iloc[:CAL_H][FEATS].values,
                          load_unit(r["unit"]).dropna(subset=[r["_ref"]]).pipe(lambda d: d[(d.hour >= md.loc[r["unit"], "First_Col_Start"]) & (d.hour <= md.loc[r["unit"], "First_Col_End"])]).iloc[:CAL_H][r["_ref"]].values)
            err_all = np.abs(m_rf.predict(rec[FEATS].values) - rec[r["_ref"]].values) / sc
            for _ in range(200):
                idx = rng.choice(len(err_all), size=min(n, len(err_all)), replace=False); est = err_all[idx].mean()
                agree.append((est > tau) == truth); est_err.append(abs(est - err_all.mean()))
        ver[n] = dict(agreement=float(np.mean(agree)), mean_abs_error_of_estimate=float(np.mean(est_err)))
    # indicator vs error (window level pooled, and unit level)
    wl_s, wl_e = [], []
    for r in rows:
        t3 = r["_t3"]; w = ((t3.hour - t3.hour.min()) / pd.Timedelta(hours=WIN_H)).astype(int).values
        df_ = pd.DataFrame(dict(w=w, sh=r["_shift_series"], er=r["_e"]["stale"]["rf"] / r["scale"])).groupby("w").agg(sh=("sh", "mean"), er=("er", "mean"), n=("er", "size")).query("n >= 12")
        wl_s += df_.sh.tolist(); wl_e += df_.er.tolist()
    rho_win = spearmanr(wl_s, wl_e)[0]; rho_unit = spearmanr([r["shift"] for r in rows], [r["nmae_stale"] for r in rows])[0]
    rho_unit_dis = spearmanr([r["disagree"] for r in rows], [r["nmae_stale"] for r in rows])[0]
    res[tname] = dict(tau=tau, n_units=len(rows), verification=ver, rho_shift_window=float(rho_win), rho_shift_unit=float(rho_unit), rho_disagree_unit=float(rho_unit_dis),
                      pct_units_need_recal=100 * float(np.mean([r["needs_recal"] for r in rows])),
                      median=dict(fresh=float(np.median([r["nmae_fresh"] for r in rows])), stale=float(np.median([r["nmae_stale"] for r in rows])), recal=float(np.median([r["nmae_recal"] for r in rows]))),
                      win_exceed_stale=float(np.mean([r["win_exceed_stale"] for r in rows])), win_exceed_recal=float(np.mean([r["win_exceed_recal"] for r in rows])),
                      ridge_median=dict(fresh=float(np.median([r["mae_fresh_ridge"] / r["scale"] for r in rows])), stale=float(np.median([r["mae_stale_ridge"] / r["scale"] for r in rows])), recal=float(np.median([r["mae_recal_ridge"] / r["scale"] for r in rows]))),
                      units=[{k: v for k, v in r.items() if not k.startswith("_")} for r in rows], win_shift=wl_s, win_err=wl_e)
    print(tname, "tau", round(tau, 3), "units", len(rows), "median nMAE fresh/stale/recal", {k: round(v, 3) for k, v in res[tname]["median"].items()},
          "| units needing recal", res[tname]["pct_units_need_recal"], "| rho shift (window/unit):", round(rho_win, 2), round(rho_unit, 2))
    print("  verification agreement:", {n: round(v["agreement"], 2) for n, v in ver.items()})
json.dump(res, open(ROOT / "reports" / "results_senseur.json", "w"), indent=1, default=float)
print("saved")
