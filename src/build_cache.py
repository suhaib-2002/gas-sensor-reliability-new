import numpy as np, pickle, time, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from pipeline import *
t=time.time()
df, feats = load(); df = make_windows(df)
scale = df[df.batch <= SCALE_BATCHES].groupby("gas_id").conc_ppmv.median().to_dict()
print("windows", df.win.max()+1, "scale", scale)
T = build_tables(df, feats, scale)
bw = df.groupby("win").batch.first().values
cache = dict(T=T, bw=bw, scale=scale, win_n=df.groupby("win").size().values)
pickle.dump(cache, open(str(ROOT/"models"/f"cache{SUFFIX}.pkl"), "wb"))
df[["batch","order","gas_id","gas","conc_ppmv","win"]].to_csv(str(ROOT/"data"/f"windows_index{SUFFIX}.csv"), index=False)
print("done", round(time.time()-t), "s")
