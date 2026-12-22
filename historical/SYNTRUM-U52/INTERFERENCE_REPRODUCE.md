# Independent reproduction
Use a clean extraction of interference-source.zip with assertions on, Apple ARM64 clang++, Python 3.15.3 and NumPy 2.5.5. Source lock covers the registered native controller, main harness, analysis, pilot generator and protocol plus U1 core/study. Other files are archived for reproduction. Run in this order. cycle.py as a script rebuilds the development precursor without the random-prior flag, so use the archived variant.cpp directly for final testing.

```zsh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p evidence
tail -n+2 interference.lock | shasum -a 256 -c -
python -m unified.study build
python -m unified.next
clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib variant.cpp -o variant.dylib
python -c 'from cycle import *; np.save("pilot.npy", np.stack([dev(s) for s in range(296000,296006)]))'
python extra.py
python motor_probe.py
python temporal/monitor.py python validate.py final > run.log
python analysis2.py
python table2.py
python verify2.py
python localization.py
```

Each results/SEED.zst is an NPZ compressed with Python compression.zstd. Read as in verify2.py. Suffix w stores the full brain including transient state. Recreate fixed projection with network(seed)[1]. Suffix train or log stores active observations as base-three codes, action and reward in hundredths. z and ztest contain the first eight trial traces per segment. Recreate inputs and clocks via validate.py. JSON contains scores and costs. Checks columns are passive accuracy, six motor transplants in ABCDFG order, four initial entropies for each of E and H in fresh/prior/unrelated/random order and three B cue effects. Local columns are three C cue effects then entropy and score pairs at gains 1, .25, 0 for E then H. Development files pilot.npy and supp.npy follow cycle.dev and extra.trial. No final exclusions. Smoke seed 296020 excluded by design.

Next executable diagnostic in a clean copy after reproducing results
```zsh
sed 's/\[1,.25,0\]/[1,.75,.5]/;s/local.csv/midpoint.csv/' localization.py > midpoint.py
python midpoint.py
```
This tests sensitivity of early transfer to intermediate motor amplitudes, exploratory only. A gain intervention at a known transition is unsuitable for deployment.

Run python matched.py after localization.py for the exact tape prefix. matched.csv uses the same column layout.
