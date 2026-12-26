# Research history — December 17–26, 2026

## Status and provenance

This chronology synthesizes the experiment reports available to the project as of December 26, 2026. Values are reported, not independently reconstructed here. Some historical records contain preliminary or exploratory measurements; we keep their scope explicit. Curated historical source and original reports are available in [historical snapshots](../historical/README.md); full original archives and raw evidence are not public.

## 1. Foundation (December 17)

A NumPy prototype implemented spiking neuron dynamics, structural plasticity, persistent memory and an embodied agent. Eleven tests were reported as passing. The early engine demonstrated timed association in a small circuit: 32 ordered spike pairs increased a synaptic weight from 0.1 to 1.0; reversed ordering weakened it to zero. A cue could trigger a spike after 6 ms. Recurrent 1,000-neuron runs reported at least 495 formed connections and three pruned connections over two seconds.

A controller audit distinguished a pure sensory-to-motor spiking path from a hybrid planner/tabular path, which could independently select behavior. The hybrid was not evidence of neural reasoning.

## 2. Delayed learning and early prediction (December 17)

- Phase 3: 30 final seeds with seven conditions and two controls. Combined delayed-response accuracy 45.00% vs 25.40% in the original model and 25% chance. Silencing recurrent feedback yielded 25.06%. Forgetting-reduction target missed.
- Phase 4: a 32-cell sensory prediction subsystem reportedly improved one-step prediction MSE by 0.0445 and three-step MSE by 0.0235 under the latest rule; the improvement vanished when the old rule returned. Simulated outcome feedback gave a modest +3.96 percentage-point delayed-acquisition gain and negligible navigation benefit.
- Connectivity comparison: 50 seeds across seven methods. Fixed connectivity and uniform random alternatives were competitive; adaptive structural rules did not consistently outperform them.

## 3. Structural adaptation and algorithm search (December 17–18)

| Experiment | Reported result | Scientific interpretation |
|---|---|---|
| ASL-V1 | 400 runs; acquisition 45.57%, measured forgetting 11.23 percentage points, retained 40.52% | Some acquisition; failed forgetting target |
| ASL-V2 | 450 runs; measured forgetting fell from 11.91 to 8.27 percentage points; retained 43.19% | Narrow reduction in this comparison; no general proof |
| ASL-V3 | 150 seeds; 550 runs; 1,188 counterfactuals; all-fast vs all-slow activity changed 19.76% of decisions under identical initial weights | Distinct dynamics; not stable continual learning |
| Evolutionary discovery | 4,800 equations; 50-seed final comparisons; evolved rules did not reliably beat random or tuned controls | No validated superiority |
| Constrained evolutionary search | 4,032 equations; 2,400 trials; equal-budget random methods remained competitive | A more complicated search did not guarantee a better rule |

Structural changes occurred, but the independently beneficial contribution of structural plasticity remains unresolved. Later unified experiments did not establish a reliable independent advantage.

## 4. Learning from mistakes and changing rules (December 18–19)

100-seed navigation comparison: repeat unsuccessful action rate 25.11% → 12.10%; collisions 45.88% → 19.99%; mean return improved from −1.719 to +0.379. The learning-disabled and random controls had mean returns of −0.327 and −0.258 respectively. The system used local reward-modulated activity/eligibility updates rather than global backpropagation.

Following unexpected rule reversals, the reported mean return improved from −1.409 to −0.049 and from −1.371 to +0.036 across the first and repeated reversal conditions. Repeated mistakes fell from 21.42% to 7.05% and 25.00% to 6.82%, respectively. Opposing learned pathways emerged.

These experiments demonstrate narrow feedback-dependent learning and adaptation, not general reasoning, autonomous transfer, or proof of novel reinforcement learning.

## 5. Frozen retrieval and protection (December 19–20)

In a later two-rule navigation experiment, 99 of 100 runs had positive returns under both learned rules while learning was frozen. Retention became weaker with a third rule. Restoring earlier motor weights improved a separate diagnostic by +0.412 return (reported interval 0.321–0.503), showing that damage to prior action associations mattered.

A 12-condition motor-memory-protection study across 100 seeds per condition compared local importance methods with EWC and SI. Representative frozen returns: original −0.515, activity-weighted −0.363, independent importance −0.072, EWC −0.214, SI −0.279. EWC yielded a 44.2% measured deterioration reduction. The desired positive return and 50% reduction target were not met.

## 6. Individual benchmarks and wider failure (December 20–21)

Reported individual tests: 94.86% recall after 256 steps and 86.12% with distraction; delayed reward 98.55%; temporal recognition 84.37%. A navigation-specific circuit reuse test reported 85.1% fewer trainable parameters and 4.66× faster acquisition compute versus the preceding expansion controller. These are not Transformer comparisons.

In a distinct eight-task-family frozen evaluation, neither controller satisfied the final retention criteria for any of the eight families. Single-task successes therefore could not be used as proof of wide continual learning.

## 7. Unified architecture (December 21–22)

U1 established a one-network six-task test. U2 identified shared-synapse interference and negative transfer. U3 tested context-dependent influences on existing connections. U4 removed supplementary sensory-preview dependence and detected useful internal context but remained fragile at transitions. U5.1 and U5.2 tested transient-state regulation and delayed credit assignment.

See [unified results](UNIFIED_RESULTS.md) and [U5.2 results](U52_RESULTS.md). The [original standalone U5 report](../historical/SYNTRUM-U5/U5_RESULTS.md) documents 100 paired fresh seeds: in its unannounced-switch comparison, delayed reward improved from 38.3% to 52.2%, but the detector and preservation targets were not met. U5.1 and U5.2 use distinct protocols; do not equate their metrics.

## 8. Causal event identification and decision-making (December 26)

U5.3 achieved 94.54% controlled event identification (94.87% replication), but rewarding-action selection was 53.61% (53.92% replication). U5.4 made the predictor influence the next motor decision; matched full-budget rewarding-action accuracy increased from 69.07% to 92.93% while delayed reward fell from 39.26% to 27.82%. U5.5 reduced reward-time attribution errors; mixed delayed-event selection reached 63.30% (64.53% replication), but mixed delayed reward was only 33.26% (32.50% replication). Behavioral improvement did not survive correction in replication. No network enlargement or backpropagation was introduced in these controllers. See the [December 26 report index](2026-12-26/README.md).

## Current research focus

Before further architecture changes, diagnose whether observable history distinguishes conflicting first-action requirements; separate event storage, event selection and actual motor-update benefit. Then test stale-event competition without hidden task labels or resets. Beyond that: uninterrupted adaptation, positive transfer, retention, efficient matched baselines, and independent causal ablations. The white-room discovery scenario remains a future high-level objective, not a completed demonstration.
