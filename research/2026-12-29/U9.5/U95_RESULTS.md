# SYNELRA U9.5 · Causal experience selection

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Reject U9.5 as a replacement.** It found the right stored event on 99.125% of three-step and 95.87% of variable-delay deliveries. The same network lost earlier skills and scored below the simpler Event controller on both frozen timing behavior and mixed learning. The preregistered diagnostic passed **19 of 69 checks**. The 100 primary and 20 replication seeds were not run.

Protocol (private record) · Methods and equations (private record) · Causal analysis (private record) · Failure analysis (private record) · [Full tables](U95_TABLES.md) · Reproduction (private record)

## Did better selection produce better decisions?

Yes relative to U9.4 on the two primary timing worlds. No relative to the strongest controls. Below are fresh, paired results on seeds 441100–441115. All trials counted. Historical reproduction on different seeds is reported separately.

| Endpoint | U9.5 mean [95% interval] | U9.4 | Simple decay | Event |
|---|---:|---:|---:|---:|
| Three-step credit | 99.125 [98.99, 99.26] | 47.65 | 99.19 | distributed |
| Variable credit | 95.87 [95.43, 96.31] | 24.91 | 29.19 | distributed |
| Three-step frozen choices | 88.18 [85.64, 90.49] | 74.41 | 93.49 | 90.76 |
| Variable frozen choices | 69.40 [65.36, 73.05] | 48.11 | 63.09 | 91.21 |
| Two-world frozen mean | 78.79 [76.94, 80.57] | 61.26 | 78.29 | 90.98 |
| C after A | 84.44 [81.51, 87.50] | 93.68 | 72.72 | 91.47 |
| C after B | 86.91 [83.59, 89.84] | 93.42 | 67.32 | 92.32 |
| Isolated B | 90.04 [88.41, 91.60] | 90.36 | 90.43 | 66.21 |
| Six-task macro | 34.88 [34.24, 35.59] | 43.54 | 42.82 | 45.59 |

Values are percentages. Credit measures correct assignment at direct training deliveries. Frozen choices come from new encounters without weight updates. A higher score on one does not imply a higher score on the other. Event mixes traces and has no unique selected record.

* Both credit thresholds passed (each Holm p = .00105). U9.5 gained 17.53 points in pooled frozen choices over U9.4 (11.54 to 24.04, Holm p = .01427). It gained 26.11 over matched random selection (20.83 to 31.48, Holm p = .00105).
* Against simple decay the difference was +0.50 points (−1.99 to +3.24, Holm p = 1). Against Event it was −12.19 (−14.45 to −10.25) and against ordinary traces −8.82 (−11.52 to −6.33). U9.5 failed the required superiority tests.
* Mixed performance fell 8.66 points versus U9.4 (−9.61 to −7.64) and 10.71 versus Event (−12.20 to −9.22). All intervals are pointwise. Corrected tests were one-sided for superiority or advancement, so a failure does not itself establish significant harm. Full effects and sign counts are in gate.csv (private record).

## Did one autonomous network learn and retain all three?

No. Scores below come from copies of the same state after the third block of each order. The last column counts seeds reaching 85% on all three within that order.

| Order | A | B | C | Joint seeds |
|---|---:|---:|---:|---:|
| ABC | 64.52 | 88.67 | 86.07 | 3/16 |
| ACB | 65.43 | 90.49 | 80.60 | 2/16 |
| BAC | 84.96 | 83.27 | 86.98 | 5/16 |
| BCA | 87.57 | 80.66 | 84.11 | 4/16 |
| CAB | 70.18 | 89.97 | 80.86 | 2/16 |
| CBA | 89.71 | 80.14 | 82.68 | 3/16 |

The weakest cell was A in ABC at 64.52% [55.34, 73.37]. A reached 88.80% alone, fell to 66.93% after B and finished 24.28 points below acquisition [16.34, 32.81]. No U9.5 seed met every order. Even the best seed's worst cell was 80.21%. The separate examiner cleared all six order means, using information forbidden to the controller.

| Locked requirement | Passed | Result |
|---|---:|---|
| Three-step and variable attribution | 2/2 | Both above 85% |
| C after A, C after B and isolated B | 1/3 | Only B cleared the statistical gate |
| Final skill means in every order | 2/18 | Seven raw means reached 85% |
| Retention within five points | 2/18 | Seven raw mean losses were within margin |
| Frozen timing advantage | 10/14 | Failed versus grouped U9.1, decay, Event and ordinary traces |
| Mixed advantage | 2/14 | Cleared only shuffled feedback and disabled learning |

Seed distributions (private record) · Full matrix (private record) · Learning curves (private record) · Interval estimates (private record) · Raw delay trials by seed (private record)

![Acquisition, retention and timing outcomes](U95_CURVES.svg)

## What generalized?

* The fixed one-, two-, four- and six-step frozen scores were 93.52%, 91.18%, 79.33% and 55.89%. Six-step credit remained 97.86%. Older events sometimes survive in four slots. An age beyond the historical U9.4 search range cannot be selected by that baseline. These are separate acquisitions using new delay conditions and held-out probes, not zero-shot extrapolation.
* The 0→2→0→2 stream reached 97.35% credit. An external majority calculation found all 48 changes, with mean time to first correct majority of 31.25 encounters [28.33, 34.17] and no late-window majority changes. This is a summary of the selected ages. SYNELRA has no explicit switch detector.
* Equal distractors cut credit to 12.36% and frozen accuracy to 26.17%. Repeated misleading cues yielded 5.87% and 27.96%. In the ambiguous pair stream, 10,547 of 19,200 encounters were indistinguishable under both causal hypotheses. Selection was 5,065/10,547 (48.02%) there and 4,304/8,653 (49.74%) elsewhere. The single-guess ceiling on the indistinguishable subset is 50% in expectation. All encounters remained in the 48.80% aggregate.
* Related prior exposure yielded −773.19 over 384 transfer encounters versus −750.31 fresh and −752.02 unrelated. Paired differences were −22.88 [−47.30, +0.91] and −21.17 [−41.45, −0.16]. Frozen cold returns were −808.58, −774.58 and −813.02 respectively. There was no reliable positive transfer.

## Scope and verification

The locked local M2 run covered 16 matched seeds and 22 arms. It executed 68,021,916 training decisions, including 65,972,466 across 21 autonomous arms with equal exposure within each seed. The examiner only ran single-source branches. Each trajectory uses 12 cells, 3,606 active motor contacts and four event slots.

Four workers took 468.16 seconds wall time, 1,834.68 user and 14.96 system CPU seconds. Peak reported process RSS was 110.97 MiB. Average CPU seconds per candidate seed were 6.03 versus 6.11 for U9.4. Times include serialization and exclude separate checks and historical runs. Other verification overlapped on the same Mac.

The independent reader checked 11,168 checkpoint hashes, 1,115,136 A/B/C outcomes and 4,694,668 delay outcomes. It reproduced 3,141,546 candidate training decisions and 1,745,004 frozen decisions with private fields removed. The independent statistical reconstruction matched all 352 arm-seed records and 69 decisions. The clean rebuild matched 3,762 arrays across all 22 arms of seed 441100. The historical manifests verified before and after. All evidence stays local.

Run log (private record) · Independent audit (private record) · Reconstruction (private record) · Rebuild (private record) · Source (private record) · Raw checkpoints (private record) · SHA-256 (private record)
