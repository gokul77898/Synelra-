# What drives the motor decisions

The archived two-bank controller remains intact. Its 12 adaptive sensory spiking neurons and four competing escape-rate motors define the 16-cell baseline. The 32-cell extension uses the previous balanced extra sensory inputs, 5/8 contact density, motor initialization standard deviation .08√(12/n) and learning rate .38×12/n for n sensory neurons. The two motor banks use one shared contact mask. There is no new neuron, policy library, rule classifier trained on task labels, replay buffer or reward modification.

## Signal and parameter audit

- [Historical sensing and inferencing](experiments/capacity.c), lines 15–65, and [original Python baseline](syntrum/rule_adaptation.py), lines 55–166. The original predictors of subsequent spikes and reward compete under an exponential loss heuristic. Historical motor and reward predictor updates remain active in all learning conditions. Only the routing predictor is replaced in the persistence variants.
- [Persistence rule](experiments/lockin.c), lines 10–37, and [Python implementation](syntrum/lockin.py), lines 14–36. An engineered temporal coincidence signal compares the current four active input ports with the previous ports. It equals one when the entire receptor pattern is unchanged. This can occur without a collision. No physical movement, wall flag, reward decomposition or action label is read. The predictive pathway uses the same afferent identity that excites the sensory neurons, before recurrent integration. The motor policy uses the resulting spike fractions. The coincidence feature is an explicit design assumption about the relevance of sensory change. It is not learned or a biological discovery.
- [Regulation and firing](experiments/lockin.c), lines 39–80. All four motor rates are computed before the first-spike race. Numeric normalization, a sigmoid and a recurrent likelihood weighting perform the competition. This is a conventional mathematical gate. A separate neuron simulating that computation was not introduced.
- [Learning](experiments/lockin.c), lines 81–108. Eligibility is local to each bank. Weights only change in training. The sensory persistence predictor and scalar reward predictor have different targets.
- [World loop](experiments/lockin.c), lines 109–163. The movement permutation is indexed after a motor command has been emitted. Observations are four adjacent tiles. Grid, position, spawn, pending reward and collision are examiner data. The original 35 energy budget cannot expire within a 24-step trial. The terminal pending reward is discarded.
- [Examiner](experiments/lockin.py), lines 33–61 and 100–178. The stationary, transient, noisy and reversal branches share their A parent. Training resets per-episode sensory and motor activity and trace history. Route, leaky deficit, sensory surprise, motor fatigue and frequency can persist across episodes. Frozen panels allow these activities, with no changes to either set of motor weights, topology, reward predictor, transition predictors or learned statistics. Clinical or behavioral extrapolation beyond the simulated world is unwarranted.
- [Python verification](experiments/lockin_reference.py), lines 9–90. Reference training uses the unmodified Retrieval class and World.step for the baseline. The new subclass uses the original sensation, update machinery and world. During evaluation, the original persistent parameters and all new persistent fields are hashed, excluding transient neural activity and reset-only history. The first development check incorrectly included last_ports, a copy of the prior observation. Both the failed log and completed rerun are retained.

## Learning equations

Let c be the four previous receptor values, a the previous command and y the new coincidence bit. Each bank k uses its existing action-conditional output slot 13. The other original transition outputs are dormant for this variant. It computes

    p_k = sigmoid(b_ka + sum_i V_ka,i,c_i)
    L_k = y p_k + (1−y)(1−p_k)
    h_k = (.9998 r_k + .0001) (.01 + .98 L_k)^.85
    r'_k = h_k / sum_j h_j
    rho_k = (r'_k)^3 / sum_j (r'_j)^3
    d_k = .28 rho_k (y−p_k)

Add d_k to the active predictor coefficients (bounded ±6) and intercept (±4) when learning. Initialization is zero, r=(.98,.02), inherited from the original controller. Neither bank is assigned to A or B. Updated route shares drive the motor current on the same observation. A fresh episode has no preceding observation, so its first command uses the previous route. Reward does not specify the correct bank. The recurrent prior is replaced by .5 in the evidence-history ablation.

The ordinary scalar reward prediction uses current core sensory spikes and prior motor activation. For δ = received reward minus that prediction, maintain

    D ← .85 D − .15 clip(δ,−.4,.4)
    S ← .82 S + .18 sum_k r_k(1−L_k)
    u = clip((D + .42 max(0,S−.20) − .075)/.10, 0, 1)

S uses route shares from before the evidence update. D affects subsequent decisions. S can affect the current command. Both start at zero. In the single-mechanism conditions S is absent. The instant ablation uses the latest terms without averaging, while retaining the recurrent route. In the proposed primary controller the mixed motor potential is multiplied by 1−.80u. A cloned bare test sets this factor to one. The learned motor weights themselves remain untouched by attenuation. The route-only condition never attenuates.

For motor m, let v_m be its integrated potential and f_m the applied gain. The first independent exponential clock at rate exp(f_m v_m) wins. With race probabilities P and selected command a, the ordinary plasticity is

    g_kim = r_k x_i f_m (1[a=m]−P_m) mask_im
    E_kim ← .6 E_kim + g_kim
    W_kim ← clip(W_kim + η δ E_kim,−5,5)

The instantaneous mixed weight is derived, not independently learned. The local calculation treats gating and normalization gains as fixed during an update. No backpropagation through time or counterfactual scores enter the controller.

## Interventions

Each perturbation is applied separately. Only the explicit examiner clamps use u=1 during the first 20 B episodes, then ordinary learning resumes. The other conditions run from initialization with no access to a clock, stage cue or mapping. No reward is changed.

| Condition | Effect |
|---|---|
| weak | Scale motor currents by 1−.8u. |
| threshold | Subtract 3u times each motor's causal fatigue, with fatigue updated to .65 times prior plus the latest spike. |
| explore | Mix normalized rates with uniform rates at mass .85u. The race still chooses the command. Scale the ordinary score by the selected motor's posterior contribution from the policy component. |
| suppress | Subtract 4u from the largest motor log rate before the race. |
| rate | Multiply the learning rate by 1+4u. |
| reset | When u exceeds .5 clear sensory voltage, recurrent current, previous transition, eligibility and motor context and equalize the transient route. Retain all learned weights and regulator history. |
| norm | Multiply each mixed column by 1−u+u/√(1+‖w_m‖²/4). |

Normalization and suppression are local approximations. Inhibition of the instantaneous winner has a piecewise derivative. A diagnostic substitution of one motor bank into both slots leaves the learned sensory predictors and their routing active. The result isolates the transmitting weights, rather than granting the agent access to an oracle. The mapping of an individual motor bank to a learned behavior is emergent and may vary with order or seed.
