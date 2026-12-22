# Reproducing the retrieval study

Extract general-complete-source.zip into a new empty directory. Use Python 3.15.3, NumPy 2.5.5 and Apple clang as on the test machine. Allow 400 MiB of disk space. Assertions must remain enabled. Do not run training into the evidence directory. The runner refuses to replace an existing training phase.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m experiments.general check
python -m experiments.general dev
python -m experiments.general refdev
python -m experiments.general_stats dev
python general_verify.py dev
python -m experiments.general final
python -m experiments.general reference
python -m experiments.general_stats final
python general_verify.py final
python general_tables.py
```

In the full evidence directory use `shasum -a 256 -c SHA256SUMS.txt` before making changes. Historical and current registrations are checked separately. The native and original Python runs overlapped during final evaluation. Sequential execution above simplifies reproduction. Time and RSS can vary. Different compilers, numerical libraries or platforms can lead to divergent motor races. No new results are registered by this rerun.

## Data format

- experiments/general_data/final/SEED.npz contains real training and test layouts, sensory codes, movements, reward events, pathway activity, detailed frozen reference traces and complete episode-boundary checkpoints. Companion JSON contains endpoints, protected-state hashes, CPU and SHA-256. Load the NPZ with allow_pickle=False. The directory reference contains trusted local Python records compressed with zlib, loaded with pickle in general_verify.py. They contain the reference A/B trajectory, activity for delayed responses and checkpoints. Never unpickle unknown input.
- Layout rows encode 49 grid cells, a flat start index and 24 respawn ranks. Motor clocks are exactly reconstructed using streams(seed). Each *_log row holds observed ports in base three, command + 4 × tile + 16 × payment, flat position and the physical port code before corruption. Tile 1 is a wall and tile 2 a resource. The recorded reward is payment − .03 − .2 × wall. Each *_route array is a reduced precision copy of first-bank share. The *_trace fields preserve the four motor probabilities, first route share, modulation level, signed reward error and surprise. Measurements use double precision before logging.
- lock_learn1_state is the checkpoint after the first B. The original capacity.c header, two contiguous 12 by 4 motor banks and the transient lockin.c Activity struct form the state. Sensory parameters and the mask are recovered deterministically with fresh(seed,16). See general_verify.py for the exact restart and continuous A/B playback. Never reset the route between returning A and returning B.
- kN_rJ designates rule J (zero-based) after learning N distinct mappings. Its path0 and path1 suffixes denote forced tests. cal0 and cal1 are separate calibration layouts. perms and durations are examiner-only. firstK and soloK are one-based, for the Kth rule immediately after learning or trained separately. The final-statistics CSV contains one row per seed, and the JSON and tables.md contain estimates, pointwise intervals and the 99 corrected comparisons. final-verification.csv records trajectory discrepancies, readback checks and repeated-collision diagnostics.
- Development v1 is retained. It shared layouts between the alignment calibration and stress tests. The revised runner introduced separate calibration, matched frozen versus live exposure and added continued training of the original. No final results were available then. The references and core algorithms are unchanged.

After running the registered analyses, use `python general_supplement.py` and then `python general_crosscheck.py` for the additional descriptive results. The latter reuses the first 20 preregistered Python triple trajectories and executes the remaining 80 plus all 100 episode-local navigation checks. The extra directory must not already exist. These utilities are separate from the original preregistration.
