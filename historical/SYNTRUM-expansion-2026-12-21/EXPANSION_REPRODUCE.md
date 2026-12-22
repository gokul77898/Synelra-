# Reproduction and evidence guide

The original study used Python 3.15.3, NumPy 2.5.5 and Apple clang on an M2. Python's standard compression.zstd module is required. Keep assertions enabled. Unpack expansion-source.zip into a clean directory and allow at least 600 MiB of space. Do not rerun the training commands in the original archive. Runners refuse to replace a completed phase.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m experiments.expansion check
python -m experiments.expansion dev
python -m experiments.expansion refdev
python -m experiments.expansion_stats dev
python expansion_verify.py dev
python -m experiments.expansion final
python -m experiments.expansion reference
python -m experiments.expansion_stats final
python expansion_verify.py final
python expansion_followup.py
python expansion_tables.py
```

The original two final launchers overlapped in time. The sequential commands are simpler for a rerun. CPU, wall time, memory and associated statistical intervals will vary. Different math libraries may diverge in the stochastic trajectories. Both historical registrations and the expansion lock are checked before final jobs. Summary tables and readback utilities were written separately. In the entire archived directory check file integrity with `shasum -a 256 -c SHA256SUMS.txt`.

## Reading the data

The experiments/expansion_data folder contains the JSON registration and final-statistics.csv with one row per independent seed. final-statistics.json and tables.md include all estimates and tests. A blank p value is descriptive. An adjusted majority row is joint probability minus .5. Values labelled loss subtract the current mean from the first-acquisition mean. Lower loss is better, and negative loss can occur after reacquisition.

Use the included read function for native files, for example

```python
from expansion_verify import read
from experiments.expansion import ROOT, score
raw, meta = read(ROOT / 'final' / '232000')
print(raw['perms'], raw['special'])
print(score(raw['adaptive_k3r2_log']))
print(meta['values']['adaptive_k3_retained'])
```

- final/SEED.zst is a losslessly compressed NPZ loaded with allow_pickle=False. The companion JSON holds SHA-256, all guarded digests, activity sums, timing, structural events and endpoints. reference/SEED.pklz uses Python pickle with zlib compression and is only for trusted local files. It contains original simulator records and serialized controllers. The verifier demonstrates their use.
- train and test rows contain 49 tiles, start index and 24 spawn ranks. Generate common race clocks and lottery draws with streams(seed). The low-order port is first in each base-three sensory code. The second byte is command + 4 × encountered tile + 16 × paid. Reward = paid − .03 − .20 × wall. Third byte is pre-step position, fourth byte is dominant bank index + 8 × activation event + 16 × contact exchange. The extra byte is absent in Python logs.
- Each *_tN_state is an episode-boundary restart. The first eight scalars hold active count, ticks, birth and swap counts, repeated failure, uncertainty, fast and slow reward. Then come 16 critic values, 8-vectors for seen, excess, utility and age, 416 predictive coefficients, and 384 each for motor weights, masks and demand. The tail holds eight transient route shares, deficit and sensory surprise. Zeroed dormant storage is retained. Input cells are fixed in CELLS.
- Each structural events entry contains the source branch and zero-based decision followed by the 24 measured trace columns. Columns 0–7 are routing activity, 8–11 motor probabilities, 12 minimum accumulated excess, 13 minimum exposure, 14 repetition, 15 uncertainty, 16 recent minus slow reward, 17 surprise, 18 prediction error, 19 motor gain, 20 active width, 21 exchanged bank or −1, then dropped and grown positions. Monitors recorded after feedback can lag or lead a trigger statistic by one update. Two complete third-block traces per seed are stored. The deterministic replay functions regenerate others.
- The audit entry for each branch includes starting and ending SHA-256, bank prediction and motor operation counts, and summed routing activity. A tag such as adaptive_k3r2 denotes the third randomized rule after the third acquisition. seq_adaptive_k9r2 denotes the third distinct rule after the ninth block. Zero-based evaluation indices coexist with one-based training block numbers. The schedule is defined in experiments/expansion.py.
- Development logs preserve both early pilots, the initial missing instant-control key failure and the uncapped round before the final threshold and clipping decision. Those versions are historical evidence only. No failed run was removed.
