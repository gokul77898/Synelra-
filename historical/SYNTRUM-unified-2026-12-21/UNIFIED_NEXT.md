# Next development experiment

Run the following in the standalone Downloads directory. U1 and U2 final seeds are closed. These are six development-only networks.

```zsh
cd ~/Downloads/SYNTRUM-unified-2026-12-21
export PATH="/tmp/syntrum-diagnosis/env/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -m unified.next
```

Test how often an interleaved 240-episode update improves one skill while reducing another. At each step compare the old network, new network and an examiner clone holding old motor weights and mask alongside the new remaining state. The probe returns never update training. Examine A versus C first because they had the largest interleaved deficits. Each row records cumulative episodes, motor update norm and three six-score vectors in ABCDFG order. This is a diagnostic, not a mechanism to deploy. No advancement requires selecting the best block. Preregister any intervention and allocate new seeds before another confirmatory experiment.
