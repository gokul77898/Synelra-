# SYNELRA U11.6 · Causal repair of memory retrieval and retention

**Decision — stop after the 16-seed diagnostic.** The same network sometimes retained A, B, C and D and learned D faster from related experience. It could not do this reliably across learning orders. Four seeds passed all six primary orders, exactly the same four as the unchanged three-miss controller. Keep U11.2 and three-miss as references. The rejected U11.5 credit rule stayed off.

## What changed

In a historical case, the network scored zero on B even though its learned motor pathway still scored 84/96 when selected directly. Three consecutive misses could keep pushing the context estimate away from a potentially useful pathway. U11.6 permits that downward adjustment only when the previous pathway has the highest learned value on the relevant context coordinate. It uses the existing centers and observations, leaves motor learning intact and adds no persistent state. Equations and controls (private evidence) · Exact code change (private evidence) · Historical interventions (private evidence)

All 22 historical development checks passed. On 39 low B retests from U11.5, accuracy rose from 56.65% to 81.81%, with nine crossing the threshold. On 52 low retests from the separate U11.4 cohort it rose from 74.14% to 82.51%, with seven crossing. All 153 and 140 previously successful B retests still passed. These subsets were selected on the original outcome. The fresh cohort tests whether the change improves reliability. Development decision (private evidence) · Intervention counts (private evidence)

## Fresh, locked diagnostic

The 16 seeds each provided all six primary histories. At every stage the examiner measured each learned skill on frozen copies of the same state. Learning stayed on for training and continuous switching. Each history has 1,200 training encounters per skill. The following final scores average the six orders within seed. Intervals are pointwise 95% bootstrap intervals.

| Skill | U11.6 final | Three-miss final | U11.2 final |
|---|---:|---:|---:|
| A | 90.46% [89.04, 91.96] | 90.46% | 90.54% |
| B | 89.33% [88.16, 90.49] | 87.98% | 89.32% |
| C | 89.25% [86.88, 91.31] | 89.25% | 89.53% |
| D | 89.94% [86.96, 91.82] | 89.94% | 89.49% |

| Primary order | Lowest skill mean at any stage | Largest mean loss in points | Strict passes (target ≥14/16) |
|---|---:|---:|---:|
| ABCD | 87.24% | 3.32 | 8 |
| ACBD | 89.26% | 3.06 | 12 |
| BACD | 87.24% | 4.69 | 9 |
| BCAD | 86.07% | 3.45 | 10 |
| CABD | 86.85% | **5.92** | 13 |
| CBAD | 87.63% | 2.86 | 10 |

All four skills finished at or above 85% in 77/96 histories. Only 62/96 met every acquisition, retest and forgetting threshold. In all 62 the same network also earned more first-time D reward than both matched control starts. The four seeds passing all six orders were 2076464810, 2063675152, 2039364945 and 2053196080. Shared prefixes make these histories dependent. Across all 24 orders, 93/384 passed the common criterion, versus 92 for three-miss, 74 for U11.2 and 98 for the fixed version of U11.6. The common criterion omits the extra pre-D check. [Per-stage, per-order and per-seed results](U116_TABLES.md) · Failed criteria (private evidence)

![Retention across orders](U116_RETENTION.svg)

## Does A/B/C help learn D?

**Yes, for this family of related tasks.** At equal first-time D exposure the network earned 1,071.72/1,200 after A/B/C, 978.94 from scratch and 974.31 after an equally long unrelated prior. The paired differences were +92.78 [79.68, 105.63] and +97.41 [77.61, 116.04] rewards. All 16 seeds improved against each control, with Holm-adjusted p = .00131 for each. Mean actions through two successive qualifying blocks were 918.75, 2,250 and 1,968.75 respectively, with no censored failures. Three-miss achieved the same transfer. The new selection rule preserved this advantage.

On a rotated D mapping after ABC, reward averaged 1,081.56 versus 958.00 fresh and 967.56 unrelated. Held accuracy was 90.56%, 86.85% and 88.28%. When D came earlier, the additional repeated D block earned 1,081.66 on average. This measures reacquisition on repeated stimuli and is excluded from first-time transfer.

![Matched exposure on D](U116_TRANSFER.svg)

## Live use, mixed learning and connectivity

With a two-action transport delay, accuracy was 68.04% [66.66, 69.40] and harmful switches were 5.18%. Three-miss scored 67.94% and 5.09%, its fixed variant 68.31% and 5.00%. Relative to three-miss, accuracy changed by +0.103 points [−0.111, +0.415] and harm reduction was −0.089 [−0.195, +0.028]. Both adjusted p values were 1. Immediate, four-action and variable-delay accuracy was 80.39%, 65.19% and 66.64%.

![Live switching by delay](U116_SWITCHING.svg)

The six-task macro score from scratch and after ABCD was 43.42% and 40.45%. Three-miss reached 43.52% and 40.38%, and Fast reached 45.72% and 43.34%. U11.6 made an average 135.59 contact exchanges, changing 270.71 mask bits. Fixed made zero and achieved 68.20% delayed accuracy with 5.07% harmful switches. The registered comparisons did not establish an independent benefit of rewiring.

**Ten of eighteen required contrasts passed** within the 43-test Holm family. Both transfer comparisons and eight isolated or final noninferiority checks passed. Four live and four mixed comparisons failed. The independent seed and forgetting requirements also failed. No 100-seed study or 20-seed replication was launched. Registration (private evidence) · Locked inputs (private evidence) · Paired tests (private evidence) · Verdict (private evidence) · Failure analysis (private evidence)

## Execution and verification

The fresh M2 execution took 416.45 s wall time, 2,149.34 s user and 13.63 s system CPU time. The maximum reported resident set was 119.9 MiB for a process. Aggregate concurrent peak memory was not measured. The recorded 69,242,304 simulator actions include checks, additional exposures and Fast. Timing (private evidence) · Counts (private evidence)

The independent audit verified 8,032 state hashes, 1,920 histories, 6,772,680 live actions and all 43 fresh comparisons. An integral-decimal input error in the original scorer required a parsing wrapper after simulation. The audit checked rewards from raw actions. No fresh seed was retrained or replaced. The clean rebuild reproduced 1,528 arrays and eight ledgers on a historical seed. Audit (private evidence) · Build (private evidence) · Clean scoring (private evidence) · Historical integrity (private evidence)

Reproduce locally (private evidence) · Private source (private evidence) · Checkpoints (private evidence) · Study checksums (private evidence) · Raw checksums (private evidence)
