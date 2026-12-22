#!/bin/sh
set -eu
PY=${PY:-env/bin/python}
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
OUT=experiments/motor
"$PY" -m experiments.motor_lock
test ! -e "$OUT/final" && test ! -e "$OUT/audit" || exit 1
(
  date -u
  /usr/bin/time -l "$PY" -m experiments.motor_audit run "$OUT/audit" --workers 2
  /usr/bin/time -l "$PY" -m experiments.motor_audit analyze "$OUT/audit"
  date -u
) > "$OUT/audit.log" 2>&1 &
AUDIT=$!
(
  date -u
  /usr/bin/time -l "$PY" -m experiments.motor_trial final --workers 6
  "$PY" -m experiments.motor_lock
  /usr/bin/time -l "$PY" -m experiments.motor_statistics final
  /usr/bin/time -l "$PY" -m experiments.motor_verify final --workers 5 --output "$OUT/verified.json"
  date -u
) > "$OUT/final.log" 2>&1
wait "$AUDIT"
"$PY" -m experiments.motor_lock
