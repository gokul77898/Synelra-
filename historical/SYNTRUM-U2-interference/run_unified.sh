#!/bin/zsh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -m unified.study build
python temporal/monitor.py python -m unified.study solo > solo.log 2>&1
python -m unified.comparisons solo | tee solo-stats.log
python temporal/monitor.py python -m unified.study main > main.log 2>&1
python -m unified.comparisons main | tee main-stats.log
