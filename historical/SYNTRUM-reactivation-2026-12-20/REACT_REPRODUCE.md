# Reproducing the experience-based motor memory study

The complete study folder in Downloads is SYNTRUM-reactivation-2026-12-20. It includes Python sources, raw networks, runtime traces, command logs, local preregistration and tables. The project also contains the new sources, reports and a small rerun ZIP. Read the full [preregistration](REACT_PROTOCOL.md), [inference plan](REACT_INFERENCE.md) and [proposal diagnostic](REACT_PROBE.md) for the scientific design.

## Rerun from scratch

Use a fresh extraction. Existing result files are protected from overwriting. The measurement stack used Apple M2, Python 3.15.3, NumPy 2.5.5, Apple clang 21, macOS /usr/bin/time and single-thread BLAS. A new run needs approximately 1 GB of result storage plus its environment. It takes several minutes, depending on temperature and other processes. The original seed ranges are for reproduction only.

~~~sh
RUN="$(mktemp -d)"
unzip -q experiments/reactivation/reactivation-source.zip -d "$RUN"
cd "$RUN"
uv venv --python 3.15.3 env
uv pip install --python env/bin/python numpy==2.5.5
sh reproduce-reactivation.sh
~~~

The script runs the development cohort and tests, verifies the original preregistration without replacing it, runs the existing eleven arms across the entire study, verifies results, runs the mechanistic intervention and generates descriptive summaries. The main run uses six workers and a concurrent separate diagnostic with two workers. No service, learned classifier, external model or online information source is required. Reproducibility targets the deterministic decisions, measurements and statistical comparisons on this stack. Time, memory, process scheduling, binary hashes and serialized metadata can vary between runs.

## Verify the saved run

From the complete Downloads folder, verify all archived files first. Deserialize only trusted local data. With Python and NumPy installed as above the following commands reconstruct measurements, check raw records and perform the prespecified replays.

~~~sh
shasum -a 256 -c SHA256SUMS.txt
env/bin/python -m experiments.react_lock
env/bin/python -m experiments.react_verify final --workers 5 --check
env/bin/python -m experiments.react_stats final --check
env/bin/python -m experiments.correct_kernel
env/bin/python -m experiments.react_integrity final --check
~~~

## Inspect a single memory and its causal probe

~~~sh
env/bin/python - <<'PY'
import pickle, zlib
from pathlib import Path
from experiments.react_probe import doses, unpack, outcome
root=Path('experiments/reactivation')
def read(p):
    return pickle.loads(zlib.decompress(p.read_bytes()))
r=read(root/'final/reactivation/182000.pklz')
brain=r['parents'][-1]
print(brain.memory.shape, brain.memory.dtype.names)
print(brain.memory[0])
print(r['records'][0])
e=read(root/'probe/final/182000.pklz')['events'][0]
without, with_change=doses(e)
print(unpack(e).shape, outcome(182000,e))
PY
~~~

## Evidence map

All paths here are relative to experiments/reactivation. The archive and the project have the same folder structure. The larger binary arrays are in Downloads.

- registration.json binds the 59 locked files. SHA256SUMS.txt in the full folder also covers later descriptive readouts, packaging and reports. The historical correction source was checked against its existing manifest before branching. Its abandoned prediction model is never loaded. Its original validation endpoints are reused.
- final/{arm}/{seed}.pklz and its .json sidecar contain the six navigation checkpoints and training logs, frozen probes, two delay checkpoints, measured resource usage and archive digest. records stores the assigned historical event and slot, reward, original error, KL before and after the live update, installed L1 change, response variation and final motor distribution. The timing instrument keeps its logs outside controller state. The none archive also contains offline forks keyed by completed stage and condition, including their 24 update records, post-treatment network and actual old/current probe logs. Each controller record is a zlib-compressed protocol 5 pickle.
- Reservoir axes are slot, then previous and current event. The 24-packet ring buffer is indexed by (event ID − 1) modulo 24. A missing predecessor is zeroed. Responses in memory refer to historical decision time. The guard hash includes every non-transient field, including episodic data. Intermediate assertions occur at runtime, and archived endpoints and counts support independent checks. The frozen probe matrix is independently verified as the current routing mixture of the fixed banks.
- final-seeds.csv, final-offline.csv, final-statistics.json and final-tables.md are the registered controller results. final-verified.json records validation counts and replays. final-causal.csv reports the first common-history command divergence and single bank transplant. final-descriptive.json, final-frozen.csv and final-offline-detail.csv explain payment, collisions, consistency and behavior. These last three outputs use secondary descriptive estimates only. The no-write job includes additional offline examiner work in its total CPU, so use training_cpu and replay_seconds for matched training costs.
- probe/final has observations, actions, weights, preserved proposals, before/after motor probabilities and matched tapes. Decode with unpack as shown above. contact/final stores single-contact interventions. Its suppressed_xor_full field combines by bitwise XOR with unpack(event)[:,1] from the whole-update probe to recover the complete suppressed trajectory. Each trace contains the four-port base-three input, then command + 4 × collision + 8 × payment. Both diagnostic folders have events.csv and summary.json including paired confidence intervals. Their seeds coincide with one another and with controller validation.
- Raw dev archives, corresponding tables and logs remain separate from final data. No observations were removed because of poor performance. The clean package includes the original study source dependencies alongside new scripts. For development-only execution use sh reproduce-reactivation.sh dev on a clean extraction.
