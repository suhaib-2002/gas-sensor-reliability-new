"""Builds the research paper (Word). Every score is read from reports/*.json and *.csv.
Reuses the data loading and table helpers at the top of build_report.py."""
import re
from pathlib import Path

_src = (Path(__file__).parent / "build_report.py").read_text(encoding="utf8")
exec(_src[:_src.index('# ============================================================ TITLE')])
import json as _j
RS = _j.load(open(ROOT / "reports" / "results_senseur.json"))

REFS = {
 "vergara": "Vergara, A., Vembu, S., Ayhan, T., Ryan, M. A., Homer, M. L., & Huerta, R. (2012). Chemical gas sensor drift compensation using classifier ensembles. Sensors and Actuators B: Chemical, 166-167, 320-329. https://doi.org/10.1016/j.snb.2012.01.074",
 "rodriguez": "Rodriguez-Lujan, I., Fonollosa, J., Vergara, A., Homer, M., & Huerta, R. (2014). On the calibration of sensor arrays for pattern recognition using the minimal number of experiments. Chemometrics and Intelligent Laboratory Systems, 130, 123-134. https://doi.org/10.1016/j.chemolab.2013.10.012",
 "fonollosa": "Fonollosa, J., Rodriguez-Lujan, I., & Huerta, R. (2015). Chemical gas sensor array dataset. Data in Brief, 3, 85-89. https://doi.org/10.1016/j.dib.2015.01.003",
 "uci270": "Vergara, A. (2012). Gas Sensor Array Drift at Different Concentrations [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5MK6M",
 "maho": "Maho, P., Herrier, C., Livache, T., Comon, P., & Barthelme, S. (2022). A calibrant-free drift compensation method for gas sensor arrays. Chemometrics and Intelligent Laboratory Systems, 225, 104549. https://doi.org/10.1016/j.chemolab.2022.104549",
 "kim": "Kim, S., Shin, M., Kang, K., Lee, D.-H., Churchill, D. G., & Jang, Y. J. (2026). Drift-robust lightweight deep learning on open gas sensor benchmarks: A reproducible architecture study with CBRN applicability mapping. Molecules, 31(11), 1884. https://doi.org/10.3390/molecules31111884",
 "padilla": "Padilla, M., Perera, A., Montoliu, I., Chaudry, A., Persaud, K., & Marco, S. (2010). Drift compensation of gas sensor array data by orthogonal signal correction. Chemometrics and Intelligent Laboratory Systems, 100(1), 28-35. https://doi.org/10.1016/j.chemolab.2009.10.002",
 "breiman": "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32. https://doi.org/10.1023/A:1010933404324",
 "friedman": "Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. Annals of Statistics, 29(5), 1189-1232. https://doi.org/10.1214/aos/1013203451",
 "sklearn": "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825-2830.",
 "iforest": "Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. Proceedings of the 8th IEEE International Conference on Data Mining, 413-422. https://doi.org/10.1109/ICDM.2008.17",
 "lin": "Lin, J., & Zhan, X. (2026). Sensor-drift compensation in electronic-nose-based gas recognition using knowledge distillation. Informatics, 13(1), 15. https://doi.org/10.3390/informatics13010015",
 "krayden": "Krayden, A., Avraham, M., Ashkar, H., Blank, T., Stolyarova, S., & Nemirovsky, Y. (2025). TinyML-based real-time drift compensation for gas sensors using spectral-temporal neural networks. Chemosensors, 13(7), 223. https://doi.org/10.3390/chemosensors13070223",
 "li": "Li, R., Li, Z., Kofi, B. A., Sun, J., He, Y., & Jiao, M. (2026). A comprehensive review of algorithms for drift compensation in metal oxide semiconductor gas sensor arrays. Chemosensors, 14(6), 143. https://doi.org/10.3390/chemosensors14060143",
 "tancev": "Tancev, G. (2021). Relevance of drift components and unit-to-unit variability in the predictive maintenance of low-cost electrochemical sensor systems in air quality monitoring. Sensors, 21(9), 3298. https://doi.org/10.3390/s21093298",
 "delia": "D'Elia, G., Ferro, M., Sommella, P., Ferlito, S., De Vito, S., & Di Francia, G. (2024). Concept drift mitigation in low-cost air quality monitoring networks. Sensors, 24(9), 2786. https://doi.org/10.3390/s24092786",
 "devito": "De Vito, S., Massera, E., Piga, M., Martinotto, L., & Di Francia, G. (2008). On field calibration of an electronic nose for benzene estimation in an urban pollution monitoring scenario. Sensors and Actuators B: Chemical, 129(2), 750-757. https://doi.org/10.1016/j.snb.2007.09.060",
 "uciair": "De Vito, S. (2008). Air Quality [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C59K5F",
 "poppel": "Van Poppel, M., Schneider, P., Peters, J., Yatkin, S., Gerboles, M., Matheeussen, C., Bartonova, A., Davila, S., Signorini, M., Vogt, M., Dauge, F. R., Skaar, J. S., & Haugen, R. (2023). SensEURCity: A multi-city air quality dataset collected for 2020/2021 using open low-cost sensor systems. Scientific Data, 10, 322. https://doi.org/10.1038/s41597-023-02135-w",
 "yatkin": "Yatkin, S., Gerboles, M., Van Poppel, M., Schneider, P., Peters, J., Matheeussen, C., Bartonova, A., Davila, S., et al. (2023). SensEURCity: A multi-city air quality dataset collected using networks of open low-cost sensor systems [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.7669644",
}
ORDER = []
def c(text):
    def sub(m):
        nums = []
        for k in m.group(1).split(","):
            assert k in REFS, k
            if k not in ORDER: ORDER.append(k)
            nums.append(ORDER.index(k) + 1)
        return "[" + ", ".join(map(str, sorted(nums))) + "]"
    return re.sub(r"\[@([\w,]+)\]", sub, text)

def H(t, l=1): doc.add_heading(t, l)
def T(text, **kw):
    p = P(c(text), **kw)
    if "align" not in kw: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p
NF = [0]; NT = [0]
def FIG_(name, caption, width=15.8):
    NF[0] += 1; FIGURE(name, width); P(f"Figure {NF[0]}. {caption}", italic=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
def TAB(caption, header, rows, **kw):
    NT[0] += 1
    p = P(f"Table {NT[0]}. {c(caption)}", italic=True, size=9); p.paragraph_format.keep_with_next = True
    TABLE(header, [[c(str(v)) for v in r] for r in rows], **kw)
names = ["A. Fixed interval", "B. Raw-response threshold", C_, D_, N_]
short = {"A. Fixed interval": "A. Fixed interval", "B. Raw-response threshold": "B. Raw-response threshold", C_: "C. Reactive error threshold", D_: "D. Predictive (proposed)", N_: "Never recalibrate"}
m1 = lambda mode, mod: e1(mode, mod)
rf, ridge, curve = m1("stale", "Random Forest"), m1("stale", "Ridge"), m1("stale", "Calibration curve (1 feature)")
tauA, tauB = A["tau"], B["tau"]
pa, pb = A["paired"]["mean_diff"], B["paired"]["mean_diff"]
def wins(RR, sp):
    return winners(RR, sp)

# ---------------------------------------------------------------- front matter
H("1. Title")
P("Reliability-Aware Sensor Health Assessment and Predictive Recalibration of Low-Cost Gas Sensors Using Machine Learning", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
P("Suhaib Ahmad", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
P("Roll Number: mscs26009, MS Computer Science", size=10, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)
H("Abstract", 2)
T(f"Low-cost gas sensors drift over time, so that the accuracy of their concentration estimates degrades without any visible sign of failure. Recalibration is usually scheduled at fixed intervals or performed after an error has been noticed, while most research on drift addresses gas classification rather than the timing of maintenance. This study formulates measurement reliability as the target of a maintenance decision and proposes a framework that estimates concentration, tracks error against sparse reference checks, predicts the probability that the error will exceed a tolerance, and recommends whether to continue, monitor, verify or recalibrate. The framework was implemented as a reproducible software prototype and evaluated in strict chronological order on the UCI Gas Sensor Array Drift dataset (13,910 measurements over 36 months), with a second evaluation on the UCI Air Quality dataset and a limited check on the field-deployed SensEURCity dataset. A Random Forest was the most drift-tolerant concentration model on the primary benchmark, with a pooled mean absolute error (MAE) of {rf.mae:.0f} ppmv. The learned risk model did not generalise convincingly across time, with a precision-recall area under the curve (PR-AUC) of {rk('A','full','pr_auc_onset'):.2f} and {rk('B','full','pr_auc_onset'):.2f} on sensors that were still within tolerance, against a chance level of {rk('A','full','prevalence_onset'):.2f}. The proposed predictive policy did not reduce simulated maintenance cost. A simple reactive rule based on sparsely observed reference error achieved a cost of {pt('A',C_).cost:.2f} per window against {pt('A',D_).cost:.2f} for the proposed policy in the first chronological split. The findings indicate that, for the data studied, measuring reliability against a reference is more useful than predicting it, and they identify the data that a conclusive test of predictive recalibration would require.")
P("Keywords: gas sensors, sensor drift, predictive maintenance, recalibration, concentration estimation, chronological evaluation, decision support", italic=True, size=10)

H("2. Introduction")
T("Low-cost gas sensors make dense and affordable measurement possible in environmental and industrial monitoring [@devito,fonollosa]. Their usefulness is limited by drift, a gradual and irregular change in the response to the same stimulus caused by ageing, contamination, environmental variation and changes in the measurement system [@vergara,li]. A substantial literature addresses drift through signal correction and adaptive classification. An operator, however, faces a different question, namely whether a sensor is still measuring accurately enough for its purpose and when it should be recalibrated.")
T("This study examines that question as a data science problem. Its contributions are the following.")
BL(["A formulation of recalibration as a decision based on predicted concentration error relative to a declared tolerance.",
    "A software prototype comprising a data pipeline, a risk model, four maintenance policies, a cost-based simulator and an interactive dashboard.",
    "A chronological evaluation on two public benchmarks with explicit baselines, ablations and sensitivity analysis.",
    "A transparent report of negative results for the predictive component, together with the data requirements for a conclusive test."])

H("3. Problem Statement")
T("A change in the raw reading of a sensor is not by itself evidence that the sensor has become unreliable. A sensor that returns a response of 255 for a given reference concentration when new may return 300 six months later. The difference may reflect ageing, an environmental change, a real change in concentration or a combination of these factors. The operational question is whether the concentration estimate remains sufficiently close to a trusted reference value.")
T("Fixed-interval recalibration spends effort on sensors that may still be reliable, whereas reactive recalibration allows inaccurate data to accumulate until the error is noticed. Methods for drift compensation attempt to correct the signal or preserve classification accuracy. Neither a corrected signal nor a stable classification score demonstrates that the measured concentration is accurate. The research problem is therefore the lack of a sufficiently evaluated decision process that links long-term sensor behaviour to a prediction of future measurement error and to a cost-aware recalibration recommendation.")
H("3.1 Research question and objectives", 2)
T("The research question is how machine learning can use the temporal behaviour of low-cost gas sensors, together with available environmental and reference measurements, to distinguish acceptable response variation from measurement degradation, predict future error and recommend recalibration at an appropriate time. The objectives are listed below.")
NL(["To construct a temporal dataset and feature set describing long-term sensor behaviour.",
    "To estimate gas concentration and quantify error against reference concentrations.",
    "To investigate how sensor age and measured environmental conditions relate to reliability.",
    "To predict whether future error will exceed an application tolerance.",
    "To design an interpretable and cost-sensitive policy with the actions continue, monitor, verify and recalibrate.",
    "To compare the policy with fixed-interval and threshold-based baselines under chronological evaluation."])

H("4. Literature Review")
H("4.1 Drift benchmarks and compensation", 2)
T("Vergara et al. [@vergara] introduced a 36-month dataset from an array of 16 metal-oxide sensors and showed that an ensemble of support vector machines, weighted by performance on recent data, maintains gas discrimination under drift. The dataset has since been documented in detail [@fonollosa] and is publicly archived [@uci270]. Signal-level correction, for example orthogonal signal correction, removes variation unrelated to the target [@padilla]. More recent work reduces the need for calibration samples [@maho], distils knowledge from earlier sessions [@lin], or deploys compact neural networks on constrained hardware [@kim,krayden]. A recent review notes the heavy reuse of the UCI benchmark and the associated risk of overfitting to it [@li].")
H("4.2 Calibration effort and recalibration timing", 2)
T("Rodriguez-Lujan et al. [@rodriguez] studied how to select a small number of calibration experiments, which addresses the cost of calibration but not its timing. Field studies of low-cost air-quality devices calibrate sensor responses against reference analysers [@devito]. Closest to the present work are studies of predictive maintenance for electrochemical sensors based on drift components [@tancev] and of concept-drift mitigation in low-cost monitoring networks [@delia].")
TAB("Position of this study relative to the main strands of prior work.", ["Strand", "Primary target", "Decides when to recalibrate", "Sources"],
    [["Drift benchmarks and classifiers", "Gas identity under drift", "No", "[@vergara,fonollosa]"],
     ["Signal compensation and adaptation", "Corrected signal or accuracy", "No", "[@padilla,maho,kim,krayden,lin]"],
     ["Calibration design and field calibration", "Calibration effort and accuracy", "Not as a policy", "[@rodriguez,devito]"],
     ["Maintenance of low-cost sensors", "Drift detection and recalibration", "Partly, in air-quality networks", "[@tancev,delia]"],
     ["This study", "Error relative to tolerance", "Yes, with explicit costs", "This work"]], widths=[5.0, 4.6, 3.8, 2.9])
H("4.3 Research gap", 2)
T("Prior work has made considerable progress on compensation, recognition under drift, calibration design and lightweight adaptation, and it should not be read as ignoring calibration or reliability. The gap addressed here is narrower. Among the sources reviewed, no chronological evaluation was found of a cost-aware recalibration policy driven by concentration error on a metal-oxide gas sensor array drift benchmark. Such a framework should estimate error from reference measurements, assess whether the error is stable or likely to exceed a declared tolerance, and translate that assessment into an action while accounting for the costs of false alarms and delayed recalibration. This statement concerns the reviewed sources and does not claim that no such study exists.")

H("5. Proposed Solution / Methodology")
T("The proposed solution is a condition-based decision-support framework. It estimates concentration, measures error against reference values, tracks the error over time, predicts the risk of crossing a tolerance and recommends an action. It is intended for research and evaluation and does not replace traceable calibration or certified safety equipment.")
FIG_("fig_architecture.png", "Architecture of the proposed framework.")
H("5.1 Research design and data", 2)
T("A quantitative experimental design was adopted. The primary benchmark is the UCI Gas Sensor Array Drift at Different Concentrations dataset [@uci270], which contains 13,910 measurements in 10 sequential batches from 16 metal-oxide sensors exposed to six gases (ethanol, ethylene, ammonia, acetaldehyde, acetone and toluene) at concentrations between 1 and 1000 ppmv. Each measurement has 128 derived features. The dataset provides no temperature, humidity, operating-hour, maintenance or reference-uncertainty records, so these quantities were not invented and their effects were not evaluated on it.")
T("The UCI Air Quality dataset [@devito,uciair] was added because it includes environmental variables and a co-located reference analyser. It contains hourly records from March 2004 to April 2005 for five metal-oxide sensors, with reference concentrations of carbon monoxide, benzene, nitrogen dioxide and nitrogen oxides, and with temperature and humidity. After removal of hours with missing sensor or environmental values, 8,991 hours remained. The non-methane hydrocarbon target was excluded because about 90 percent of its values are missing. The SensEURCity dataset [@poppel,yatkin] was used for a limited calibrate, deploy and verify check on field-deployed electrochemical sensors.")
H("5.2 Preprocessing and monitoring windows", 2)
T("Data were audited for missing values, duplicates and implausible entries, and raw files were not modified. On the drift benchmark, measurements were grouped into consecutive windows of 100 samples that never cross a batch boundary, which produced 139 windows. Rows within a batch were assumed to be in acquisition order. On the Air Quality data a window covers 72 hours within one calendar month, which produced 135 windows. No random splitting was used, because adjacent measurements share the same drift state and would leak information. Every quantity used by a model at a given window was computed only from data observed up to that window.")
H("5.3 Concentration model and measurement error", 2)
T("One concentration model was deployed per gas and calibrated on the 100 most recent reference samples of that gas. A Random Forest with 60 trees [@breiman,sklearn] served as the deployed model and a Ridge regression trained on the same data served as a shadow model. For a reference concentration y and an estimate y', the absolute error is e = |y' - y|. Because the gases span different ranges, the normalised error e / s was used, where s is the median concentration of the gas in the early batches. The window error is the mean normalised error over the window and was used only for labelling and evaluation.")
H("5.4 Observable information and tolerance", 2)
T("In practice a reference value is available for only a small share of measurements. The simulation therefore revealed reference values for 10 percent of samples in routine operation, 30 percent after a monitor recommendation and all samples of a window after a verify recommendation, using five random seeds. Three indicators that require no reference were also computed, namely the spread of the Random Forest trees, the disagreement between the Random Forest and the Ridge model, and the shift of the input features from the calibration set. The number of windows since calibration served as a proxy for age.")
T(f"The tolerance was fixed before test evaluation as the 95th percentile of the error of freshly calibrated models over the training windows, so that a newly calibrated model lies within tolerance about 95 percent of the time. The resulting values were {tauA:.3f} for Split A and {tauB:.3f} for Split B in normalised units. The 90th and 99th percentiles were examined as sensitivity checks. In a real deployment the tolerance should be derived from the application.")
H("5.5 Risk model and decision policy", 2)
T("The prediction target is whether the error of the deployed model will exceed the tolerance within the next three windows if no recalibration takes place. Training examples were generated from trajectories in which a model calibrated at one window was followed over later windows. A histogram gradient boosting classifier [@friedman] was proposed, with logistic regression as a baseline, using eleven features describing age, observed reference error, number of reference samples, tree spread, model disagreement and input shift. Anomaly detection methods such as Isolation Forest [@iforest] were not used as triggers, because an unusual response does not prove an inaccurate concentration.")
T("After each window the proposed policy computes the risk p. It recommends recalibration if the verified error exceeds the tolerance or if p reaches an upper threshold for a set number of consecutive windows. It requests verification if p lies between the verification and recalibration thresholds or if reference data are insufficient, recommends closer monitoring if p exceeds half the verification threshold, and otherwise continues. All thresholds were tuned on validation data and then fixed.")
FIG_("fig_decision_flow.png", "Decision policy applied after each monitoring window.", 14)
H("5.6 Baselines, chronological protocol and cost model", 2)
T("The proposed policy (D) was compared with a fixed recalibration interval (A), a threshold on the reference-free input shift (B) and a reactive rule that recalibrates when the observed reference error exceeds a multiple of the tolerance (C). Never recalibrating and recalibrating at every window served as bounds. Split A used batches 1 to 6 for training, 7 to 8 for validation and 9 to 10 for testing. Split B used batches 1 to 5, 6 to 7 and 8 to 10 respectively. For the Air Quality data, Split A used months 1 to 7, 8 to 10 and 11 to 14, and Split B used months 1 to 6, 7 to 9 and 10 to 14.")
FIG_("fig_protocol.png", "Chronological evaluation protocol, shown for Split A.")
T("Simulations started at every fourth test window with a freshly calibrated model. The cost per window is the sum of the costs of recalibrations, verifications, monitored windows and windows out of tolerance, divided by the number of windows. In the base scenario these costs were 10, 2, 0.5 and 2 relative units. A grid of recalibration costs of 5, 10 and 20 and out-of-tolerance costs of 0.5, 1, 2 and 4 was also evaluated. These values are assumptions and are not measured maintenance costs.")
H("5.7 Evaluation metrics", 2)
T("Concentration estimates were assessed with MAE, root mean squared error (RMSE) and normalised MAE (nMAE). The risk model was assessed with PR-AUC, the Brier score and the lead time before tolerance crossings. Because a model that is already out of tolerance usually remains so, results are also reported for the onset subset, which contains only cases still within tolerance. Policies were assessed with simulated cost, recalibrations per 100 windows, the share of windows out of tolerance and the share of unnecessary recalibrations, with bootstrap 95 percent confidence intervals (CI).")

H("6. Implementation")
T("The prototype was written in Python using pandas, NumPy, scikit-learn, XGBoost, matplotlib and Streamlit. The modules are summarised below.")
TAB("Modules of the prototype.", ["Module", "File", "Role"],
    [["Data loading", "src/data.py, src/data_air.py", "Parses the raw files into tidy tables"],
     ["Windows and models", "src/pipeline.py, src/build_cache.py", "Windowing, concentration models and error tables"],
     ["Risk model", "src/risk.py", "Features, training trajectories and classifiers"],
     ["Policies", "src/policy.py", "Policies, bounds and cost accounting"],
     ["Experiments", "src/exp1_models.py, src/run_experiment.py, src/exp3_senseurcity.py", "All reported experiments"],
     ["Figures and paper", "src/make_*.py, src/build_paper.py", "Figures and this document"],
     ["Dashboard", "dashboard/app.py, src/score_upload.py", "History replay, recommendations and scoring of uploaded data"]], widths=[3.6, 6.2, 6.5])

H("7. Results")
T("All results come from the chronological protocol described above. They refer to public benchmarks with simulated maintenance costs and do not demonstrate field reliability or real savings.")
H("7.1 Evidence of drift", 2)
T("The same stimulus produced markedly different sensor responses in different batches, and the input distribution moved away from that of the first batch. The benchmark therefore exhibits strong drift, although individual measurements cannot separate ageing from other batch effects.")
FIG_("fig_eda.png", "Composition of the drift benchmark and evidence of sensor drift.")
H("7.2 Concentration estimation under drift", 2)
mods1 = ["Random Forest", "Gradient Boosting (HGB)", "Ridge", "Calibration curve (1 feature)", "XGBoost", "PLS (5 comp.)"]
TAB("Concentration error pooled over batches 2 to 10 (ppmv). Stale models were calibrated on batch 1 only. Recalibrated models were calibrated before each batch on recent samples from earlier batches.",
    ["Model", "Stale MAE", "Stale RMSE", "Stale nMAE", "Recal. MAE", "Recal. RMSE", "Recal. nMAE"],
    [[m, f"{m1('stale',m).mae:.0f}", f"{m1('stale',m).rmse:.0f}", f"{m1('stale',m).nmae:.2f}", f"{m1('recalibrated',m).mae:.0f}", f"{m1('recalibrated',m).rmse:.0f}", f"{m1('recalibrated',m).nmae:.2f}"] for m in mods1],
    widths=[4.6, 1.8, 1.9, 1.9, 1.9, 2.0, 1.9], fs=8.5)
T(f"The Random Forest gave the lowest stale error (MAE {rf.mae:.0f} ppmv), compared with {ridge.mae:.0f} ppmv for Ridge and {curve.mae:.0f} ppmv for a single-feature calibration curve, and it was therefore deployed. Recalibration on data from earlier batches did not improve the pooled error of the Random Forest ({m1('recalibrated','Random Forest').mae:.0f} ppmv). This suggests that drift between batches can exceed what older reference points are able to correct, so that recalibration is useful only when the reference data are recent relative to the measurements.")
FIG_("fig_exp1.png", "Concentration estimation under drift, by batch.")
H("7.3 Error dynamics and risk prediction", 2)
T("After calibration the error did not increase smoothly with age. It rose sharply at some batch boundaries and occasionally fell again, because batches differ in gas mixture, concentration range and acquisition conditions.")
FIG_("fig_error_drift.png", "Error of frozen models over time.")
TAB("Risk prediction in the held-out test batches, averaged over five seeds.", ["Predictor", "A: PR-AUC (all)", "A: PR-AUC (onset)", "A: Brier", "B: PR-AUC (all)", "B: PR-AUC (onset)", "B: Brier"],
    [["Gradient boosting (proposed)"] + [f"{rk(s,'full',f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
     ["Logistic regression"] + [f"{rk(s,'logistic',f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
     ["Last observed error above tolerance"] + [f"{bs(s,REACT,f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
     ["Age only"] + [f"{bs(s,AGE,f):.2f}" for s in "AB" for f in ("pr_auc", "pr_auc_onset", "brier")],
     ["Chance level (prevalence)", f"{rk('A','full','prevalence'):.2f}", f"{rk('A','full','prevalence_onset'):.2f}", "-", f"{rk('B','full','prevalence'):.2f}", f"{rk('B','full','prevalence_onset'):.2f}", "-"]],
    widths=[5.2, 1.9, 2.0, 1.6, 1.9, 2.0, 1.6], fs=8.5)
T(f"The overall PR-AUC of {rk('A','full','pr_auc'):.2f} and {rk('B','full','pr_auc'):.2f} appears high but largely reflects persistence, since a model that is already out of tolerance usually remains so and simple predictors achieve comparable or higher values. On the onset subset the proposed model reached only {rk('A','full','pr_auc_onset'):.2f} and {rk('B','full','pr_auc_onset'):.2f}, against a chance level of {rk('A','full','prevalence_onset'):.2f}, and it was outperformed by age alone ({bs('A',AGE,'pr_auc_onset'):.2f} and {bs('B',AGE,'pr_auc_onset'):.2f}). A likely cause is non-stationarity. In the validation period of Split A {A['risk_val']['full']['prevalence_onset']*100:.0f} percent of within-tolerance cases exceeded the tolerance within three windows, compared with {A['risk_test']['full']['prevalence_onset']*100:.0f} percent in the test period. At an alert threshold of 0.5 the model warned before {A['lead']['detected']} of {A['lead']['n_cross']} crossings in Split A (median lead {A['lead']['median_lead_windows']:.1f} windows) and {B['lead']['detected']} of {B['lead']['n_cross']} in Split B (median lead {B['lead']['median_lead_windows']:.1f} windows).")
FIG_("fig_risk.png", "Performance of the risk model and baselines.")
H("7.4 Comparison of maintenance policies", 2)
rows = []
for sp in "AB":
    for pn in names:
        r = pt(sp, pn)
        rows.append([sp, short[pn], f"{r.cost:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]", f"{r.recal_per100:.1f}", f"{r.oot_pct:.0f}%", f"{r.unnecessary_pct:.0f}%"])
TAB("Policy performance on the held-out test batches, base cost scenario.", ["Split", "Policy", "Cost per window [95% CI]", "Recal. per 100 windows", "Windows out of tolerance", "Unnecessary recal."], rows, widths=[1.1, 4.9, 3.6, 2.3, 2.3, 2.1], fs=8.5, hl=[2, 3, 7, 8])
T(f"The reactive rule (C) had the lowest simulated cost in both splits ({pt('A',C_).cost:.2f} and {pt('B',C_).cost:.2f}). The proposed policy (D) cost {pt('A',D_).cost:.2f} and {pt('B',D_).cost:.2f}. When tuned on validation data it rarely recalibrated and behaved much like never recalibrating ({pt('A',N_).cost:.2f} and {pt('B',N_).cost:.2f}). The paired difference in cost between D and C was {pa[0]:+.2f} (95% CI {pa[1]:.2f} to {pa[2]:.2f}) in Split A and {pb[0]:+.2f} (95% CI {pb[1]:.2f} to {pb[2]:.2f}) in Split B, so the proposed policy was worse than the reactive rule. The confidence intervals of the individual policies are wide and overlap, because each test period contains few windows, and no simple policy can be declared conclusively best.")
FIG_("fig_policy.png", "Simulated cost of the policies and its sensitivity to cost assumptions.")
FIG_("fig_traces.png", "Example traces of error, risk and recalibration decisions.", 15)
H("7.5 Sensitivity and ablation", 2)
T("The cheapest policy depended on the relative costs. Where recalibration was expensive relative to operation out of tolerance, doing nothing was cheapest, and where operation out of tolerance was costly, one of the threshold rules was cheapest. The proposed policy was not the cheapest in any cell of the grid in either split.")
sens = pd.DataFrame(R["tau_sensitivity"]); rows = []
for q in (90, 95, 99):
    g = sens[sens.tau_q == q].set_index("policy"); rows.append([f"{q}th percentile ({g.iloc[0].tau:.2f})"] + [f"{g.loc[p].cost:.2f}" for p in names])
TAB("Cost per window under alternative tolerance definitions (Split A).", ["Tolerance", "A", "B", "C", "D", "Never"], rows, widths=[4.8, 2.2, 2.2, 2.2, 2.2, 2.2], fs=8.5)
ab = [("D-logistic", "logistic", "Logistic risk model"), ("D-no_obs", "no_obs", "Without observed error"), ("D-no_labelfree", "no_labelfree", "Without reference-free indicators"),
      ("D-no_age", "no_age", "Without age"), ("D-no_uncertainty", "no_uncertainty", "Without uncertainty"), ("D-no_shift", "no_shift", "Without input shift"), ("D-no_verify_persist", None, "Without verification and persistence")]
rows = [["Full proposed policy", f"{rk('A','full','pr_auc_onset'):.2f}", f"{pt('A',D_).cost:.2f}", f"{rk('B','full','pr_auc_onset'):.2f}", f"{pt('B',D_).cost:.2f}"]]
for k, key, lab in ab:
    rows.append([lab, "-" if key is None else f"{rk('A',key,'pr_auc_onset'):.2f}", f"{pt('A',k).cost:.2f}", "-" if key is None else f"{rk('B',key,'pr_auc_onset'):.2f}", f"{pt('B',k).cost:.2f}"])
TAB("Ablation study with the policy re-tuned for each variant.", ["Variant", "A: onset PR-AUC", "A: cost", "B: onset PR-AUC", "B: cost"], rows, widths=[6.4, 2.4, 2.2, 2.4, 2.2], fs=8.5)
T("The differences between variants were small and inconsistent between the two splits, so no individual component can be shown to contribute. An ablation of environmental features was not possible on this benchmark.")

H("7.6 Air Quality dataset", 2)
T("The pipeline was repeated on the Air Quality data, once with the five sensor responses together with temperature and humidity and once with the sensor responses alone. The remaining rules for tolerance, costs, tuning and baselines were unchanged.")
FIG_("fig_eda_air.png", "Air Quality dataset with sensor responses, reference concentrations and environment.")
mods2 = ["XGBoost", "PLS (5 comp.)", "Calibration curve (1 feature)", "Random Forest", "Random Forest (sensors only, no T/RH)", "Ridge", "Ridge (sensors only, no T/RH)", "Gradient Boosting (HGB)"]
TAB("Normalised MAE across the four targets (months 2 to 14).", ["Model", "Stale nMAE", "Recalibrated nMAE"],
    [[m.replace(", no T/RH", ""), f"{e2('stale',m).nmae:.2f}", f"{e2('recalibrated',m).nmae:.2f}"] for m in mods2], widths=[8.4, 3.5, 3.9], fs=8.5)
T(f"In contrast to the drift benchmark, recalibration with recent reference data clearly reduced error, for example from {e2('stale','Random Forest').nmae:.2f} to {e2('recalibrated','Random Forest').nmae:.2f} for the Random Forest. The XGBoost model achieved the lowest recalibrated error ({e2('recalibrated','XGBoost').nmae:.2f}), and the Random Forest was retained so that both benchmarks used the same deployed model. Temperature and humidity did not improve the recalibrated Random Forest ({e2('recalibrated','Random Forest').nmae:.3f} with them and {e2('recalibrated','Random Forest (sensors only, no T/RH)').nmae:.3f} without) and improved Ridge only slightly ({e2('recalibrated','Ridge').nmae:.3f} against {e2('recalibrated','Ridge (sensors only, no T/RH)').nmae:.3f}). This finding applies to one device at one site.")
FIG_("fig_exp1_air.png", "Concentration estimation on the Air Quality data.", 15)
FIG_("fig_error_drift_air.png", "Error of frozen models on the Air Quality data.")
ra, rb = RA["A"], RA["B"]
def two(f): return [f(ra), f(rb)]
TAB("Risk prediction on the Air Quality data with environmental inputs.", ["Measure", "Split A", "Split B"],
    [["Tolerance (normalised)"] + two(lambda x: f"{x['tau']:.2f}"),
     ["PR-AUC, all cases"] + two(lambda x: f"{x['risk_test']['full']['pr_auc']:.2f}"),
     ["PR-AUC, onset subset"] + two(lambda x: f"{x['risk_test']['full']['pr_auc_onset']:.2f}"),
     ["Age only, onset subset"] + two(lambda x: f"{x['risk_test_baselines'][AGE]['pr_auc_onset']:.2f}"),
     ["Last observed error, onset subset"] + two(lambda x: f"{x['risk_test_baselines'][REACT]['pr_auc_onset']:.2f}"),
     ["Chance level, onset subset"] + two(lambda x: f"{x['risk_test']['full']['prevalence_onset']:.2f}"),
     ["Brier score"] + two(lambda x: f"{x['risk_test']['full']['brier']:.2f}"),
     ["Crossings warned in advance"] + two(lambda x: f"{x['lead']['detected']} of {x['lead']['n_cross']}")], widths=[8.6, 3.6, 3.6], fs=8.5)
FIG_("fig_risk_air.png", "Risk model performance on the Air Quality data.")
rows = []
for lab, RR in [("With environment", RA), ("Sensors only", RN)]:
    for sp in "AB":
        for pn in names:
            r = ptx(RR, sp, pn); rows.append([lab, sp, short[pn], f"{r.cost:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]", f"{r.recal_per100:.1f}", f"{r.oot_pct:.0f}%"])
TAB("Policy performance on the Air Quality test months, base cost scenario.", ["Inputs", "Split", "Policy", "Cost per window [95% CI]", "Recal. per 100 windows", "Windows out of tolerance"], rows, widths=[2.7, 1.0, 4.6, 3.6, 2.1, 2.1], fs=7.5)
ev_a = ptx(RA, "A", "Recalibrate every window").oot_pct; ev_b = ptx(RA, "B", "Recalibrate every window").oot_pct
T(f"The results resembled those of the drift benchmark. The proposed policy was not the cheapest in any cell of the cost grid, and the risk model offered no material advantage over the best simple predictor on the onset subset. Because most test cases were already positive, there was little left to predict. Error under fresh calibration rose from about September onwards, so that even recalibration at every window left {ev_a:.0f} percent of test windows in Split A and {ev_b:.0f} percent in Split B above the tolerance fixed from earlier months. In that situation the limiting factor is model accuracy under changing conditions rather than the age of the calibration, and no recalibration schedule can remove it.")
FIG_("fig_policy_air.png", "Simulated policy cost on the Air Quality data.")
FIG_("fig_traces_air.png", "Example decision traces on the Air Quality data.", 15)

H("7.7 Field-deployed sensors (SensEURCity)", 2)
T("Ten AirSensEUR units deployed in Antwerp were studied using hourly means for nitrogen dioxide, carbon monoxide and nitric oxide. For each unit and target a Random Forest was calibrated on the first 28 days of the first co-location with a reference station, tested on the remainder of that period, and then applied to a second co-location about ten months later, either unchanged or after refitting on the first 14 days. Reference values were not available during deployment, so the policy simulation could not be run on this dataset.")
TAB("Median error across ten units. The last column is the Spearman correlation between input shift and error across units.", ["Target", "Fresh nMAE", "Stale nMAE", "Recalibrated nMAE", "Tolerance", "Shift correlation"],
    [[t, f"{RS[t]['median']['fresh']:.2f}", f"{RS[t]['median']['stale']:.2f}", f"{RS[t]['median']['recal']:.2f}", f"{RS[t]['tau']:.2f}", f"{RS[t]['rho_shift_unit']:+.2f}"] for t in ["NO2", "CO", "NO"]], widths=[2.4, 2.5, 2.5, 3.2, 2.4, 3.3], fs=8.5)
FIG_("fig_senseur.png", "Fresh, stale and recalibrated error on SensEURCity units.", 15)
T("Error increased between the two co-locations, most strongly for nitric oxide. Recalibration improved the estimates only for nitric oxide, and median errors remained below the tolerance. The reference-free input shift correlated inconsistently with error across gases and is therefore not a reliable drift detector on its own. With ten units from a single city these observations are descriptive only.")

H("8. Discussion")
T("The central hypothesis, that predicting future error would reduce maintenance cost, was not supported on either benchmark. The predictive policy did not outperform simple baselines, and the risk model did not improve on elapsed time since calibration when predicting the onset of failure. No claim of reduced recalibration or maintenance savings is therefore made.")
T("The most robust active strategy was the simplest one that uses a reference, which compares sparsely observed error with a declared tolerance. This indicates that periodic verification against a reference deserves priority over sophisticated prediction when data are limited. The choice of tolerance was as influential as the recalibration schedule, which shows that it should be derived from the requirements of the application.")
T("Several factors may explain the weak predictive performance, although they were not tested separately. The drift benchmark offers few independent time points, its batches represent changes of regime that alter the rate of tolerance crossings, jumps at batch boundaries cannot be anticipated from earlier behaviour, and the reference-free indicators are simple.")

H("9. Limitations and Future Work")
T("Each benchmark represents a single array or device. The order of measurements within a batch was assumed to be chronological. The drift benchmark lacks environmental, operating-hour, maintenance and reference-uncertainty data, and the Air Quality data lack maintenance records. Reference checks were simulated by sampling labelled measurements and all costs were assumed. The test sets are small, with about 40 windows per split on the primary benchmark, and simulation start points overlap.")
T("The tolerance rule and base costs were fixed after an initial exploratory run in which a looser rule labelled 96 percent of cases positive. Because that run displayed test-period values, this part of the design is not fully blind to the test data. Models, thresholds and baselines were nevertheless fitted only on training and validation data. The search grid of the proposed policy was also widened once after validation showed selected values at its edge.")
T("Future work should collect a controlled dataset with identified sensors, traceable reference gases, logged temperature and humidity, operating hours and repeated campaigns over several months under supervised gas handling. Risk models should then be trained on many sensor trajectories, updated online and calibrated probabilistically. Assumed costs should be replaced with stakeholder data, and drift-compensation methods should be combined with the same decision policy for a direct comparison.")

H("10. Conclusion")
T("This study treated measurement reliability, rather than signal drift or classification accuracy, as the target of a maintenance decision. A complete prototype was built and evaluated chronologically with explicit costs, baselines and ablations. The predictive component did not outperform simple alternatives on the UCI drift or Air Quality data. On the evidence available, the practical recommendation is to monitor sparse reference error against a justified tolerance. The framework, code and stated data requirements provide a basis for a controlled study that can properly test predictive recalibration.")

H("Data and Code Availability")
T("All datasets are public and are identified in the reference list. The source code, result files and instructions for reproducing every experiment are available at https://github.com/suhaib-2002/gas-sensor-reliability-new. The submission archive includes the code, the UCI drift and Air Quality data, and a script that downloads the larger SensEURCity files.")
H("References")
for k in REFS:
    assert k in ORDER, "uncited " + k
for i, k in enumerate(ORDER, 1):
    p = P(f"[{i}] {REFS[k]}", size=9.5, after=3); p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8)

# ---- layout: tables stay on one page, header rows repeat, page numbers in the footer
for t in doc.tables:
    for i, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:cantSplit"))
        if i == 0: trPr.append(OxmlElement("w:tblHeader"))
        if i < len(t.rows) - 1:
            for cell in row.cells:
                for par in cell.paragraphs: par.paragraph_format.keep_with_next = True
for sec in doc.sections:
    par = sec.footer.paragraphs[0]; par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f = OxmlElement("w:fldSimple"); f.set(qn("w:instr"), "PAGE"); par._p.append(f)

out = ROOT / "reports" / "suhaib_mscs26009_research_paper.docx"
doc.save(out)
bad = [p.text[:90] for p in doc.paragraphs if ";" in p.text and not p.text.startswith("[")]
bad += [x.text[:90] for t in doc.tables for r in t.rows for x in r.cells if ";" in x.text]
print("saved", out, "| figures", NF[0], "tables", NT[0], "| refs", len(ORDER), "| semicolons:", bad[:5])
