#!/bin/bash

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"

if [ ! -d "$ROOT/.venv-dashboard" ]; then

    echo "Dashboard environment not found."
    echo "Install dashboard dependencies first."

    exit 1

fi

source "$ROOT/.venv-dashboard/bin/activate"

exec python -m streamlit run dashboard/app.py
