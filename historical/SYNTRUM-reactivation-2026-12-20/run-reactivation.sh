#!/bin/sh
set -eu
cd "$(dirname "$0")"
PY=${PY:-env/bin/python}
D=experiments/reactivation
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
test ! -e "$D/final" && test ! -e "$D/probe/final" && test ! -e "$D/contact/final" || exit 1
"$PY" -m experiments.react_lock
(
    /usr/bin/time -l "$PY" -m experiments.react_probe final --workers 2
    /usr/bin/time -l "$PY" -m experiments.react_contact final --workers 2
) > "$D/diagnostic.log" 2>&1 &
diags=$!
/usr/bin/time -l "$PY" -m experiments.react_trial final --workers 6 > "$D/trials.log" 2>&1
"$PY" -m experiments.react_lock
wait "$diags"
/usr/bin/time -l "$PY" -m experiments.react_verify final --workers 5 > "$D/verify.log" 2>&1
/usr/bin/time -l "$PY" -m experiments.react_cause final --workers 4 > "$D/causal.log" 2>&1
/usr/bin/time -l "$PY" -m experiments.react_stats final > "$D/inference.log" 2>&1
"$PY" -m experiments.react_stats final --check
"$PY" -m experiments.react_lock
