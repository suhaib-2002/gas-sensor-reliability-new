"""Builds the research document (Word) from results.json so every number in the text is traceable."""
import json
from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parents[1]; FIG = ROOT / "reports" / "figures"
R = json.load(open(ROOT / "reports" / "results.json")); S1 = pd.read_csv(ROOT / "reports" / "exp1_summary.csv")
A, B = R["A"], R["B"]
D_, C_, N_ = "D. Reliability-aware (proposed)", "C. Error threshold (reactive)", "Never recalibrate"

def pt(sp, pol, cr=10, co=2):
    t = pd.DataFrame(R[sp]["policy_table"]); return t[(t.policy == pol) & (t.c_recal == cr) & (t.c_oot == co)].iloc[0]
def e1(mode, model): return S1[(S1["mode"] == mode) & (S1.model == model)].iloc[0]
def rk(sp, k, f): return R[sp]["risk_test"][k][f]
def bs(sp, k, f): return R[sp]["risk_test_baselines"][k][f]
REACT, AGE = "reactive: last observed error > tau", "age only (windows since calibration)"
RA = json.load(open(ROOT / "reports" / "results_air.json")); RN = json.load(open(ROOT / "reports" / "results_air_noenv.json"))
S2 = pd.read_csv(ROOT / "reports" / "exp1_summary_air.csv")
def ptx(RR, sp, pol, cr=10, co=2):
    t = pd.DataFrame(RR[sp]["policy_table"]); return t[(t.policy == pol) & (t.c_recal == cr) & (t.c_oot == co)].iloc[0]
def winners(RR, sp):
    nm = ["A. Fixed interval", "B. Raw-response threshold", "C. Error threshold (reactive)", "D. Reliability-aware (proposed)", "Never recalibrate"]
    t = pd.DataFrame(RR[sp]["policy_table"]); t = t[t.policy.isin(nm)]
    return t.loc[t.groupby(["c_recal", "c_oot"]).cost.idxmin()].policy.value_counts().to_dict()
def e2(mode, model): return S2[(S2["mode"] == mode) & (S2.model == model)].iloc[0]

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Cm(2.3); sec.top_margin = sec.bottom_margin = Cm(2.2)
for n, sz, col in [("Heading 1", 16, "1F3A5F"), ("Heading 2", 13, "2A6FBB"), ("Heading 3", 11.5, "374151")]:
    h = doc.styles[n]; h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor.from_string(col)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

def P(text="", bold=False, italic=False, size=None, align=None, after=6):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(after); return p
def RP(parts, style=None):
    p = doc.add_paragraph(style=style)
    for t, b in parts:
        r = p.add_run(t); r.bold = b
    p.paragraph_format.space_after = Pt(4); return p
def BL(items):
    for i in items:
        if isinstance(i, tuple): RP([(i[0], True), (i[1], False)], "List Bullet")
        else: doc.add_paragraph(i, style="List Bullet").paragraph_format.space_after = Pt(2)
def NL(items):
    for i in items: doc.add_paragraph(i, style="List Number").paragraph_format.space_after = Pt(2)
def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcol); tcPr.append(shd)
def TABLE(header, rows, widths=None, fs=9, hl=None):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(fs); r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1F3A5F")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(fs)
            if hl is not None and ri in hl: shade(cells[i], "FFF4E0")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2); return t
def FIGURE(name, width=16.3):
    doc.add_picture(str(FIG / name), width=Cm(width)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

# ============================================================ TITLE
P("RESEARCH PROPOSAL AND PROTOTYPE EVALUATION  |  DATA SCIENCE", bold=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_heading("1. Title", 1)
P("Reliability-Aware Sensor Health Assessment and Predictive Recalibration of Low-Cost Gas Sensors Using Machine Learning", bold=True, size=15, after=4)
P("A condition-based decision-support framework, a software prototype, and a chronological evaluation on the UCI Gas Sensor Array Drift benchmark", italic=True, after=10)

doc.add_heading("Abstract", 2)
P("Low-cost gas sensors drift: the same gas concentration produces different responses months apart, so concentration estimates silently become inaccurate. "
  "Maintenance is usually either fixed-interval (wasteful) or reactive (late), and the drift-compensation literature mostly targets gas classification rather than the question a maintainer actually faces: "
  "is the sensor still measuring within tolerance, and when should it be recalibrated? This work proposes a reliability-aware framework that (i) estimates concentration, (ii) tracks measurement error against sparse reference checks, "
  "(iii) predicts the probability that error will exceed an application tolerance within a horizon, and (iv) converts that risk into a continue / monitor / verify / recalibrate recommendation. "
  "A complete software prototype (pipeline, simulator and Streamlit dashboard) was built on the public UCI Gas Sensor Array Drift dataset (13,910 measurements, 16 sensors, 6 gases, 10 batches over 36 months) and evaluated strictly chronologically against fixed-interval, raw-response-threshold and reactive error-threshold baselines.")
P(f"Main findings. (1) Drift is large and irregular: a Random Forest concentration model reaches a pooled MAE of {e1('stale','Random Forest').mae:.0f} ppmv across batches 2-10, and the error of a frozen model grows non-monotonically after calibration. "
  f"(2) The learned future-risk model did not generalise convincingly across batches: for the 'onset' task (error currently within tolerance) its PR-AUC was {rk('A','full','pr_auc_onset'):.2f} (Split A) and {rk('B','full','pr_auc_onset'):.2f} (Split B) against a chance level of {rk('A','full','prevalence_onset'):.2f}, and a trivial 'time since calibration' predictor scored higher ({bs('A',AGE,'pr_auc_onset'):.2f} and {bs('B',AGE,'pr_auc_onset'):.2f}). "
  f"(3) In the simulated maintenance comparison the proposed predictive policy did not beat simple baselines; a reactive policy that recalibrates when the sparsely observed reference error exceeds the tolerance was the most robust active policy (simulated cost {pt('A',C_).cost:.2f} vs {pt('A',D_).cost:.2f} for the proposed policy, Split A, base scenario). "
  "A second public dataset with a co-located reference analyser, temperature and humidity (UCI Air Quality, 13 months of hourly data) gave the same overall conclusion: the predictive policy did not beat simple alternatives, and adding temperature and humidity to the concentration model brought no clear benefit. "
  "These are honest, reproducible negative results for the predictive component, together with a reusable evaluation framework and a clear account of what data (temperature, humidity, sensor-level maintenance logs, a reference analyser) would be needed to test the idea properly.", after=8)

# ============================================================ PROBLEM STATEMENT
doc.add_heading("2. Problem Statement", 1)
P("Low-cost gas sensors are widely used in environmental monitoring and industrial applications because they make dense, affordable measurement possible. Their responses, however, change during prolonged operation through ageing, contamination or poisoning, temperature and humidity variation, and changes in the measurement system. The same sensor can therefore produce different outputs under comparable conditions, a phenomenon known as sensor drift.")
P("A changed reading is not by itself evidence of an unreliable sensor. A new sensor may produce a response of 255 under a specified reference concentration and, six months later, 300. The difference may reflect ageing, an environmental change, a real change in gas concentration, or a combination. The question that matters operationally is whether the sensor's concentration estimate is still sufficiently close to a trusted reference value for the intended application.")
P("Current practice either recalibrates at fixed intervals, which can be unnecessary when a sensor is still reliable, or reactively after an error is noticed, which allows inaccurate data to accumulate. Drift-compensation research attacks a related but different task: correcting the signal or preserving classification accuracy. A corrected signal or a stable classification score does not demonstrate accurate concentration measurement.")
RP([("Research problem. ", True), ("There is no sufficiently evaluated, measurement-reliability-driven decision process that links long-term sensor behaviour to a prediction of future measurement error and a cost-aware recalibration recommendation.", False)])
RP([("Research question. ", True), ("How can machine learning use the temporal behaviour of low-cost gas sensors, together with available environmental and reference measurements, to distinguish acceptable response variation from measurement degradation, predict future error, and recommend recalibration at an appropriate time?", False)])
doc.add_heading("2.1 Objectives", 2)
NL(["Build a temporal dataset and feature set describing long-term sensor response behaviour.",
    "Estimate gas concentration and quantify measurement error against reference concentration labels.",
    "Investigate how sensor age and (where measured) environmental conditions relate to measurement reliability.",
    "Predict whether future error will exceed a predefined, application-specific tolerance.",
    "Develop an interpretable, cost-sensitive policy: continue, monitor, verify or recalibrate.",
    "Compare the framework with fixed-interval and threshold-based approaches using chronological evaluation."])

doc.add_heading("2.2 Review of Existing Literature", 2)
TABLE(["Work", "What it does", "Relation to this study"],
 [["Vergara et al. (2012) [1]", "Three-year, 16-sensor metal-oxide array dataset; weighted ensemble of SVM classifiers to maintain gas discrimination under drift.", "Shows drift degrades classification and temporal ensembles help. Target is gas recognition, not concentration-error-based maintenance decisions."],
  ["Rodriguez-Lujan et al. (2014) [2]", "Selects a minimal set of experiments to calibrate sensor arrays (active sampling).", "Addresses cost/information value of calibration experiments; does not forecast when an operating sensor will cross an error tolerance."],
  ["Fonollosa et al. (2015) [3]", "Describes the 36-month chemical gas-sensor-array dataset (16 MOX sensors, six volatile compounds) supporting drift, calibration, classification and regression research.", "Our benchmark. Lacks a full time-aligned temperature/humidity record and maintenance log."],
  ["Padilla et al. (2010) [7]", "Orthogonal signal correction for drift compensation of gas-sensor array data.", "Classic signal-level compensation; does not decide when to recalibrate."],
  ["Maho et al. (2022) [5]", "Maho et al.: software drift compensation for gas-sensor arrays that works without calibrant samples in each session and tolerates sessions in which not all target compounds are sampled.", "Evidence that calibration-sample needs can be reduced. We ask when reliability is no longer acceptable and whether recalibration is preferable to continued compensation."],
  ["Kim et al. (2026) [6]", "Lightweight 1-D CNN (LiteSensor-Net) with quantisation, pruning and a knowledge-distillation drift module on the UCI drift benchmark (about 92.6% within-batch accuracy reported).", "Shows classification-under-drift remains active; novelty here cannot come from another network, only from the concentration-error / maintenance-decision objective."],
  ["Krayden et al. (2025) [13]", "TinyML drift compensation for a low-cost ethylene sensor using spectral-temporal neural networks, intended to correct drift on-device.", "Aims to reduce the need for recalibration by correcting the signal; does not estimate when measurement error becomes unacceptable."],
  ["Lin & Zhan (2026) [12]", "Semi-supervised knowledge-distillation drift compensation for e-nose gas recognition; argues earlier UCI results lacked rigorous statistical validation.", "Reinforces the need for careful chronological validation, which this study applies, but remains a recognition task."],
  ["Li et al. (2026) [14]", "Comprehensive review of drift-compensation algorithms for metal-oxide gas-sensor arrays.", "Notes the heavy reuse of the UCI benchmark and a risk of over-fitting to it, a caution that applies to our results too."],
  ["Tancev (2021) [15]; D'Elia et al. (2024) [16]", "Predictive maintenance of low-cost electrochemical air-quality sensors from drift components and calibration data; concept-drift mitigation for low-cost air-quality calibration models.", "Closest in spirit (when to recalibrate; adapt after drift detection), but for electrochemical air-quality networks with field co-location, not for gas-sensor arrays on concentration-error tolerance with cost-aware actions."]],
 widths=[3.6, 6.4, 6.4], fs=8.5)
doc.add_heading("2.3 Identified Research Gap", 2)
P("The literature has made substantial progress on drift compensation, gas recognition under drift, calibration-experiment selection and lightweight adaptation. These studies should not be read as ignoring calibration or reliability. The narrower gap proposed here is the absence of an integrated decision framework whose primary target is measurement reliability over time rather than drift magnitude or classification accuracy. Specifically, the framework should (i) estimate concentration-measurement error from reference labels; (ii) track whether error is stable, increasing or likely to exceed a pre-declared tolerance; and (iii) translate that risk into an interpretable action while accounting for the relative costs of false alarms and delayed recalibration, validated against fixed-interval and threshold baselines with strictly chronological testing. Recent work on recalibration timing for low-cost air-quality sensors [15,16] shows that this question is active in neighbouring fields; we did not find, in the sources reviewed, a chronological evaluation of a cost-aware, concentration-error-driven recalibration policy on the metal-oxide gas-sensor-array drift benchmark. This is a statement about the reviewed sources, not a claim that none exists.")
P("Data limitation that shapes the whole study: the UCI benchmark provides concentration labels, gas labels and batch order, but not time-aligned temperature/humidity, individual sensor operating hours, reference-instrument uncertainty or maintenance events. Environmental compensation and real maintenance-cost savings therefore cannot be established from it; they are stated as future validation, not as results.", italic=True)

# ============================================================ METHODOLOGY
doc.add_heading("3. Proposed Solution / Methodology", 1)
P("The proposed solution is a reliability-aware, condition-based decision-support framework. It estimates concentration, measures error against reference values, tracks error over time, predicts the risk of crossing an acceptable tolerance, and recommends an operational action. It is decision support for research and evaluation, not a certified calibration instrument, a safety alarm, or a replacement for traceable calibration.")
FIGURE("fig_architecture.png", 16.3)
doc.add_heading("3.1 Research design", 2)
P("A quantitative experimental design with two levels: (A) retrospective benchmarking on a public long-term dataset, carried out in this document; and (B) a supplementary controlled experiment with known concentrations, a calibrated reference, and temperature and humidity records, which is specified but not performed (Section 6.3).")
doc.add_heading("3.2 Data", 2)
P("Primary benchmark: UCI Machine Learning Repository, Gas Sensor Array Drift at Different Concentrations (Dataset 270; DOI 10.24432/C5MK6M) [3,4]. After download and audit the files contain 13,910 measurements in 10 batches, 16 metal-oxide sensors, 6 gases (ethanol, ethylene, ammonia, acetaldehyde, acetone, toluene) and 128 features per measurement (8 per sensor: two steady-state features and six exponential-moving-average transient features), plus the gas label and concentration (observed range 1-1000 ppmv). No values are missing.")
TABLE(["Field in this study", "Source", "Notes"],
 [["Measurement order / window", "Batch id + acquisition (file) order", "Rows are assumed to be in acquisition order inside a batch (documented assumption). Batches are the only explicit time structure; calendar months are not used."],
  ["Sensor response features", "128 provided features", "Raw, unscaled; scaling is fitted on calibration data only."],
  ["Reference concentration", "Concentration label", "Treated as the reference value when a 'reference check' is simulated."],
  ["Gas type", "Gas label", "Assumed known (e.g. from a classifier or protocol); models are per gas."],
  ["Temperature / humidity", "NOT AVAILABLE", "Not invented. Environmental compensation is not evaluated."],
  ["Sensor operating hours / maintenance log", "NOT AVAILABLE", "Replaced by 'windows since last calibration' inside the simulation."],
  ["Reference-instrument uncertainty", "NOT AVAILABLE", "Reference labels treated as exact."]], widths=[4.2, 4.4, 7.8], fs=8.5)
FIGURE("fig_eda.png", 16.3)
P("Figure 4 shows that the same stimulus (ethanol, 100 ppmv) produces very different sensor-1 responses in different batches (panel b) and that the input distribution moves away from batch 1 (panel c). The benchmark exhibits strong drift, but individual measurements cannot be separated into 'ageing' and 'other batch effects'.", italic=True, size=9.5)
P("Second benchmark (added to cover what the drift benchmark lacks): UCI Air Quality (DOI 10.24432/C59K5F; De Vito et al. [17,18]). It contains hourly averages from an Italian city road-level site, March 2004 to April 2005 (9,357 hourly records): five low-cost metal-oxide sensor responses (PT08.S1-S5), reference concentrations from a co-located certified analyser (CO, benzene, NO2, NOx; NMHC is 90% missing and is not used), and temperature, relative and absolute humidity. Missing values are coded -200. After removing hours with missing sensor or environment readings, 8,991 hours remain; each (hour, target) pair with a reference value is one sample. This dataset has real timestamps, reference values and environmental variables, so it allows an environmental-compensation ablation; it does not contain maintenance events, individual sensor IDs or reference-instrument uncertainty, and it covers a single multisensor device at a single site.")
FIGURE("fig_eda_air.png", 16.3)
doc.add_heading("3.3 Monitoring windows, preprocessing and chronology", 2)
BL(["Data are checked for type, missing values, duplicates and plausibility; raw files are never modified.",
    "Measurements are grouped into consecutive monitoring windows of 100 samples that never cross a batch boundary (remainders of 50 or more samples form their own window; smaller ones are merged). This gives 139 windows. For the Air Quality data a window is 72 hours inside one calendar month (small remainders merged), giving 135 windows, and the calendar month plays the role of the batch.",
    "No random splitting: adjacent measurements share drift state and would leak information. All splits, scaling, thresholds and models respect time order.",
    "Every quantity used by a model at window t is computed from data observed up to window t."])
doc.add_heading("3.4 Concentration model and measurement error", 2)
P("A concentration model is deployed per gas. It is (re)calibrated on the most recent 100 reference samples of each gas observed so far (a 'recalibration campaign'). The deployed model is a Random Forest [8] (60 trees, scikit-learn [10]); a Ridge model trained on the same data acts as a 'shadow' model. Model choice is justified by Experiment 1 (Section 5.1).")
P("For a sample with reference concentration y and estimate y-hat the absolute error is e = |y-hat - y|. Because gases span different ranges, the normalised error is e / s_g, where s_g is the median concentration of gas g in batches 1-5 (relative error is unsafe at 1 ppmv). The window error E is the mean normalised error over the window; this is the 'true' reliability signal and is used for evaluation and for labelling, never as an input the policy can see.")
doc.add_heading("3.5 What the monitoring system can actually observe", 2)
P("In practice a reference value is available for only a few measurements. The simulation therefore gives the policy:")
BL([("Sparse reference error: ", "10% of samples are randomly designated reference-checked (30% after a 'monitor' recommendation; 100% of a window after 'verify'). The observed error is the normalised MAE over these samples. Five random seeds are used."),
    ("Label-free indicators (no concentration needed): ", "(i) Random Forest tree spread, a predictive-uncertainty measure; (ii) disagreement between the Random Forest and the Ridge shadow model; (iii) input shift, the median absolute z-score of the features relative to the calibration set."),
    ("Temporal feature: ", "windows since last calibration (age proxy).")])
doc.add_heading("3.6 Tolerance and health states", 2)
P(f"The tolerance tau is set before test evaluation from training data only: tau is the 95th percentile of the window error of a freshly calibrated model (calibrated at window k-1, tested on window k) over the training windows. A healthy, freshly calibrated model therefore lies inside tau about 95% of the time by construction. This gives tau = {A['tau']:.3f} (Split A) and {B['tau']:.3f} (Split B) in normalised units; the 90th and 99th percentiles are examined as sensitivity checks. In a real deployment tau must come from the application, standards or stakeholders.")
P("Health states: Healthy (error comfortably within tau); Warning (rising error or uncertainty approaching tau); Verify/inspect (risk elevated or evidence inconclusive, including 'insufficient reference data', which the system may report instead of making an unsupported claim); Recalibration recommended (verified or persistently predicted exceedance).")
doc.add_heading("3.7 Future-risk model", 2)
P("Target: y = 1 if the deployed model's window error exceeds tau in any of the next H = 3 windows (assuming no recalibration). Training rows come from 'frozen-model trajectories': for every calibration time c in the training period, the model calibrated at c is tracked over later windows; each (c, k) pair is a row whose features use only information up to window k. Features (11): age; last, mean and slope of observed reference error; number of reference samples; last and 3-window mean of tree spread, model disagreement and input shift. Models: a HistGradientBoosting classifier [9,10] (proposed) and a logistic regression (baseline); ablations remove one feature group at a time. Anomaly detection (e.g. Isolation Forest [11]) was deliberately not used as a trigger: an unusual response is not proof of inaccurate concentration.")
doc.add_heading("3.8 Decision policy", 2)
FIGURE("fig_decision_flow.png", 15)
P("After each window the proposed policy (D) computes the risk p and applies: recalibrate if the verified error exceeds tau, or p is at least theta_R for m consecutive windows; verify if theta_V <= p < theta_R (or reference data are insufficient); monitor if theta_V/2 <= p < theta_V; otherwise continue. theta_R, theta_V and m are tuned on validation data only (grid: theta_R from 0.5 to 0.95, theta_V from 0.15 to 0.75 or 'never verify', m in {1,2,3}) and then locked. A recommendation is not an automatic recalibration; a real recalibration needs a traceable reference procedure.")
doc.add_heading("3.9 Baselines", 2)
BL([("A. Fixed interval: ", "recalibrate every N windows (N tuned on validation)."),
    ("B. Raw-response threshold: ", "recalibrate when the label-free input-shift indicator exceeds a threshold; uses no reference information."),
    ("C. Reactive error threshold: ", "recalibrate when the observed (sparse) reference error exceeds kappa x tau for m windows; no future prediction."),
    ("Bounds: ", "never recalibrate; recalibrate every window.")])
doc.add_heading("3.10 Chronological protocol, simulation and cost model", 2)
FIGURE("fig_protocol.png", 15.5)
P("Split A: train batches 1-6, validation 7-8, test 9-10. Split B (a second cut point): train 1-5, validation 6-7, test 8-10. Each policy is simulated forward from several start windows (every 4th window), starting each run with a freshly calibrated model; every run is repeated with five reference-sampling seeds. Cost per window = (recalibrations x C_R + verifications x C_V + monitor windows x C_M + out-of-tolerance windows x C_O) / windows. Base scenario: C_R = 10, C_V = 2, C_M = 0.5, C_O = 2 relative units; a grid of C_R in {5,10,20} and C_O in {0.5,1,2,4} (C_V and C_M scaled with C_R) is evaluated, re-tuning every policy on validation for each cell. These costs are assumptions, not measured maintenance costs.")
doc.add_heading("3.11 Evaluation metrics", 2)
BL(["Concentration: MAE, RMSE (ppmv) and normalised MAE.",
    "Risk model: PR-AUC, Brier score, precision/recall, lead time before tolerance crossing. Because a model that is already out of tolerance usually stays out, the 'onset' subset (rows whose current window error is within tau) is reported separately.",
    "Policy: simulated cost, recalibrations per 100 windows, % windows out of tolerance, % unnecessary recalibrations (no exceedance in the next H windows), 95% bootstrap CI over start points."])

# ============================================================ PROTOTYPE
doc.add_heading("4. Prototype Implementation", 1)
P("The prototype is a Python code base (folder gas-sensor-reliability/) with the following modules:")
TABLE(["Module", "File", "Role"],
 [["Data loading", "src/data.py", "Parses the libsvm-style .dat files into a tidy table."],
  ["Windows, models, error tables", "src/pipeline.py, build_cache.py", "Windowing; per-gas RF + Ridge shadow; error and indicator tables for every (calibration time, window)."],
  ["Risk model", "src/risk.py", "Feature vector, frozen-trajectory dataset builder, HGB/logistic models, ablation groups."],
  ["Policies + simulator", "src/policy.py", "Policies A-D, bounds and the cost-accounting simulator."],
  ["Experiments", "src/exp1_models.py, run_experiment.py", "Experiment 1 and the full chronological evaluation (two splits, cost grid, ablations, tolerance sensitivity)."],
  ["Figures / report", "src/make_*.py, build_report.py", "All figures and this document, generated from results.json."],
  ["Dashboard", "dashboard/app.py", "Streamlit app: history replay, error vs tau, risk, recommendation with reason, event history, policy comparison; plus a Check-my-own-data mode (src/score_upload.py): upload a CSV, get a reference-free shift check and, if reference values exist, error vs tolerance and a recommendation."],
  ["Upload scorer", "src/score_upload.py", "Baseline-period model + per-window shift z-score and reference error; states clearly that slow drift cannot be confirmed without reference values or long spans."]],
 widths=[3.7, 4.8, 7.9], fs=8.5)
P("To run the Air Quality experiments set the environment variable GSR_DATASET=air (or air_noenv) before build_cache.py, exp1_models.py, run_experiment.py and make_results_figs.py; src/make_eda_air.py draws its exploratory figures. Run order for the drift benchmark: src/data.py, src/build_cache.py, src/exp1_models.py, src/run_experiment.py, src/make_eda.py, src/make_results_figs.py, src/build_report.py; dashboard: streamlit run dashboard/app.py. The complete evaluation takes about 8 minutes on a laptop.")

# ============================================================ RESULTS
doc.add_heading("5. Results", 1)
P("All numbers below come from the chronological evaluation described above and are reproducible from the supplied code. They are results on two public benchmarks with simulated maintenance costs; they do not demonstrate field reliability or real maintenance savings.", italic=True)
doc.add_heading("5.1 Experiment 1: concentration estimation under drift", 2)
rows = []
for m in ["Random Forest", "Gradient Boosting (HGB)", "Ridge", "Calibration curve (1 feature)", "XGBoost", "PLS (5 comp.)"]:
    s, r = e1("stale", m), e1("recalibrated", m)
    rows.append([m, f"{s.mae:.0f}", f"{s.rmse:.0f}", f"{s.nmae:.2f}", f"{r.mae:.0f}", f"{r.rmse:.0f}", f"{r.nmae:.2f}"])
TABLE(["Model", "Stale MAE", "Stale RMSE", "Stale nMAE", "Recal. MAE", "Recal. RMSE", "Recal. nMAE"], rows, widths=[4.6, 1.8, 1.9, 1.9, 1.9, 2.0, 1.9], fs=8.5, hl=[0])
P("Table 1. Pooled over test batches 2-10 (ppmv). 'Stale': calibrated on batch 1 only. 'Recalibrated': calibrated before each batch on the most recent 100 samples per gas from earlier batches.", italic=True, size=9)
FIGURE("fig_exp1.png", 16.3)
P(f"The Random Forest is the most accurate and drift-tolerant model (stale MAE {e1('stale','Random Forest').mae:.0f} ppmv vs {e1('stale','Ridge').mae:.0f} for Ridge and {e1('stale','Calibration curve (1 feature)').mae:.0f} for a single-feature calibration curve), which is why it is the deployed model. A notable and somewhat surprising result: recalibrating on data from earlier batches did not improve the pooled error. The drift between batches is larger than what older reference points can correct. Recalibration only pays off when the calibration data are recent relative to the data being measured, which is the situation created in the simulation of Section 5.3 (calibration campaigns immediately precede the monitored windows).")
doc.add_heading("5.2 Error dynamics and the future-risk model", 2)
FIGURE("fig_error_drift.png", 16.3)
P("Figure 6 shows why the prediction problem is hard: after calibration, error does not rise smoothly with age. It jumps at batch boundaries and sometimes falls again, because batches differ in gas mix, concentration range and acquisition conditions.")
rowsr = [["HistGradientBoosting (proposed)"] + [f"{rk(s,'full',f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
         ["Logistic regression"] + [f"{rk(s,'logistic',f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
         ["Last observed error > tau"] + [f"{bs(s,REACT,f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
         ["Age only (windows since calibration)"] + [f"{bs(s,AGE,f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
         ["Prevalence of positives (chance PR-AUC)", f"{rk('A','full','prevalence'):.2f}", f"{rk('A','full','prevalence_onset'):.2f}", "-", f"{rk('B','full','prevalence'):.2f}", f"{rk('B','full','prevalence_onset'):.2f}", "-"]]
TABLE(["Predictor (test period)", "A: PR-AUC (all)", "A: PR-AUC (onset)", "A: Brier", "B: PR-AUC (all)", "B: PR-AUC (onset)", "B: Brier"], rowsr, widths=[5.2, 1.9, 2.0, 1.6, 1.9, 2.0, 1.6], fs=8.5, hl=[0])
P("Table 2. Future-risk prediction on frozen-model trajectories in the held-out test batches (H = 3 windows; mean of 5 reference-sampling seeds).", italic=True, size=9)
FIGURE("fig_risk.png", 16.3)
P(f"Overall PR-AUC looks high ({rk('A','full','pr_auc'):.2f} / {rk('B','full','pr_auc'):.2f}) but this is mostly persistence: once a frozen model is out of tolerance it nearly always stays out. On the harder onset task the model is barely above chance ({rk('A','full','pr_auc_onset'):.2f} / {rk('B','full','pr_auc_onset'):.2f} vs {rk('A','full','prevalence_onset'):.2f}) and below the 'age only' predictor. "
  f"A key reason is non-stationarity: in the validation period only {A['risk_val']['full']['prevalence_onset']*100:.0f}% of currently-in-tolerance rows turn bad within 3 windows, compared with {A['risk_test']['full']['prevalence_onset']*100:.0f}% in the test batches (later batches, including batch 10 collected much later, drift faster), so a model fitted on earlier regimes is mis-calibrated later (Brier {rk('A','full','brier'):.2f}). "
  f"At an alert threshold of 0.5 the model warned before {A['lead']['detected']} of {A['lead']['n_cross']} tolerance crossings in Split A (median lead {A['lead']['median_lead_windows']:.1f} windows) and {B['lead']['detected']} of {B['lead']['n_cross']} in Split B (median lead {B['lead']['median_lead_windows']:.1f} windows): useful lead time when it fires, but most crossings are missed.")
doc.add_heading("5.3 Maintenance-policy comparison (held-out test batches)", 2)
names = ["A. Fixed interval", "B. Raw-response threshold", C_, D_, N_]
rows = []
for sp in "AB":
    for pn in names:
        r = pt(sp, pn)
        rows.append([sp, pn, r.config, f"{r.cost:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]", f"{r.recal_per100:.1f}", f"{r.oot_pct:.0f}%", f"{r.unnecessary_pct:.0f}%"])
TABLE(["Split", "Policy", "Config tuned on validation", "Cost/window [95% CI]", "Recal./100 win.", "Windows > tau", "Unnecessary recal."], rows, widths=[1.1, 4.4, 3.4, 3.2, 1.6, 1.6, 1.9], fs=8, hl=[2, 3, 7, 8])
P("Table 3. Base cost scenario (C_R = 10, C_O = 2). Unnecessary recalibration = none of the next 3 windows would have exceeded tau. Highlighted rows: reactive baseline (C) and proposed policy (D).", italic=True, size=9)
FIGURE("fig_policy.png", 16.5)
FIGURE("fig_traces.png", 15.5)
pa, pb = A["paired"], B["paired"]
P(f"In the base scenario the reactive error-threshold policy (C) had the lowest simulated cost in both splits ({pt('A',C_).cost:.2f} and {pt('B',C_).cost:.2f}). The proposed policy (D) cost {pt('A',D_).cost:.2f} and {pt('B',D_).cost:.2f}; tuned on validation it degenerated toward 'rarely recalibrate' (theta_V set to 'never verify'; {pt('A',D_).recal_per100:.1f} and {pt('B',D_).recal_per100:.1f} recalibrations per 100 windows) and behaved much like never recalibrating ({pt('A',N_).cost:.2f} and {pt('B',N_).cost:.2f}). "
  f"The paired difference D minus C was +{pa['mean_diff'][0]:.2f} (95% CI {pa['mean_diff'][1]:.2f} to {pa['mean_diff'][2]:.2f}) in Split A and +{pb['mean_diff'][0]:.2f} ({pb['mean_diff'][1]:.2f} to {pb['mean_diff'][2]:.2f}) in Split B, so D was worse than C. Differences among A, B, C and 'never' are small relative to their confidence intervals, which are wide because each test period contains only about 40 windows and the start points overlap; none of the simple policies can be called conclusively best.")
doc.add_heading("5.4 Sensitivity to cost assumptions and to the tolerance", 2)
P("The right-hand panel of Figure 8 shows which policy is cheapest as relative costs change (Split A). When recalibration is expensive relative to being out of tolerance, doing nothing is cheapest; when out-of-tolerance operation is costly, the reactive error-threshold rule (C) or the raw-response threshold (B) wins. The proposed policy D is not the cheapest in any cell of the grid in either split.")
sens = pd.DataFrame(R["tau_sensitivity"]); rows = []
for q in (90, 95, 99):
    g = sens[sens.tau_q == q].set_index("policy"); rows.append([f"{q}th percentile (tau = {g.iloc[0].tau:.2f})"] + [f"{g.loc[p].cost:.2f}" for p in names])
TABLE(["Tolerance rule (Split A)", "A Fixed", "B Raw-resp.", "C Error thr.", "D Proposed", "Never"], rows, widths=[4.8, 2.2, 2.4, 2.4, 2.4, 2.2], fs=8.5)
P("Table 4. Simulated cost per window vs tolerance definition (base cost scenario). Policy D only approaches the best baselines when tau is loose.", italic=True, size=9)
doc.add_heading("5.5 Ablation", 2)
ab = [("D-logistic", "logistic", "Logistic risk model"), ("D-no_obs", "no_obs", "Without observed reference-error features"), ("D-no_labelfree", "no_labelfree", "Without label-free indicators"),
      ("D-no_age", "no_age", "Without age feature"), ("D-no_uncertainty", "no_uncertainty", "Without uncertainty features"), ("D-no_shift", "no_shift", "Without input-shift feature"),
      ("D-no_verify_persist", None, "Without verify / persistence logic")]
rows = [["Full proposed policy", f"{rk('A','full','pr_auc_onset'):.2f}", f"{pt('A',D_).cost:.2f}", f"{rk('B','full','pr_auc_onset'):.2f}", f"{pt('B',D_).cost:.2f}"]]
for k, key, lab in ab:
    rows.append([lab, "-" if key is None else f"{rk('A',key,'pr_auc_onset'):.2f}", f"{pt('A',k).cost:.2f}", "-" if key is None else f"{rk('B',key,'pr_auc_onset'):.2f}", f"{pt('B',k).cost:.2f}"])
TABLE(["Variant", "A: onset PR-AUC", "A: cost", "B: onset PR-AUC", "B: cost"], rows, widths=[6.4, 2.4, 2.2, 2.4, 2.2], fs=8.5)
P("Table 5. Ablations (policy re-tuned on validation for each variant). An environmental-feature ablation was impossible: the benchmark has no temperature or humidity. Differences between variants are inconsistent between splits and within noise; no component can be shown to contribute.", italic=True, size=9)


# ============================================================ SECOND DATASET
doc.add_heading("5.6 Second dataset: UCI Air Quality (reference analyser, temperature and humidity)", 2)
P("The whole pipeline was re-run unchanged on the Air Quality data to test whether the conclusions depend on the drift benchmark. Differences: the monitored unit is a five-sensor low-cost device measuring four targets (CO, benzene, NO2, NOx) against a reference analyser; windows are 72 hours; the chronological splits use calendar months (Split A: train March-September 2004, validation October-December, test January-April 2005; Split B: train March-August, validation September-November, test December-April); and the deployed concentration model uses the five sensor responses plus temperature, relative humidity and absolute humidity ('with environment'). The same pipeline was also run with sensor responses only ('no environment') to measure the value of environmental compensation. Tolerance, costs, grids and baselines follow the same rules as before; tolerance is again the 95th percentile of fresh-model error over the training months.")
doc.add_heading("Concentration estimation and environmental compensation", 3)
mods = ["XGBoost", "PLS (5 comp.)", "Calibration curve (1 feature)", "Random Forest", "Random Forest (sensors only, no T/RH)", "Ridge", "Ridge (sensors only, no T/RH)", "Gradient Boosting (HGB)"]
rows = [[m, f"{e2('stale', m).nmae:.2f}", f"{e2('recalibrated', m).nmae:.2f}"] for m in mods]
TABLE(["Model (Air Quality, months 2-14 pooled)", "Stale nMAE", "Recalibrated nMAE"], rows, widths=[8.4, 3.5, 3.9], fs=8.5, hl=[3, 4])
P("Table 6. Normalised MAE across the four targets. 'Stale': calibrated once on the first month; 'Recalibrated': calibrated before each month on the most recent 100 reference hours per target.", italic=True, size=9)
FIGURE("fig_exp1_air.png", 15.5)
P(f"Unlike the drift benchmark, recalibration with recent reference data clearly helps here (Random Forest nMAE {e2('stale','Random Forest').nmae:.2f} stale vs {e2('recalibrated','Random Forest').nmae:.2f} recalibrated). Adding temperature and humidity did not improve the Random Forest ({e2('recalibrated','Random Forest').nmae:.3f} with vs {e2('recalibrated','Random Forest (sensors only, no T/RH)').nmae:.3f} without) and helped Ridge only modestly ({e2('recalibrated','Ridge').nmae:.3f} vs {e2('recalibrated','Ridge (sensors only, no T/RH)').nmae:.3f}). With these sensors and this single site, environmental compensation is therefore not demonstrated to matter once the model is recalibrated recently; this is a finding about this dataset, not a general statement about humidity effects.")
doc.add_heading("Error dynamics, risk prediction and policies", 3)
FIGURE("fig_error_drift_air.png", 16.3)
ra, rb = RA["A"], RA["B"]
TABLE(["Air Quality, test period", "Split A", "Split B"],
 [["Tolerance tau (normalised)", f"{ra['tau']:.2f}", f"{rb['tau']:.2f}"],
  ["Risk model PR-AUC, all rows", f"{ra['risk_test']['full']['pr_auc']:.2f}", f"{rb['risk_test']['full']['pr_auc']:.2f}"],
  ["Risk model PR-AUC, onset subset", f"{ra['risk_test']['full']['pr_auc_onset']:.2f}", f"{rb['risk_test']['full']['pr_auc_onset']:.2f}"],
  ["'Age only' PR-AUC, onset subset", f"{ra['risk_test_baselines'][AGE]['pr_auc_onset']:.2f}", f"{rb['risk_test_baselines'][AGE]['pr_auc_onset']:.2f}"],
  ["'Last observed error > tau' PR-AUC, onset", f"{ra['risk_test_baselines'][REACT]['pr_auc_onset']:.2f}", f"{rb['risk_test_baselines'][REACT]['pr_auc_onset']:.2f}"],
  ["Chance level (onset prevalence)", f"{ra['risk_test']['full']['prevalence_onset']:.2f}", f"{rb['risk_test']['full']['prevalence_onset']:.2f}"],
  ["Brier score (proposed risk model)", f"{ra['risk_test']['full']['brier']:.2f}", f"{rb['risk_test']['full']['brier']:.2f}"],
  ["Tolerance crossings warned in advance (alert at 0.5)", f"{ra['lead']['detected']} of {ra['lead']['n_cross']}", f"{rb['lead']['detected']} of {rb['lead']['n_cross']}"]],
 widths=[8.6, 3.6, 3.6], fs=8.5)
P("Table 7. Future-risk prediction, Air Quality (with environment).", italic=True, size=9)
FIGURE("fig_risk_air.png", 16.3)
rows = []
for lab, RR in [("with T/RH", RA), ("sensors only", RN)]:
    for sp in "AB":
        for pn in names:
            r = ptx(RR, sp, pn); rows.append([lab, sp, pn, r.config, f"{r.cost:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]", f"{r.recal_per100:.1f}", f"{r.oot_pct:.0f}%"])
TABLE(["Model inputs", "Split", "Policy", "Config tuned on validation", "Cost/window [95% CI]", "Recal./100 win.", "Windows > tau"], rows, widths=[2.0, 1.0, 4.4, 3.2, 3.2, 1.6, 1.6], fs=7.5)
P("Table 8. Air Quality, base cost scenario (C_R = 10, C_O = 2), held-out test months.", italic=True, size=9)
FIGURE("fig_policy_air.png", 16.5)
FIGURE("fig_traces_air.png", 15.5)
ev_a = ptx(RA, "A", "Recalibrate every window").oot_pct; ev_b = ptx(RA, "B", "Recalibrate every window").oot_pct
wa, wb = winners(RA, "A"), winners(RA, "B")
P(f"Results mirror the drift benchmark. The proposed policy was not the cheapest in any cell of the cost grid (cheapest in Split A: {', '.join(f'{k} in {v} cells' for k, v in wa.items())}; in Split B: {', '.join(f'{k} in {v} cells' for k, v in wb.items())}). The risk model is no better than simple predictors on the onset task (differences of at most about 0.03 PR-AUC), and in the test months most rows are already positive (onset prevalence {ra['risk_test']['full']['prevalence_onset']:.2f} and {rb['risk_test']['full']['prevalence_onset']:.2f}), so there is little to predict. "
  f"A new, important observation: because fresh-model error rises from about September onwards (Figure 10), even recalibrating at every window left {ev_a:.0f}% (Split A) and {ev_b:.0f}% (Split B) of test windows above a tolerance fixed from the earlier months. When a recalibrated model cannot get back inside tolerance, the problem is the model's accuracy under changing conditions rather than staleness, and no recalibration schedule, however clever, can fix it. This argues for choosing tau from the application and for adding model re-training or sensor replacement to the action set. Removing temperature and humidity changed policy costs very little (Table 8), consistent with the concentration-model result.")


# ============================================================ THIRD DATASET
import json as _j
RS = _j.load(open(ROOT / "reports" / "results_senseur.json")) if (ROOT / "reports" / "results_senseur.json").exists() else None
if RS:
    doc.add_heading("5.7 Third dataset: SensEURCity (field-deployed electrochemical sensors, multiple units)", 2)
    P("SensEURCity [19, 20] contains 85 open low-cost AirSensEUR units deployed in Antwerp, Oslo and Zagreb in 2020-2021, with reference measurements only during co-location periods before and after deployment. We used 10 Antwerp units (hourly means, at least 40 valid minutes per hour) and three electrochemical targets: NO2, CO and NO. The ozone sensor signal is not included in the public release, so ozone was not evaluated. For each unit and target a Random Forest was calibrated on the first 28 days of the first co-location (inputs: the three electrochemical channels, temperature, relative humidity, absolute humidity), tested on the rest of that co-location ('fresh'), and then applied unchanged to the second co-location about 10 months later ('stale') or refitted on its first 14 days ('recalibrated'). Tolerance is the 95th percentile of the fresh-model 72-hour normalised error. Because no reference exists during the roughly eight deployment months, the monitoring policy simulation could not be run on this dataset; only this calibrate-deploy-verify check is possible.")
    rows = [[t, f"{RS[t]['median']['fresh']:.2f}", f"{RS[t]['median']['stale']:.2f}", f"{RS[t]['median']['recal']:.2f}", f"{RS[t]['tau']:.2f}", f"{RS[t]['rho_shift_unit']:+.2f}"] for t in ["NO2", "CO", "NO"]]
    TABLE(["Target", "Fresh nMAE", "Stale nMAE", "Recalibrated nMAE", "Tolerance tau", "Spearman: input shift vs error (units)"], rows, widths=[2.2, 2.4, 2.4, 3.2, 2.6, 4.2], fs=8.5)
    P("Table 9. Median across 10 Antwerp units. nMAE is MAE divided by the median reference concentration of each unit.", italic=True, size=9)
    FIGURE("fig_senseur.png", 15.5)
    P("Observations (10 units, one city, so descriptive only): error increased between co-locations (most for NO), recalibration helped only for NO and not for NO2 or CO, and no unit's median error exceeded the tolerance in a way that would have triggered recalibration. The label-free input-shift indicator correlated inconsistently with error across gases (Spearman between units from -0.41 to +0.48, n = 10), so it is not a reliable stand-alone drift detector. These results again do not support a claim that predictive recalibration outperforms simple reference-based checks.")

# ============================================================ DISCUSSION
doc.add_heading("6. Discussion, Limitations and Future Work", 1)
doc.add_heading("6.1 What the results do and do not show", 2)
BL([("Hypothesis not supported on either benchmark. ", "The predictive, reliability-aware policy did not reduce simulated maintenance cost relative to simple baselines on the drift benchmark or on the Air Quality data, and the learned risk model did not beat a time-since-calibration predictor on onset prediction. We do not claim reduced recalibrations or maintenance savings."),
    ("Environmental compensation not demonstrated. ", "On the Air Quality data, adding temperature and humidity to the concentration model gave no clear gain for Random Forest and a small one for Ridge; policy costs were essentially unchanged. This covers one device and one site only."),
    ("Tolerance matters as much as the schedule. ", "On the Air Quality data a tolerance fixed from early months was exceeded in many later windows even with continuous recalibration, so the limiting factor was model accuracy under changing conditions, not calibration staleness."),
    ("A strong, cheap baseline emerged. ", "Tracking the sparsely observed reference error against a pre-declared tolerance and recalibrating when it is exceeded (policy C) was the most robust of the active policies across both splits and tolerance definitions (doing nothing is cheapest in the half of the cost grid where out-of-tolerance operation is cheap or recalibration is expensive). Measuring reliability against a reference mattered more here than predicting it."),
    ("Why prediction struggled (hypotheses, not proven). ", "(i) Very few independent time points: 139 windows from 10 batches; (ii) regime shifts between batches change the base rate of exceedance; (iii) batch boundaries cause jumps that are not predictable from within-batch history; (iv) the label-free indicators are crude; (v) no environmental or operating-hour data exist in the benchmark."),
    ("Useful by-products. ", "A reproducible chronological evaluation framework with explicit costs, reference sparsity and ablations; evidence that Random Forest is the most drift-tolerant concentration model among those tested; evidence that recalibrating with stale (older-batch) references does not help.")])
doc.add_heading("6.2 Limitations", 2)
BL(["Two public benchmarks, each with a single sensor array or device rather than many individually identified sensors; within-batch order assumed chronological in the drift benchmark; the Air Quality data are hourly averages from one road-side site.",
    "The drift benchmark has no temperature, humidity, operating-hour, maintenance-event or reference-uncertainty data. The Air Quality data adds temperature and humidity and real timestamps but is one device at one site over 13 months, with no maintenance log or reference uncertainty. Real maintenance savings are not evaluated on either.",
    "Reference checks are simulated by sampling labelled measurements; costs are assumptions. Protocol revision: the tolerance rule (95th percentile of fresh-model error) and the base cost scenario were fixed after an initial exploratory run showed that a looser rule (1.5 x median) labelled 96% of rows positive; that exploratory run printed test-period numbers, so the tolerance/cost design is not fully blind to the test data. Thresholds, models and baselines were nevertheless fitted on training/validation windows only.",
    "Small test sets (about 40 windows per split), overlapping simulation starts and wide confidence intervals. The proposed policy's search grid was widened once after validation showed tuned values at its edge; reported results use the widened grid.",
    "Tolerance tau is data-derived, not application-derived."])
doc.add_heading("6.3 Future work", 2)
BL(["Collect the supplementary controlled dataset: low-cost sensors with known IDs, a calibrated reference or traceable gas standard, logged temperature/humidity, operating hours and repeated campaigns over months (with safe, supervised gas handling).",
    "Train the risk model on more trajectories (per-sensor streams), use regime-aware or online-updating models, calibrate probabilities, and test uncertainty-aware (e.g. conformal) triggers.",
    "Replace assumed costs with stakeholder cost data; derive tau from the intended application.",
    "Evaluate on additional public drift datasets and compare with drift-compensation methods followed by the same decision policy."])
doc.add_heading("6.4 Conclusion", 2)
P("This study formulated measurement reliability, rather than signal drift or classification accuracy, as the target of a maintenance decision framework, built an end-to-end prototype, and evaluated it with strict chronological protocols and transparent costs. On both the UCI drift benchmark and the UCI Air Quality data the predictive component did not outperform simple baselines, so the practical recommendation from this evidence is to monitor sparse reference error against a justified tolerance. The framework, code and the explicit list of missing data provide a basis for a controlled follow-up experiment that could properly test the predictive idea.")

# ============================================================ REFERENCES
doc.add_heading("References", 1)
refs = ["Vergara, A., Vembu, S., Ayhan, T., Ryan, M. A., Homer, M. L., & Huerta, R. (2012). Chemical gas sensor drift compensation using classifier ensembles. Sensors and Actuators B: Chemical, 166-167, 320-329. https://doi.org/10.1016/j.snb.2012.01.074",
 "Rodriguez-Lujan, I., Fonollosa, J., Vergara, A., Homer, M., & Huerta, R. (2014). On the calibration of sensor arrays for pattern recognition using the minimal number of experiments. Chemometrics and Intelligent Laboratory Systems, 130, 123-134. https://doi.org/10.1016/j.chemolab.2013.10.012",
 "Fonollosa, J., Rodriguez-Lujan, I., & Huerta, R. (2015). Chemical gas sensor array dataset. Data in Brief, 3, 85-89. https://doi.org/10.1016/j.dib.2015.01.003",
 "Vergara, A. (2012). Gas Sensor Array Drift at Different Concentrations [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5MK6M",
 "Maho, P., Herrier, C., Livache, T., Comon, P., & Barthelme, S. (2022). A calibrant-free drift compensation method for gas sensor arrays. Chemometrics and Intelligent Laboratory Systems, 225, 104549. https://doi.org/10.1016/j.chemolab.2022.104549",
 "Kim, S., Shin, M., Kang, K., Lee, D.-H., Churchill, D. G., & Jang, Y. J. (2026). Drift-robust lightweight deep learning on open gas sensor benchmarks: A reproducible architecture study with CBRN applicability mapping. Molecules, 31(11), 1884. https://doi.org/10.3390/molecules31111884",
 "Padilla, M., Perera, A., Montoliu, I., Chaudry, A., Persaud, K., & Marco, S. (2010). Drift compensation of gas sensor array data by orthogonal signal correction. Chemometrics and Intelligent Laboratory Systems, 100(1), 28-35. https://doi.org/10.1016/j.chemolab.2009.10.002",
 "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32. https://doi.org/10.1023/A:1010933404324",
 "Friedman, J. H. (2001). Greedy function approximation: a gradient boosting machine. Annals of Statistics, 29(5), 1189-1232. https://doi.org/10.1214/aos/1013203451",
 "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825-2830.",
 "Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. Proceedings of the 8th IEEE International Conference on Data Mining (ICDM), 413-422. https://doi.org/10.1109/ICDM.2008.17",
 "Lin, J., & Zhan, X. (2026). Sensor-drift compensation in electronic-nose-based gas recognition using knowledge distillation. Informatics, 13(1), 15. https://doi.org/10.3390/informatics13010015",
 "Krayden, A., Avraham, M., Ashkar, H., Blank, T., Stolyarova, S., & Nemirovsky, Y. (2025). TinyML-based real-time drift compensation for gas sensors using spectral-temporal neural networks. Chemosensors, 13(7), 223. https://doi.org/10.3390/chemosensors13070223",
 "Li, R., Li, Z., Kofi, B. A., Sun, J., He, Y., & Jiao, M. (2026). A comprehensive review of algorithms for drift compensation in metal oxide semiconductor gas sensor arrays. Chemosensors, 14(6), 143. https://doi.org/10.3390/chemosensors14060143",
 "Tancev, G. (2021). Relevance of drift components and unit-to-unit variability in the predictive maintenance of low-cost electrochemical sensor systems in air quality monitoring. Sensors, 21(9), 3298. https://doi.org/10.3390/s21093298",
 "D'Elia, G., Ferro, M., Sommella, P., Ferlito, S., De Vito, S., & Di Francia, G. (2024). Concept drift mitigation in low-cost air quality monitoring networks. Sensors, 24(9), 2786. https://doi.org/10.3390/s24092786",
 "De Vito, S., Massera, E., Piga, M., Martinotto, L., & Di Francia, G. (2008). On field calibration of an electronic nose for benzene estimation in an urban pollution monitoring scenario. Sensors and Actuators B: Chemical, 129(2), 750-757. https://doi.org/10.1016/j.snb.2007.09.060",
 "De Vito, S. (2008). Air Quality [Dataset]. UCI Machine Learning Repository (CC BY 4.0). https://doi.org/10.24432/C59K5F",
 "Van Poppel, M., Schneider, P., Peters, J., Yatkin, S., Gerboles, M., Matheeussen, C., Bartonova, A., Davila, S., Signorini, M., Vogt, M., Dauge, F. R., Skaar, J. S., & Haugen, R. (2023). SensEURCity: A multi-city air quality dataset collected for 2020/2021 using open low-cost sensor systems. Scientific Data, 10, 322. https://doi.org/10.1038/s41597-023-02135-w",
 "Yatkin, S., Gerboles, M., Van Poppel, M., Schneider, P., Peters, J., Matheeussen, C., Bartonova, A., Davila, S., et al. (2023). SensEURCity: A multi-city air quality dataset collected using networks of open low-cost sensor systems [Dataset]. Zenodo (CC BY 4.0). https://doi.org/10.5281/zenodo.7669644"]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph(f"[{i}] {r}"); p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8); p.paragraph_format.space_after = Pt(3)
    for run in p.runs: run.font.size = Pt(9.5)
P("Reference check: every DOI above was resolved against the Crossref registry (and the dataset DOI against DataCite) on 12 December 2026 and matched the title, authors, venue, volume and pages given. The Fonollosa et al. (2015) record differs from the project proposal, which gave pages 1-4 and DOI 10.1016/j.dib.2015.02.005 (that DOI belongs to an unrelated paper); the correct details are used here. Reference [10] has no DOI; it is cited from the journal volume.", italic=True, size=9)

# ============================================================ APPENDIX
doc.add_heading("Appendix A. Reproducibility and data dictionary", 1)
TABLE(["Item", "Value"],
 [["Dataset", "UCI 270, batch1.dat ... batch10.dat (libsvm-like: 'gas;concentration 1:f1 ... 128:f128')"],
  ["Feature naming", "s{1..16}_{dR, dRn, ema_inc_001, ema_inc_01, ema_inc_1, ema_dec_001, ema_dec_01, ema_dec_1} (order per UCI documentation)"],
  ["Windows", "139 windows; windows per batch 1..10: 4, 12, 16, 2, 2, 23, 36, 3, 5, 36"],
  ["Calibration campaign", "latest 100 labelled samples per gas up to the current window"],
  ["Horizon H", "3 windows"],
  ["Air Quality data", "AirQualityUCI.csv; 8,991 usable hours; targets CO, C6H6, NO2, NOx; 135 windows of 72 h; months 1-14 (Mar-2004 to Apr-2005); Split A 1-7 / 8-10 / 11-14, Split B 1-6 / 7-9 / 10-14; env features T, RH, AH"],
  ["Reference sampling", "10% routine, 30% monitor, 100% verify; seeds 0-4 (evaluation), 100-102 (risk-model training)"],
  ["Splits", "A: 1-6 / 7-8 / 9-10; B: 1-5 / 6-7 / 8-10"],
  ["Cost scenarios", "C_R in {5,10,20}, C_O in {0.5,1,2,4}; C_V = 0.2 C_R, C_M = 0.05 C_R; base = (10, 2)"],
  ["Software", "Python 3, pandas, NumPy, scikit-learn, XGBoost, matplotlib, Streamlit"]], widths=[4, 12.4], fs=8.5)
out = ROOT / "reports" / "Reliability_Aware_Gas_Sensor_Research_Report.docx"
try:
    doc.save(out)
except PermissionError:                       # file open in Word: do not touch it, save next to it
    out = out.with_name(out.stem + "_updated.docx"); doc.save(out)
print("saved", out.name)
