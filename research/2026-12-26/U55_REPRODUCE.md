# Reproducing U5.5

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


The original evidence is in $HOME/Downloads/SYNTRUM-U55 on the Apple M2. Historical evidence is in the sibling directory SYNTRUM-U54. Verify the original in place and perform new training in a separate extraction. All scripts assume assertions are enabled. Historical source code is included in the ZIP, while large numerical archives, local compiled libraries and the final checksum manifest are retained beside it.

## Original evidence

```zsh
cd $HOME/Downloads/SYNTRUM-U55
export PATH=/tmp/syntrum-diagnosis/env/bin:/opt/homebrew/bin:$PATH
export PYTHONPATH=/tmp/syn-env53
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c U55_SHA256SUMS.txt
python integrity55.py
python - <<'PY'
from study55 import *
v,r=get(329001)
b=r['u552state'],r['projection']
assert frozen(b)==r['u552sha'].item()
y=run(b,gett(r,2),extra=True)
assert np.array_equal(y[0],r['u552held'])
assert np.array_equal(y[2],r['u552exam'])
print(scores52(gett(r,2),y[0]))
PY
```

The two temporary Python paths above are specific to the original machine. For a separate rebuild use Python 3.15.3 with NumPy 2.5.5, Apple clang 21 and the macOS command line developer tools. The native loop uses ARM NEON with floating-point contraction disabled. A different toolchain may change binary digests. Report this as a separate build and check numerical equivalence before using it. The collector requires more than 4 GB free before each job. Allow at least 12 GB for an additional run.

## Clean extraction and build

```zsh
set -eu
src=$HOME/Downloads/SYNTRUM-U55
work=$(mktemp -d /tmp/syn55.XXXXXX)
unzip -q "$src/U55_SOURCE.zip" -d "$work"
cd "$work"
export PYTHONPATH=$(mktemp -d /tmp/syn55deps.XXXXXX)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3.15 -m pip install --target "$PYTHONPATH" numpy==2.5.5
ln -s "$(command -v python3.15)" "$PYTHONPATH/python"
export PATH="$PYTHONPATH:$PATH"
python -m unified.study build
python mk51.py
python build52.py
python build53.py
python build54.py
python build55.py
for f in u55.lock audit55.lock analysis55.lock; do
  tail -n +2 "$f" | shasum -a 256 -c -
done
mv proof55 bundled_proof55
mv evidence bundled_evidence
mkdir proof55 raw55 checks55 evidence
```

The original run copied checksum-verified dependencies through U5.4 and compiled the new library separately. Running `zsh clean55.sh` from the original evidence root with the documented environment rebuilds all libraries from the ZIP in an isolated temporary folder, verifies all three locks, then reproduces the examiner and motor rollback arrays for seed 329001.

## Recount U5.4 before U5.5

In the fresh extraction the following commands run the original library in the historical directory and write only into the new work directory. This requires the original U5.4 raw archives. U5.5 training has no runtime dependence on that directory.

```zsh
(cd "$src/../SYNTRUM-U54" && shasum -a 256 -c U54_SHA256SUMS.txt) > historical.log
(cd "$src/../SYNTRUM-U54" && PYTHONPATH="$work:$PYTHONPATH" python - <<'PY'
import os
from pathlib import Path
work=Path(os.environ['PYTHONPATH'].split(':')[0])
s=(work/'reproduce55.py').read_text()
s=s.replace('proof55/replay.csv',str(work/'proof55/replay.csv'))
exec(compile(s,'reproduce55.py','exec'))
PY
) > proof55/replay.log
```

Simpler alternative when the extraction is a sibling of the archive directory, run `python reproduce55.py` there. This is how the original replay was run. The archived source files in proof55/v1 through v4 document the exploratory variants. Their pilot names differ from the locked interface. For a specific pilot, in a disposable extraction replace build55.py and model55.py with that version, run `python build55.py`, then `python model55.py`. Run each in its own directory. These variants never select a final seed or enter the locked comparisons.

## Collect and analyze

```zsh
python watch55.py python study55.py dev
python stats55.py dev
python audit55.py dev
python extract55.py dev
python figure55.py dev
caffeinate -i zsh execute55.sh > proof55/execution.log 2>&1
caffeinate -i python watch55.py python follow55.py > proof55/verify.log 2>&1
caffeinate -i zsh after55.sh > proof55/extract.log 2>&1
python tables55.py final rep ledger
python figure55.py final rep
python integrity55.py > proof55/integrity.log
```

In the original run, follow55.py followed completed seed files while training continued. after55.sh waited for each cohort's verification and statistics. Executing sequentially as above is equivalent for decisions. Timing differs with host load. The final JSON for each seed is published only after the raw archive is written. A repeated collector checks the archived digest and resumes missing seeds. The examiner skips existing branch files. Use empty checks55 and copies of raw55 in a new extraction to force independent rechecking. Use `python archive55.py zip`, `zsh clean55.sh > proof55/cleanbuild.log`, then `python archive55.py hash` only in a fresh evidence directory. These scripts create files exclusively and preserve the original evidence.

## Evidence map

* Raw records *(local artifact not included)* include seed.json with archive hash and scalar measurements, and seed.zst with Zstandard-compressed NumPy arrays. Use `v,r=get(seed)` from study55. The arrays under t0, t1 and t2 reproduce the two training blocks and frozen held stream. gett reads family, world rows, exponential clocks and intervention coins. The world uses private fields to generate outcomes. Only the four current sensory values and race randomness reach motor computation.
* Arm names plus 1 or 2 denote cumulative exposure. For example u552state and u552sha are the entire checkpoint and persistent digest, including the common projection. u552train and u552held have 40 columns. u552syn and u552exam store 48 observer fields. u552detail gives 384 fields on the first 180 decisions of the block. u552curve records training by encounter quarter. Other arms retain compact logs of sensory code, action, true feedback, gate, winning age, winning motor and delivered feedback. U5.4 retains all 40. The two primary arms have additional independent B, C and D checkpoints. Examiner and replay copies never write into a training network.
* Signed worlds use an underscore, for example u55_Estate, u55_Eheld and u55_E0flow. The world suffixes clean and now are isolated delayed and immediate signed decisions. G, I and M test multiple, absent or hidden causes. U5.5 stores full flow and syn arrays for every controlled training step. The other arms keep actual action, true feedback, winning age, winning motor and delivered feedback. Each world has scored training rows, a frozen test, and private truth arrays. E includes a delay grid. Inputs are deterministically regenerated by cue55. In a score row the indices 0, 1, 2, 5, 6, 7 and 14 give exact time, motor match, feedback, winning index, source, delivery and rewarding choice. See [U5.4 field definitions](U54_REPRODUCE.md#evidence-map) for the unchanged 40 and 384 column layouts.
* For each observed training step the new 48 fields hold four residual availability values at 0–3, temporal gains at 4–7, candidate motors at 8–11, admission priority at 12–15, sensory firing rates at 16–27, pre-update uncertainty at 28, updated bias at 29, exchanges at 30 and bank count at 31. On nonzero feedback 32–39 store total motor change norm, most changed contact, its old and new weights, post-step ordinary tag, mask, importance and feature. At 40–43 the **next row** stores that motor change projected onto the next actual features. It excludes changes via the bank, predictor and subsequent trajectory. The first row of each native call has no previous projection. At 44–47 are the selected contact's retrospective term and applied eligibility, population firing change and feedback density. Contact fields on zero deliveries are placeholders. Exchange steps may erase old tags and are excluded from the independent motor-equation check.
* In examiner arrays *(local artifact not included)*, D and E contain four direct substitutions, four free distractor substitutions, four clamped distractor substitutions and the original hit. channels holds D feedback, factual winning age, winner after removing temporal features, winner after removing spatial features, winner after undoing temporal attenuation, and source presence. The motor file stores pre/post state, matched actions, outcomes, probabilities and encounter indices. Branch CSV rows use unnormalized sums. Divide by trials or repeats. Rollback covers the first eight positive D payments in the second block and is descriptive.
* The statistics *(local artifact not included)* include the contrasts, seed metrics, training windows, frozen checkpoints, plotted points, lag grid, motor interventions, input conflicts, credit timing and audit counts. The primary and replication cohorts are kept distinct. All phase and task labels remain in examiner code and results only. The scripts for the primary outcomes are locked separately from the supplemental audit. The latter makes no new confirmatory comparisons.

## Supplemental analysis commands

Run these after both collections, the two independent checks and the descriptive extraction. The first command regenerates the main tables, plots and integrity checks. The other two generate diagnostic tables and the late error partition.

```zsh
zsh finish55.sh
python describe55.py dev final rep
python leakage55.py final rep
```

The timing decomposition *(local artifact not included)* was added after the primary D scores showed frequent earlier-encounter winners. It uses completed records only and excludes no trials. The hypothetical within-encounter comparison is a diagnostic upper bound on re-ranking if the candidates are held fixed and contention with stale records is removed. It is not a controller result. A withheld source cannot win. The implementation compares its mass strictly with the best intervening or current score, recording ties separately. No additional p values were calculated.

The original pilot logs use a role order of U5.4, centered combined, centered without zero, centered without modulation, uncentered combined, modulation alone, zero fitting alone and partial centering alone. Their columns are A, B, C, D, F, G, positive B timing, positive D timing, held D timing, controlled identification and controlled rewarding choice. The first three candidates are archived separately. The historical pilot failure occurred before a valid evaluation. The initial development run completed numerical collection but JSON output failed. The original archive and script remain under proof55/dev_initial. The repeated development run reproduced every array. The first draft of consequence55.py is also retained. Its assertion included log column 10, which uses different meanings in the custom scalar replay versus the original stream. The corrected audit excludes only this diagnostic column when comparing those streams.
