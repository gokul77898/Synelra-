# S5 • Learn when context is predictable

S4 found that a fixed expectation of persistence hurts even under deterministic alternation. S5 tests a small online transition prediction readout without identifying the task. The first development example checked execution only. The next command resumes at the first missing seed.

```zsh
cd ~/Downloads/SYNTRUM-temporal-2026-12-21
export PATH="/tmp/syntrum-diagnosis/env/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m temporal.next --count 12
```

The diagnostic freezes motor synapses, learns a linear predictor of the observed terminal signature for 256 episodes and freezes that predictor for the next 256. With previous signature h, x=[1,h], predict clip(Rx,±1), then R ← R + .045(observed−prediction)xᵀ. The update uses no future signal at decision time. It is a prediction readout for a context intervention. Both paired action rolls start with identical random clocks. Endpoints here are action-independent. Do not transfer that assumption to navigation. The feature norm squared is at most four. The unclipped linear residual update is contractive along the current input because .045 × 4 < 2. Clipping limits output but does not prove global stability of weights. The readout adds 12 doubles, constant time per episode. Closest concepts are delta-rule prediction and fast context inference. No originality claim.

Before confirmation test prediction calibration, zero context, shuffled history, constant modulation, identical-exposure training and the impact of soft prediction magnitude on motor gain. Predict improvement at high switch rates, potential loss under noise. A later test must change the switch rate unexpectedly. No new final seeds have been used. Preserve the current archive first and add a separate protocol and manifest for that study.
