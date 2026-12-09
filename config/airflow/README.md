# Apache Airflow configuration

## Environment

- Apache Airflow 2.10.5
- Python 3.10
- SQLite
- SequentialExecutor
- Ubuntu 22.04 / WSL2

## Installation

python3 -m venv .venv-airflow

source .venv-airflow/bin/activate

pip install --no-cache-dir \
  -r config/airflow/requirements.txt \
  --constraint \
  https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.10.txt

## Initialization

source airflow/scripts/env_airflow.sh

airflow db migrate

## Services

airflow webserver --port 8080

airflow scheduler

Run each service in a separate terminal.

The metadata database and logs are stored outside the Git repository.
