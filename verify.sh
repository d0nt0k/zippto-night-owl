#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p output/pdf data
python analysis/build.py "${1:?Provide the v1.1 dataset ZIP path}"
python -m tests.independent
python tests/empty_night.py
python -m tests.cells
python -m tests.chat
python -m tests.intent
python -m tests.brief
python -m tests.comparisons
python -m tests.scenarios
python tests/payback.py
python -m tests.pilot
python tests/forecast.py
python -m tests.controls
python -m tests.warm_worker
python analysis/report.py
python tests/release.py
