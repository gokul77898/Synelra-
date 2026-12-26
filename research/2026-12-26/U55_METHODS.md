# U5.5 · Causal event competition

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Registration](U55_PROTOCOL.md) · [U5.4 equations](U54_METHODS.md) · Generator *(local artifact not included)* · Generated native code *(local artifact not included)* · Observer *(local artifact not included)* · Schedules *(local artifact not included)* · Statistics *(local artifact not included)*

## Diagnosis before implementation

The [original evidence](U54_RESULTS.md) contains 1,178 files in its checksum manifest. All passed the read-only check *(local artifact not included)*. The reproduction script *(local artifact not included)* loaded the original full-exposure primary checkpoints, verified each digest, reproduced the complete held log in the original library and independently stepped the examiner through row lengths, first actions and payoff frames.

Of 9,600 delayed-reward trials, 7,983 retained the true action, 85 selected it and 6,993 selected the payment-time motor. A frozen intervention set predictor rows 108–131 to zero. The actions and rewards were identical at every step. The source remained present on 7,989 trials, won 5,184 times and lost to the current motor 1,620 times. Its average credit mass went from 3.74% to 35.49%. This first test changes both admission priority and competition. The per-trial record *(local artifact not included)* preserves both conditions. The intervention takes place after training with frozen motor parameters and cannot establish better learning.

Rows 108–131 project neural traces from before each candidate action. On a uniform frame their gain is maximal. Repeated actions while waiting for reward can therefore inherit the representation of a much earlier sensory event. The linear predictor assigns effects to the action taken alongside this representation. A large predicted action range can then reward the wrong motor. Removing temporal information indiscriminately would also remove useful information on delayed recall. We tested a bounded modulation of these existing inputs.

## One shared model

U5.5 uses the [historical spiking computation, temporal states and motor readout](U54_METHODS.md). There are 12 sensory spiking cells with three integration ticks, 980 motor features, four motor scores, 3,606 live of 3,920 motor contacts, a 151 × 4 outcome predictor, 128 transition prototypes and 64 positive-response slots. The fixed random context projection has 192 coefficients. Network storage remains 25,632 persistent plus 4,549 transient doubles plus the projection, or 242,984 bytes. The four-event buffer has the same capacity. Four existing spare scalars store one local gain per event. Read-only diagnostic scratch and the examiner's shuffle buffer never enter a feature or an action score. Computational costs include instrumentation.

The controller has a continuous motor readout, a kernel response memory and engineered interaction features. Credit updates use local activity and a global scalar payoff or prediction residual. No layered error propagation, external planner, source metadata, hidden task label or episode reset is used. The inherited generator computes passive frames but prepare discards them. Motor sampling is an exponential race with exogenous independent clocks. Only after the race does the world compute an outcome. An intentional intervention override is restricted to frozen evaluation. Inspect the native functions sense, observe, choose, decide, save54, assign54, receive, teach and run55. The baseline kernel and all inherited source files are unchanged.

## Equations

Let y be a 4 × 3 binary matrix of positive firing counts by input port and sensory channel, μ its channel means, z = y − μ and X = sum of z squared. The temporal vectors a and b are the 12 slow and 12 recent trace features actually available at the event, after the inherited read modulation. The action sampled at that time is one-hot u with motor probabilities p. The candidate's residual availability ρ starts at one, decays by .999 per subsequent step, and is multiplied following each outcome by 1 − .90 min(1, |R|). The current action is always admitted. Older actions compete for the three remaining places by availability times the U5.4 write priority

    v = .06 + .8 X/(X+.15) + .13 mean|firing − previous firing|
        + .06(1 − p[chosen]) + .65 tanh(s_at_write).

Lowest priority loses, with oldest discarded on ties. This is an existing admission bias. The selected action time is determined separately by the learned competition. It can still be biased by the available set and attenuation.

### Temporal modulation

At recording time compute a bounded change in the population firing distribution. The startup previous vector is zero. It evolves continuously across encounters.

    d_j = .5 Σ_c |μ_jc − μ_(j−1)c|
    g_j = .04 + .96 d_j³
    φ_j[108:132] = ρ_j g_j [a_j, b_j] / (1 + 6 X_j)

The index interval excludes 132. Each record carries its own gain when moves or evictions occur. Activity in a repeating population has a .04 floor. This is an engineered inductive bias favoring changes in population composition on the temporal inputs. It neither selects a winner directly nor learns the cubic exponent. It can hurt on a truly causal repeated motor over identical observations. A change of illuminated port alone may leave the population mean invariant. The remaining features follow U5.4, including centered firing times channel means, contrast-rank blocks, age kernels with time constants 2 and 32, port energies by rank and mean firing. They are all multiplied by ρ. The [specific row definitions](U54_METHODS.md#learned-credit) use the same 151 inputs. Full synaptic weights are learned from the stream.

### Learned competition, feedback and action

For each occupied event use the same matrix Q, intercept b₀ and running absolute prediction error U. All start at zero. There are K ≤ 4 events. The U5.5 prediction and allocation are computed before observing the current payoff.

    h_j = φ_j Q
    V = b₀ + Σ_j (u_j − .25) · h_j
    s_j = max(h_j) − min(h_j)
    r_j = ρ_j exp(min(12, 6 s_j/(1+.8 U)))
    ε = min(.35, .32 U)
    w_j = (1−ε) r_j / Σ_k r_k + ε/K
    c = max(w) (1 − exp(−s_winner²))

The range estimates action sensitivity under an additive model. It can be wrong when action and context are correlated. The top event is the first maximum in newest-first order. In the absence of evidence, recency and ties can therefore dominate. Credit is distributed across all candidates and the stored response bank uses the winner for eligible positive writes.

The new weak-zero update fits every observed scalar, with zero meaning just the observed value. It does not provide a label for a pending or unsuccessful response.

    L = 1 if R ≠ 0, otherwise .04
    δ = clip(R − V, −2, 2)
    η = .52 L / (1 + Σ_j ||φ_j||²)
    Q ← clip(Q + η δ φ_jᵀ (u_j − .25), −2, 2) for each j in slot order
    b₀ ← clip(b₀ + .06 L δ, −1, 1)
    U ← U + .04 L (|δ| − U)

All terms share a single pre-update residual. The small rate limits dilution by unpaid steps but it cannot distinguish a pending outcome from a failure. The actor still uses the original R, never a manufactured penalty. For motor feature f, write λ = .94(1−feedback density)/(1+novelty), except that temporal interaction rows 180–323 have zero decay multiplier. With retained neural activation f_j and importance I,

    e ← λ e + f (u − p)
    m = Σ_j w_j f_j (u_j − p_j)
    β = .85 (.15 + .85 c)
    e_used = (1 − β)e + βm
    W ← clip(W + .043 R e_used/(1+300 I), −4, 4).

The blend applies to the 36 direct and 432 gated rows. Remaining rows use the ordinary trace. Only active contacts transmit and update. The inherited activity-based replacement procedure runs every 128 steps at fixed budget. No new connections beyond that budget are introduced. The readout before the next motor race adds clip(4.5 ψQ, −5, 5) to the actor and positive-memory logits. The rank-averaged ψ uses centered firing, sensory interaction and port-energy rows. It excludes the modulated temporal rows. Thus the new rule can affect future actions through changes to Q, actor weights, support and the response bank. It cannot change the choice already made.

### Comparators and resource accounting

* U5.4 uses g = 1 and L = 0 for zero feedback. U5.5 without temporal modulation (`nobind`) uses g = 1. Without weak-zero fitting (`nozero`) it sets L = 0 at zero. These two and U5.4 form the other three cells of the factorial comparison.
* Partial centering (`center`) replaces .25 with .125 + .5p_j in prediction and Q learning only. It is a separate variant.
* The heuristic keeps U5.4 pre-action current and uses r_j = ρ_j exp(−age_j/4)(.05+X_j), with the uncertainty mixture. Its earlier or more salient events can win without learned sensitivity. The historical ordinary, immediate, delayed and uniform random-credit variants are exact U5.4 comparators. See [control definitions](U54_METHODS.md#controls-and-differences). They also differ in readout, so these between-arm effects cannot isolate ranking. Ordinary timing is the bank-event proxy. A current-only policy gets perfect recall timing by construction.
* The shuffled and silent conditions use U5.5 with disrupted training feedback. In the first, uniformly exchange the real scalar with one of 32 initially empty examiner registers each step, resetting the external queue only at each training call. In the second deliver zero. Evaluation uses normal environmental feedback and frozen learned parameters in all conditions. Silent training retains sensory learning and transient dynamics.
* The developmental label `nocenter` is the final registered U5.5. The permanent interface uses index 19, while the exploratory centered variant retains index 16. The native enum is generated to preserve pilot numbering. The signed tasks use distinct new networks per world. The six-task result uses one persistent network per seed and condition.
* With K candidates, D predictor rows, A motors, F motor features and J retrospectively mixed features, competition and local update work is O(KDA + KJA + FA). The new gain costs O(3 + 24) operations per event, and writing zero-feedback Q updates increases compute. Prototype and memory scans remain bounded. Cost comparisons include different logging loads. No hardware acceleration, biological fidelity or energy-efficiency inference follows from these operations.

## Scope

A frozen score can reveal both earlier learning and transient evidence from current feedback. It does not prove permanent retention under all task orders. The gain's effect on the competition is testable through fixed-record rescoring, the learned rule through fresh paired training. A large improvement in an event label is insufficient evidence of a better policy.
