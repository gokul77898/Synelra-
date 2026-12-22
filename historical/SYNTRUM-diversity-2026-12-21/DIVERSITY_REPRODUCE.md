# Evidence and reproduction

The full archive is `$HOME/Downloads/SYNTRUM-diversity-2026-12-21`. The project copy includes summary files and the self-contained source ZIP. Use `shasum -a 256 -c SHA256SUMS.txt` from the archive to check integrity. The simulator ran on local Apple silicon with Python 3.15.3, NumPy 2.5.5 and Apple clang/clang++. Extract diversity-source.zip to a new directory. Allow at least 1 GiB free, plus space for the environment. Historical registrations are included. Use assertions and keep registration files unchanged.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m experiments.diversity check
python diversity_check.py
python -m experiments.diversity dev
python -m experiments.diversity_stats dev
python diversity_verify.py dev
python -m experiments.diversity final
python -m experiments.diversity_stats final
python diversity_verify.py final
python diversity_diagnosis.py
python diversity_tables.py
python diversity_replay.py
```

Timed runs stop at an episode boundary. System load and hardware affect their exposure. To reproduce **original counts** from a clean source extraction, run the check and diversity_check.py commands, then run

```sh
DIVERSITY_ARCHIVE="$HOME/Downloads/SYNTRUM-diversity-2026-12-21" python diversity_replay.py
```

The replay uses the recorded episode counts for every timed branch, runs all other branches normally, then compares every generated array, state hash and outcome with the original. Numerical differences in compilers and libraries can alter sampled trajectories. This test deliberately ignores new timing and memory readings. Runners use exclusive output creation. The earlier development run and its source are stored separately under pilot. The expanded development run added the all-open control, fivefold exposure, targeted transplants and individual silencing. Registration followed the final development checks.

## Reading the archive

Under experiments/diversity_data, final-statistics.csv has one row per seed, final-statistics.json stores all estimates, and contrasts.md covers the full correction family. Each final/SEED.json holds the compressed file digest, values, CPU exposures, timings and audit. Each corresponding .zst is a lossless NPZ, read with allow_pickle=False.

```python
from diversity_verify import read
a, d = read('final',252000)
print(a['reuse_learn9_state'][112:118])
print(a['reuse_s12_A_log'][0])
print(d['audit']['reuse_s12_A'])
print(d['values']['reuse_A_end'])
```

Each log gives ternary observation code (low-order port first), motor index and experienced reward in hundredths. Task A scores are per episode, B/E/F per scored response, C/D/H per trial and G per original capital unit. The shuffled control changes only feedback delivered to training. Its recorded score is always actual reward. A log tag with learn0 through learn12 refers to the ordered 13 blocks. A tag with s12 refers to a held probe of the final state. Solo and extend denote independent and 5× training. The suffix cpu denotes timed training. Panel suffixes 1, 2 and 3 mean matched-distribution evaluation, shifted evaluation and shifted adaptation. Tapes contain examiner-private grids, labels, offers and random outcomes. The environment generator and seed reproduce the separate motor clocks and shuffle indices.

Audit arrays list controller, task index, exposure flag, pre/post SHA-256, CPU seconds, raw return, mean maximum motor probability, mean gain and decision count. The exposure flag also covers disabled controls, whose parameter integrity is checked. Traces for primary training on first encounters and final probes store columns 0–11 for spiking fractions, 12–15 for motor probabilities, 16–31 for routing, then predicted reward, scale, gain and delivered feedback. Scores are verified by independently recomputing all primary block payments and all controllers' initial, independent and final shifted probe payments. The supplementary diagnosis directory holds independent cue perturbations and frozen transplant probes. In B/C/F its paired matrices are twelve original spike fractions, twelve perturbed fractions, and two four-way motor probability vectors.

## Implementation map

[Tasks and simulator](experiments/diversity.cpp) lines 25–79 define environmental observations and consequences. Lines 80–120 call the historical spiking, prediction, motor and eligibility functions. Lines 130 onward keep scoring separate from the choice and enforce read-only evaluation. [Neural baselines](experiments/diverse_policy.hpp) implement the forward pass at line 40, exact episode gradients at 96 and optimizer at 159. [Examiner](experiments/diversity.py) defines streams at 71, trials at 99 and the comparisons at 120. [Registered analysis](experiments/diversity_stats.py) lists all contrasts. The [readback](diversity_verify.py), [post hoc diagnosis](diversity_diagnosis.py) and [replay](diversity_replay.py) are separate from the locked code.

SYNTRUM uses the legacy State layouts. The first 262 doubles of reuse and 1,624 of expansion are protected. Route activity, signed deficit, recent surprise and episode activity may evolve. Conventional models preserve weights, Adam arrays, masks, update count and baseline. All use a common motor clock stream. The Transformer has causal scaled dot-product attention, fixed sinusoidal positions, a tanh feedforward block, residuals and RMS normalization. Tanh RNN and GRU use full backpropagation through the episode. Linear REINFORCE, linear advantage actor–critic and sequence policies use discounted return (.97), gradient clipping (5) and Adam (.01). The actor–critic learns a linear state value with a half-scaled residual update. Other gradient policies use a running scalar return baseline. The 100- and 52-coefficient matches mask random connections at initialization. The dense larger variants use widths 8, 4 and 5. No parameter is selected by success on a final seed.
