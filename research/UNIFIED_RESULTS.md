# Unified learning results (U1–U5.5)

**Reported measurements, not independent replication.** The six tasks are navigation, delayed recall, temporal recognition, delayed reward association, alternating actions, and resource allocation. Retention should be reported with absolute performance and the acquisition baseline; ratios above 100% can reflect improved performance and are not guarantees of flawless memory. Compare protocols only when interaction budgets and evaluation settings are matched.

## U1 original-budget retention

| Skill | Retention |
|---|---:|
| Navigation | 26.0% |
| Delayed recall | 95.3% |
| Temporal recognition | 52.8% |
| Delayed reward | 92.7% |
| Alternating actions | 91.3% |
| Resource allocation | 93.5% |

One persistent controller learned all six tasks and outperformed random and learning-disabled controls. Four original-budget task means exceeded 90%; two did not.

## U2 matched quarter-budget evaluation

100 fresh seeds, with U1 and U2 tested under the same reduced training exposure.

| Skill | U1 | U2 |
|---|---:|---:|
| Navigation | 10.8% | 12.9% |
| Delayed recall | 91.5% | 92.2% |
| Temporal recognition | 40.1% | 40.9% |
| Delayed association | 85.8% | 85.1% |
| Alternating actions | 94.9% | 98.4% |
| Resource allocation | 91.9% | 81.4% |

204 of 288 selected synaptic interventions helped one skill while harming another. Restoring earlier motor weights increased navigation return from 0.318 to 2.471. Earlier sensory information could still reach decision neurons. Prior experience sometimes inhibited exploration and slowed new learning; rewiring had no statistically reliable independent performance benefit.

## U3 context-dependent synaptic computation

Reported 100 independent final seeds at each training exposure plus 100 transfer seeds.

| Skill | U1 full | U2 full | U3 full | U3 retention |
|---|---:|---:|---:|---:|
| Navigation return | 0.967 | 0.919 | 1.433 | 43.2% |
| Delayed recall | 74.1% | 79.5% | 83.5% | 100.6% |
| Temporal recognition | 61.0% | 62.6% | 66.6% | 58.8% |
| Delayed reward | 93.4% | 92.2% | 97.8% | 99.6% |
| Alternating actions | 87.1% | 88.4% | 88.5% | 91.7% |
| Resource allocation | 0.539 | 0.543 | 0.539 | 86.3% |

Motor interference fell 45.2% relative to U2. Four tasks significantly improved versus U2 after correction. Signed modulation performed better than nonnegative modulation on three tasks. No individual network passed all six at 90% retention. Positive transfer and independently useful rewiring were not shown. Passive observations supplied substantial context, motivating U4.

Reported verification: 2,400 frozen replays; 35,712 Python-reproduced decisions; 1,077 artifact checksums; peak monitored primary memory 839 MiB.

## U4 context inferred from experience

100 fresh final seeds. This table contains the U3 comparator used in the **U4 report**, not the separate preceding full-budget table.

| Skill | U3 | U4 | U4 retention |
|---|---:|---:|---:|
| Navigation return | 1.377 | 1.675 | 45.2% |
| Delayed recall | 83.3% | 88.1% | 96.1% |
| Temporal recognition | 67.2% | 64.9% | 56.3% |
| Delayed reward | 97.7% | 97.9% | 99.1% |
| Alternating actions | 89.6% | 90.6% | 93.2% |
| Resource allocation | 52.5% | 52.9% | 79.1% |

Navigation and delayed recall improved after statistical correction. A diagnostic decoded environment context at 31.5%, 54.1%, and 62.8% on the first three decisions (16.7% chance). Changing supplementary sensory previews produced no decision changes.

Destructive motor interference increased 38.5% vs U3. When unexpected transitions occurred without a pause, delayed-reward accuracy fell from 98.0% to 40.9%. Stale temporal activity and destructive motor modification remained; prior training sometimes obstructed unfamiliar skill acquisition. Keep U3 as historical baseline.

Verification: 259 corrected comparisons; 1,000 frozen checkpoint replays; 17,856 Python-reproduced decisions; 1,010 checksums; peak measured primary process memory ~1.01 GiB.

## U5.1: temporal regulation and retrieval

The [original standalone U5 report](../historical/SYNTRUM-U5/U5_RESULTS.md) documents 100 paired fresh seeds, delayed reward after unannounced switching 38.3% to 52.2%, and failure to meet the full research targets. U5.1 was reported complete with 100 fresh independent seeds. Original U5.1 cohort:

| Metric | Target | Achieved |
|---|---:|---:|
| Unexpected switch detection | 80% | 35.2% |
| Delayed reward after switching | 80% | 52.7% |
| Motor-memory damage reduction | 70% | 38.2% |
| Temporal acquisition | 74.2% | 69.6% |
| Skills meeting retention criteria | 6/6 | 2/6 |

With learned weights frozen, temporal accuracy was 29.1% normally, 69.7% after removing one erroneous suppression event, and 80.1% with memory regulation disabled. This suggests useful learned information was present but its retrieval was impaired. An unfamiliar delay was treated as a change of environment.

The initially reported 26.4% stored-event attribution was subsequently diagnosed in U5.2 as a recording defect, not an independently established learning metric. U5.2 separately uses a matched evaluation cohort; do not combine its U5.1 comparison numbers with the original U5.1 table.

Reported verification: 176 corrected comparisons; 3,500 checkpoint hashes; 1,200 frozen replays; 543 artifact checksums; clean rebuild; peak monitored training memory ~1.08 GiB.

## U5.2–U5.5: later controlled credit experiments

See [U5.2](U52_RESULTS.md) and the [December 26 experimental release](2026-12-26/README.md). Later tables distinguish single-world attribution, rewarding actions, and the continuously mixed six-task stream, with matched exposure and separate primary and replication cohorts.

| Cycle | Selected reported result | Important failure |
|---|---|---|
| U5.3 | Controlled event identification 94.54% | Rewarding action only 53.61%; mixed recall and alternation deteriorated |
| U5.4 | Matched full-exposure rewarding actions 69.07% → 92.93% | Mixed delayed reward 39.26% → 27.82% |
| U5.5 | Matched mixed delayed-event attribution 0.85% → 63.30%; replication 64.53% | Mixed delayed-reward accuracy 33.26%; improvement did not replicate statistically; heuristic beat the learned timing rule |

These are different endpoints and cohorts; do not combine them into one learning score.
