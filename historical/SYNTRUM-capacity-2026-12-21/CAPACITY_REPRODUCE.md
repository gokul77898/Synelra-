# Reproduce the capacity study

Use a new empty directory. Extract capacity-source.zip there. The registered sources and the original CPU calibration are bundled. Python 3.15.3, NumPy 2.5.5 and Apple clang were used on Apple silicon. Keep Python assertions enabled. Set aside about 500 MiB of disk. Do not point the runner into the evidence directory. The runner refuses to replace an existing phase.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -m experiments.capacity check
python -m experiments.capacity_check
python -m experiments.capacity dev
python -m experiments.capacity_stats dev
python -m experiments.capacity_verify dev
python -m experiments.capacity final
python -m experiments.capacity_stats final
python -m experiments.capacity_verify final
python capacity_tables.py
```

To check existing evidence in the full study directory, run `shasum -a 256 -c SHA256SUMS.txt` before making changes. The registration digest is in the original final.log. Fresh CPU, wall, memory and associated intervals vary. Different compiler, NumPy or math libraries can produce trajectory differences. The development timing file is intentionally reused for the matched CPU comparison. In a separate unregistered copy without that file, `python -m experiments.capacity calibrate` generates hardware-specific estimates. Replacing calibration invalidates the original registration.

## File guide

- experiments/capacity_data/final/SEED.npz contains actual initial worlds and spawn ranks, masks, cells, schedules encoded by key, per-step raw records, episode-boundary network states, spike-count histograms and detailed samples. Load using numpy.load with allow_pickle=False. Companion JSON holds measurements, clocks in CPU seconds, protected-state hashes and archive SHA-256. Final-statistics CSV has a row per independent seed, JSON holds reported estimates and tests. Training outcomes are retained even when negative.
- train and tests rows encode 49 cells, flat start position and 24 spawn ranks. The first 12 tests are held obstacle layouts and the remaining six are fresh in-distribution layouts. Every *_live and *_test row is indexed by episode and decision. Fields are a base-three sensory code (least significant port first), command + 4 × encountered tile + 16 × paid, flat pre-step position and a bitmask of visible-through-empty straight two-cell resources used only by the examiner. Map tiles 0/1/2 to empty, wall, food. Reconstruct reward with paid − .03 − .2 × wall. Use streams(seed) to regenerate command clocks, rules and layouts.
- n16B_240_state is the reversed-rule model after 240 episodes. Header order follows capacity.c. Last two header entries are route shares. Two contiguous sensory-by-four banks follow. Combine with cells16, mask16.astype('d') and the proper slice of the exogenous streams for a restart. Episode resets discard within-episode activity. The verifier gives a working example. Histograms *_counts count zero to three spikes per sensory neuron per decision. *_trace and *_late are detailed initial and terminal two-episode training excerpts for the original width. *_neural holds its held-panel activity. Channels 0–11 are spike fractions, 12–15 motor probabilities, then predicted reward, route 0, write projections on previous and current motor scores, and their squared score norms. The last four are zero in probes with no writes. Full activity can be regenerated via run(...,detail=True).
- block24AB_48A is the A test after 24 A and 24 B episodes. scratch24B_24 starts fresh on that exact second block. altA starts with A then alternates. restore24A replaces only the earlier A motor banks at the end of AB. Per-trial mappings are in rules. No examiner variable is fed to the decision function.
Run `python capacity_followup.py` after the final jobs to reproduce the explicitly exploratory replay summaries.
