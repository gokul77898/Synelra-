# SYNELRA U9.6 · Learning under unresolved feedback

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**Stop after the causal experiment.** Premature punishment explains much of the variable-delay deficit. Preventing it and forcing credit to the responsible event still left skill B at 72.53% after B → C → A. None of the three specified interventions on U9.5 recovered all skills across all orders. There is no validated new autonomous controller.

Protocol (private evidence) · Methods and equations (private evidence) · Causal audit (private evidence) · Failure analysis (private evidence) · [Tables](U96_TABLES.md) · Reproduction (private evidence)

## What reproduced

We used archived seeds only. These are four separately recorded conditions (private evidence) plus the earlier isolated grouped U9.1 check. Credit counts all susceptible deliveries including failures and missing records. Frozen performance scores actual decisions on new encounters. Mixed values are the original six-task macro × 100, including scaled navigation.

| Controller | Historical seeds | Three credit | Variable credit | Three frozen | Variable frozen | Mixed |
|---|---|---:|---:|---:|---:|---:|
| U9.4 | 431100–115 | 48.55% | 24.51% | 86.17% | 47.43% | 43.66 |
| U9.5 | 441100–115 | 99.125% | 95.87% | 88.18% | 69.40% | 34.88 |
| U9.4 | 441100–115 | 47.65% | 24.91% | 74.41% | 48.11% | 43.54 |
| Grouped U9.1 | 441100–115 | 99.16% | 25.56% | 93.52% | 50.49% | 43.00 |

Grouped U9.1's archived isolated B result on 401100–401115 reproduced at 90.04%. The previously reported **70.64% → 93.65%** came from U9.5's separate variable-delay delivery-mask probe on 431100–431115. Its equal-count random control scored 58.30%. We reloaded and replayed those frozen probes. The paired study below uses the later historical cohort and a narrower suppression intervention.

## Timing versus continual learning

All 16 seeds and all six orders are included. Worst is the lowest final skill mean. Loss is the largest mean drop from acquisition at any later stage. Orders count how many of six reached 85% on all three final means. Timing and skill scores are percentages.

| Condition | Three | Variable | Worst skill and order | Loss, points | Orders |
|---|---:|---:|---|---:|---:|
| Original U9.5 | 88.18 | 69.40 | 64.52 A in ABC | 24.28 | 0 |
| Examiner withholds early penalties | 94.01 | 94.40 | 67.06 B in BCA | 22.98 | 0 |
| Examiner forces source age | 87.01 | 72.95 | 78.58 A in ACB | 10.48 | 2 |
| Both examiner interventions | 94.01 | 94.47 | 72.53 B in BCA | 19.40 | 3 |
| Skip every zero | 94.01 | 94.24 | 37.17 B in ABC | 11.46 | 0 |
| Random matched count and magnitude | 41.44 | 56.97 | 44.08 A in BAC | 6.64 | 0 |
| Fixed window | 92.94 | 93.59 | 56.12 B in BCA | 23.31 | 0 |
| Original Event | 90.76 | 91.21 | 60.87 B in BCA | 5.86 | 0 |
| U9.4 | 74.41 | 48.11 | 78.26 A in ACB | 8.66 | 2 |

With both interventions, variable-delay frozen accuracy rose by **25.07 percentage points** [21.45, 29.33], Holm p = .00513 against U9.5. Three-step performance gained 5.83 points [3.55, 8.40], Holm p = .05447. The fixed window also achieved 93.59% on variable delays. No superiority over a simple rule is established. The nine conditions generated 15,746,592 training decisions across shared-prefix branches. The complete comparisons (private evidence), stage matrix (private evidence), seed distributions (private evidence) and branch returns (private evidence) include failures.

![Training success and individual frozen B outcomes](U96_CURVES.svg)

## Two causes of forgetting

- **Retrieval.** After B → C → A in the combined examiner arm, 72.53% [55.53, 87.63] rose to 91.67% [90.23, 93.03] when the examiner substituted one transient routing value from the earlier B state. Final learned parameters were unchanged. This one order still supported A at 90.30% and C at 91.80% from the same edited state. Three seeds accounted for 84.35% of the recovered openings.
- **Motor interference.** In unmodified U9.5 after A → B → C the same kind of transient substitution left A at 64.52%. Restoring only the earlier weights of motor bank 0 lifted A to 85.94%, with B and C still above 85%. These probes isolate different bottlenecks. Neither substitution is available to an autonomous policy.
- **Information.** On 1,443 balanced pairs the identical visible histories and neural states concealed different delivery states. The immediate classification ceiling on those pairs is 50%. A useful inference rule would have to tolerate genuine uncertainty.

The older U9.4-based privileged examiner reached a worst cell of 85.81%. See why it differs (private evidence). The stop concerns the specified U9.5 interventions. It does not establish that every architecture or every feedback rule must fail.

## Reliability and compute

The Apple M2 clean rebuild took 106.74 seconds wall time and 419.82 worker CPU seconds for all intervention branches. Four workers ran with peak reported individual worker RSS of 218.86 MiB. These measurements exclude compilation, independent audits, additional historical replays and file comparison. They are not a whole-system peak. The separate clean single-seed reproduction including verification peaked at 393.97 MiB.

Independent scoring (private evidence) verified 3,072 state hashes, 646,656 frozen outcomes and all training payoffs, including 14,258,430 grouped update records. A stripped-input replay reproduced 255,808 frozen decisions on the first seed. Statistical reconstruction (private evidence) checked 168 Holm tests, 189 intervals and 324 stage rows. A second clean build (private evidence) reproduced 18,320 arrays byte for byte and identical branch scores and release. The three historical manifests verified before and after. Verification is independent code on the same machine and data, without a fresh experimental cohort.

Source package (private evidence) · Raw checkpoints and traces (private evidence) · Checksums (private evidence)
