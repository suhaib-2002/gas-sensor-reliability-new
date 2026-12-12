"""Experiment 1: concentration-estimation model comparison with chronological (forward-chaining) evaluation.
For each batch b=2..10 the models are calibrated on the most recent N_CAL_PER_GAS reference samples of each gas
observed up to the end of batch b-1 and tested on batch b ('recalibrated') or on a batch-1-only model ('stale')."""
import json, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge, LinearRegression
from sklearn.cross_decomposition import PLSRegression
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from config import *
from pipeline import load, make_windows
from data_air import SENSORS
try:
    from xgboost import XGBRegressor
except Exception: XGBRegressor = None
ROOT = Path(__file__).resolve().parents[1]
df, feats = load(); df = make_windows(df)
scale = df[df.batch <= SCALE_BATCHES].groupby("gas_id").conc_ppmv.median().to_dict()

class CalCurve:   # simple calibration curve: linear fit on the single most correlated feature
    def fit(self, X, y):
        r = [abs(np.corrcoef(X[:, j], y)[0, 1]) if X[:, j].std() > 0 else 0 for j in range(X.shape[1])]
        self.j = int(np.argmax(np.nan_to_num(r))); self.m = LinearRegression().fit(X[:, [self.j]], y); return self
    def predict(self, X): return self.m.predict(X[:, [self.j]])
M = {"Calibration curve (1 feature)": CalCurve, "Ridge": lambda: make_pipeline(StandardScaler(), Ridge(100)),
     "PLS (5 comp.)": lambda: make_pipeline(StandardScaler(), PLSRegression(5)),
     "Random Forest": lambda: RandomForestRegressor(60, min_samples_leaf=2, max_features=0.33, n_jobs=-1, random_state=0),
     "Gradient Boosting (HGB)": lambda: HistGradientBoostingRegressor(max_depth=3, max_iter=100, learning_rate=0.08, random_state=0)}
if XGBRegressor: M["XGBoost"] = lambda: XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.08, subsample=0.8, n_jobs=4, verbosity=0)

NB = int(df.batch.max())
# Air-quality only: same Random Forest without the temperature/humidity inputs (environmental-compensation ablation)
SUBSET = {}
if DATASET.startswith("air") and DATASET == "air":
    M["Random Forest (sensors only, no T/RH)"] = M["Random Forest"]; SUBSET["Random Forest (sensors only, no T/RH)"] = SENSORS
    M["Ridge (sensors only, no T/RH)"] = M["Ridge"]; SUBSET["Ridge (sensors only, no T/RH)"] = SENSORS

def run(mode):
    rows = []
    for b in range(2, NB + 1):
        te = df[df.batch == b]
        cal_all = df[df.batch == 1] if mode == "stale" else df[df.batch < b]
        cal = cal_all.groupby("gas_id", group_keys=False).tail(N_CAL_PER_GAS)
        for name, mk in M.items():
            pred = np.full(len(te), np.nan)
            for g in te.gas_id.unique():
                d = cal[cal.gas_id == g]
                if len(d) < 10: continue
                ff = SUBSET.get(name, feats); m = mk().fit(d[ff].values, d.conc_ppmv.values); ii = (te.gas_id == g).values
                pred[ii] = np.ravel(m.predict(te.loc[ii, ff].values))
            ok = ~np.isnan(pred); y = te.conc_ppmv.values[ok]; p = pred[ok]; sc = te.gas_id[ok].map(scale).values
            rows.append(dict(mode=mode, model=name, batch=b, n=int(ok.sum()), mae=np.abs(p - y).mean(), rmse=np.sqrt(((p - y) ** 2).mean()), nmae=(np.abs(p - y) / sc).mean()))
    return pd.DataFrame(rows)
res = pd.concat([run("stale"), run("recalibrated")])
res.to_csv(ROOT / "reports" / f"exp1_by_batch{SUFFIX}.csv", index=False)
def pool(g): return pd.Series(dict(mae=np.average(g.mae, weights=g.n), rmse=np.sqrt(np.average(g.rmse ** 2, weights=g.n)), nmae=np.average(g.nmae, weights=g.n)))
summ = res.groupby(["mode", "model"]).apply(pool).reset_index(); summ.to_csv(ROOT / "reports" / f"exp1_summary{SUFFIX}.csv", index=False)
print(summ.round(3).to_string())
