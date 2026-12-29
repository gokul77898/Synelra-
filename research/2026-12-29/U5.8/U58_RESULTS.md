# SYNELRA U5.8 · Reliable causal learning

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Reject U5.8 for advancement. Keep U5.5 as the primary reference.** The candidate retained substantial synaptic learning, yet its reliability estimate was less informative than simple sensory and timing controls. The preregistered screen passed **4 of 18** mandatory tests. The 100-seed primary and 20-seed replication runs did not start.

Protocol (private record) · Equations (private record) · Calibration (private record) · Causal analysis (private record) · Failure analysis (private record) · [Numerical tables](U58_TABLES.md) · Reproduction (private record) · Source (private record) · Checksums (private record)

## What the experiment established

1. **Recognition of unreliable credit was partial.** Among paid training events, U58's mean per-seed AUROC was .669 [.656, .682]. Salience scored .984 and recency .855 when applied to the same winning events. U58's Brier error was .299 and calibration error .290. The score has some discriminating information but cannot be treated as a calibrated probability of causation.
2. **Prevention of misleading updates was not demonstrated.** At the registered cutoff, 958 of 4,180 pooled high-scoring U58 cases had the wrong winner. In 118 of those, the actor step reduced the probability of the rewarding action by over .001 on a matched probe. The analogous count was 124 for U57. The reduction was uncertain, adjusted p = 1. These counts measure risk on a designated probe, not 118 and 124 actual lost rewards.
3. **Correctly ranked updates influenced motor probabilities.** Compared with rolling back the motor write, rewarding probability rose .000957 [.000801, .001125] per seed on average. Across 9,087 such updates there were 24 changed choices, 16 additional wins and four lost wins. Net reward did not clear multiplicity correction (adjusted p = .305). Mixed D reached 35.68% versus 36.00% on U55, a paired change of −.33 percentage points [−4.43, +3.65]. There was no reliable improvement.
4. **Preservation failed the joint requirement.** Only resource allocation cleared its registered skill-preservation test. Navigation, delayed recall, temporal recognition and alternation did not. Temporal recognition fell by 7.88 points [−12.11, −3.45]. A failed non-inferiority test alone does not establish deterioration.
5. **The adaptive rule did not beat a simpler matched alternative.** The fixed-strength arm applied 99.52% of U58's total motor change and scored 38.48% on delayed reward. U58 scored 2.80 points lower [−8.14, +2.47]. The off arm reproduced U55 exactly. Ordinary eligibility reached 47.20% on D, ahead of U58 by 11.52 points (exploratory adjusted p = .0249), but was worse on temporal recognition. There is no general superiority result.

## Six-task frozen evaluation

Each seed trained one persistent network per arm for 65,280 interactions. Values below use the same 16 fresh seeds and held worlds, so the historical U57 percentages from an earlier cohort are not the paired reference.

|Skill|U55|U56|U57|U58|Constant strength|
|---|---:|---:|---:|---:|---:|
|Navigation return|1.274|1.357|1.821|1.083|1.111|
|Delayed recall|58.56%|58.95%|59.77%|56.93%|56.97%|
|Temporal recognition|64.71%|66.28%|62.30%|56.84%|62.04%|
|Delayed reward|36.00%|39.78%|34.31%|35.68%|38.48%|
|Alternation|90.41%|89.92%|90.55%|88.40%|87.13%|
|Resource score|.541|.547|.544|.542|.537|

![Online learning curves](U58_LEARNING.svg)

U58 stored the responsible event in 82.81% of held D trials and ranked it first in 63.87%. Training availability and top accuracy on paid D steps were 88.89% and 64.48%. Among those with a source available, mean conditional accuracy was 72.55%. Frozen evaluation includes paid and unpaid episodes. Training and held D also differ in delay. These values should not be read as direct evidence of forgetting.

The four successful gate tests were total learning activity, activity on correctly ranked steps, paired rewarding-probability change, and preservation of resource score. The estimated ratios of total and correctly ranked motor change to U55 were .715 and .707. The gain failed to demonstrate an actual D advantage relative to U55, fixed strength, salience, shuffled training or learning disabled under the registered tests. See all gate outcomes (private record), exploratory comparisons (private record), per-seed metrics (private record), matched outcomes (private record) and full curves (private record).

## Verification and resources

The original U57 replay matched all 32 training blocks and their held and stable-port intervention arrays. All 1,783 historical manifest entries passed before and after. A separate verifier replayed the 320 fresh checkpoints, matched 1,904,640 held actions, regenerated 50 training blocks including every U58 block, rechecked 128 motor rollback pairs and verified 42 statistical comparisons. These are same-machine computational checks. No external independent replication is implied.

The initial summary column collision and the floating-point assertion restart are detailed in reproduction notes (private record). Eight completed seeds were retained. No gate threshold, controller, seed or reported score formula was changed. The original and corrected locks are included.

Apple M2 with 8 GiB RAM, 68 GiB initially free storage, maximum three workers. The first (private record) and resumed (private record) screen invocations took 80.88 and 74.72 seconds wall time, including partial work. Combined user CPU was 412.99 seconds and system CPU 4.11 seconds. Half-second process-tree samples peaked at 563,808 KiB summed RSS. This can double-count shared pages and miss instantaneous peaks. U58 block-two simulator time averaged 1.105 CPU seconds for training including observer probes and .098 seconds for held evaluation. No energy or speed advantage is claimed.

Next diagnostic (private record)
