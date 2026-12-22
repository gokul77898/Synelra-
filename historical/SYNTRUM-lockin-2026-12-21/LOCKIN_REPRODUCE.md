# Running and checking the study

Extract lockin-source.zip in an empty directory. Use Python 3.15.3, NumPy 2.5.5 and Apple clang as on the original M2. Allow about 600 MiB disk space. Scripts use assertions and refuse to overwrite completed training directories. Do not use Python optimization flags. SHA-256 verification of the full archive can be performed in its own directory with `shasum -a 256 -c SHA256SUMS.txt`. Only load trusted Python checkpoints. NPZ files require no object deserialization.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5
export PYTHONDONTWRITEBYTECODE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m experiments.lockin check
python -m experiments.lockin dev
python -m experiments.lockin refdev
python -m experiments.lockin_stats dev
python lockin_verify.py dev
python -m experiments.lockin final
python -m experiments.lockin original
python -m experiments.lockin_stats final
python lockin_verify.py final
python lockin_tables.py
```

The original final and Python runs overlapped on the machine. Execute them sequentially for the simplest rerun. Lock verification checks the original simulation, statistics and protocol, not subsequent presentation and verification utilities. Timing estimates, compressed bytes and numerical outcomes can vary with the host. Computational cost metrics vary on repetition. Reproduction of the initial pilot is optional via python pilot.py.

## Archive structure

- experiments/lockin_data/final/SEED.npz stores the native study. The companion JSON holds frozen digests, measurements, CPU, archive checksum and RSS. A and B are normal and opposite moves, respectively. Numeric stage prefixes 0/1/2/3 refer to A/B/A/B. Training grids and held grids are encoded in train and test, one row per episode, 49 tiles, the start index and 24 spawn ranks. Regenerate paired motor clocks with experiments.lockin.streams(seed). Evaluate using the stored rules in *_commands for perturbations and the standard mappings for ordinary trials.
- *_log and *_probe records store the four-port sensory code (base three, first port least significant), command + 4 × destination tile + 16 × reward pending on entry, and flat pre-action position. Recover the original reward as pending − .03 − .2 × wall. Tile values are empty 0, wall 1, food 2. Each probe is 12 episodes of 24 steps.
- *_z arrays preserve the first 20 episodes of detailed diagnostic traces. Channels 0–3 are command probabilities, 4 predicted reward, 5 signed error, 6 first pathway activity, 7 regulator drive, 8 prior deficit, 9 sensory surprise, 10 squared score norm, 11 squared eligibility norm, 12 squared write norm, 13 write projection on current score, 14 bound count, 15 sum of absolute motor weights, 16 chosen motor frequency, 17 fatigue and 18 post-feedback alarm. Channels 10–15 are computed inside the update and absent as information in frozen trials. Use the write-enabled trials for their interpretation.
- *_state arrays are complete episode-boundary checkpoints. The capacity.c header is followed by two sensory-by-four motor banks and eleven transient scalars from lockin.c. The paired cells and mask and position in the replayable exogenous streams complete a restart. See lockin_verify.py for executable checkpoint loading, test replication and numerical comparison.
- original/SEED-base.pklz and original/SEED-primary.pklz are zlib compressed Python simulator checkpoints and command records, with training and probe trials for the delayed experiment under the delay key. Each JSON contains measured endpoints and SHA-256. The code compares original and accelerated decisions individually. The two implementations share seeds, so their results are not independent statistical samples.
- final-statistics.csv has one row per seed and signed contrasts plus diagnostics. JSON and tables.md include intervals, unadjusted p and Holm p for registered tests. final-verification.csv contains numerical divergences and per-worker resource records. The failed development verifier is preserved under refdev-attempt1.
