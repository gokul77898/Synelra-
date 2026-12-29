# SYNELRA U9.2 · Isolated acquisition improved, continual retention failed

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Stop after the 16-seed diagnostic.** The simpler correction rule learned B in isolation. Once the same network learned A, B and C, it lost much of A and fell short on B. Across all six orders, no Simple run reached 85% on all three skills at the final frozen test. Keep Event as the reference. Retain grouped U9.1 for comparison. Neither larger cohort was opened.

Locked protocol (private record) · Methods and equations (private record) · Isolated B (private record) · [Full tables](U92_TABLES.md) · Per-seed matrix (private record) · Causal analysis (private record) · Failure analysis (private record) · Verification and reproduction (private record)

## Reference and decision rule

Replaying the original 16 U9.1 seeds reproduced Event 66.02%, grouped U9.1 90.04%, ungrouped 90.43%, learning disabled 28.19% and shuffled feedback 32.81%. The only U9.1 failure was superiority of grouped over ungrouped at native lag zero. The difference was −0.39 percentage points (95% CI −1.56 to +0.85, Holm p = .895). Its verdict remains **25/26, failed**. See replay (private record) and historical decision (private record).

U9.2 separately nominated the unchanged ungrouped rule, called Simple, before running 411100–411115. A means delayed reward, B conflicting alternation and C temporal recognition. A and B score the first action, C the last. Every encounter counts. Each result below averages the same 16 seeds. Intervals are pointwise 95% percentile bootstrap intervals over seeds, paired for differences. Directional exact sign tests have Holm correction within each locked family. All required lower bounds and corrected tests must pass. The pilot and historical seeds are excluded.

## Isolated acquisition

Simple scored **88.09%** (86.52–89.52) versus Event 65.69%, a gain of 22.40 points (18.68–26.17, adjusted p = .000137). Grouped U9.1 reached 89.26% and also beat Event. Either win authorized the continual diagnostic. Simple beat reward-only by 8.46 points (5.14–12.30, adjusted p = .000137). Scrambling the sign at matched magnitude scored 33.85%, shuffled feedback 26.50% and disabled learning 24.80%.

The first family (private record) passed 8/9 tests. Simple did not beat randomly suppressing approximately the same number of writes as reward-only suppression. The difference was +0.33 points (−0.98 to +1.69, adjusted p = .895). Thus promotion was already blocked. The additional timing challenges were descriptive. With feedback two decisions late Simple reached 88.41%, falling to 26.30% and 27.15% at four and six decisions.

## One network across three skills

| Simple checkpoint | A frozen | B frozen | C frozen |
|---|---:|---:|---:|
| A | 93.82% | — | — |
| A → B | 58.85% | 78.06% | — |
| A → B → C | 58.98% | 72.20% | 92.51% |
| Additional live A block | 92.19% | 71.29% | 90.56% |
| Additional live A then B | 81.25% | 88.02% | 90.89% |

The three final ABC intervals were 52.34–65.56%, 65.49–77.73% and 91.41–93.68%. A lost 34.83 points (28.52–41.34) from its first acquisition. B lost 5.86 points (3.39–8.40) from its already weak acquisition after A. The allowed loss was five points. The last two rows include retraining. ABC cumulative training reward averaged 8,286.44 for Simple, 9,221.75 for grouped and 10,244.06 for Event.

| Order | Simple final A | B | C | Simple seeds all ≥85% | Grouped U9.1 seeds all ≥85% |
|---|---:|---:|---:|---:|---:|
| ABC | 58.98 | 72.20 | 92.51 | 0/16 | 9/16 |
| ACB | 61.98 | 81.71 | 26.76 | 0/16 | 0/16 |
| BAC | 27.08 | 69.73 | 86.85 | 0/16 | 1/16 |
| BCA | 27.47 | 76.50 | 89.26 | 0/16 | 12/16 |
| CAB | 56.84 | 76.24 | 58.53 | 0/16 | 1/16 |
| CBA | 29.69 | 64.84 | 54.10 | 0/16 | 1/16 |

Order rows reuse matched seeds. Grouped U9.1 averaged 88.41%, 86.91%, 92.90% in ABC. Its C score dropped to 27.73% in ACB and 28.78% in BAC. Selecting ABC alone would obscure this failure. Event reached 88.48%, 63.41%, 90.43% in ABC.

![Learning curves](U92_CURVES.svg)

In isolation all 16 Simple networks first reached 85% training accuracy on B within 12 blocks, averaging 5.75 blocks of 100 encounters. After A only four reached that level on B. When B came first, none reached it on the subsequent A block. See speed including censored runs (private record), raw curves (private record) and all endpoint intervals (private record).

## Other primary outcomes

* **Mixed learning.** The six-task macro was 40.82% versus 43.78% for Event, the strongest observed comparator. The paired difference was −2.96 points (−4.12 to −1.72, adjusted p = 1 for superiority). Recall rose from 45.18% to 58.37%, temporal recognition fell from 47.66% to 31.71% and navigation return fell from +1.53 to −0.65. The macro includes return divided by 24.
* **Switching.** In the separate live alternation stream the sixth encounter reached 49.17% versus Event 70.00%. The frozen switch difference was −3.32 points (−8.07 to +1.56), failing the five-point noninferiority bound. Under novel timing A/B/C reached 52.28/72.79/93.49%. All timing conditions (private record) remain included.
* **Transfer.** Over 384 encounters, related prior training earned −747.03 against −736.83 fresh and −715.47 unrelated. Paired differences were −10.20 (−39.22 to +16.50) and −31.56 (−53.73 to −8.22). Neither directional test passed.
* **Causal finding.** After B, restoring only A’s earlier dominant motor bank raised A by 30.73 points while B stayed at 78.06%. The restored weights were examiner interventions. No autonomous agent received them.

The continual family (private record) passed **14/85** tests. Both gate files include per-test thresholds, standardized effects, intervals, wins, raw and adjusted p-values. No secondary finding supersedes these tests. The 100 primary and 20 replication seeds remain unused.
