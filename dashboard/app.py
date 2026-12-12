"""Streamlit dashboard: replays the chronological test-period monitoring simulation and explains each recommendation.
Run:  streamlit run dashboard/app.py   (after python src/run_experiment.py)"""
import json
from pathlib import Path
import pandas as pd, streamlit as st
import plotly.graph_objects as go
st.set_page_config(page_title="Gas sensor reliability", layout="wide")

ROOT = Path(__file__).resolve().parents[1]

import sys; sys.path.insert(0, str(ROOT / "src"))
mode = st.sidebar.radio("Mode", ["Replay research results", "Check my own data"])
if mode == "Check my own data":
    from score_upload import score
    st.title("Check my own sensor data")
    st.warning("Slow drift cannot be confirmed from a few minutes of readings. Without reference values this tool only flags sudden shifts from your baseline period. With some reference values (even a few dozen spot checks) it estimates error and recommends an action.")
    up = st.file_uploader("CSV file", type="csv")
    if up is None:
        sample = ROOT / "data" / "sample_upload.csv"
        if sample.exists(): st.caption("No file? Try the demo: data/sample_upload.csv (SensEURCity unit 4047E7, NO2).")
        use = sample.exists() and st.checkbox("Use demo file")
        df0 = pd.read_csv(sample) if use else None
    else: df0 = pd.read_csv(up)
    if df0 is not None:
        st.dataframe(df0.head(), width="stretch")
        cols = list(df0.columns); num = [c for c in cols if pd.api.types.is_numeric_dtype(df0[c])]
        tc = st.selectbox("Time column (optional)", ["(none)"] + cols); sc = st.multiselect("Sensor response columns", num, default=num[:3])
        ec = st.multiselect("Temperature / humidity columns (optional)", [c for c in num if c not in sc])
        rc_ = st.selectbox("Reference column (optional)", ["(none)"] + [c for c in num if c not in sc + ec])
        bf = st.slider("Share of data used as baseline (calibrated period)", 0.1, 0.7, 0.3)
        if sc and st.button("Analyse"):
            try:
                o = score(df0, sc, None if rc_ == "(none)" else rc_, ec, None if tc == "(none)" else tc, bf)
                W = o["windows"]
                st.write(f"{o['n_rows']} rows; baseline = first {o['n_baseline']}; window = {o['window']} rows" + (f"; time span {o['span']}" if o["span"] else ""))
                if o["span"] and pd.Timedelta(o["span"]) < pd.Timedelta(days=1): st.error("Span under 24 h: results can only reflect short-term behaviour, not drift.")
                if not o["has_reference"]: st.info("No usable reference values (need >=30 in the baseline and >=6 later): showing the reference-free shift check only.")
                else: st.success(f"Tolerance tau = {o['tau']:.3f} (95th percentile of validation error in the baseline period).")
                if len(W):
                    f = go.Figure(go.Scatter(x=W.window, y=W["nmae"] if o["has_reference"] else W.shift_z_max, mode="lines+markers"))
                    if o["has_reference"]: f.add_hline(y=o["tau"], line_dash="dash", line_color="#c0392b")
                    f.update_layout(height=320, yaxis_title="normalised MAE vs reference" if o["has_reference"] else "max sensor shift (baseline SDs)", xaxis_title="window")
                    st.plotly_chart(f, width="stretch"); st.dataframe(W, width="stretch", hide_index=True)
                    st.subheader("Latest recommendation: " + str(W.recommendation.iloc[-1]).upper())
            except Exception as e: st.error(str(e))
    st.stop()
DATASETS = {"UCI Gas Sensor Array Drift (Dataset 270)": "", "UCI Air Quality, with temperature/humidity": "_air", "UCI Air Quality, sensors only": "_air_noenv"}
avail = {k: v for k, v in DATASETS.items() if (ROOT / "reports" / f"results{v}.json").exists()}
ds = st.sidebar.selectbox("Dataset", list(avail))
R = json.load(open(ROOT / "reports" / f"results{avail[ds]}.json"))
st.title("Reliability-aware gas-sensor monitoring (research prototype)")
st.caption("Decision support for research/evaluation on UCI Dataset 270. Not a certified calibration instrument or safety alarm.")

split = st.sidebar.selectbox("Chronological split", ["A", "B"])
policy = st.sidebar.selectbox("Policy", list(R[split]["traces"].keys()), index=3)
r = R[split]; tau = r["tau"]; tr = r["traces"][policy]
df = pd.DataFrame(tr["trace"]); df["window"] = df.t
lo, hi = int(df.t.min()), int(df.t.max())
a, b = st.sidebar.slider("Window range", lo, hi, (lo, hi))
d = df[(df.t >= a) & (df.t <= b)]
st.sidebar.markdown(f"**Tolerance τ** = {tau:.3f} (normalised error)\n\n**Tuned config:** `{tr['cfg']}`")

last = d.iloc[-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Current true error", f"{last.E:.3f}", "above τ" if last.E > tau else "within τ", delta_color="inverse")
c2.metric("Observed (sparse reference)", "n/a" if pd.isna(last.obs) else f"{last.obs:.3f}")
c3.metric("Predicted risk (next H windows)", "n/a" if pd.isna(last.get("risk")) else f"{last.risk:.2f}")
c4.metric("Recommendation", str(last.action).upper())

fig = go.Figure()
fig.add_trace(go.Scatter(x=d.t, y=d.E, name="true error (all samples)", line=dict(color="#2a6fbb")))
fig.add_trace(go.Scatter(x=d.t, y=d.obs, name="observed error (sparse reference)", mode="markers", marker=dict(color="#6b7280", size=5)))
fig.add_hline(y=tau, line_dash="dash", line_color="#c0392b", annotation_text="tolerance τ")
rc = d[d.action == "recalibrate"]
fig.add_trace(go.Scatter(x=rc.t, y=rc.E, name="recalibrate", mode="markers", marker=dict(symbol="triangle-up", size=13, color="#c0392b")))
vf = d[d.action == "verify"]
fig.add_trace(go.Scatter(x=vf.t, y=vf.E, name="verify", mode="markers", marker=dict(symbol="diamond", size=9, color="#e07b00")))
fig.update_layout(height=360, margin=dict(l=10, r=10, t=30, b=10), xaxis_title="Monitoring window (chronological)", yaxis_title="Normalised MAE")
st.plotly_chart(fig, width="stretch")
if "risk" in d and d.risk.notna().any():
    f2 = go.Figure(go.Scatter(x=d.t, y=d.risk, line=dict(color="#e07b00"), name="risk"))
    f2.update_layout(height=220, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="P(error > τ within H)", xaxis_title="Window", yaxis_range=[0, 1])
    st.plotly_chart(f2, width="stretch")

REASON = {0: "insufficient reference data", 1: "verified error above tolerance", 2: "persistent high predicted risk", 3: "elevated / inconclusive risk"}
st.subheader("Why this recommendation?")
rs = last.get("reason")
st.write(f"Window {int(last.t)}: **{last.action}**" + (f" — {REASON.get(int(rs), '')}." if rs is not None and not pd.isna(rs) else "."))
st.subheader("Event history")
ev = d[d.action.isin(["recalibrate", "verify", "monitor"])][["t", "action", "E", "obs", "risk"]] if "risk" in d else d[d.action != "continue"][["t", "action", "E", "obs"]]
st.dataframe(ev.rename(columns={"t": "window"}), width="stretch", hide_index=True)
st.subheader("Policy comparison on the held-out test period (simulated cost, base scenario)")
t = pd.DataFrame(r["policy_table"]); t = t[(t.c_recal == 10) & (t.c_oot == 2)][["policy", "config", "cost", "ci_lo", "ci_hi", "recal_per100", "oot_pct"]]
st.dataframe(t.round(3), width="stretch", hide_index=True)
st.info("Costs are simulated assumptions, not measured maintenance costs. See the report for limitations.")
