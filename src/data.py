"""Load UCI Gas Sensor Array Drift (Dataset 270) into a tidy DataFrame."""
from pathlib import Path
import numpy as np, pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
GAS = {1: "Ethanol", 2: "Ethylene", 3: "Ammonia", 4: "Acetaldehyde", 5: "Acetone", 6: "Toluene"}
# Original dataset: 16 sensors x 8 features (2 steady-state + 6 EMA-transient features)
FEAT_NAMES = ["dR", "dRn", "ema_inc_001", "ema_inc_01", "ema_inc_1", "ema_dec_001", "ema_dec_01", "ema_dec_1"]

def load_raw() -> pd.DataFrame:
    rows = []
    for b in range(1, 11):
        with open(RAW / f"batch{b}.dat") as f:
            for i, line in enumerate(f):
                head, *feats = line.split()
                g, c = head.split(";")
                x = np.full(128, np.nan)
                for t in feats:
                    k, v = t.split(":"); x[int(k) - 1] = float(v)
                rows.append([b, i, int(g), float(c), *x])
    cols = ["batch", "order", "gas_id", "conc_ppmv"] + [f"s{s+1}_{n}" for s in range(16) for n in FEAT_NAMES]
    df = pd.DataFrame(rows, columns=cols)
    df["gas"] = df.gas_id.map(GAS)
    return df

if __name__ == "__main__":
    df = load_raw()
    df.to_parquet if False else None
    df.to_csv(RAW.parent / "processed_all.csv", index=False)
    print(df.shape, df.isna().sum().sum())
