#!/bin/sh
# Extract the clean ZIP once for each run.
set -eu
cd "$(dirname "$0")"
export PY=${PY:-env/bin/python} VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
D=experiments/reactivation
if [ -e "$D/dev" ] || [ -e "$D/final" ]; then echo "Use a clean source extraction" >&2; exit 1; fi
"$PY" -m experiments.react_lock
"$PY" -m experiments.react_probe dev --workers 3
"$PY" -m experiments.react_contact dev --workers 3
"$PY" -m experiments.react_trial dev --workers 5
"$PY" -m experiments.react_verify dev --workers 3
"$PY" -m experiments.react_cause dev --workers 3
"$PY" -m experiments.react_stats dev
"$PY" -m experiments.react_integrity dev
"$PY" -m experiments.react_explain dev
"$PY" -m experiments.react_figure dev
"$PY" -m unittest discover -s tests -p 'test_react*.py' -v
if [ "${1:-all}" = dev ]; then exit 0; fi
sh run-reactivation.sh
"$PY" -m experiments.react_integrity final
"$PY" -m experiments.react_explain final
"$PY" -m experiments.react_figure final
