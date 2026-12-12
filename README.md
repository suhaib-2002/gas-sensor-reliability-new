# Reliability-aware gas-sensor health assessment (research prototype)

Data: UCI "Gas Sensor Array Drift at Different Concentrations" (Dataset 270, https://doi.org/10.24432/C5MK6M).
Download the zip from the UCI page and extract `batch1.dat` ... `batch10.dat` into `data/raw/` (not committed).

```
pip install -r requirements.txt
python src/data.py            # parse .dat -> data/processed_all.csv
python src/build_cache.py     # windows, models, error tables (models/cache.pkl)
python src/exp1_models.py     # Experiment 1: concentration models under drift
python src/run_experiment.py  # chronological policy evaluation (~8 min) -> reports/results.json
python src/make_diagrams.py; python src/make_eda.py; python src/make_results_figs.py
python src/build_report.py    # -> reports/Reliability_Aware_Gas_Sensor_Research_Report.docx
streamlit run dashboard/app.py
```
Decision support for research only; not a certified calibration instrument. Costs are simulated assumptions.
See the report for limitations (no temperature/humidity, maintenance log or reference uncertainty in the benchmark).
