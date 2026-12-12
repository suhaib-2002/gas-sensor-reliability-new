"""UCI Air Quality (De Vito et al.) -> same tidy schema the pipeline uses for the drift benchmark.

One row per (hour, reference target): five low-cost MOX sensor responses (+ temperature / relative / absolute humidity
unless env=False), the reference analyser value for that target, a calendar-month 'batch' and a 72-hour monitoring window.
Targets: 1=CO (mg/m3), 2=C6H6 benzene (ug/m3), 3=NO2 (ug/m3), 4=NOx (ppb). Reference value column keeps the name
'conc_ppmv' so the existing pipeline can be reused unchanged; units are the native units of each target."""
from pathlib import Path
import numpy as np, pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw_air" / "AirQualityUCI.csv"
SENSORS = ["PT08.S1(CO)", "PT08.S2(NMHC)", "PT08.S3(NOx)", "PT08.S4(NO2)", "PT08.S5(O3)"]
ENV = ["T", "RH", "AH"]
TARGETS = {1: ("CO", "CO(GT)"), 2: ("Benzene", "C6H6(GT)"), 3: ("NO2", "NO2(GT)"), 4: ("NOx", "NOx(GT)")}
WINDOW_HOURS, MIN_ROWS = 72, 40

def load_air(env=True):
    d = pd.read_csv(RAW, sep=";", decimal=",").dropna(how="all", axis=1).dropna(how="all").replace(-200, np.nan)
    d["dt"] = pd.to_datetime(d.Date + " " + d.Time.str.replace(".", ":", regex=False), format="%d/%m/%Y %H:%M:%S")
    feats = SENSORS + (ENV if env else [])
    d = d.dropna(subset=SENSORS + ENV).sort_values("dt").reset_index(drop=True)      # sensor / environment outages dropped
    d["batch"] = (d.dt.dt.year - 2004) * 12 + d.dt.dt.month - 2                        # Mar-2004 = 1 ... Apr-2005 = 14
    rows = []
    for gid, (name, col) in TARGETS.items():
        t = d[d[col].notna()].copy(); t["gas_id"], t["gas"], t["conc_ppmv"] = gid, name, t[col]; rows.append(t)
    df = pd.concat(rows).sort_values(["dt", "gas_id"]).reset_index(drop=True)
    df["order"] = df.groupby("batch").cumcount()
    # 72-hour windows inside each calendar month (never cross a month); small remainders merge into the previous window
    wid, w = np.zeros(len(df), int), 0
    for b in sorted(df.batch.unique()):
        idx = np.where(df.batch.values == b)[0]
        h = ((df.dt.values[idx] - df.dt.values[idx[0]]) / np.timedelta64(1, "h")).astype(int) // WINDOW_HOURS
        blocks = [idx[h == k] for k in np.unique(h)]
        merged = []
        for blk in blocks:
            if merged and len(blk) < MIN_ROWS: merged[-1] = np.concatenate([merged[-1], blk])
            else: merged.append(blk)
        for blk in merged: wid[blk] = w; w += 1
    df["win"] = wid
    df["hours_since_start"] = (df.dt - df.dt.min()).dt.total_seconds() / 3600
    keep = ["batch", "order", "gas_id", "gas", "conc_ppmv", "win", "dt", "hours_since_start"] + SENSORS + ENV
    return df[keep], feats
