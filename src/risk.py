"""Future-risk model: P(error of the deployed model exceeds tau within the next H windows)."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from config import *

FEATS = ["age", "obs_last", "obs_mean3", "obs_slope", "n_ref3",
         "spread_last", "spread_mean3", "disagree_last", "disagree_mean3", "shift_last", "shift_mean3"]
GROUPS = dict(age=[0], obs=[1, 2, 3, 4], uncertainty=[5, 6, 7, 8], shift=[9, 10])

def feat_vector(hist, age):
    """hist: list of (obs, nref, spread, disagree, shift) for windows observed since the last calibration."""
    h = hist[-3:]
    obs = np.array([x[0] for x in h], float); ok = ~np.isnan(obs)
    obs_last = obs[ok][-1] if ok.any() else np.nan
    obs_mean = obs[ok].mean() if ok.any() else np.nan
    obs_slope = (obs[ok][-1] - obs[ok][0]) if ok.sum() >= 2 else np.nan
    sp = [x[2] for x in h]; di = [x[3] for x in h]; sh = [x[4] for x in h]
    return np.array([age, obs_last, obs_mean, obs_slope, sum(x[1] for x in h),
                     sp[-1], np.mean(sp), di[-1], np.mean(di), sh[-1], np.mean(sh)], float)

def build_rows(T, OBS, NREF, lo, hi, tau, H=HORIZON):
    """Frozen-model trajectories: rows (c,k) with calibration time c in [lo-1, hi-H-1], decision window k in [c+1, hi-H].
    Label = any(E[c, k+1..k+H] > tau). Uses only windows <= hi (no look-ahead beyond the period)."""
    X, y, meta = [], [], []
    E = T["E"]
    for c in range(max(lo - 1, 0), hi - H):
        hist = []
        for k in range(c + 1, hi - H + 1):
            hist.append((OBS[c, k], NREF[c, k], T["SP"][c, k], T["DI"][c, k], T["SH"][c, k]))
            X.append(feat_vector(hist, k - c))
            y.append(int(np.nanmax(E[c, k + 1:k + H + 1]) > tau)); meta.append((c, k))
    return np.array(X), np.array(y), np.array(meta)

def make_model(kind="hgb", cols=None, seed=0):
    if kind == "hgb":
        m = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=150, min_samples_leaf=30,
                                           l2_regularization=1.0, random_state=seed)
    else:
        m = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(),
                          LogisticRegression(C=0.5, max_iter=1000))
    return _Cols(m, cols)

class _Cols:
    def __init__(self, m, cols): self.m, self.cols = m, cols
    def _s(self, X): return X if self.cols is None else X[:, self.cols]
    def fit(self, X, y): self.m.fit(self._s(X), y); return self
    def proba(self, X): return self.m.predict_proba(self._s(np.atleast_2d(X)))[:, 1]

def cols_without(*groups):
    drop = {i for g in groups for i in GROUPS[g]}
    return [i for i in range(len(FEATS)) if i not in drop]
