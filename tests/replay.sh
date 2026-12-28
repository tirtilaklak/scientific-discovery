#!/usr/bin/env bash
# Offline replay in a full Git checkout. Poppler and Python 3.9+ required.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -BO tests/manifest.py
python3 -BO audit.py
python3 -BO verify.py
python3 -BO tests/enumerate_completions.py . | cmp - tests/enum.json
python3 -BO paper/verify_bounds.py data/cases.csv | cmp - paper/bounds.json
python3 -BO paper/generate.py
python3 -BO tests/test_evaluator.py
python3 -BO tests/test_states.py
python3 -BO tests/test_evidence.py
python3 -BO tests/test_report.py
python3 -BO tests/manifest.py
