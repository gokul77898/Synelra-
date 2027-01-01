# SYNELRA U11.5 · Stable memory retrieval

**The simplest switch helped. Reliable four-skill learning failed.** The unchanged three-miss controller improved live delayed switching on all 16 fresh seeds and preserved positive transfer to D. Only one seed met the skill and forgetting requirements in every primary order. The new feedback rule reduced wrong-bank writes largely through abstention. It did not improve switching over three misses, and its transfer advantage did not survive correction.

Keep the original U11.2 as the complete reference and its three-miss variant as the simpler switching and transfer reference. Preserve the other arms as experimental controls. Neither preregistered candidate advanced. No second round of tuning or 100+20 study was run.

Protocol (private evidence) · Methods and equations (private evidence) · Historical reproduction and interventions (private evidence) · Failure analysis (private evidence) · [Tables](U115_TABLES.md) · Reproduction (private evidence)

## Did the same trained network retain A, B, C and D?

Each history trains one continuously changing network. Frozen measurements of A, B, C and D branch from the identical final state for that history. The final column counts seeds that met the strict requirements across all six primary orders. The strict test includes every prefix and retest, and a five-point loss limit. A final score alone is less demanding.

| Arm | A | B | C | D | All four ≥85% /96 | Strict /96 | All six /16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| U11.2 | 90.44% | 89.40% | 89.38% | 87.37% | 76 | 44 | 0 |
| Three misses | 90.20% | 84.94% | 89.30% | 87.20% | 67 | 45 | 1 |
| Credit alone | 90.44% | 89.23% | 79.96% | 84.06% | 54 | 29 | 0 |
| U11.5 combined | 90.35% | 86.64% | 80.20% | 82.22% | 51 | 36 | 2 |
| U11.4 | 90.42% | 87.22% | 89.28% | 87.38% | 72 | 45 | 0 |
| Now | 90.45% | 86.17% | 88.99% | 86.32% | 69 | 50 | 0 |
| Fast | 58.63% | 74.42% | 31.53% | 82.76% | 0 | 0 | 0 |
| Three fixed | 90.13% | 85.69% | 88.69% | 87.11% | 65 | 48 | 0 |
| Combined fixed | 90.32% | 87.11% | 83.67% | 85.20% | 61 | 44 | 1 |

Three's final seed-mean 95% intervals were A [88.87, 91.57], B [80.08, 89.14], C [86.70, 91.00] and D [77.38, 93.45] percent. For U11.5 they were A [88.93, 91.73], B [82.36, 90.16], C [74.12, 85.90] and D [75.20, 88.60]. Seed summaries (private evidence) · Every seed and primary history (private evidence).

| Order | Three strict | Weakest final mean | Largest mean loss | U11.5 strict | Weakest final mean | Largest mean loss |
|---|---:|---:|---:|---:|---:|---:|
| ABCD | 8/16 | D 88.54% | 4.04 pp | 8/16 | C 81.05% | 10.61 pp |
| ACBD | 8/16 | D 84.38% | 3.52 pp | 6/16 | D 78.39% | 12.24 pp |
| BACD | 6/16 | B 71.94% | 25.07 pp | 4/16 | C 74.61% | 16.86 pp |
| BCAD | 7/16 | B 78.84% | 20.96 pp | 5/16 | B 81.58% | 8.59 pp |
| CABD | 3/16 | D 88.54% | 4.36 pp | 5/16 | D 82.03% | 8.98 pp |
| CBAD | 13/16 | D 88.67% | 3.12 pp | 8/16 | C 78.39% | 13.09 pp |

Neither candidate reached 14/16 in any primary order. Three cleared the order-level mean scores and loss limits in ABCD, CABD and CBAD only. U11.5 missed them in all six. Seed 2002012034 passed all six with Three. Seeds 2008653932 and 1982097268 did with U11.5. Each strict pass also earned more D reward than both corresponding fresh and unrelated controls in that history. This descriptive overlap cannot replace the seed-level transfer tests. Joint outcomes (private evidence) · Failed requirements (private evidence).

![Combined controller by order](U115_RETENTION.svg)

**All 24 orders.** These include the primary six and use the common acquisition-to-retest loss rule without the extra pre-D comparison. Across 384 dependent histories per arm, Three achieved 117 final four-skill passes and 77 common passes. U11.5 achieved 81 and 56, U11.2 achieved 128 and 73, and Now achieved 120 and 86. The complete ledger (private evidence) and weakest-skill file (private evidence) include every arm, order and seed. The [tables](U115_TABLES.md) list all 24 orders for both candidates. The 384 histories are not independent replicates.

## Does ABC experience speed D learning?

**Yes for Three on the related mapping.** Its cold held score was 24.93% against 25.98% fresh. During the first 200 training encounters it achieved 79.76% against 58.81%. The last 200 averaged 89.93% against 89.84%. Learning on this particular mapping was faster, with little difference at the end. D combines features shared with the prior skills by construction.

| Controller and prior | Reward /1,200 | Mean actions to criterion with cap | Failed |
|---|---:|---:|---:|
| Three after ABC | 1,062.38 | 1,046.88 | 0/96 |
| Three fresh | 984.75 | 2,118.75 | 1/16 |
| Three after unrelated | 986.06 | 1,818.75 | 0/16 |
| U11.5 after ABC | 1,010.27 | 1,343.75 | 9/96 |
| U11.5 fresh | 965.44 | 2,343.75 | 1/16 |
| U11.5 after unrelated | 980.62 | 1,893.75 | 0/16 |

Three earned an extra 77.63 [55.94, 97.94] rewards versus fresh and 76.31 [56.10, 95.60] versus unrelated. Each difference favored related knowledge on 15/16 seeds, Holm p = .01868 for each. Frozen ABC earned 302.79 on average. The live advantage over frozen was 759.58 [734.94, 783.16], adjusted p = .00162. Criterion requires two consecutive 100-encounter blocks at ≥85%. Failures cost 3,600 actions. Each fresh and unrelated control is used once per seed.

U11.5 gained 44.83 [3.15, 83.09] versus fresh and 29.65 [−11.21, 66.11] versus unrelated. Both adjusted p values were 1. Its first 200 were strong at 78.46%, but its last 200 reached 83.59% against 88.84% fresh. Frozen ABC earned 302.89. On the supplementary rotated D map following ABC, U11.5 earned 1,024.50 against 952.81 fresh and 976.13 unrelated, yet held D was only 76.76% versus 85.87% fresh. See the training blocks (private evidence) and variant scores (private evidence).

![Three misses learning curves](U115_THREE_TRANSFER.svg)

![Combined learning curves](U115_TRANSFER.svg)

## What happened during uninterrupted learning?

All rates below describe streams with learning active. Each contains 384 encounters with unannounced changes, held-out timings and no queue reset between skills. Accuracy counts one task-appropriate decision per encounter. Harm counts a bank change accompanied by a transition from correct to incorrect within a stable run. The denominator includes every stable consecutive pair.

| Controller | Immediate | Lag 2 | Lag 4 | Variable 1–5 | Lag-2 bank changes | Lag-2 harm |
|---|---:|---:|---:|---:|---:|---:|
| U11.2 | 80.82% | 61.43% | 61.67% | 61.47% | 26.02% | 8.22% |
| Three | 81.58% | 68.23% | 65.33% | 66.87% | 20.55% | 5.61% |
| Credit | 78.09% | 60.57% | 60.37% | 60.89% | 23.99% | 7.59% |
| U11.5 | 78.38% | 66.86% | 65.37% | 65.98% | 20.85% | 6.08% |
| U11.4 | 81.02% | 62.04% | 61.33% | 61.59% | 25.58% | 8.27% |

Three gained 6.80 points [5.42, 8.15] over U11.2 at lag two and reduced harmful changes by 2.61 points [2.22, 3.01], both adjusted p = .00162. The advantage held at lag four (+3.66 points, p = .00226) and variable lag (+5.40, p = .01868). U11.5 gained 5.43 points [4.01, 6.90] and reduced harm by 2.14 points [1.45, 2.81] against U11.2. Against Three, U11.5's accuracy difference was −1.37 [−2.26, −0.49], 3 wins and 13 losses, adjusted p = .53177. No superiority over Three was established. Credit alone was −0.86 [−1.98, 0.09] against U11.2, p = 1.

Time from change to a correct choice on the modal bank averaged 33.77 actions for U11.2, 31.95 for Three and 32.32 for U11.5, counting unresolved changes and charging 60 for failures. From the later common observable evidence time on 1,994 paired changes, U11.2 needed 30.70 actions and Three 28.51, a descriptive saving of 2.19 [0.97, 3.48]. The registered U11.2 versus U11.5 pair yielded 30.62 and 28.85 actions, adjusted p = 1. Evidence time is a lower bound calculated by the examiner. Details appear in transitions (private evidence), paired times (private evidence) and the descriptive check (private evidence).

![Live switching](U115_SWITCHING.svg)

## Preservation and fixed connections

Three passed 10 of 11 primary statistical comparisons. It preserved isolated acquisition within the registered margins. Its six-task score rose from U11.2's 43.28% to 44.27% from scratch and from 39.22% to 39.98% after ABCD. The latter difference was +0.76 points [−0.50, 2.06]. Only 13/16 seed differences exceeded the −2-point margin, so the adjusted test failed (p = .53177). This is insufficient evidence for preservation under the preregistered rule. Fast reached 46.49% fresh but failed every strict primary history.

U11.5 passed 7 of 12. Isolated D was 84.77% against 87.30% with U11.2, below both the absolute floor and the required statistical evidence for noninferiority. Its six-task scores were 42.66% fresh and 39.49% after ABCD. Fresh noninferiority, transfer against fresh and unrelated, and superiority to Three also failed. All gate decisions (private evidence) · Order thresholds (private evidence) · Mixed-task detail (private evidence).

Three and U11.5 exchanged an average of 135.72 and 133.97 contacts per final primary checkpoint. Both fixed arms had zero exchanges. Relative to their fixed versions Three and U11.5 changed lag-two accuracy by −0.18 and −0.51 points, weakest retained ABC by −0.29 and −3.06 points, and D reward by +7.44 and −10.02. All six adjusted p values were 1. These data establish no independent benefit from rewiring.

## Scope, cost and verification

We used 16 independent seeds, paired histories and nine arms. The lock preceded evaluation. Pointwise 95% intervals use 20,000 bootstrap resamples of seeds. The two-sided sign tests assess consistency relative to each margin. One Holm correction spans 53 entries. The intervals and corrected tests answer different questions. A duplicated secondary latency comparison remains in the correction and is explicitly flagged in [the tables](U115_TABLES.md). The direct Three latency estimate is descriptive only. The 23 primary entries and advancement rule were unaffected.

The local M2 run took 987.63 seconds wall time with six workers, 4,740.02 user and 54.81 system CPU seconds. Maximum reported process RSS was 140.59 MiB, not an aggregate simultaneous memory peak. The cost ledger (private evidence) counts 90,918,072 main simulator actions, 35,599,446 additional actions, 679,320 random-route intervention actions and 901,632 stripped replay checks. The audit rescored 5,376 streams containing 19,020,960 decisions and 112,896 changes.

Checks covered 14,400 checkpoint hashes and all registered statistics (private evidence), the 3,456 histories and causal source indices (private evidence), one clean nine-arm seed (private evidence), six rebuilt historical ledgers (private evidence) and clean aggregate outputs (private evidence). Independent scoring uses the same raw observations. The clean seed is a reproducibility check, not an independent replication cohort. Historical sources and evidence were left intact.

Source archive (private evidence) · Checkpoints (private evidence) · All tests (private evidence) · Protocol lock (private evidence) · Raw hashes (private evidence) · File manifest (private evidence)
