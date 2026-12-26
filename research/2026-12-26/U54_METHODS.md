# U5.4 · What the network learns

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Preregistration](U54_PROTOCOL.md) · [Original equations](U53_EQUATIONS.md) · Native implementation *(local artifact not included)* · Trial runner *(local artifact not included)* · Examiner *(local artifact not included)*

## What failed in U5.3

Before changing the learner, audit_history54.py *(local artifact not included)* reads each original compressed archive, verifies its digest, segments the completed logs in the examiner, and compares the actual responsible time with the proposed time. The original delayed recall rule in experiments/diversity.cpp *(local artifact not included)* pays for the **current** choice on the two final response frames. Those frames are uniform. Delayed reward D instead pays on the last frame for the **first** choice. Confusing these two would make the audit meaningless.

In the independent recount *(local artifact not included)*, 70,563 successful recall responses appeared on uniform frames, zero had the winning time correct, and 10,291 assigned credit before the current encounter started. See U5.3 admission *(local artifact not included)* lines 9–19. A spatial firing-contrast threshold rejected the response frame before competition. U5.3 still had the ordinary eligibility term. Zero winning records does not imply zero synaptic change. The same recount gives 18,015/34,186 temporal responses, 28,977/39,167 delayed rewards and 25,863/440,285 alternation rewards with the correct winning time. The CSV stores seed followed by paid, top hit, prior encounter and uniform counts for B, C, D, F in order.

## Information flow and resource limits

The generator *(local artifact not included)* builds a new native library from the unmodified U5.3 source. It uses the same 12 spiking sensory cells and three integration ticks, 980 motor features, four output scores, 3,606 live motor contacts of 3,920, 128 active transition prototypes, 64 positive-response records and four event slots. The same 151 × 4 learned consequence coefficients, intercept and scalar residual estimate occupy the same reserved region. The network still has 25,632 persistent and 4,549 transient doubles, plus 192 fixed random projection doubles, totaling 242,984 bytes. Two previously spare transient scalars hold recent contrast. Four temporary logits are recomputed each decision. No learned state or circuit is added. The simulator uses continuous readout, a learned kernel memory and engineered features alongside spiking cells.

In brain54.cpp *(local artifact not included)* lines 681–750, the simulator calls choose using the four current observations, prior activity, supplied random race clocks and the fixed projection. Only after motor selection and allocation does the world calculate a reward. None of the episode labels, hidden causal indices, correct actions, task family, boundary indicators or elapsed time to the future reward is a controller input. The loop uses world metadata only in the examiner. The action override asserts learning is off. The U5.3 arithmetic in the motor plasticity loop is vectorized for the M2 in fast54.hpp *(local artifact not included)*. Zero-reward steps still update traces, support, utility, importance, context, the sensory model and periodic connectivity. Persistent state is compared on every frozen step and hashed at probe boundaries. Transient voltage, recurrence, firing, history, feedback, gates and event priorities evolve on frozen copies. Frozen probes never modify the training branch.

## Event admission

credit54.hpp *(local artifact not included)* lines 1–19 reserves slot zero for the action just sampled, even when every port is identical. The prior three derive from the four previous entries. Age increases by one, the residual gain ρ is multiplied by .999, and the weakest priority × ρ drops when full. Ties drop the oldest. Other entries keep their temporal order. Information I is X/(X+.15) for summed squared spatial contrast X. Δ is mean absolute sensory firing-rate change. p is the motor sampling distribution and a is the actual motor.

    priority = .06 + .80 I + .13 Δ + .06(1 − p[a])
    learned admission bonus = .65 tanh(s_current)
    ρ at write = 1
    ρ after outcome = ρ (1 − .90 min(1, |R|))

The bonus is present in learned versions, absent from record-only and non-learned versions. The random-admission comparison uses .01 plus a fresh uniform draw. No current action is excluded on sensory grounds. Delayed information must survive competition for three older places. Each entry stores its own motor, probabilities, firing pattern, 36 sensor and temporal features, 12 context gates, priority, age and gain. The running action trace in the actor also encodes previous actions, feedback and their products with activity. A sequence is represented by these ordered events and recurrent action history. There is no explicit task partition. There is no external reset or reference to a known lag. The design favors recent responses through admission, not through a correct-source label.

## Learned credit

For entry j let y be the 4 × 3 indicator of firing in each sensory channel, μ the three column means, z = y − μ and X = sum of squared z. Its rank r is the number of more recent **contrasting** events. The new 151-dimensional vector φ is multiplied throughout by ρ. Positions are zero-based.

| Rows | Values |
|---|---|
| 0–35 | z flattened, outer product with μ |
| 36–83 | .72 z in the 12-row block for rank r |
| 84–107 | .45 z exp(−age/τ), τ = 2 and 32 |
| 108–131 | 24 stored temporal features divided by 1 + 6X |
| 132–147 | .96 times portwise contrast energy in four rows for rank r |
| 148–150 | .45 μ |

The one-hot action u, initialized zero matrix Q, intercept b and running absolute error U give

    h_j = φ_j Q
    V = b + Σ_j (u_j − .25) · h_j
    s_j = max(h_j) − min(h_j)
    m_j = ρ_j exp(min(12, 6 s_j/(1+.8 U)))
    ε = min(.35, .32 U)
    w_j = (1−ε) m_j / Σ_k m_k + ε / count
    confidence = max(w) (1−exp(−s_winner²))

All estimates and weights precede feedback. A tie selects the newest eligible candidate. Multiple candidates influence the motor weights. The top candidate alone supplies a pattern when the existing bank stores a positive event. The outcome model learns only on delivered nonzero R, using the pre-update error for all entries.

    δ = clip(R−V, −2, 2)
    η = .52 / (1 + Σ_j ||φ_j||²)
    Q ← clip(Q + η δ φ_jᵀ (u_j−.25), −2, 2)   for each j in order
    b ← clip(b + .06 δ, −1, 1)
    U ← .96 U + .04 |δ|

Each coefficient receives **η δ φ_j[h] (u_j[k]−.25)**. This is a shared additive prediction rule, without backpropagation. It learns from the sampled choice only. The spread over alternatives is a proxy for sensitivity, not a calibrated probability of causation. Pending outcomes and failed choices with zero reward remain indistinguishable to this update. Historical zero rewards have not been converted to penalties.

## Motor learning and pre-action readout

Writing f for motor features and u for the current one-hot motor, the basic eligibility is

    e ← λ e + f (u−p),    λ = .94 (1−density)/(1+novelty)
    D = Σ_j w_j f_j (u_j−p_j)
    β = .85 (.15 + .85 confidence)
    e_used = (1−β)e + βD
    W ← clip(W + .043 R e_used/(1+300 importance), −4, 4)

The mixture applies to 36 direct features and 432 gated context products. The other 512 use ordinary traces, subject to the temporal change below. There is no replacement of the ongoing e with the mixed value. The original importance rule, mask, support and exchange every 128 decisions remain active. A negative signed payoff can weaken a positively contributing contact. No rule specifies which motor to suppress. The ordinary and delayed controls are defined below.

U5.3 read the learned cause scores only after acting. In prospect54.hpp *(local artifact not included)* U5.4 evaluates the existing Q on current firing **before** the race. The input ψ uses the same z × μ products. In place of the unknown future rank it repeats .18 z and .24 port energies across all four rank blocks, giving each one quarter of the corresponding retrospective coefficient. All other entries are zero. Add clip(4.5 ψQ, −5, 5) to the actor and positive-memory logits. The original exponential race samples the result. U5.4 removes U5.3's absolute-error temperature flattening and global attenuation of the learning rate. Those changes apply to all new controls except record-only. A uniform response has z = 0. Its choice therefore still needs the motor weights, recurrent features and response bank.

In brain54.cpp *(local artifact not included)* lines 213–217, only the existing 144 feature rows 180–323 receive an additional temporal interaction. For temporal feature i=12…23 and spatial feature j=0…11 add 6 exp(−6H) x[12+i] x[j] to x[36+12i+j], where H is the preceding contrast average. For these rows the current interaction already includes history, so set λ=0. This changes eligibility **and** gain together, without adding weights. The nodrive versus uncertain contrast measures this bundle. It cannot identify the individual contribution of each operation. These features encode coincidences across channels without a hardcoded relative-position mapping.

## Autonomous activity regulation

detect54.hpp *(local artifact not included)* measures change in sensory populations. Let P be previous sensory error average, x=current prediction MSE/(.025+P), distance the nearest prototype residual and H the previous contrast average. Use clip to mean restriction to [0,1].

    Δμ = .5 Σ_k |μ_now[k] − μ_previous[k]|
    abrupt = clip(Δμ/.25)
    unexpected = clip((x−.30)/1.60)
    rarity = clip(distance/(.12+P))
    release = clip(Δμ + .65 unexpected + .20 rarity)
    g = clip((.47 abrupt + .53 release)(.086 + .82 max(0,I−H)))
    H_next = .5 H + .5 I

The gate is zero before any previous motor activity. It attenuates the current read of stored temporal information, previous feedback and action history using the inherited reversible U5.3 rule. The underlying recurrent write preserves the direct old contribution. The gate is also the measured alarm when g exceeds .5. This is a hand-specified continuous gain, with learned forecasts and prototypes. It is not a trained Bayesian switch classifier. A quiet-to-contrasting transition can activate it even without a family change. A change between identical observations can pass without notice. No threshold is used to choose a specific task or action.

## Controls and differences

| Arm | Active change |
|---|---|
| u53 | Original combined U5.3 controller, using the vectorized implementation of the same synaptic arithmetic |
| record | U5.3 with current and three earlier records, unchanged original feature/ranking equations |
| ordinary | Ordinary decaying motor trace, with current response offered to the positive bank |
| immediate | Current entry only, β = 1 on the 468 mixed rows |
| delayed | Prior entries with mass ρ(.05+X), falling back to current only if none exist |
| compete | All candidates weighted by residual gain ρ |
| action | Per-motor competition with mass ρ (1.25−p[a])/(1+sum of more recent ρ for this motor) |
| scales | Mass ρ (.55 exp(−age/2)+.45 exp(−age/100)) |
| random | Uniform random winner from the occupied slots |
| learned | ρ exp(min(12, 6s)) competition, learned admission bonus, fixed β=.85 |
| uncertain | Learned competition softened with U, uncertainty mass and confidence-dependent β |
| nodrive | Uncertain plus the changed temporal interaction and its local eligibility |
| u54 | Nodrive plus learned current before the motor race |
| noalarm | U5.4 using the old U5.3 attenuation equation. The name means replacement of the new detector, not zero inhibition |
| admission | Uncertain with random initial priority, no learned admission bonus, keeps current |
| disabled | U5.4 without any persistent updates. Transient activity still evolves |

Only u53 and record retain the prior detector throughout the historical control pair. The other arms share the new regulator except noalarm. All new allocation controls compute the outcome estimates, even when they ignore them in credit allocation. This retains capacity and comparable work, without guaranteeing identical arithmetic costs. The ordinary, delayed and immediate controls are causal restrictions deliberately imposed by the experimenter. Only the autonomous mixed policy tests the joint hypothesis. The new action and scales variants test alternative bases separately. The candidate includes action-specific gradients and two temporal basis functions, without incorporating every alternative weighting rule.

With K=4 candidates, A=4 actions, D=151 predictor inputs, P=468 retrospective feature rows and F=980 motor features, predictor and mixed eligibility work per decision scale as O(KDA + KPA + FA). The prototype and response-bank scans remain bounded by 128 × 10 and 64 × 48. Persistent and transient storage are fixed. Profiles include the complete controller, including the fixed projection, sensory prediction, bank and gating. Bounded weights, gains, normalized prediction error updates and a capped softmax protect numerical stability. They give no guarantee of convergence, accurate causal decomposition, useful calibration or memory retention. These are engineered approximations of local plasticity with population normalization and global reward and error signals.
