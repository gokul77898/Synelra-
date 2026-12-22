# Reproduce and verify the correction study

The completed study folder in Downloads is SYNTRUM-correction-2026-12-20. It contains the full unabridged evidence tree, including the original sources used for the five reference controllers, registered designs, development experiments, test logs, archived failure, neural states and raw observations. The project directory has a smaller copy with the scripts, measurements and source ZIP. Neither requires a server.

## Clean execution

Use a fresh directory. The local run used Apple M2, macOS, Apple clang 21, Python 3.15.3 and NumPy 2.5.5. Run from the study or SYNTRUM project root.

~~~sh
RUN="$(mktemp -d)"
unzip -q experiments/correction/correction-source.zip -d "$RUN"
cd "$RUN"
uv venv --python 3.15.3 env
uv pip install --python env/bin/python numpy==2.5.5
sh rerun-correction.sh
~~~

The launcher checks the original three manifests and does not register new hypotheses. It refuses an existing results tree. It runs sequentially for reproducibility. The actual validation reference run was initiated separately before the other cohorts. Process scheduling, cost records, pickle metadata and math libraries may differ across hosts. Compilation uses clang without fast math or fused multiply-add. The within-run frozen neural comparison test is mandatory. Reuse the prescribed seed ranges only for reproduction. New claims need independent seeds.

## Inspect the archival copy

In the full Downloads folder verify all files before running any pickled data inspection. Only open trusted local pickle archives. The virtual environment is excluded.

~~~sh
shasum -a 256 -c SHA256SUMS.txt
uv venv --python 3.15.3 env
uv pip install --python env/bin/python numpy==2.5.5
env/bin/python -m experiments.correct_kernel
env/bin/python -m experiments.correct_review
env/bin/python - <<'PY'
from experiments.correct_precision import read
from experiments.correct_trial import branches, unpack, metrics
record, costs = read('test', 173000, 'importance')
event = record['events'][1]
off, half, full = branches(event)
print(event['index'], event['features'], costs)
print(unpack(event).shape)
print(list(metrics(173000, 'importance', event))[-1])
PY
~~~

The reviewed controller validation includes every archive checksum, endpoint hash, outcome and packet of motor clocks. To repeat those checks independently without writing another manifest use the following command on the original research stack.

~~~sh
env/bin/python -c "from experiments.correct_validate import verify, ARMS; print(verify('final', ARMS, 4)['counts'])"
~~~

## Data dictionary

Paths below are relative to experiments/correction. The paired assignment unit is an independent seed. The validation, fitting and test folders hold disjoint cohorts.

- fit and test each contain two controller directories with a compressed .pklz and JSON digest/cost sidecar per seed. Use the provided read function for the multiprocessing observer class. Each record includes the actual training inputs, positions, actions, latencies, sensory firing, rewards, predictions, route, six-stage logs, final controller and ten complete pre-reinforcement states including the RNG and post-action world. Events are sorted by event ID, which identifies sampling stratum and stage. Use saved episode and decision for temporal ordering.
- The dose order is suppression, midpoint and full efficacy. Each event stores the subsequent real-state digest, the three frozen branch hashes, the complete observer and the raw branch trace. The unchanged parent never receives any results. branches(event) replays all proposals and checks hashes. unpack(event) reverses lossless XOR against the suppression branch. The axes are rule, dose, layout block, clock replicate, decision and field. The first rule is current, then the other encountered rules in ascending order. Field zero is the four receptors in base three with port zero least significant. Field one is command + 4 × collision + 8 × paid. Actual scalar reward is paid − .03 − .2 × collision. Replay tapes by calling tapes(seed, event_id, block). Use evaluate with diagnostic=True to recover firing fractions, route and potentials.
- events.csv contains one row per opportunity and horizon. The 20 columns beginning x_ are the only candidate predictors. current and previous are full minus suppressed cumulative return. half_current and half_previous are half minus suppressed. effect_A through effect_C retain individual skill effects. Unseen rules have blank cells. No data are imputed. Label and strict_label are defined in CORRECTION_PROTOCOL.md.
- fit/prediction contains the fitted model, preprocessing and digest lock. test/prediction contains per-row predictions, all metrics, feature-group exclusions, confusion matrices and the corrected decision. effects.json records paired contrasts, frequency intervals and changed actions. precision.pklz stores matched cumulative scores in fifths before the constant move cost with axes rule, suppression/full, block, replicate, horizon. Load with pickle.loads(zlib.decompress(...)) on the trusted local artifact. precision.json gives its digest and paired estimates. precision.log and precision-original.py preserve the failed first reader. precision-replay.log records the successful corrected reader. breakdown.csv and breakdown.json are exploratory.
- validation/final stores all 500 runs with per-seed cost and hash sidecars. Each archive includes six learned checkpoints, training records, autonomous probes and earlier motor-bank swaps, and a separate delayed task with saved cue and response records. final-seeds.csv and final-statistics.json in validation summarize all five arms. The optional extension was never invoked.
