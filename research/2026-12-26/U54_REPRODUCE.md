# U5.4 · Reproduction guide

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


The evidence root is $HOME/Downloads/SYNTRUM-U54. Use the original for read-only checks. Run training in a separate clean extraction of U54_SOURCE.zip. The source archive excludes native binaries, the large original data files in raw54 and checks54, and the external manifest. The extracted study includes the generator, historical simulators, collection code, inference code and scripts for rebuilding the diagnostics. Historical U5.3 remains separately at $HOME/Downloads/SYNTRUM-U53.

## Read-only integrity check

```zsh
cd $HOME/Downloads/SYNTRUM-U54
export PATH=/tmp/syntrum-diagnosis/env/bin:/opt/homebrew/bin:$PATH
export PYTHONPATH=/tmp/syn-env53
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c U54_SHA256SUMS.txt
tail -n +2 u54.lock | shasum -a 256 -c -
tail -n +2 verifier54.lock | shasum -a 256 -c -
python -c 'from check54 import *; print(review(326000))'
python - <<'PY'
from check54 import *
v, r = load54(326000)
b = r['u542state'], r['projection']
assert frozen(b) == r['u542sha'].item()
held = gett(r,2)
l = sim(b,held)[0]
assert np.array_equal(l,r['u542held'])
print(scores52(held,l))
PY
```

The two temporary interpreter paths above are specific to the research machine. Rebuild the environment as below if those directories expire.

## Fresh build on Apple silicon

The recorded run used Python 3.15.3, NumPy 2.5.5, Apple clang 21.0.0 (clang-2100.5.3.3), ARM NEON and the Apple M2. Python assertions must be enabled. The compiler disables floating-point contraction. Keep at least 10 GB free on the destination volume, accounting for the runtime low-space guard. The following commands assume Python 3.15 with pip, the command line developer tools and NumPy installation access. All research computation is local.

```zsh
set -eu
work=$(mktemp -d /tmp/syntrum54.XXXXXX)
unzip -q $HOME/Downloads/SYNTRUM-U54/U54_SOURCE.zip -d "$work"
cd "$work"
export PYTHONPATH=$(mktemp -d /tmp/syntrum54deps.XXXXXX)
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3.15 -m pip install --target "$PYTHONPATH" numpy==2.5.5
ln -s "$(command -v python3.15)" "$PYTHONPATH/python"
export PATH="$PYTHONPATH:$PATH"
mkdir -p proof54 raw54 checks54 evidence
python -m unified.study build
python mk51.py
python build52.py
python build53.py
python build54.py
tail -n +2 u54.lock | shasum -a 256 -c -
tail -n +2 verifier54.lock | shasum -a 256 -c -
```

A toolchain producing different native hashes requires its own documented replication. Do not silently drop checks. The original implementation reused already verified historical binaries. The source ZIP supports rebuilding those binaries.

## Collection and analysis

From the clean extraction, preserve the bundled evidence before generating a new set of logs. Start these commands once, in order.

```zsh
mv proof54 bundled_proof54
mv evidence bundled_evidence
mkdir proof54 evidence
python watch54.py python study54.py dev >proof54/dev.log
python compare54.py dev
caffeinate -i zsh execute54.sh
caffeinate -i zsh verification54.sh
zsh summarize54.sh
python figure54.py final rep
```

execute54.sh collects primary and replication archives and generates the two families of corrected statistics. A seed publishes its JSON last, after the compressed archive. Rerunning the same collector checks each published digest and resumes missing seeds. Use a fresh log name if resuming after failure. The verification script has a separate lock for its descriptive implementation. It checks the primary lock before each final cohort. To force all checks again, use an empty checks54 folder in a new extraction with a copy of the original raw54. It otherwise loads completed auxiliary branch files. Auxiliary timing and output formatting do not determine the primary statistics. The report figures use only saved estimates.

To independently recount the U5.3 training records from the previous directory, run `python audit_history54.py` in a fresh sibling directory next to SYNTRUM-U53. That audit needs the previous raw53 archives. It is independent of new model training. The earlier development harness failed because the perturbation routine expected per-encounter clocks and received a flattened matrix. The current code reshapes the same clocks. This occurred before the protocol lock.

## Evidence map

- Each raw54/SEED.json has the per-seed metrics, job CPU seconds and SHA-256 of raw54/SEED.zst. The latter stores NumPy arrays under Zstandard compression. Use load54(seed) to verify and read them. The projection is common across paired arms. Dataset prefixes t0_ and t1_ are the two 32,640-step mixed training blocks, t2_ the held mixed probes, t3_ and t4_ independent temporal training and t5_ held temporal. Four suffixes encode private family, world rows, random motor clocks and selection coins. The examiner consumes those rows to generate observations and evaluate actions. Causal inputs are regenerated from lab53.env, the seed and study54.causal54.
- A tag concatenates the policy name and budget, for example u542 for U5.4 at 2×. state is a full checkpoint, sha is its persistent digest, Cstate is the independent temporal checkpoint. train is the compact training log. held is the frozen mixed decision log. Full decision logs are kept for U5.3 and U5.4. The other variants retain the first six columns. curve stores four acquisition windows per block. temporal stores the compact independent C probe. Attribution contains the gate, selected age/action, prediction and error, confidence, entropy, modulation, candidate count, four ages and four weights for both main policies.
- Causal probes use a tag plus world, for example u542E. Learn arrays record 144 training outcomes per block, change arrays the J reversal, exam arrays the 24 frozen tests. Columns are event hit, motor agreement, feedback, confidence, squared calibration error, selected time, true time, payment time, actual motor at source, credited motor, prediction, competition entropy, joint hit, second-index indicator and action success. For I the examiner omits event and motor interpretations. For G, success is the heavier parent's success. cue-state checkpoints are stored under the lowercase suffix cuestate for both primary policies across all 13 causal worlds. E also has a grid, held log and detailed streams (flow and neural).
- Compact training rows encode base-three input, motor, reward × 200, winning age, winning motor, delivered reward × 200. Full 40-column rows use actual units. Columns 0–5 contain sensory code, selected motor, reward, attenuation, winning age and winning motor. Columns 6–11 give eligibility decay, blend, activity information, prototype score, prior error (alternate age for custom worlds) and sensory residual. Columns 12–15 are probabilities, 16–23 outcome prediction, error, confidence, entropy, plasticity multiplier, delivered feedback, motor gain and count. Columns 24–39 are four ages, weights, prospective motor currents and candidate score ranges. Inactive ages have value −1. An ordinary-eligibility proxy is not the whole trace.
- The 384-column sample and neural arrays give 48 example local drives, ordinary tags, applied tags and weights before and after the decision. The next columns start at 240 firing rates, 252 motor probabilities, 256 voltages, 268 recurrent current, 280 sensory predictions, 292 temporal activity, 304 event ages, 308 scores, 312 weights, 316 predicted motor contributions and 332 features. The 40 trailing fields are pre-update importance. The mixed sample is the first 200 decisions per block. The E trace spans all training steps for each block.
- checks54/SEED.npz contains direct and free intervention payoffs, chain rows, pre-payment and post-payment state, full matched branches for 12 updates and alternate frozen readouts. The first 12 columns of doE and doD give the four parent substitutions, four free distractor substitutions and four clamped substitutions. The last column records agreement with the direct source. The numerical residual fields are defined in check54.check_update. Original simulator comparison in full training uses seeds divisible by 25.
- evidence/u54final-stats.csv and u54rep-stats.csv contain the paired comparisons first and descriptive estimates afterward. Each file also has a JSON version. Training curves, source coverage, detector breakdown, lag grid and motor rollback records are separate CSVs. The first column of each long-format file is the independent seed.

After summarize54.sh run `python review54.py` for the cross-cohort decision ledger, `python integrity54.py` for the numerical and count audit, and `python figure54.py final rep` for the plots. The descriptive verifier implementation was timestamped separately after primary collection started. Read the supplemental diagnostic specification *(local artifact not included)* before interpreting its interventions. To test the source ZIP on this Mac, `zsh clean54.sh` creates an isolated temporary directory, builds all native libraries, checks both locks and replays an original seed, comparing every independent branch array with the matching archive.

The process monitor records one row per sample with Unix time, tracked parent PID, estimated tree RSS in KiB and available disk bytes. The native timers measure compute time within the simulator. Job CPU seconds include data generation, all arms, repeated probes and compression through publication of each compressed data file. Timing and resource fields will vary across runs. Use archive54.py with zip and hash, in order, only in a new destination. It uses exclusive file creation to protect existing evidence.

## Additional descriptive files

After the primary outcomes were available, two read-only analyses were added to localize failure. In the extracted directory after successful verification, run the following commands.

```zsh
python timing54.py final rep
python examples54.py final rep
```

The first script uses every held recall and delayed-reward decision. It produces timing54 CSVs. The sum_source_range, sum_max_other_range and sum_current_range fields condition on presence of the source. Reduce these three sums by source_present. Reduce sum_source_mass and winner counts by trials. For recall, the source and current winner coincide. For delayed reward, the source is the first action. The second script writes decisionsAtCue54 CSVs from the locked examiner branches. Each row includes the largest absolute change among the first forty verified motor contacts with an unchanged live mask, the feedback error before clipping, the applied eligibility, and the later paired choices. The outcome of rolling back the whole motor matrix and mask cannot be attributed to this single example contact. All rows, including failures, are retained. These diagnostics contribute no new hypothesis tests.
