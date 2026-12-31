# SYNELRA U11.3 · Faster returns, less reliable retention

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**No. The same network learned D faster from earlier knowledge and often recovered the right response sooner, but it did not reliably retain and switch among all four skills.** Keep U11.2 as the reference. The locked diagnostic (private evidence) stopped after 16 fresh seeds. The 100 primary and 20 replication seeds were not opened.

## What changed in behavior

When a previously reliable payment failed to arrive, a competing pathway could now weaken one part of the old context. The network separately reduced negative writes to the selected bank when observed feedback was disputed. The old donor readout, credit assignment, network size, four event slots and active contact count remained intact.

The new rule improved the specific return to A after B. Across 48 frozen return probes it selected A’s original bank on the second encounter **48/48** times, versus **0/48** for U11.2. Yet it sometimes interpreted an ordinary missed B payment as a new situation. In one B return, turning off only the new reassessment changed the score from **50/96 to 84/96 on identical frozen weights**. The earlier skill was still accessible. Causal evidence (private evidence) · Failure analysis (private evidence)

## One unchanged network after learning D

Each row compares matched seeds. Each history contributes all four probes from clones of its one final state, including transient routing. Intervals are pointwise 95% seed bootstrap intervals. Six orders of the same seed are dependent.

| Skill | U11.2 | U11.3 |
|---|---:|---:|
| A | 91.03% | 90.41% [89.08, 91.79] |
| B | 90.56% | 87.29% [84.77, 89.51] |
| C | 91.54% | 91.11% [89.41, 92.58] |
| D | 91.28% | 90.23% [88.18, 92.19] |

All four finished at 85% or better in **67/96** U11.3 histories versus **88/96** matched U11.2 histories. Five U11.3 seeds reached that endpoint in every order, compared with 13 under U11.2. When earlier acquisition and forgetting are included, 49/96 histories passed versus 51/96. Only 2/16 U11.3 seeds passed the strict test across every order, versus 1/16 with U11.2. The two U11.3 seeds were 1897946824 and 1856010282. The original U11.2 result of 92/96 final successes was on a different cohort.

| Order before D | Weakest final mean | Largest mean loss | All four final ≥85% | Strict pass /16 |
|---|---:|---:|---:|---:|
| ABC | 87.11% | 4.10 pp | 12 | 8 |
| ACB | 89.39% | 4.30 pp | 12 | 9 |
| BAC | 82.36% | 9.31 pp | 9 | 7 |
| BCA | 83.66% | 8.40 pp | 9 | 8 |
| CAB | 89.26% | 4.30 pp | 13 | 8 |
| CBA | 88.48% | 3.58 pp | 12 | 9 |

No order reached 14/16. In BAC and BCA the weak skill was B. Before D it had already fallen to 81.45% and 82.36% respectively. Thirty-three histories failed before D. The comparison with U11.2 is especially clear on final B, which fell below threshold in 18 histories versus two.

![Order-by-order retention](U113_RETENTION.svg)

## Continuous switches, including delayed feedback

After observable evidence distinguished the actual rule from continuing the old one, U11.3 required **27.17 decisions** to reach a correct scored action on its usual bank, compared with **30.93** for U11.2 on 8,251 matched transitions. It saved 3.76 decisions [2.65, 5.00], Holm p = .001221. Correct action alone took 16.36 versus 20.07 decisions. Short and failed recoveries count at the registered cap of 60 when no qualifying decision occurs. There were 8,352 U11.3 transitions across orders and conditions, 99 without discriminating evidence before the next switch, and 1,739 capped joint latencies among identified cases. Unresolved trials remain in behavioral scores.

The .35 fixed decay reference had a shorter joint latency (25.71 versus 26.96 in that pairing). The registered U11.3 advantage was −1.25 decisions [−2.29, −.24], Holm p = 1. Fixed decay also retained C at only 35.54% and averaged fewer than three distinct reference banks. A modal bank alone can be a poor proxy for recovery. The familiar rule and fixed-decay comparisons use different matched evidence times. Neither comparison changes the gate.

| Unfamiliar timing | U11.2 accuracy | U11.3 accuracy | U11.2 harmful switches | U11.3 harmful switches |
|---|---:|---:|---:|---:|
| Frozen, normal feedback | 81.53% | 82.62% | 0.88% | 1.10% |
| Frozen, two actions late | 61.80% | 68.63% | 13.33% | 10.28% |
| Learning, normal feedback | 81.81% | 83.04% | 0.89% | 1.12% |
| Learning, two actions late | 61.71% | 60.25% | 9.45% | 13.45% |

Each stream was one uninterrupted simulation. In delayed U11.3 streams, 3,752 earned payments were delivered across a rule change. Accuracy averaged 73.63% versus 71.71% pooled across learning and delay conditions, +1.92 points [1.26, 2.61], Holm p = .013489. This aggregate obscures the difference between frozen retrieval (75.63% versus 71.66%) and ongoing learning (71.64% versus 71.76%). At unfamiliar timing, U11.3 scored 34.20% on the first scored choice after each switch and 34.27% on literal A/B openings. The native four-skill stream scored 82.01% frozen and 82.23% live, with 33.40% and 33.58% on first scored choices. These are separate from single-skill retests.

Across unfamiliar streams there were 32,742 bank changes among 138,720 within-skill transitions. Of those, 8,998 changed a successful choice into an error. The mean harmful-switch rate was 6.49% versus 6.14% in U11.2. The reduction was −.35 points [−.68, −.02], Holm p = 1. The safety requirement failed. With identical frozen switch times but randomized banks, accuracy was 45.94% versus U11.3’s 75.63%. The immediate-reset and locally random alternatives scored 66.44% and 67.15% across modes. Removing write protection did not significantly reduce overall accuracy. These labels refer to specific interventions (private evidence).

![Switching and harmful changes](U113_SWITCHING.svg)

## Did earlier knowledge accelerate D?

Yes on this benchmark’s fixed-budget reward test. All 16 seeds earned more reward after A/B/C than with either comparison. The inherited D task recombines compatible prior motor maps. These measurements do not establish general transfer to arbitrary new skills.

| D starting state | Cold | First 200 | Earned /1,200 | Capped actions | Reached |
|---|---:|---:|---:|---:|---:|
| A/B/C | 25.88% | 84.21% | 1,082.38 | 856.25 | 96/96 |
| Fresh | 22.46% | 54.03% | 972.44 | 2,043.75 | 16/16 |
| Equally exposed unrelated | 27.34% | 56.81% | 986.88 | 1,800.00 | 16/16 |
| A/B/C frozen | 25.88% | 25.35% | 291.86 | 3,600 cap | 0/96 |

Reward advantages were +109.94 [101.45, 118.59] versus fresh and +95.50 [83.99, 106.51] versus unrelated, both Holm p = .001221. Capped actions saved were 1,187.50 [934.38, 1,443.75] and 943.75 [740.63, 1,168.75]. Speed is descriptive. Matched U11.2 also required 856.25 actions after A/B/C. Thus the new selector preserved the observed speed without adding a further gain.

The stricter learning contrast subtracts each prior’s frozen reward. It favored U11.3’s related prior by 6.91 points [5.61, 8.23] over fresh, Holm p = .001221, and 9.31 [6.35, 12.19] over unrelated, Holm p = .096161. The latter failed the corrected test with 14 positive and two negative seed differences. The confidence interval estimates a mean while the sign test measures consistency. The gate required both. Held D at unseen durations scored 89.32% [87.03, 91.43].

![D reward curves](U113_TRANSFER.svg)

## Other gates and verification

Isolated A/B/C/D scored 93.68%, 90.76%, 93.42% and 87.30%. All four passed noninferiority to U11.2. Mixed six-task performance was 43.84%, versus U11.2 at 43.49% and the best raw mixed reference Fast at 46.23%. No mixed superiority test passed. Connectivity changed by 136.17 exchanges and 271.98 different mask bits per history on average. The fixed controller had zero exchanges and zero changed bits. U11.3 gained 2.79 D rewards [−5.97, 12.59] versus fixed, Holm p = 1. None of the four rewiring comparisons passed.

Ten of the 29 primary statistical contrasts passed. Evidence is diagnostic only. The experiment ran on the local Apple M2. Main and additional runs took 320.65 and 175.70 seconds wall time, using 1,252.00 and 685.12 CPU seconds summed over workers. Peak worker RSS was 94.97 and 88.00 MiB respectively. These are individual process peaks. Timings exclude development and separate verification, some of which overlapped the study.

The main ledger counted 57,455,508 actions. Independent scoring checked 1,537,536 held trials. Stripped-input replay matched 248,832 held and 652,800 training or control decisions. A separate checker reconstructed 4,416 unfamiliar streams with 15,622,428 actions and 96,048 transitions including controls. The verification checked 6,512 checkpoint hashes, all 40 paired comparisons and the advancement decision. An isolated rebuild matched all 3,301 archive arrays, 60 return arrays and ten deterministic ledgers for the first registered seed. The remaining seeds were checked from raw records. Recomputing statistics, tables and four figures in a clean extraction reproduced them byte for byte. Rebuild log (private evidence) · Table reproduction (private evidence) · Checkpoint verification (private evidence) · Stream checks (private evidence). The local U11.2 files passed checksum verification after the study.

Methods (private evidence) · [Full tables](U113_TABLES.md) · Per-seed scores (private evidence) · Statistical tests (private evidence) · Reproduction instructions (private evidence) · Source package (private evidence) · Raw checkpoints (private evidence) · Manifest (private evidence)
