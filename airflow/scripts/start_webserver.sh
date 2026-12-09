#!/bin/bash

set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

source "$ROOT/airflow/scripts/env_airflow.sh"

exec airflow webserver --port 8080
