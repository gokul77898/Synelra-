# Reproduction protocol and limits

All audit training began with clean constructors. Checkpoints were used only for restoration and frozen interventions. Historical source and results remain preserved. Reproduction artifacts live under audit-data.

| Block | Coverage |
|---|---|
| Phase 1 and 2 engine | Repeated verify, context and interference. Fresh temporal-pair and stability inputs used seeds 71–80. Constructed circuits and task targets unchanged. |
| Hybrid | Nine conditions retrained on new seeds 51–53. Original selectors replayed on seeds 1–3. Three fresh seeds constrain inference; historical raw files retain aggregate probe outcomes. |
| Pure | Full original protocol on 200–209, temporal on 210–219. Independent-process checkpoint assertions passed. New controls used seeds 500–529 and alternate obstacle graphs. |
| Continual | All nine arms, two tasks, seeds 400–429. Independently recomputed archived and fresh primary contrasts. Stronger-protection follow-up independently retrained on seeds 470–499. |
| Phase 4 | Fresh seeds 440–469 for all five sizes, the eight 32-cell ablations and all five normalized variants. Supplemental transfer and tuning assays were inspected and their preserved results reviewed, without retraining every specialized diagnostic branch. |

The independent verifier checks log lengths, score sums, paired probe values, skill-grid reconstruction, motor latency ordering and training/evaluation seed disjointness for selected raw blocks. It uses 40,000 seed-level paired bootstrap draws with pointwise intervals. This is an independent-seed, same-code reproduction and forensic audit rather than an independent implementation or laboratory replication.

## Commands

From the project directory. Use a fresh output path and trusted local checkpoints only.

```sh
P=../../work/venv/bin/python
B=../../work/bench/bin/python
D=../../work/replicate-audit
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$P" -m unittest -v
"$P" -m experiments.verify
"$P" -m experiments.context
"$P" -m experiments.interference
"$B" -m experiments.benchmark
for s in 51 52 53; do
  for m in syntrum fixed random table mlp gru transformer no-plan no-readout; do
    "$B" -m experiments.benchmark --worker "$m" --seed "$s"
  done
done
for s in $(seq 200 209); do
  "$P" -m experiments.neural_trial --seed "$s" --output "$D/neural"
done
for s in $(seq 210 219); do
  "$P" -m experiments.neural_trial --temporal --seed "$s" --output "$D/temporal"
done
"$P" -m experiments.continual --output "$D/continual" --seeds 400 430
"$P" -m experiments.phase4 "$D/p4" 440 470 32 none
"$P" -m experiments.phase4 "$D/p4" 440 470 32 simulation
"$P" -m experiments.phase4 "$D/p4" 440 470 64 normalized
PYTHONPATH=. "$P" audit-data/run_controls.py trace
PYTHONPATH=. "$P" audit-data/run_controls.py cost
PYTHONPATH=. "$P" audit-data/run_controls.py controls > ../../work/fresh-controls.jsonl
PYTHONPATH=. "$P" audit-data/summarize.py . "$D"
```

The expanded run is reproduced by passing the interpreter and run root to audit-data/run_expanded.sh after the core commands. audit-data/check_replication.py independently validates the finished archived runs. The summarizer uses the archived negative-control file by default. The fresh executable output can be compared separately. Fresh mechanism seeds use verify.pairing in both orders plus verify.stability(seed,1000,2000) for each seed 71–80. [Fresh raw logs and checkpoints](audit-data/fresh-runs.tar.gz) · [Fresh mechanism runs](audit-data/fresh-mechanisms.json) · [Test log](audit-data/unit-tests.txt)

## Temporal cycles
Follow TEMPORAL_REPRODUCTION.md and the standalone source archive. Preserve original locks. CPU-budget episode counts vary with host load. The verification script uses recorded counts to replay saved trials.
