#!/bin/sh
# Run on macOS, from an unused unpacking of motor-source.zip.
set -eu
cd "$(dirname "$0")"
export PY=${PY:-env/bin/python}
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
if [ -e experiments/motor/final ] || [ -e experiments/motor/audit ]; then
    echo 'Choose a fresh extraction to avoid overwriting archived results.' >&2
    exit 1
fi
"$PY" -m experiments.motor_lock
"$PY" -m unittest discover -s tests -v
sh execute-study.sh
"$PY" -m experiments.motor_write_diagnostic
"$PY" -m experiments.motor_match
"$PY" -m experiments.motor_supplement
"$PY" -m experiments.motor_tables
