# SYNTRUM U4 • 22 December 2026

**U4 uses active history to form context without a supplementary preview. It improved navigation and delayed recall, but it increased measured motor interference and failed the six-skill retention target. Keep U3 as the primary reference.** The strongest restriction is that U4 still depends on ordinary trial boundaries. Delayed-reward accuracy fell from 98.0% to 40.9% when a second task started without a break.

[Protocol](U4_PROTOCOL.md) · [Implementation and equations](U4_ARCHITECTURE.md) · [All tables](U4_TABLES.md) · [Interference](U4_INTERFERENCE.md) · [Transfer](U4_TRANSFER.md) · [Reproduction](U4_REPRODUCE.md) · [Next experiment](U4_NEXT.md)

## Frozen performance

100 paired seeds 314000–314099, no exclusions. Each primary mixed stream contained 11,040 encounters and 65,280 active decisions in six worlds. Same active inputs where exogenous, motor clocks, learning opportunities and reward definitions. U3 additionally saw 264,960 passive frames. Each independent network saw only its own task's portion of the budget. All final scores use unfamiliar held environments. All learned gate offsets, predictors, contact masks and weights were frozen during probes. Gate activity and other transients continued.

| Task | U3 mixed | U4 independent | U4 mixed, 95% CI | U4 retention |
|---|---:|---:|---:|---:|
| A Navigation return | 1.377 | 3.706 | 1.675 [1.562, 1.787] | 45.2% |
| B Delayed recall | .833 | .906 | .881 [.870, .891] | 96.1% |
| C Temporal relations | .672 | .957 | .649 [.633, .665] | 56.3% |
| D Delayed reward | .977 | .986 | .979 [.976, .982] | 99.1% |
| F Alternation | .896 | .954 | .906 [.897, .914] | 93.2% |
| G Allocation per resource unit | .525 | .542 | .529 [.521, .536] | 79.1% |

Mixed navigation improved .298 return over U3 [.190, .410], paired d_z=.526. Recall gained 4.75 points [3.50, 6.00], d_z=.741. Both Holm p=.00259. C was 2.28 points lower [−4.18, −.48], adjusted p=1. The pointwise interval excludes zero, but this comparison does not survive the registered correction. B, D, F and G met the two-point preservation criterion against U3. B, D and F alone cleared their own 90% margins. No individual run met all six point targets.

Retention is the ratio of group means after subtracting measured random performance, except raw navigation. All denominators passed the minimum test, but G's .065 independent advantage still makes its ratio sensitive to small changes. U3 had 41.9% A and 59.8% C retention. U4's improved absolute navigation reflects stronger independent learning too. Neither A nor C achieved a reliable improvement in the registered retention margin against U3.

![Frozen trajectories after each skill](U4_TRAJECTORIES.svg)

## Evidence for context and its limits

On archived U3 checkpoints, removing previews impaired behavior before U4 implementation. In the final sample, removing them at retrieval alone lowered D from .977 to .619. Replacing the preview with noise yielded .464 and a common fixed history yielded .460. Retraining U3 under those constraints recovered D to .905, .897 and .914 respectively. For A, retrained U3 with silence, random noise and common history averaged .633, .475 and .761. U4 reached 1.675 without consuming any of those frames. Both random and constant preview replacements left every U4 held action and reward unchanged across all 100 seeds.

An offline decoder calibrated on ordinary episodes identified the task from U4 gate activity on unfamiliar trials with 31.5%, 54.1% and 62.8% accuracy before the first three decisions. The gain from first to third was 31.26 points [30.24, 32.27], adjusted p=.00002. Chance was 16.7%. Every matched initial state, cue and clock across B, C, D and F produced identical pre-choice fields. Exact observed prefixes were shared across task families in 81.6% of first decisions and 35.3% of third decisions. The network cannot be expected to know a rule before there is evidence.

Untrained gates already yielded 54.2% on decision three. Trained gates gained 8.52 points in the supplementary test. Removing learned means and sensory predictor from trained checkpoints reduced accuracy by just 1.44 points. Both effects passed the supplementary correction. A simple raw-history decoder reached 64.1%. Gate activity contains process information, substantially driven by engineered sensory summaries. Decoding is not proof of abstract task discovery. The decoder never chooses an action. Policy-dependent histories differ between branches.

In paired combinations with no pause before the second world, U4 scored A 1.649, B .610, C .403, D .409, F .635 and G .510. With normal pauses the corresponding values were 1.708, .878, .650, .980, .905 and .536. All losses except A survived correction. These are unfamiliar switches between known primitives, not a demonstration of learning an arbitrary composite task.

## Integrity, statistics and costs

[259 primary contrasts](evidence/u4-stats.csv) and [two decoder tests](evidence/context4-stats.csv) were locally registered before final testing. The [G-first and decoder supplement](evidence/extra4-stats.csv) was added during execution, with seven separately corrected tests. [Post hoc interventions](U4_POSTHOC.md) are exploratory. All families use the seed as unit, 10,000 paired bootstrap resamples for pointwise intervals, 99,999 sign randomizations plus identity and Holm adjustments. All failed targets are retained. Zero paired variance has no defined standardized effect.

On the M2, the monitored primary job took about 491 seconds elapsed and 2,410 summed worker CPU seconds including tape handling, training, controls, probes and compression. Full mixed training alone averaged 1.137 CPU seconds U4 versus 1.199 U3. U4 skips a large information and computation allowance. This comparison is matched on active interactions. Primary sampled peak tree RSS was 1,032 MiB. Concurrent verification and diagnostic tree maxima were 400 and 348 MiB. Free disk remained above 62 GiB in these logs. RSS sampling can miss brief peaks and excludes short separate commands. No energy claim.

All 100 final files passed their embedded digest checks. Ten frozen policies per seed reproduced the full active logs and sampled internal traces, 1,000 probes in total. Three full U3 trainings reproduced the original kernel's complete state and decisions exactly. A separately coded NumPy replay matched all 17,856 U4 decisions on three frozen checkpoints, including 288 native Python navigation episodes. Maximum probability discrepancy was below 3×10⁻⁸. A clean archive build reproduced U3, silent U3 and U4 validation scores on seed 313000. No external replication or algorithmic novelty claim follows.
