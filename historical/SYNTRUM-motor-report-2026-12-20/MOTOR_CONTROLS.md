# Continual-learning motor comparators

The controls adapt diagonal elastic weight consolidation and Synaptic Intelligence to a continuous stream with no tasks supplied to the learner. Both use only existing synapses, sampled neural activity, routing shares, motor commands, prediction errors and the training update count. Neither affects the action-selection function. They use the same initialization and penalty scaling. Their coefficients are fixed engineering choices, and these experiments do not establish how an optimally tuned implementation would perform.

## Common mechanism

Index each occupied bank–receptor–motor coefficient by i. Let W be its efficacy, A its reference, P its importance and G its signed, unregularized ascent signal (reward prediction error times the bank's eligibility). Initially A = W and P = 0. Every update uses

    L_i = min(0.5, 0.04 P_i / (mean_occupied(P) + 1e-12))
    W'_i = clip(W_i + 0.38 [G_i − L_i (W_i − A_i)], −5, 5)

The contact mask is applied after clipping. A and P change only after each 128 completed training decisions. At that point update P using the method below, set A to the realized W′, recalculate the common scale, and clear the within-window statistic. The final partial window is never flushed at an episode or skill boundary. The coefficient cap bounds the purely restorative step at 19% of the displacement. The reference stays outside the forward dynamics. Its effect is through subsequent changes to the motor synapses. No weight splitting or second inference pathway is involved.

## Online EWC adaptation

For the current sampled action, S_i is the instantaneous score of the neural motor distribution, holding the current gate fixed. With routing share c, firing fraction x, one-hot action y and motor probability π, S = c x (y − π) on occupied contacts. At a window end use

    P_i ← 0.95 P_i + mean_window(S_i²)

This uses an on-policy diagonal Fisher estimate along the learning trajectory. A window endpoint replaces a task optimum, and the earlier importance receives exponential discounting. The model does not revisit prior data or estimate curvature at one fixed policy. The quadratic penalty derives from [Kirkpatrick et al., Overcoming catastrophic forgetting in neural networks](https://arxiv.org/pdf/1612.00796), with a single rolling anchor and discounted precision following [Schwarz et al., Progress & Compress, section 4](https://proceedings.mlr.press/v80/schwarz18a/schwarz18a.pdf).

## Synaptic Intelligence adaptation

Accumulate the unregularized ascent signal times the actual displacement after regularization and clipping. At a window end use

    P_i ← P_i + max(0, sum_window(G_i (W'_i − W_i))) / ((W'_end,i − A_i)² + 0.10)

The sign convention corresponds to ascent. The nonnegative floor is applied to the entire window integral. The local reward-modulated estimate can be noisy or biased, so an increase in P does not establish causal contribution to a previous skill. The integral, displacement normalization and reference penalty are adapted from [Zenke, Poole and Ganguli, Continual Learning Through Synaptic Intelligence, equations 3–5](https://proceedings.mlr.press/v70/zenke17a/zenke17a.pdf).

## Audit

Both methods use O(N) work per decision and O(N) persistent state for N stored coefficients. The dense implementation adds three 2 × 12 × 4 float64 arrays (2,304 array bytes) and one scale scalar per controller, excluding interpreter overhead. The occupied-mean scaling is a global reduction. The window, clipping, recentering, damping and normalization choices are engineering adaptations. Fixed windows can mix different rules. Discounted or recentered references can drift, and SI can overweight noisy updates.

[syntrum/motor_controls.py](syntrum/motor_controls.py) initializes state at lines 17–24 and computes the proposal, precision and reference at lines 27–57. [tests/test_motor_controls.py](tests/test_motor_controls.py) compares both methods to independently accumulated formulas over 256 real development decisions each, checks checkpoint restart and protection during frozen evaluation, and verifies that the penalty changes later learning. Run with `python -m unittest discover -s tests -p test_motor_controls.py -v`.
