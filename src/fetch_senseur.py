"""Download selected SensEURCity (Zenodo 10.5281/zenodo.7669644, CC BY 4.0) sensor files from inside the 4.9 GB zip using HTTP
range requests, reduce each one-minute file to hourly means (only the columns we need) and delete the raw extract.
Usage: python src/fetch_senseur.py [n_units]   (Antwerp units that have both a first and a second co-location)"""
import sys, shutil
from pathlib import Path
import numpy as np, pandas as pd
from remotezip import RemoteZip

ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "data" / "raw_senseur"; OUT = RAW / "hourly"; OUT.mkdir(parents=True, exist_ok=True)
URL = "https://zenodo.org/records/7669644/files/senseurcity_data_v02.zip?download=1"
META = RAW / "senseurcity_data_v02" / "metadata" / "metadata_dates.csv"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
USE = ["date", "Location.ID", "SHT31TE", "SHT31HE", "Absolute_humidity", "NO2_B43F_P1", "OX_A431_P1", "CO_A4_P1", "NO_B4_P1",
       "Ref.NO2", "Ref.O3", "Ref.CO_ppm", "Ref.NO"]

md = pd.read_csv(META, encoding="latin-1").drop_duplicates("ASEs")
md = md[(md.City == "Antwerp") & md.Second_Col_Start.notna() & md.First_Col_Start.notna()]
units = md.ASEs.astype(str).tolist()[:N]
print("units:", units, flush=True)
with RemoteZip(URL) as z:
    for u in units:
        dst = OUT / f"Antwerp_{u}_hourly.csv"
        if dst.exists(): continue
        name = f"senseurcity_data_v02/dataset/Antwerp_{u}.csv"
        z.extract(name, RAW / "tmp")
        f = RAW / "tmp" / name
        ALIAS = {"NO2_B": "NO2_B43F_P1", "OX_A": "OX_A431_P1", "OX_B": "OX_A431_P1", "CO_A": "CO_A4_P1", "CO_B": "CO_A4_P1", "NO_B": "NO_B4_P1"}
        def keep(c):
            return c in USE or (c.endswith("_P1") and c[:4] in ALIAS) or (c.endswith("_P1") and c[:5] in ALIAS)
        d = pd.read_csv(f, usecols=keep, parse_dates=["date"])
        ren = {}
        for c in d.columns:
            if c.endswith("_P1") and c not in USE:
                for k, v in ALIAS.items():
                    if c.startswith(k) and v not in d.columns and v not in ren.values(): ren[c] = v; break
        d = d.rename(columns=ren)
        print("  columns used:", [c for c in d.columns if c.endswith("_P1")], flush=True)
        d["hour"] = d.date.dt.floor("h")
        num = [c for c in USE if c not in ("date", "Location.ID") and c in d.columns]
        g = d.groupby("hour")
        h = g[num].mean()
        h["n_min"] = g.size()
        h["Location.ID"] = g["Location.ID"].agg(lambda x: x.dropna().mode().iloc[0] if x.notna().any() else np.nan)
        h = h[h.n_min >= 40].reset_index(); h.insert(0, "unit", u); h.to_csv(dst, index=False)
        f.unlink(); print("done", u, len(h), "hours", flush=True)
shutil.rmtree(RAW / "tmp", ignore_errors=True)
md.to_csv(RAW / "antwerp_dates_selected.csv", index=False)
