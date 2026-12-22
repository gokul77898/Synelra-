# Reproducing the motor-memory study

The study ran on Apple M2 using Python 3.15.3 and NumPy 2.5.5. The controller code, environment, protocol and analyses are in the source archive. No remote inference service, model download, benchmark change or label input is required. The new files are independent of the historical retrieval evaluator's paths and data archives.

## Clean run

From the SYNTRUM project root, use a new directory. Full results are written inside that directory. The study uses the macOS implementation of /usr/bin/time with its -l option.

```sh
RUN="$(mktemp -d)"
unzip -q experiments/motor/motor-source.zip -d "$RUN"
cd "$RUN"
uv venv --python 3.15.3 env
uv pip install --python env/bin/python numpy==2.5.5
PY="$RUN/env/bin/python" sh rerun-motor.sh
```

The rerun checks the 33 preregistered files against the original lock. The source package adds the two launcher scripts, descriptive diagnostics, reporting and these instructions. No new registration is needed. The reference trajectories and metrics are deterministic on the original stack. CPU time, scheduling, RSS and some serialized metadata can vary. The study writes a fresh result tree under experiments/motor. It refuses to replace an existing cohort. See execute-study.sh for exact worker counts and commands. For a small development run only, use these commands from the clean source directory after installing the environment.

```sh
env/bin/python -m experiments.motor_trial dev --workers 5
env/bin/python -m experiments.motor_verify dev --workers 3
env/bin/python -m experiments.motor_statistics dev
env/bin/python -m experiments.motor_audit run dev-audit --workers 2 --dev
env/bin/python -m experiments.motor_audit analyze dev-audit --dev
```

## Inspect saved results

The full evidence ZIP contains the original result tree. Only deserialize trusted local pickle files. Extract it, open the SYNTRUM-motor directory inside, then use the matching environment. The full study uses separate seed directories for development and final results. The failed pilot, intermediate development versions and pre-lock test output are preserved separately.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 -m experiments.motor_lock
python3 -m experiments.motor_verify final --workers 5
```

To verify one microscopic baseline case without training a controller, run the following from the extracted evidence directory.

```sh
python3 - <<'PY'
from pathlib import Path
from experiments.motor_audit import verify_one
record, checks, signatures, rows = verify_one(162000, Path('experiments/motor/audit'))
print(record['seed'], checks, len(signatures), len(rows))
PY
```

### Evidence index

- experiments/motor/preregistration.json records the study files and local registration time.
- experiments/motor/audit/{seed}.pklz contains every baseline motor efficacy and eligibility after each step, actual activation, action, reward and prediction, six trained networks, intervention selections and matched frozen branch logs. Stored arrays have axes decision, bank and occupied edge. The start matrix holds the pre-training weights. The edges matrix maps edge indices to receptor and motor. The prior weight on any decision is the preceding stored weight across episode and stage boundaries.
- experiments/motor/audit/contacts.csv lists 60 coefficients per return and seed. experiments/motor/events.csv lists selected update indices and controls. Their scores are hypotheses. The held interventions test groups and do not attribute a specific return to each single update.
- experiments/motor/final/{arm}/{seed}.pklz contains six training logs and networks, all frozen branches with hash endpoints, and the separate delayed task logs and checkpoints. The first six checkpoints include the protection state. The adjacently named JSON files contain measurements, cost records and archive SHA-256 digests.
- experiments/motor/verified.json and experiments/motor/audit/summary.json report verification scope. experiments/motor/seed-results.csv contains the flat per-arm, per-seed table. experiments/motor/final-statistics.json holds all estimates and contrasts. experiments/motor/tables.md presents the numerical tables.
- The follow-ups write-diagnostic.json and matched.json, matched.pklz, and supplement.json are descriptive and have no influence on the controller. They are separate from the locked tests.
