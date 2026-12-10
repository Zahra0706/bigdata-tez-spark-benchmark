# Big Data Benchmark Dashboard

Interactive dashboard for the comparative study
of Hive/Tez, Spark SQL and Pig/MapReduce.

## Requirements

- Python 3.10
- Streamlit 1.44.1
- Pandas 2.2.3
- Plotly 6.0.1

## Installation

From the project root:

python3 -m venv .venv-dashboard

source .venv-dashboard/bin/activate

pip install --no-cache-dir -r dashboard/requirements.txt

## Run

bash dashboard/start_dashboard.sh

Open http://localhost:8501

## Data sources

- results/benchmark/measurements.csv
- results/benchmark/summary.csv
- results/benchmark/analysis_report.json

## Features

- Engine, query and volume filters
- Execution time comparison
- Speedup relative to Hive/Tez
- Throughput analysis
- Statistical variability
- Raw experimental measurements
- CSV export
- Experimental methodology

The dashboard reads existing benchmark results.
Hadoop and Airflow are not required to visualize them.
