"""Build monitoring windows, concentration models and the (calibration time c, window k) error tables."""
import numpy as np, pandas as pd, warnings
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from joblib import Parallel, delayed
from config import *
warnings.filterwarnings("ignore")

def load():
    if DATASET.startswith("air"):
        from data_air import load_air
        return load_air(env=(DATASET == "air"))
    df = pd.read_csv(__import__("pathlib").Path(__file__).resolve().parents[1] / "data" / "processed_all.csv")
    feats = [c for c in df.columns if c[0] == "s" and c[1].isdigit()]
    return df, feats

def make_windows(df):
    if "win" in df.columns: return df          # air dataset builds its own calendar windows
    """Assign window ids in acquisition (file) order inside each batch."""
    wid, w = np.zeros(len(df), int), 0
    for b in sorted(df.batch.unique()):
        idx = np.where(df.batch.values == b)[0]
        n = len(idx); nfull = n // WINDOW; rem = n - nfull * WINDOW
        sizes = [WINDOW] * nfull
        if rem >= MIN_WINDOW or nfull == 0: sizes.append(rem)
        elif rem: sizes[-1] += rem
        pos = 0
        for s in sizes:
            wid[idx[pos:pos + s]] = w; w += 1; pos += s
    df = df.copy(); df["win"] = wid
    return df

class GasModel:
    """Deployed concentration model: per-gas Random Forest + Ridge shadow model (for disagreement)."""
    def __init__(self, seed=0): self.seed = seed
    def fit(self, cal, feats):
        self.m, self.sh, self.mu, self.sd = {}, {}, {}, {}
        for g, d in cal.groupby("gas_id"):
            X, y = d[feats].values, d.conc_ppmv.values
            self.m[g] = RandomForestRegressor(60, min_samples_leaf=2, max_features=0.33, n_jobs=1, random_state=self.seed).fit(X, y)
            self.sh[g] = make_pipeline(StandardScaler(), Ridge(100)).fit(X, y)
            self.mu[g], self.sd[g] = X.mean(0), X.std(0) + 1e-9
        return self
    def predict(self, d, feats, scale):
        """Return per-sample prediction, normalised abs-error helper pieces (spread, disagreement, shift)."""
        n = len(d); pred = np.full(n, np.nan); spread = np.full(n, np.nan); dis = np.full(n, np.nan); shift = np.full(n, np.nan)
        gas = d.gas_id.values
        for g in np.unique(gas):
            ii = np.where(gas == g)[0]
            if g not in self.m: continue
            X = d[feats].values[ii]
            tp = np.stack([t.predict(X) for t in self.m[g].estimators_])
            pred[ii] = tp.mean(0); spread[ii] = tp.std(0) / scale[g]
            dis[ii] = np.abs(pred[ii] - self.sh[g].predict(X)) / scale[g]
            shift[ii] = np.median(np.abs((X - self.mu[g]) / self.sd[g]), axis=1)
        return pred, spread, dis, shift

def calibration_set(df, c):
    """Most recent N_CAL_PER_GAS reference samples of each gas observed up to the end of window c."""
    past = df[df.win <= c]
    return past.groupby("gas_id", group_keys=False).tail(N_CAL_PER_GAS)

def _one_c(df, feats, c, scale, nwin):
    cal = calibration_set(df, c)
    mdl = GasModel(seed=c).fit(cal, feats)
    fut = df[df.win > c]
    pred, spread, dis, shift = mdl.predict(fut, feats, scale)
    ok = ~np.isnan(pred)
    err = np.abs(pred - fut.conc_ppmv.values) / fut.gas_id.map(scale).values
    return c, fut.index.values[ok], err[ok], spread[ok], dis[ok], shift[ok]

def build_tables(df, feats, scale, n_jobs=-1):
    """For every calibration time c and later window k compute window-level tables.
    E[c,k]  true window error (all samples, normalised MAE)
    SP/DI/SH label-free indicators; samples kept for sparse-reference sampling."""
    nwin = int(df.win.max()) + 1
    res = Parallel(n_jobs=n_jobs)(delayed(_one_c)(df, feats, c, scale, nwin) for c in range(0, nwin - 1))
    E = np.full((nwin, nwin), np.nan); SP, DI, SH = E.copy(), E.copy(), E.copy()
    samples = {}
    for c, idx, err, sp, di, sh in res:
        w = df.win.values[idx]
        for k in np.unique(w):
            m = w == k
            E[c, k], SP[c, k], DI[c, k], SH[c, k] = err[m].mean(), sp[m].mean(), di[m].mean(), sh[m].mean()
        samples[c] = (idx, err)
    return dict(E=E, SP=SP, DI=DI, SH=SH, samples=samples, nwin=nwin)

def observed_error(df, T, frac, seed):
    """Sparse reference-check estimate: normalised MAE over a random subset of each window.
    Returns OBS[c,k] (nan when no reference sample) and NREF[c,k]."""
    nwin = T["nwin"]; rng = np.random.RandomState(seed)
    mask = rng.rand(len(df)) < frac
    wins = df.win.values
    OBS = np.full((nwin, nwin), np.nan); NREF = np.zeros((nwin, nwin))
    for c, (idx, err) in T["samples"].items():
        mm = mask[idx]; w = wins[idx][mm]; e = err[mm]
        if len(w) == 0: continue
        s = np.bincount(w, e, minlength=nwin); n = np.bincount(w, minlength=nwin)
        with np.errstate(invalid="ignore", divide="ignore"):
            OBS[c] = np.where(n > 0, s / n, np.nan)
        NREF[c] = n
    return OBS, NREF
