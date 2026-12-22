# U4 • Online sensory context

## What reaches the controller

The environment and the shared neural population are separated in [brain4.cpp](brain4.cpp#L272). The environment receives its task index, private mapping, state and horizon. The policy receives the current four sensory observations, its previous activity, fresh motor sampling clocks, and reward after acting. The evaluator may use labels to measure decoding or assemble worlds, but it never sends those labels or the decoder output to the network. The only policy flags are fixed by experimental arm.

U3 receives 24 preceding sensory frames from separate realizations of the upcoming environment. U4 bypasses that code entirely at lines 35–86. No simulated zero frames are substituted. The historical shared relaxation remains at each ordinary encounter boundary. It attenuates two sensory traces, motor activity, previous rates, feedback density and eligibility by .0005 and restores a depleted activity resource. It leaves spiking voltage, fatigue, recurrent current, context trace and all learned state intact. **A trial boundary still supplies timing information.** In the joined challenge the second world starts with no boundary operation at all. No controller receives a switch notification.

## Context before the next action

Read [U3 equations](U3_EQUATIONS.md) and [base neural dynamics](UNIFIED_ARCHITECTURE.md) for unchanged terms. U4 replaces only how gates are computed. Lines 93–110 update receptor firing and the existing sensory predictor. Let r denote the twelve receptor firing rates from three neural ticks, r⁻ their previous values, a and b the two temporal traces, and u the last motor event. The prediction is the preceding action's learned sensory matrix applied to r⁻. Its residual is e. With no preceding active choice, prediction is zero and the running error decays. Prediction learning remains .045 e r⁻ᵀ clipped to ±1.

Lines 113–140 assemble a 15-value vector c in this order.

1. Three fractions of ports firing in each category, then three analogous fractions from previous rates above .01.
2. Sum of previous rates divided by 4, L1 change in rates divided by 8, L1 distance between temporal traces divided by 4 and the available resource.
3. Sum of absolute clipped prediction errors divided by 8 and running prediction MSE with .12 innovation rate.
4. Previous clipped reward, recent reward magnitude (max of .9 times previous density and latest absolute clipped reward) and recurrent current dotted with inhibitory fatigue divided by 4.

For each of twelve distributed channels j, P and phase are the original seeded sensory projection, μ is a learned running mean, and h is a transient trace. They start at zero except for the fixed projection and phase.

```
y_j = cos(1.5 P_j c + phase_j)
μ_j ← μ_j + .0004 (y_j − μ_j)         during training only
x_j = tanh(1.55 (y_j − .6 μ_j))
g_j = .86 x_j + .14 h_j
h_j ← .78 h_j + .22 x_j
```

The twelve gates are continuous. There are no context categories or assigned pathways. Their fixed random basis, summary features and update rates are engineering assumptions. Context depends on learned prediction, centering and the network's own actions. The design does not learn its projection basis. A decoder that identifies a task does not establish learned semantic categories.

## Shared motor learning

At lines 141–189, for non-product channels i outside [524,956), multiply by .89+.15gⱼ with j=(7i+floor(i/13)) mod 12. Divide features 12–523 by 1+1.9 times running sensory MSE. The 432 contextual products use .56 g times the first 36 already modulated inputs. Current modulated features also enter both memories. The resulting z drives the shared competing motor outputs. Exponential clocks sample the softmax of the four clipped weighted sums. At lines 214–246 each active motor weight uses local reward-modulated eligibility

```
λ = .94 (1 − reward_density) / (1 + running_MSE)
E_ia ← λ E_ia + z_i (chosen_a − probability_a)
W_ia ← clip(W_ia + .043 reward E_ia, −4, 4)
```

There are 3,606 active contacts out of 3,920, 576 predictor coefficients and 12 adaptive offsets. The global budget rule and one exchange opportunity per 128 decisions are inherited without expansion. The original mask control retains the initial topology throughout. Dense candidate scanning remains. The same 20,332-double brain and 192-double projection use 164,192 bytes, including supporting traces. There are no per-skill states, hidden solutions, external decision algorithms or gradients propagated through the controller.

## Controls and limitations

* u3 and u4 are the main arms. silent retrains U3 with 24 silent frames, noise uses independent random ternary previews, same repeats one seed-specific random preview across every trial in training and testing. u3silent, u3noise and u3same apply these only at retrieval. The matched preview eliminates process-dependent information but does not equalize active past actions. A separate matched-prefix test supplies identical internal state, cue and noise to B, C, D and F.
* fixedmean removes offset learning. fixedmask disables switching contacts. ungated retrains with gates zeroed. cutgate zeroes them only in frozen tests. The direct scale stays .89. cuthistory removes context entries 3–9, cuterror entries 10–11, cutreward entries 12–13, cutrecurrent entry 14 and the gate trace contribution. The latter ablations remove direct paths while other correlated inputs can remain. cutforecast disables predictor output. cutmemory disconnects temporal readout features while the gate can still observe trace distance. cutloop removes recurrent receptor drive and its motor features. zero clears transient state once at probe entry. soft scales frozen logits by .55 to test excessive confidence. It is not deployed.
* iid uses novel samples at the training lengths. Main shifted tests use unfamiliar obstacle layouts and altered horizons. Joined pairs are held combinations with the second segment unannounced. Separate tests restore the usual boundary. Removing the U3 boundary also removes its second preview. The composition test does not imply the network solves a new task from primitives.
* The first three pre-choice vectors are decoded offline at [verify4.py](verify4.py). An IID calibration sample supplies each nearest-centroid reference. The held set is disjoint. Raw prefixes use all observations through the present with earlier one-hot actions and rewards. Gates and rates use only the current activation vector. Ties in this descriptive decoder use the first nearest centroid. Empirical collision is the fraction sharing an exact raw prefix with another family in this test sample. The empirical maximum is the same-sample majority fraction per prefix, an optimistic lookup statistic, never an operating policy or population bound.
