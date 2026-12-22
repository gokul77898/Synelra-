#!/bin/zsh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -c 'from experiments import reuse; reuse.build_all()'
python -m temporal.research build
python -c 'from temporal.credit import compile_credit; from temporal.sequence import compile_series; from temporal.reliability import compile; from temporal.context import compile_context; compile_credit();compile_series();compile();compile_context()'
python -c 'from temporal.research import lock;lock()'
for k in credit reliability series ambiguity context switches; do
  shasum -a 256 -c "$k.lock"
done
tail -n +2 history.lock | shasum -a 256 -c -
tail -n +2 correction.lock | shasum -a 256 -c -
