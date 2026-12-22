# Reproduction and artifact map

Run in a clean directory from U3_SOURCE.zip. Keep the original runs directory intact. Use the recorded Apple ARM64 environment or a compatible clang++ C++17, Python 3.15.3 with compression.zstd and NumPy 2.5.5. Assertions must be enabled. No online resources or paid services are used by the simulator.

```zsh
export PATH=/tmp/syntrum-diagnosis/env/bin:$PATH
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p evidence
python -m unified.study build
python make3.py
python peers3.py
python execute3.py > smoke.log
python watch3.py python execute3.py final > final.log
python analyse3.py
python checkwatch.py python check3.py > check.log
python switchwatch.py python transitions3.py
python reference3.py
python historical3.py
python curve3.py
python summarize3.py
```

The original lock is local and timestamped. To check original sources in a clean extraction, run
```zsh
tail -n +2 u3.lock | grep -v '\.dylib$' | shasum -a 256 -c -
```
The full lock includes binaries whose hash can differ on recompilation. On the original run verify the cumulative evidence manifest with `shasum -a 256 -c U3_SHA256SUMS.txt`. Process CPU, resource sampling, compressed timestamps, and CPU-prefix stopping points are host dependent. Conventional training continues from that prefix without resetting optimizer or weights.

**Resume.** The runner completes each seed and exposure independently, saves its archive and atomically publishes the JSON last. Re-running the same final command skips published jobs. A partially completed seed is recomputed from its initial conditions. Frozen checks read the saved archives. To repeat those checks in a new directory use an empty checks directory. Sampled RSS is process-tree resident memory with possible shared-page double counting. Monitors also record Unix time, parent PID and free disk bytes. In the original run the extra checks and switch measurements ran concurrently. All registered training and results are independent of them.

**Raw evidence.** runs/SEED_1 denotes quarter exposure and _4 full. 309021 is the excluded smoke seed. Each zst file contains a NumPy archive. Load via reference3.get(seed, exposure). q, rows, stim and clocks contain mixed task order, private world tape, passive observations and noise clocks. The policy sees only those signals specified in the architecture. Trial data for the other schedules regenerate from the stages in execute3.py. Keys ending in train and log store packed observation, chosen action and actual reward times 100. Log lengths follow row[0]. Keys ending in w store brain states or conventional coefficients with optimizer. z and activity contain sampled neural traces from the first eight trials of the corresponding probe or training segment when recorded. The mixed training logs are complete for every decision, but internal neural fields are sampled, not a complete internal history. U3 z columns are 36 post-modulation sensory/temporal features, four motor probabilities, 12 rates, 12 predictions, 12 gate values, delivered reward, density, cumulative swaps and sensory surprise. cal, context, cutindex, controlindex and oneindex record contact selection evidence. order gives the random block order as indices into ABCDFG. The JSON files contain all scalar scores and timings.

**Development.** diagnose3.py is pre-change diagnosis. In separate copies, run first/make3.py followed by lab3.py, second/make3.py followed by refine_run.py, third/make3.py followed by test2.py, fourth/make3.py followed by test3.py. The stage-specific generators write to the working directory. Run first/peers3.py from a copy in the root for the .01 baseline with val3.py, then peers3.py and peercheck.py for .001. Writing these files inside the verified final workspace would overwrite locked artifacts. Use separate copies. The sequence of generation scripts refine.py, refine2.py, refine3.py and finish3.py is also retained. The historical cycle.py script regenerates an early U2 draft if run as a program. Use historical3.py to verify the archived kernels.

**Independent checks.** reference3.py reconstructs frozen motor computation in NumPy on six checkpoints, using active observation and payment logs, then separately steps the original syntrum.world.World for navigation. This checks frozen inference and the original navigation environment. It is not an independent Python retraining. historical3.py compares physical state, learned weights and decisions against both earlier kernels, ignoring only newly allocated unused U3 fields. check3.py compares replayed traces and raw decisions and changes private mappings before the first active action. Reward and density recorded after the action are allowed to differ. The initial verification drafts and their failures are archived under first. Neither failure changed the registered execution.

The supplementary registration is in matched3.lock. Run `python equalwatch.py python equal3.py` in the same clean build. It writes one JSON and compressed checkpoint file per supplementary seed. Run `python mechanism3.py` to reproduce the separate development-only preview mismatch and prediction attenuation ablations. `python close3.py` summarizes saved resources and switch measurements after all checks finish. Files in first/ include the failed verification drafts. Inspect the actual scientific outputs in evidence/ and runs/, independently of the narrative reports.
