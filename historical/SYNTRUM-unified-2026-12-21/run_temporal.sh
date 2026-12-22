#!/bin/zsh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
zsh build_temporal.sh
python -m temporal.history final
python -m temporal.stats history
python -m temporal.correction final
for phase in final replication; do
 python temporal/monitor.py python -m temporal.research "$phase"
 python -m temporal.stats "$phase"
done
for phase in two reliability sequence ambiguity context switches; do
 python temporal/monitor.py python -m "temporal.$phase" final
done
python -m temporal.tables
python -m temporal.verify
python -m temporal.verify_more
python -m temporal.verify_switches
