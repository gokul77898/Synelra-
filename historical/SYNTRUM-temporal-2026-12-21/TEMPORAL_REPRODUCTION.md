# Reproduction • macOS ARM64

The working research directory is $HOME/Downloads/SYNTRUM-temporal-2026-12-21. The Desktop project contains a separate research_temporal subdirectory. Use the standalone copy for imports because historical module names and root protocol filenames overlap. Keep the raw evidence directory intact. Frozen traces are in .zst compressed NumPy archives. H2 uses .npz. The training archives keep motor states, trial actions, selected neural traces and examiner tapes or deterministic generation keys. Regenerate exact observations from the tape generators for arms storing actions only. No pickle loading is required.

The original interpreter was /tmp/syntrum-diagnosis/env/bin/python with Python 3.15.3 and NumPy 2.5.5. The build uses Apple clang, C++17 and disabled floating point contraction. If the temporary environment is gone, create a Python 3.15 environment with NumPy 2.5.5. Use a local path and a few GB free. Run without Python optimization so assertions remain active.

## Verify the delivered standalone directory

```zsh
cd ~/Downloads/SYNTRUM-temporal-2026-12-21
export PATH="/tmp/syntrum-diagnosis/env/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c SHA256SUMS.txt > /tmp/syntrum-integrity.log
python -m temporal.verify
python -m temporal.verify_more
python -m temporal.verify_switches
```

## Rebuild and rerun from an empty directory

```zsh
export PATH="/tmp/syntrum-diagnosis/env/bin:$PATH"
work=$(mktemp -d ~/Downloads/syntrum-reproduction.XXXXXX)
cd "$work"
unzip -q ~/Downloads/SYNTRUM-temporal-2026-12-21/temporal-source.zip
zsh run_temporal.sh > replay.log 2>&1
```

The launcher rebuilds and checks locks before execution. It reruns all confirmatory studies including repetitions. Pilot logs, single-seed setup checks and preliminary variants are separate evidence. The actual studies ran in phases with the same entry points. Do not run the full launcher in the archived directory. The runner skips existing seed JSONs, and reanalysis and H2 can overwrite local reports. Elapsed times and counts in CPU-limited arms vary. Verification uses the stored episode counts. Bitwise repeatability across other libraries or hardware is unverified.

## Read a checkpoint

```zsh
python - <<'PY'
from temporal.verify import load_data
d,v=load_data('final',262000)
print(d['Bdualw'].shape, d['Bdualintacttrace'].shape, v['Bdual'])
d.close()
PY
```

Results in evidence/*-stats.csv contain means, bounds, standardized means, raw p and Holm-adjusted p. Rows without p are descriptive. Only standardized paired contrasts should be interpreted as paired effect sizes. The historical H lock and H2 lock start with a date line. Later locks reference the T1 source dependency chain. See EXPERIMENT_REGISTRY.md and the individual protocol files. Local timestamps are not third-party preregistration.
