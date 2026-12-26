# U5.3 equations and ablations

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


This document specifies the implemented hypothesis. Formulas are engineering choices. Symbols referring to action and time are distinct from the examiner's hidden causal labels. The scope of locality is a recorded event, its motor probabilities, a population statistic and a scalar outcome signal.

## Sensory and reversible memory path

The inherited sensory integrator uses three ticks per input. For each cell, input current is .81 on its matching port value and −.74 otherwise. Voltage before thresholding is clamp(.62 V + input + .48 loop − .28 fatigue, 0, 2). Emit one spike at ≥1, subtract it from voltage and update loop = .66 loop + .34 spike and fatigue = .96 fatigue + .04 spike. Let y denote the 12 indicators of nonzero spike count. Across ports, let μ be the three within-value firing fractions. The 12 deviations z equal y minus the corresponding μ. Define X = z·z and information proxy I = X/(X+.15). A missing port stimulates no matching cells. A legitimate zero port drives its value-zero cell. The model does not have a semantic missingness detector.

As in U5.2 let d be squared distance from the nearest pooled three-frame prototype (with prior feedback), e prior sensory prediction MSE smoothed with gain .12, and r current MSE against the clipped predictor. The sensory predictor is updated using .045 times prediction residual times previous activity for the active motor. Its coefficients are clipped to ±1. Let clip mean clamp to [0,1]. Before each action calculate

    x = r / (.025+e)
    H_next = .8 H + .2 clamp(x−1,0,2)
    c = I clip((x−.65)/1.2)
    Z_next = .7 Z + .3 c
    g0 = clip((d/(1+12e)−.065)/.06) / (1+H)
    g = clip((.55 g0 + .85 clip(.35 Z + .65 c)) I / (1+3 e))

H and Z on the right are the prior values. If no previous motor is active, the g0 score input is zero. A large g is evidence of a mismatch. It need not be a true switch. The action history, previous rate, previous feedback and density are multiplied by 1−g. During the read, multiply a by 1−g(1−y)(.35+.65 Z) and b by 1−g y (.35+.65 Z), coordinatewise. The stored vectors use their pre-inhibition values for the next recurrent write. With P the input pool, f the first twelve gated features, v=X/(X+.12),

    a_next = clamp(.998 a + P f,−1,1)
    b_next = .998(1−v)b + v f
    P_next = .002 + .998(1−v)P

This preserves the direct recurrent contribution. Inhibition can still indirectly alter future state by changing gates and actions. Only the originals and the u52memory control use older rules. The supplementary no-inhibition experiment takes g to zero during the read with the other learned fields fixed.

## Competing event traces

Events are written when I>.01. A new entry displaces the oldest of four, independent of motor identity. Each records the current first 36 motor features, 12 gate values, motor one-hot u, probabilities p, binary firing pattern, elapsed decisions a, initial I and a residual gain ρ. Initialize ρ to 1 at entry, multiply existing values by .999 at each step, and after nonzero experienced feedback R multiply by 1−.90 min(1,|R|). No clearing on physical boundaries. Short gaps and large payments therefore have different effects. A fourth later contrast can expel the true event. Nothing labels the retained candidates as correct.

For each of up to four retained events in most-recent-first order j form 151 features φ. All are multiplied by ρ.

| Indices | Construction before multiplying by ρ |
|---|---|
| 0–35 | Outer product of z and μ |
| 36–83 | .72 z in the j-th 12-value block, other blocks zero |
| 84–131 | .52 z exp(−age/τ) in four blocks with τ = 1, 4, 16, 64 |
| 132–147 | .96 times each port's sum of squared deviations in the j-th four-value block |
| 148–150 | .7 μ |

The predict and effects arms omit indices 36–147. This contrast with timing changes relative position and age together. A separate frozen test removes them independently. Ordinal coding is an explicit architectural assumption. There is no rule giving one position a preferred coefficient at initialization.

## Learned outcome and alternative-action estimates

The matrix B of size 151 × 4, b₀, absolute error estimate U and event gains start at zero. The initial motor matrix is the seed-specific U5.1 random masked initialization (normal standard deviation .02). For each event,

    v_j = φ_j B
    V = b₀ + Σⱼ (v_j · u_j − mean(v_j))
    δ = clamp(R − V,−2,2)
    η = .52 / (1 + Σⱼ ||φ_j||²)
    B ← clamp(B + η δ φ_jᵀ (u_j − .25),−2,2)   for each event in order
    b₀ ← clamp(b₀ + .06 δ,−1,1)
    U ← .96 U + .04 |δ|

The event updates share the same pre-update error and have coordinatewise clipping after each event. The last three updates to B, b₀ and U occur only on nonzero delivered feedback during training. Zeros continue to update neural activity, eligibility and sensory prediction. This is important for historical tasks where zero also means a failed choice. V predicts the signed outcome conditional on feedback. No output of B is used as a motor command or value lookup. It is a linear, distributed local delta rule without differentiation through time. The absolute error is a global uncertainty proxy, not a posterior variance.

In the prediction arms use s_j=|v_j·u_j−mean(v_j)|. In the action-contrast arms use s_j=max(v_j)−min(v_j). The latter approximates the largest difference between two choices with other recorded contributions held fixed. It assumes additivity, observed action coverage and appropriate features. It can be wrong for interacting causes or when the causal effect on later actions matters. It never reads outcomes of unperformed actions. Competition and confidence are

    w_j = softmax_j(min(12, 5 s_j))
    j* = argmax w_j
    confidence = w_j* (1−exp(−s_j*²))

Exact score ties in the learned model favor the most recent candidate. The winning event is reported even if confidence is low. There is no trained abstention head. With no eligible event the current motor event is used and the retrospective blend is zero. The top probability surrogate is tested against actual event matches and negatives. It is not a guaranteed calibrated probability.

## Motor plasticity and exploration

The same 980-feature motor actor remains the only trainable action readout. The inherited 64-entry reactivation bank can add currents based on positively reinforced neural experiences. Scores are multiplied by 1/(1+.65 U) in exploration-enabled arms, bounded to ±20, exponentiated, and sampled by the existing motor race. This flattens choices following large errors. It estimates no information gain and cannot distinguish all forms of noise. A uniform random motor comparator is evaluated independently with the legacy simulator.

For feature i and motor k, maintain the ordinary local eligibility

    drive = f_i (u_k−p_k)
    E_next = .94 (1−density)/(1+novelty) E + drive
    D = Σⱼ w_j f_ji (u_jk−p_jk)
    E_use = .15 E_next + .85 D
    W_next = clamp(W + .043 m R E_use / (1+300 importance),−4,4)
    importance_next = .9999 importance + .0001 min(1, |drive W|)

Use the mixture for the 36 primary and 432 context-product features only. Context products are reconstructed as .56 times stored features times stored gates. Other contacts use E_next. m=.35+.65 confidence for confidence-enabled arms and 1 otherwise. The ongoing eligibility always remains E_next. Positive R can store the winning event in the unchanged reservoir. Masked weights never transmit. Activity-dependent support and utility compete for replacement every 128 choices. New contacts start at zero. The fixed control blocks exchange. Historical U5.1 and U5.2 use their own original eligibility rules. There is no external policy or backpropagation.

## Component comparisons

| Arm | Intervention | Falsifiable comparison |
|---|---|---|
| trace | Ordinary eligibility only for weights. Retains the common reservoir and uses a geometric proxy for its event. | If temporal proximity suffices, longer-lived evidence adds little. |
| uniform, random, salience | Equal weights, one sampled event, or maximum initial contrast with random ties among eligible candidates. Retain the newest even when older gains fall below .15. | Learned attribution must exceed these controls at matched exposure. |
| recent, compete | Latest only or competition proportional to Iρ. | Competition based on activity and age should fail on equally salient distractors if learned evidence matters. |
| predict, timing | Factual deviation, excluding or including rank and temporal terms. | Learned timing should help predictable order relations. |
| effects | Range over alternatives, without timing. | Comparison with predict tests the contrast statistic in isolation. |
| explore, confidence | Full feature set and action contrasts with only temperature or only learning-rate modulation. | Compare individually to combined and inspect exploration/training tradeoffs. |
| u53 | Full feature set, contrast, temperature and modulation. | Jointly meet all preregistered criteria. |
| disabled, shuffle, scramble | No persistent updates, or 64-place random delayed feedback with initial zeros, or shuffled learned motor weights. | Abolishing feedback integrity or motor knowledge should impair motor performance. |
| fixed, u52memory | Block exchange or use the prior temporal equation. | Isolate structural and regulation effects under the new credit mechanism. |

A limitation of the registered explore-versus-timing and confidence-versus-timing contrasts is that these comparisons also switch from factual to alternative-action scores. Full versus confidence isolates exploration. Full versus explore isolates confidence. The reported event label of the trace arm is a recency proxy. No discrete causal detector exists in ordinary accumulating eligibility. Legacy controllers do not emit a learned confidence. Their logged default zero is not a calibrated estimate.

## Complexity, stability and biological scope

For K≤4 events, D=151 features and A=4 actions, the outcome estimate and local updates take O(KDA) operations and O(DA) learned state. Event retention and feature construction take O(KD) scratch. Temporal attenuation takes O(12) beyond prototype scanning. The retroactive drive takes O(K × 468 × A). The common actor scans 3,920 potential contacts. Reservoir and prototype processing are bounded by 64 × 48 and 128 × 10 for new arms. This is not sparse event-driven execution. State size is fixed. Gains decay, sampled probabilities have bounded scores, matrices are clipped and the outcome update is normalized. Bounded parameters do not guarantee convergence or calibrated confidence under a changing policy.

Eligibility timescales, error broadcasts and competition are biological analogies. Shared normalization, global max/min and softmax, exact event rank, deterministic reservoir subsampling, structured feature cross-products and the compact working buffer are engineering assumptions. Global information consists of the delivered scalar reward, sensory population averages, aggregate prediction residuals, motor competition and their normalizers. No proposition here establishes a biological implementation.
