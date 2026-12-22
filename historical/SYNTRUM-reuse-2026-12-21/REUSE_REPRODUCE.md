# Reproduction and evidence

The complete folder is `$HOME/Downloads/SYNTRUM-reuse-2026-12-21`. The project contains code, source ZIP, registration and summaries. All raw data live in the complete folder. Check it there with `shasum -a 256 -c SHA256SUMS.txt`. Extract reuse-source.zip to a **new directory** to rerun. Tested locally with Apple clang, Python 3.15.3 and NumPy 2.5.5, assertions on. Allow roughly 1 GiB for outputs and additional space for a virtual environment. Keep older archives intact.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -m experiments.reuse check
python -m experiments.reuse dev
python -m experiments.reuse refdev
python -m experiments.reuse_stats dev
python reuse_verify.py dev native
python reuse_verify.py dev reference
python -m experiments.reuse final
python -m experiments.reuse reference
python -m experiments.reuse_stats final
python reuse_verify.py final native
python reuse_verify.py final reference
python reuse_tables.py
python reuse_followup.py
python reuse_failures.py
```

The two main launchers originally ran concurrently. Timings, memory, related intervals and bit-level numerical trajectories can vary. Do not replace the registration. The historical intervention requires the prior full archive. Set EXPANSION_ARCHIVE to that directory and run `python reuse_history.py` separately. The old source lock checks the historical files. All subsequent verification scripts are outside the preregistered source list. Development pilots use `python reuse_pilot.py`.

## Archive format

experiments/reuse_data contains paired CSV and JSON estimates, per-seed raw files and logs. Run this in the original directory or a finished rerun.

```python
from reuse_verify import read, ret
raw,meta = read(242000,'final')
print(raw['perms'], raw['components'])
print(ret(raw['reuse_24r0_log']))
print(meta['audit']['reuse_24r0'][:2])
print(raw['reuse_t24_state'][112:118])
```

Native files are Zstandard-compressed NumPy archives with pickle disabled. Reference files are zlib-compressed Python pickle for trusted local use only. Each JSON holds a SHA-256 digest, scores and resources. Native audit entries start with before and after SHA-256 followed by sums of routing activity (two additional workload counters precede these for historical arms). The packed decision bytes are sensory base-three code with port zero least significant, command + 4 × tile + 16 × previous payment indicator, position and number of newly opened contacts for reuse. The fourth byte for historical controllers instead logs dominant bank + 8 × birth + 16 × swap. Original Python records use three bytes. Layout rows store 49 cells, initial position and 24 respawn ranks. The replay function regenerates paired clocks. First and eighth reuse training traces store 16 routing activities, four motor probabilities, gain, signed error, motor scale and surprise. Other activity is recoverable from checkpoints and RNG streams.

Reuse checkpoints hold 16 critic coefficients, 48 direct weights, 48 masks, three predictor logits, three shared weights, 48 residuals, 48 active flags, 48 cumulative activities, 16 routes, deficit and surprise. Each block tag tK is one-based. Probe suffix rJ is zero-based. The examiner's independent random permutations are in perms. The components array holds target, two related and two unfamiliar predecessors. Raw extra and transfer files are compressed NPZ with digests in exploratory.csv and failures.csv. The historical survey stores paired readback scores in history.csv. See the audit for interpretation.
