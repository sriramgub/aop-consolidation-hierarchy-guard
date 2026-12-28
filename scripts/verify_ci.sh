#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH=src
python3 tools/check_repo_hygiene.py
python3 tools/check_lint.py
python3 tools/run_tests.py
python3 tools/check_numbers.py
set +e
python3 -m aop_guard audit >/dev/null
CODE=$?
set -e
test "$CODE" -eq 2
python3 -m aop_guard audit --mode remediated >/dev/null
python3 -m aop_guard audit --allow-faults >/dev/null
python3 -m aop_guard fx-bridge >/dev/null
python3 -m aop_guard hierarchy >/dev/null
echo "PASS: Full CI verification completed cleanly."
