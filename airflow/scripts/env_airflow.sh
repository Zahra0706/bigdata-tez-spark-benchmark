#!/bin/bash

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

export PROJECT_ROOT

export AIRFLOW_HOME="$HOME/bigdata/storage/airflow"

export AIRFLOW__CORE__DAGS_FOLDER="$PROJECT_ROOT/airflow/dags"

export AIRFLOW__CORE__EXECUTOR=SequentialExecutor

export AIRFLOW__CORE__LOAD_EXAMPLES=False

export AIRFLOW__CORE__PARALLELISM=1

export AIRFLOW__CORE__MAX_ACTIVE_TASKS_PER_DAG=1

export AIRFLOW__CORE__MAX_ACTIVE_RUNS_PER_DAG=1

export AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8080

export AIRFLOW__WEBSERVER__WEB_SERVER_HOST=127.0.0.1

mkdir -p "$AIRFLOW_HOME"

source "$PROJECT_ROOT/.venv-airflow/bin/activate"

echo "Airflow environment configured"
echo "AIRFLOW_HOME=$AIRFLOW_HOME"
echo "PROJECT_ROOT=$PROJECT_ROOT"
