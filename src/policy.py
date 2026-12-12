"""Decision policies and the chronological recalibration simulator."""
import numpy as np
from config import *
from risk import feat_vector

CONT, MON, VER, REC = "continue", "monitor", "verify", "recalibrate"

class Ctx:
    """Everything a policy may look at when deciding after window t (no future information)."""
    pass

def simulate(policy, T, OBS, NREF, tau, s0, end, costs=COSTS, win_n=None, trace=False):
    """Deploy a model calibrated with data up to window s0; score windows s0+1..end. Policy acts after each window."""
    E = T["E"]; c = s0; hist = []; mode = "R"; mode_next = "R"
    cost = dict(recal=0.0, verify=0.0, monitor=0.0, oot=0.0)
    n_rec = n_unn = n_ver = n_mon = n_oot = 0; tr = []; errs = []
    policy.reset()
    for t in range(s0 + 1, end + 1):
        mode = mode_next
        if mode == "V": o, nr = E[c, t], float(win_n[t]); cost["verify"] += costs["verify"]; n_ver += 1
        elif mode == "M": o, nr = OBS["M"][c, t], NREF["M"][c, t]; cost["monitor"] += costs["monitor"]; n_mon += 1
        else: o, nr = OBS["R"][c, t], NREF["R"][c, t]
        oot = E[c, t] > tau; errs.append(E[c, t])
        if oot: cost["oot"] += costs["oot"]; n_oot += 1
        hist.append((o, nr, T["SP"][c, t], T["DI"][c, t], T["SH"][c, t]))
        act, info = CONT, {}
        if t < end:
            x = Ctx(); x.t, x.c, x.age, x.hist, x.mode, x.tau, x.obs = t, c, t - c, hist, mode, tau, o
            act, info = policy.decide(x)
        if trace:
            tr.append(dict(t=t, c=c, mode=mode, E=float(E[c, t]), obs=None if np.isnan(o) else float(o), oot=bool(oot),
                           action=act, **{k: (None if v is None else float(v)) for k, v in info.items()}))
        if act == REC:
            horizon = E[c, t + 1:min(t + HORIZON, end) + 1]
            n_unn += int(len(horizon) > 0 and np.nanmax(horizon) <= tau)
            cost["recal"] += costs["recal"]; n_rec += 1; c = t; hist = []; mode_next = "R"; policy.after_recal()
        else:
            mode_next = {VER: "V", MON: "M"}.get(act, "R")
    n = end - s0
    total = sum(cost.values())
    out = dict(cost_per_window=total / n, n_recal=n_rec, recal_per100=100 * n_rec / n, unnecessary=n_unn,
               oot_frac=n_oot / n, verifies=n_ver, monitors=n_mon, mean_err=float(np.mean(errs)), n=n, **{f"c_{k}": v / n for k, v in cost.items()})
    if trace: out["trace"] = tr
    return out

# ----------------------------------------------------------------------------- policies
class Policy:
    name = "base"
    def reset(self): self.cool = 0; self.hi = 0
    def after_recal(self): self.cool = 1; self.hi = 0

class FixedInterval(Policy):
    name = "A. Fixed interval"
    def __init__(self, N): self.N = N
    def decide(self, x): return (REC if x.age >= self.N else CONT), {}

class RawShiftThreshold(Policy):
    name = "B. Raw-response threshold"
    def __init__(self, thr): self.thr = thr
    def decide(self, x):
        s = np.mean([h[4] for h in x.hist[-3:]]); return (REC if s > self.thr else CONT), dict(shift=s)

class ErrorThreshold(Policy):
    """C. Reactive, reference-based: act only when the observed (sparse) reference error is already above kappa*tau."""
    name = "C. Error threshold (reactive)"
    def __init__(self, kappa, m): self.kappa, self.m = kappa, m
    def reset(self): self.hi = 0
    def after_recal(self): self.hi = 0
    def decide(self, x):
        o = np.nanmean([h[0] for h in x.hist[-self.m:]]) if any(~np.isnan([h[0] for h in x.hist[-self.m:]])) else np.nan
        return (REC if (not np.isnan(o) and len(x.hist) >= self.m and o > self.kappa * x.tau) else CONT), dict(obs_mean=o)

class NoRecal(Policy):
    name = "Never recalibrate"
    def decide(self, x): return CONT, {}

class EveryWindow(Policy):
    name = "Recalibrate every window"
    def decide(self, x): return REC, {}

class Proposed(Policy):
    """D. Reliability-aware predictive policy: risk -> persistence -> verify/monitor/recalibrate."""
    name = "D. Reliability-aware (proposed)"
    def __init__(self, risk_fn, thR, thV, m, use_verify=True, use_persist=True):
        self.risk_fn, self.thR, self.thV, self.m = risk_fn, thR, thV, m
        self.use_verify, self.use_persist = use_verify, use_persist
    def decide(self, x):
        if x.age < 1: return CONT, {}
        p = self.risk_fn(x)
        self.hi = self.hi + 1 if p >= self.thR else 0
        info = dict(risk=p)
        need = self.m if self.use_persist else 1
        verified = x.mode == "V"
        if verified and x.obs > x.tau: info["reason"] = 1; return REC, info      # verified exceedance
        if self.hi >= need: info["reason"] = 2; return REC, info                 # persistent high predicted risk
        if verified: return (MON if p >= self.thV / 2 else CONT), info           # verified healthy: do not re-verify at once
        if self.use_verify:
            nref3 = sum(h[1] for h in x.hist[-3:])
            if nref3 < 3: info["reason"] = 0; return VER, info                   # insufficient reference data
            if p >= self.thV: info["reason"] = 3; return VER, info               # inconclusive / elevated risk
        elif p >= self.thV: return REC, info
        if p >= self.thV / 2: return MON, info
        return CONT, info
