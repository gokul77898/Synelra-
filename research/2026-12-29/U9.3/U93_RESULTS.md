# SYNELRA U9.3 · Autonomous continual learning failed

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Stop at the 16-seed diagnostic.** Selective plasticity preserved isolated B learning. It failed to beat matched random suppression on retention and failed to reach 85% on all three skills in any order. No controller passed across all orders. The 100 primary and 20 replication seeds remain unused. Keep grouped U9.1 for B acquisition and Event for the mixed reference.

Protocol (private record) · Equations (private record) · Causal interventions (private record) · Failure analysis (private record) · [Full tables](U93_TABLES.md) · Reproduction (private record)

## Frozen performance after all three blocks

Each cell averages 16 networks. The same seeds, worlds and action clocks were paired across controllers. A scores the opening choice with delayed payoff, B the opening choice under conflicting alternation, C the terminal temporal decision. The last column counts individual seeds clearing 85% simultaneously. All trials count.

| Order | A | B | C | Joint hits |
|---|---:|---:|---:|---:|
| ABC | 84.38% | 88.67% | 92.97% | 10/16 |
| ACB | 84.64% | 90.04% | 28.71% | 0/16 |
| BAC | 89.78% | 88.80% | 30.47% | 0/16 |
| BCA | 93.23% | 82.23% | 91.21% | 11/16 |
| CAB | 84.57% | 90.43% | 53.19% | 3/16 |
| CBA | 93.23% | 87.63% | 52.67% | 3/16 |

Every acquisition and return (private record) · Seed endpoints (private record) · Pointwise intervals (private record) · Training blocks (private record)

![All six orders and frozen retention](U93_CURVES.svg)

## Locked verdict

Only **18/58** required comparisons (private record) passed. The file gives margins, standardized effects, wins, pointwise 95% bootstrap intervals and one-sided exact sign tests corrected by Holm. Only 10/18 final means reached 85%, and 12/18 earlier-skill returns met the five-point loss limit by point estimate. Seven final and four return tests cleared both statistical requirements.

* **Isolated B.** Selective reached 90.69% (89.06–92.19%). Relative to U9.1 the difference was +0.07 points (−0.13 to +0.26), meeting the three-point noninferiority margin. Against Event the gain was 25.52 points (22.79 to 28.32). Both adjusted p = .000885.
* **Retention.** Frozen earlier skills averaged 76.37% (73.88–78.85%). Differences in points were +1.33 versus uniform (−1.42 to +4.01), −0.26 versus random (−3.34 to +2.89), −0.75 versus U9.1 (−4.04 to +2.52) and −0.33 versus magnitude (−3.40 to +2.88). All superiority tests had adjusted p = 1. The within-order weakest skill averaged 54.76%, below random's 55.13%. Average loss of 3.82 points hid an 8.53-point A loss after ABC and 8.46-point B loss after BCA.
* **Acquisition.** New skills averaged 81.52% (80.54–82.54%). All four acquisition noninferiority tests passed. C after A reached only 28.65% on acquisition versus 93.16% after B. After A the timing statistic selected age two for every C decision, bypassing the responsible current eligibility. The order comparison also changes prior weights and neural state. It cannot quantify the isolated effect of timing.
* **Mixed learning.** The six-task macro reached 41.24% versus 44.83% for Event, a difference of −3.59 points (−4.63 to −2.48, adjusted p = 1 for improvement). Navigation returned −0.78 versus +1.75. ABC training reward averaged 9,266.06 versus 9,222.12 grouped and 10,286.94 Event. Full component scores and cumulative rewards appear in the tables.

## Mechanism and secondary results

The historical joint restoration from 58.85/78.06 to 86.59/90.10 was reproduced on ungrouped Simple. Preventing those changes during B achieved only 74.74/89.78. On grouped U9.1 prevention reduced A from 87.50% to 78.45%. The old intervention did not generalize. Subtracting B's interaction displacement in the fresh selective AB state had little immediate effect on A. Some interaction changes were essential for C. See survival estimates (private record).

Across ABC, selective attenuated an average 226,126 of 1,314,290 proposed interaction writes and reduced absolute movement from 926.22 to 862.24. Uniform and random matched the shadow rule within each decision on their own histories, with realized totals of 897.27 and 890.90. Random attenuated 222,746 proposals on average. Contact summaries (private record) and sampled checks (private record) distinguish movement from behavioral value.

Under novel timing after ABC the scores were 85.42/88.87/94.47%. With a four-step delivery shift A fell to 47.07%. Frozen switching scored 47.14% (44.14–50.20%). In the examiner split (private record), 106/754 ambiguous openings and 618/782 distinguishable openings succeeded. This conditional diagnostic assumes known run boundaries for the examiner only. Live switching rose from 5.42% at encounter one to 76.67% at encounter six. Related prior experience changed cumulative return by −7.17 versus fresh (−23.77 to +7.38). Positive transfer remains unproven.

## Cost and checks

The diagnostic (private record) used 31,895,040 training decisions across ten arms and separate branches. Three workers took 297.72 wall seconds, 767.70 user CPU seconds and 9.69 system seconds. Maximum reported process RSS was 142.78 MiB, not summed machine memory. Selective averaged 5.02 CPU seconds per seed versus 4.62 for grouped. Reusing utility entries consumed no extra persistent bytes.

The replay audit (private record) checked 4,160 state hashes, 12,960 frozen streams containing 11,451,140 decisions and 1,824,000 training decisions stripped of task fields. The independent matrix calculation checked 160 arm-seed endpoints and all 58 corrected tests. The clean rebuild (private record) matched 2,202 arrays and untimed metrics for seed 421100. The same compiled neural implementation was used for replay. No second full-cohort rebuild or independent replication was performed.
