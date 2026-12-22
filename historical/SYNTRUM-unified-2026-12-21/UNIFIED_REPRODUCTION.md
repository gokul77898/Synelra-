# U1 reproduction and validation

The complete working directory is $HOME/Downloads/SYNTRUM-unified-2026-12-21. Use the standalone archive to avoid collisions between historical research module names. Checked on Apple ARM64, Python 3.15.3, NumPy 2.5.5, clang++ C++17 with floating point contraction off. Python must run with assertions enabled. The smoke audit of the old hybrid is isolated from all proposed controller runs.

## Verify the original archive

```zsh
cd ~/Downloads/SYNTRUM-unified-2026-12-21
export PATH="/tmp/syntrum-diagnosis/env/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c UNIFIED_SHA256SUMS.txt > /tmp/u1-check.log
python -c 'from unified.study import checklock; checklock()'
```

## Reproduce in a new directory

Install the listed interpreter and NumPy if the original temporary environment no longer exists. Reserve at least 3 GB free. The launcher runs the independent acquisition gate before starting either continuous curriculum. CPU times vary by load. No cloud services or paid calls are used.

```zsh
export PATH="/tmp/syntrum-diagnosis/env/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d ~/Downloads/syntrum-u1.XXXXXX)
cd "$work"
unzip -q ~/Downloads/SYNTRUM-unified-2026-12-21/unified-source.zip
zsh run_unified.sh
python -m unified.reload > reload.log
python -m unified.diagnose > diagnose.log
python -m unified.report
python -m unified.historical > hybrid.log
python -m unified.previous ~/Downloads/SYNTRUM-temporal-2026-12-21/evidence
```

The last command requires earlier S3 archives only for the explanatory historical reanalysis. That analysis does not affect U1. Historical results need not be present for U1. No command relocks the experiment or deletes previous trials. Per-seed checkpoints let a rerun skip completed training. In the actual execution, frozen verification and follow-up diagnostics overlapped the main job and used separate CPU processes. The main pool used up to four workers. The monitor logs approximate tree RSS in KiB. Multiple rows for one time interval can represent different processes.

## Inspect an individual network

```zsh
python - <<'PY'
from unified.reload import load
meta, raw = load('main', 292000)
print(raw['trainfull_state'].shape)
print(meta['audit']['full'][:2])
print(raw['full_neural'].shape, raw['common'][:1])
raw.close()
PY
```

Each seed JSON links the zstd-compressed NumPy archive via SHA-256. Read without pickles. The solo archive records shuffled world rows, observation-only streams and examiner indices. Training and test clock keys regenerate from core.py. The examiner-only tapes include private variables for reconstruction. Only the visible sensory stream reaches the policy. *_log arrays hold base-three sensory codes, selected actions and experienced reward in cents for all active decisions. *_neural retains up to eight episodes, with fields 0–35 current contrasts and traces, 36–39 motor probabilities, 40–51 spike fractions, 52–63 predictions, 64–75 context, 76 delivered feedback, 77 density, 78 exchanges and 79 running surprise. Unused times are zero padding. The compact logs do not include padding. *_state stores the full double array. Its learned prefix is weights, active mask, utility, support, predictive weights, step counter and exchange count. The transient suffix includes voltage, firing adaptation, activity traces and credit. projection is the fixed sensory basis.

Study JSON audit entries contain pre/post hashes, native process seconds, accumulated return, active decisions, summed prediction MSE and transition count. hashes include the entire learned prefix and projection. The reload script independently reconstructs the public tapes, checks the block history, repeats held responses and transplants, and changes private mappings while checking the first motor distribution. It repeats three whole training trajectories for selected seeds. Diagnostic transplants are deliberately outside the controller, only for explaining failure. They do not count as autonomous retrieval. Post-lock diagnostics are separate from the protocol.

## Additional gain experiment

```zsh
python -c 'from unified.gain import build_gain;build_gain()'
python temporal/monitor.py python -m unified.gain_test > gain.log
python -m unified.verify_gain
```

This independent lock references the unchanged primary sources. The pilot compared six development seeds and is preserved in evidence/gaindev. The experimental branch that applies the governor only at transfer onset is an examiner intervention. The always-active variant gets no switch signal. Its entropy estimate uses eight probe starts from the corresponding frozen checkpoints under a standard replay trajectory and analytically rescales log probabilities. Treat this as a descriptive measurement of motor concentration, not a direct measurement of every subsequent action.
