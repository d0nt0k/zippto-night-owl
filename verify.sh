#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p output/pdf data
python analysis/build.py "${1:?Provide the v1.1 dataset ZIP path}"
python tests/independent.py
python tests/empty_night.py
python -m tests.cells
python -m tests.controls
python analysis/report.py
python tests/release.py
