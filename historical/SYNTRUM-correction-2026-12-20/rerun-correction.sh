#!/bin/sh
# Run only in a clean extraction of correction-source.zip on macOS.
set -eu
cd "$(dirname "$0")"
PY=${PY:-env/bin/python}
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
D=experiments/correction
for path in dev fit test validation; do
  test ! -e "$D/$path" || { echo "Use a fresh source extraction" >&2; exit 1; }
done
for manifest in validation causal prediction; do
  "$PY" -m experiments.correct_lock "$manifest"
done
"$PY" -m experiments.correct_validate dev --workers 3
"$PY" -m experiments.correct_trial dev --workers 3
"$PY" -m experiments.correct_predict dev
"$PY" -m unittest discover -s tests -v
/usr/bin/time -l "$PY" -m experiments.correct_validate final --workers 4 > "$D/validation.log" 2>&1
/usr/bin/time -l "$PY" -m experiments.correct_trial fit --workers 6 > "$D/fit.log" 2>&1
"$PY" -m experiments.correct_predict fit
/usr/bin/time -l "$PY" -m experiments.correct_trial test --workers 6 > "$D/test.log" 2>&1
"$PY" -m experiments.correct_predict test
/usr/bin/time -l "$PY" -m experiments.correct_precision > "$D/precision-replay.log" 2>&1
"$PY" -m experiments.correct_review
"$PY" -m experiments.correct_followup
"$PY" -m experiments.correct_tables
