# Temporal experiments • equations and audit

## Inputs, dynamics and readout

See temporal/cells.cpp lines 8–122. The examiner in experiments/diversity.cpp supplies four ternary observations, a 12-channel one-hot code and exponential race clocks. Only the examiner reads labels, layout or time horizons. Earlier cognitive assumptions include chosen observation alphabet, episode boundaries, positioned receptors and four commands. The single-cue test asks for one final choice. The eight-world simulator elicits a decision at every step.

For neuron i, v ← clip(.58v + 1.05 on + J,0,2). Spike s = 1[v ≥ 1+θ] resets v to zero. In the winning blank-delay variant J and θ are zero, so the deterministic spike is equivalent to the active receptor bit. Memory resides in trace dynamics. This compact model is much simpler than the replicated AdEx simulation. Ternary port coding and contrast are engineered. No trained sensory representation or novelty is claimed.

Alternative arms vary one operation where feasible. Adaptive threshold θ′ = .985θ + .26s. Compartment J = .38m with dendritic output m s. Persistent J = 1.01s_prev. Recurrent inhibition J = .78s_prev − .055 sum(s_prev). Homeostasis adds θ′ = clip(θ+.025(s−.28),±.32). Reservoir adds R s_prev to that E/I current. Hebbian and timing arms also adapt R by clip(.999R+.002L,±.25) during training, using Lij = s_i(s_prev,j−.3) or s_i t_j−t_i s_j with t′=.8t+s. These are discrete correlations, not a complete biophysical synapse. Other arms use max traces m′=max(s,ρm), ρ=.998 or .72, a mixture with f′=.7f+.3s, or saturating facilitation m′=.99m + .6s(1−.99m). Comparison includes a failed difference accumulator m′=clip(.998m+s−s_prev,±1). Its two opposing edges nearly cancel. The no-history and eligibility-only pulse variants coincide because only one action receives credit. Product terms vanish for the uniform read cue in the centered pair model. See tables for these redundant controls.

## T1, primacy and recency

For each category subtract its mean across ports to obtain x. Let g=||x||²/(.12+||x||²), depletion resource d initially 1, traces a,b initially zero. Before updating, send features φ=[x,a,b,a⊗y,b⊗y] with y=.62(s−1/3). Then

    a′ = clip(.998a + d x, ±1)
    b′ = .998(1−g)b + g x
    d′ = .998d(1−g) + .002

A common-mode pattern has zero contrast. Repeated blanks therefore only decay memory, while a high-contrast event consumes input strength and refreshes b. After 256 blanks .998^256 ≈ .599 of the first cue remains absent later interference. The product uses uncentered port identity relative to a fixed 1/3 baseline, so different uniform reads can still select different learned responses. The earlier pair model subtracted port means from both factors and lost this distinction. One-trace, no-product and erasure controls test these predictions. Depletion is a shared resource analogy. The construction intentionally favors early and recent contrasts, and is unlikely to encode arbitrary sequence length. Population normalization and dense products are substantial priors.

Motor logits are clipped to ±24. Independent unit-exponential clocks divided by exp(logit) produce the first firing, with probability p=softmax(logit). For feature i, motor j and selected action A, eligibility e′=λe+φ_i(1[A=j]−p_j), W′=clip(W+ηr e′,±5). Bias eligibility uses .15. T1 λ=.94, η=.055, pulse λ=0 and η=.16. Raw experienced reward is used directly. A zero reward gives no direct update. Competing outputs receive signed changes, and navigation includes negative reward. This is a local motor score with broadcast reward. The implementation never propagates gradients into spike dynamics. No change to historical reward definitions. Finite features, λ<1 and clipping bound the update. These safeguards do not guarantee convergence. Saturated logits deviate from the true score gradient.

## T2, feedback and credit

See temporal/credit.cpp lines 97–149. Append previous one-hot motor u, u⊗[a,b], and both scaled by the previous clipped outcome. Starting from zero, density z′=max(.90z,min(1,|r|)), λ=.94(1−z) before observing that reward. Thus recent feedback shortens traces on subsequent decisions. The joint controller uses 524 features. Cutting u also cuts its products. Cut 6 erases only outcome products. Full credit across many rewarded actions can reinforce earlier irrelevant actions. Zero credit discards unpaid actions. Shortening only after experienced feedback assumes its recent density persists. The failed reset variant clears all eligibility immediately after any nonzero payment. The feedback shuffle is a one-episode lag, not a label permutation.

## P1 and P2, sensory predictions

See experiments/reuse.c lines 11–79 and temporal/reliability.cpp lines 8–58. Historical y is the indicator that all four port values stayed equal to their previous values. The previous command's port hypotheses get leaky Bayesian likelihood updates using p_j = sigmoid(logit[old_j]). The three logits learn with rate .06 times the posterior-weighted residual y−p_j for that category, clipped to ±6. The logits control both routing and the gain of shared weights. P1 scales the committed logit displacement by h=H(old)H(now), H the number of unequal unordered port pairs divided by five. The motor race on that step still uses the historical candidate before attenuation. Only subsequent steps use the scaled coefficients. This is a specific prior about port-assignment information.

P2 tracks exponential averages with rate .02 of y, category fractions f and yh, and c_j ← .98c_j+.02(f_j−mean_fj)(y−mean_y) using previous means. Product gain is h min(1,mean_yh/.08) min(1,Σ|c_j|/.04). Initial moments are zero, carried through training, immutable at test. This bounded gate can mistake correlated nuisance for useful evidence or suppress adaptation after recoding. Prespecified comparisons include each factor alone and h/4. The sensors, scoring assumption and prior thresholds constrain generality. Added work is constant for four ports, eight additional doubles.

## S1 through S4

S1 uses an empirical diagonal policy Fisher estimated by squared action scores, averaged over 127 episodes. At each window end set anchor to current weights and F ← .9F + mean(score²). Each training step pulls post-update weights toward the anchor by .055F times displacement with clipping. Window boundaries are independent of task boundaries. An alternative keeps a uniform 128-entry reservoir of previous active feature vectors and their motor distributions. One past entry per step supplies a local .025(p_old−p_now)φ update. Replay can preserve bad responses. Neither variant is given task boundaries. See temporal/sequence.cpp lines 5–70.

S2 constructs matched compatibility exclusively in temporal/ambiguity.py. For identical cues an incompatible pair gives disjoint sets of successful first moves. Their summed success probabilities cannot exceed 1. Averaging with compatible cases yields the upper bound in the report.

S3 and S4 pool final receptor spikes across ports by category and retain h=(1,2max(s_0)−1,2max(s_1)−1,2max(s_2)−1)/2 across one episode boundary. Only the constant component starts nonzero. Effective readout W=Σh_k W_k. Each factor receives h_k times the ordinary T1 update, bounded at ±5. The constant control uses four .5 coefficients. Clearing leaves only .5 on the first coefficient, also changing effective scale. The equal-sized constant-trained control tests the benefit without this lesion confound. Terminal observations in D and H have distinct category signatures. Prior history is useful if that signature predicts the next episode. This is a supplied form of context dependence and does not learn transition probabilities.

## Complexity and biological limits

For n receptors, m motors, d features, the actor costs O(md) work and credit memory per decision and O(md) weights. T1 d=3n+2n², T2 adds 2m(1+2n). Reservoir arms add O(n²) state and work. Replay adds O(128(d+m)) storage and another readout. S3 uses four weight factors, linear in md. Fixed n=12, m=4 throughout new tests. Decay, firing, synaptic efficacy and motor feedback are biological abstractions. Dense dendritic products, common normalization, exact competition, episode resets and eligibility access are engineered operations. Only the historical fixed-topology AdEx comparison uses spike-indexed contact processing. No claim of energy or biological superiority follows.
