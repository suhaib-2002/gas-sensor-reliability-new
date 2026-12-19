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

## Second dataset: UCI Air Quality (reference analyser + temperature/humidity)
Download https://archive.ics.uci.edu/dataset/360/air+quality (DOI 10.24432/C59K5F), extract `AirQualityUCI.csv` into `data/raw_air/`, then:
```
set GSR_DATASET=air          # or air_noenv for sensor responses only (PowerShell: $env:GSR_DATASET="air")
python src/build_cache.py; python src/exp1_models.py; python src/run_experiment.py A B
python src/make_results_figs.py; python src/make_eda_air.py
```
The dashboard lets you switch between the three result sets.


## Check your own data
Run the dashboard, choose *Mode -> Check my own data*, upload a CSV (sensor columns, optional time/temperature/humidity, optional reference column). Without reference values only a sudden-shift check is possible; slow drift needs reference spot checks and a span of days or more. SensEURCity experiment: `python src/fetch_senseur.py 10` then `python src/exp3_senseurcity.py`.

## Research paper
`python src/make_senseur_fig.py` and then `python src/build_paper.py` build `reports/suhaib_mscs26009_research_paper.docx` from the result files.

## Documents and demo
- [Research proposal (PDF)](docs/suhaib_mscs26009_research_proposal.pdf): problem statement, literature review, research gap, methodology.
- [System build and data requirements (PDF)](docs/Gas_Sensor_System_Build_and_Data_Requirements.pdf)
- [Research paper (Word)](docs/suhaib_mscs26009_research_paper.docx)
- [Narrated 3-minute research video](demo/suhaib_mscs26009.mp4) (subtitles: `demo/suhaib_mscs26009.srt`)

Author: Suhaib Ahmad.
