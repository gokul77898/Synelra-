# Reproducing U5.2

Use a clean extraction of U52_SOURCE.zip in a separate workspace on macOS ARM64. Original working directory is $HOME/Downloads/SYNTRUM-U52. The archive omits runs52 and lag52, which are retained separately there. Allow 5 GB of disk space. Python 3.15.3, NumPy 2.5.5 and Apple clang 21.0.0 were used with assertions active. Original local interpreter environment is shown below. Do not run fresh training over the original evidence.

```zsh
export PATH=/tmp/syntrum-diagnosis/env/bin:$PATH
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p evidence runs52 lag52
python -m unified.study build
python mk51.py
python build52.py
tail -n +2 u52.lock | shasum -a 256 -c -
tail -n +2 correction52.lock | shasum -a 256 -c -
python watch52.py python supplement52.py >supplement52.log
python watch52.py python collect52.py final >final52.log
python aggregate52.py final
python watch52.py python replicate52.py >rep52.log
python aggregate52.py rep
python verify52.py >verify52.csv
python payment52.py
python resume52.py >lagcheck52.log
python tables52.py
```

Use a new working copy if a build is incompatible. Do not change a lock to make a mismatch appear verified. For source-only checks on a different compiler use `tail -n +2 u52.lock | grep -v '\.dylib$' | shasum -a 256 -c -`. Native numerical equivalence on another platform is unverified. The collection commands above use the same submit function as the initial locked trial with aggregation performed separately. See [correction](U52_CORRECTION.md) for why the original trial52.py final command stops at aggregation. The primary, supplementary and verification runs overlapped in time on the original machine. The sequential commands avoid interleaved monitoring output. The 100 historical U5.1 archives are only required by `python history52.py` in an adjacent workspace. An optional new seed smoke test is `python trial52.py smoke` using development seed 319050.

## Read-only verification in the evidence folder

```zsh
cd $HOME/Downloads/SYNTRUM-U52
export PATH=/tmp/syntrum-diagnosis/env/bin:$PATH
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c U52_SHA256SUMS.txt
python -c 'from verify52 import check; print(check(320000))'
python -c 'from payment52 import audit; print(audit(320000))'
```

## Raw records

Each primary seed has a JSON scalar file and a compressed NumPy archive. The SHA-256 digest in the JSON authenticates the archive against accidental changes. Files are independently resumable. Supplementary controls are in lag52. Seeds 319000–003 and 319050 are development only. 320000–099 and 321000–019 are analyzed separately. Load raw arrays with `from verify52 import unpack; metrics, r = unpack(320000)`.

- trainq, trainr, trainc and test counterparts hold examiner task indices, private environment rows and motor clocks. The policy does not receive labels. Passive preview arrays are unused. Generate the isolated streams with setdata(seed,2,1005). Long-task inputs, examiner event arrays, external payments and clocks are stored as long, cleanD and noisyD prefixed arrays. Reconstruct intervention randomness using lab52.prepare or delayed.
- Names ending in w are full serialized brain states. p is the shared read-only projection. Checkpoint hashes include all learned values and the projection. nativeC stores the original U5.1 layout and has to be loaded with its library. All other brain checkpoints use the U5.2 layout. Individual probes clone the entire state.
- Training logs store sensory code, chosen action, reward, intensity, selected event age, selected motor, original eligibility multiplier and retrospective blend. Held logs add contrast, initial novelty score, prior prediction MSE, current residual MSE and probabilities for all four actions. Actual sensory codes are base three. Missing observations are reconstructed via the perturbation condition because the missing symbol is outside that alphabet. The lagged control logs experienced environmental rewards. Lagged learning feedback can be reconstructed from the independent coins and the buffer update in loop52.hpp.
- Selected D detailed logs and diag arrays cover 300 events. Columns 0–47 are drives on 12 sensory features × 4 motors, 48–95 ordinary eligibility, 96–143 effective eligibility, 144–191 pre-update weights, 192–239 post-update weights, 240–251 firing rates, 252–255 motor probabilities, 256–263 the first eight temporal trace values. Numerical reconstruction uses the first 126 decisions before any rewiring. Columns in bydelay and online arrays are lag, actual success, motor agreement, event agreement, selected event age, initiating action, assigned action, ordinary multiplier and blend.
- evidence/verify52.csv and evidence/payment52.csv are the complete, ordered checks across both cohorts. Earlier partial files and original failure logs are retained in the root. The registered results are evidence/u52final-stats.csv and evidence/u52rep-stats.csv with JSON equivalents. Holm applies to contrasts within each cohort. All other intervals are descriptive.
