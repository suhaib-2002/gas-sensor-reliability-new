"""Pre-declared experimental settings (fixed before any test-period evaluation).
Dataset is chosen with the environment variable GSR_DATASET: uci (default, drift benchmark), air (UCI Air Quality with
temperature/humidity features), air_noenv (same data, sensor responses only)."""
import os
DATASET = os.environ.get("GSR_DATASET", "uci")
SUFFIX = "" if DATASET == "uci" else "_" + DATASET
WINDOW = 100          # samples per monitoring window (chronological, never crosses a batch)
MIN_WINDOW = 50       # shorter remainders are merged into the previous window
N_CAL_PER_GAS = 100   # reference samples per gas used in a (re)calibration campaign
HORIZON = 3           # prediction horizon H, in monitoring windows
REF_FRAC_ROUTINE = 0.10   # fraction of samples with a reference value in routine operation
REF_FRAC_MONITOR = 0.30   # raised reference fraction after a 'monitor' recommendation
N_SEEDS = 5           # random reference-sampling seeds
TAU_Q = 95            # tau = TAU_Q-th percentile of the error of freshly calibrated models over the TRAINING period
SCALE_BATCHES = 5     # per-gas error scale s_g = median concentration over batches 1..5
# Chronological splits (batch ids, inclusive). Test batches are never used for fitting or tuning.
SPLITS = {
    "A": dict(train=(1, 6), val=(7, 8), test=(9, 10)),
    "B": dict(train=(1, 5), val=(6, 7), test=(8, 10)),
}
# Simulated cost scenarios (relative units; NOT real maintenance costs)
COSTS = dict(recal=10.0, verify=2.0, monitor=0.5, oot=2.0)   # oot = per window outside tolerance

if DATASET.startswith("air"):
    SCALE_BATCHES = 7     # per-target scale = median reference value over months 1..7
    SPLITS = {            # 'batch' = calendar month, Mar-2004 = 1 ... Apr-2005 = 14
        "A": dict(train=(1, 7), val=(8, 10), test=(11, 14)),
        "B": dict(train=(1, 6), val=(7, 9), test=(10, 14)),
    }
