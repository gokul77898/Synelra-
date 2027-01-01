# SYNELRA U11.4 · Positive transfer survived, reliable switching failed

**Stop after the diagnostic.** A/B/C experience made D faster to learn. The network often retained all four skills, but no order reached the required 14/16 reliable histories. A simple rule based on three missed payments beat the proposed routing mechanism on delayed streams in all 16 seeds. Keep U11.2 as the primary reference.

The private registration (private evidence) and code lock (private evidence) preceded the fresh runs. All 16 seeds, ten arms and 24 permutations completed locally on the M2. **9/25 primary statistical tests passed**. The 100-seed primary study and 20-seed replication were withheld under the stopping rule. No candidate was selected after testing.

## Can one network retain four skills?

At each endpoint all four probes used the same complete checkpoint, including transient state. Frozen final accuracy across the six primary histories per seed averaged **A 90.22%** [88.81, 91.62], **B 88.15%** [86.69, 89.69], **C 91.62%** [90.66, 92.53] and **D 88.53%** [85.37, 91.25]. Intervals are pointwise 95% seed bootstrap intervals. The averages obscure large single-history failures.

| Controller | All four final ≥85% /96 | Full preservation gate /96 | Same seeds passing six orders /16 |
|---|---:|---:|---:|
| U11.2 | 76 | 39 | 1 |
| U11.3 | 59 | 44 | 3 |
| Three consecutive misses | 71 | 49 | 2 |
| U11.4 | 70 | 38 | 1 |
| U11.4 fixed contacts | 72 | 42 | 1 |

The full test covers acquisition and every retest, including the loss from initial acquisition and the separate drop across D. Five seeds reached the final-score requirement in all six orders when earlier tests are ignored. Seed 1929299522 was the only one satisfying every requirement in all six. The matched U11.2 score of 76/96 comes from this new cohort. Historical 92/96 and 88/96 were different cohorts.

| Order | Lowest pre-D mean | Lowest final mean | Lowest individual final | Largest mean loss | Strict /16 |
|---|---:|---:|---:|---:|---:|
| ABCD | 88.02% | 87.89% | 43.75% | 4.43 pp | 4 |
| ACBD | 89.58% | 89.06% | 44.79% | 4.04 pp | 9 |
| BACD | 84.57% | 86.46% | 25.00% | 5.08 pp | 5 |
| BCAD | 83.92% | 86.07% | 76.04% | 5.92 pp | 7 |
| CABD | 88.61% | 89.32% | 82.29% | 4.36 pp | 7 |
| CBAD | 86.07% | 83.20% | 27.08% | 3.65 pp | 6 |

![Retention across six primary orders](U114_RETENTION.svg)

**Literal reverse DCBA** ended at 93.75%, 86.46%, 80.21% and 77.67% for A through D. One of 16 cleared the four final thresholds and none cleared the common preservation criterion. Across all 24 orders, 108/384 histories cleared all final thresholds and 55/384 passed the common criterion, versus 114/384 and 56/384 under U11.2. The worst individual final skill over all orders was 4.17%. [All orders](U114_TABLES.md) · Every seed and skill (private evidence) · Primary histories (private evidence).

## Does A/B/C help D?

**Yes, on this benchmark.** With equal D exposure, earlier experience cut time to two consecutive ≥85% training blocks by 1,131 actions versus fresh [863, 1,391] and 1,000 versus equally exposed unrelated experience [772, 1,219]. These paired time estimates are descriptive. Registered inference used cumulative reward and reward above frozen continuation.

| Prior | Correct in first 200 | Actions to criterion, capped | Censored | Reward /1,200 |
|---|---:|---:|---:|---:|
| Related | 83.23% | 968.75 | 0/96 | 1,071.34 |
| Fresh | 55.38% | 2,100.00 | 0/16 | 969.81 |
| Unrelated | 57.41% | 1,968.75 | 0/16 | 983.38 |
| Related, frozen | 24.42% | 3,600.00 | 96/96 | 302.51 |

The related prior earned **101.53 more rewards** than fresh [82.41, 119.17] and **87.97 more** than unrelated [71.01, 103.73]. Both Holm p = .00122. Subtracting each prior's frozen reward left gains of 5.36 points [2.77, 8.46], Holm p = .0161, and 9.07 [5.44, 12.97], Holm p = .00122. All related histories met the training criterion at least once. Seven later failed the held D test.

Under the registered alternative D map after ABC, related experience earned 1,079.62 rewards versus 967.19 fresh and 987.31 unrelated. Differences were +112.44 [91.94, 129.94] and +92.31 [69.19, 111.00], both Holm p = .0161. The advantage survived swapping output labels. The environment still shares the cue structure and component maps, so this result is specific to related tasks. These tests establish transfer within U11.4. They do not demonstrate more transfer than U11.2, which earned 1,070.79 rewards.

![D acquisition at matched exposure](U114_TRANSFER.svg)

## Switching with learning active

| Feedback | Policy | Correct | Harmful changes | Actions from change | Actions from common evidence |
|---|---|---:|---:|---:|---:|
| Immediate | U11.2 | 78.76% | 0.98% | 36.31 | 31.35 |
| Immediate | U11.4 | 79.03% | 0.99% | 35.83 | 30.87 |
| Two actions late | U11.2 | 61.12% | 7.85% | 34.42 | 31.00 |
| Two actions late | U11.4 | 61.55% | 7.89% | 34.27 | 30.74 |

With immediate feedback the paired savings were 0.48 actions from the change [0.26, 0.71] and 0.48 from common evidence [0.26, 0.73], both Holm p = .192. With delayed feedback they were 0.14 [−0.35, 0.67] and 0.26 [−0.29, 0.83], both Holm p = 1. Harm rose descriptively by 0.008 and 0.040 points, respectively. Neither increase is statistically established. The required safety improvement failed. Delayed accuracy rose by 0.44 points [0.01, 0.87], with 11 wins and 5 losses. The paired sign test gave Holm p = 1. A positive pointwise mean interval alone does not pass the joint test.

Three consecutive missed payments achieved **66.86%** delayed accuracy with **5.29%** harmful changes. U11.4 trailed by 5.31 points [−6.83, −3.94], Holm p = .00122. U11.3 reached 58.62% with 12.64% harm. Pairwise evidence times depend on both observed trajectories. For U11.4, 64 immediate and 63 delayed changes out of 2,388 per condition had no observable distinction before the run ended. They remain in accuracy and onset recovery. Failed or truncated recoveries cost 60 decisions. Individual changes (private evidence) · Paired latencies (private evidence).

![Live delayed switching and recovery](U114_SWITCHING.svg)

## Other registered checks

- Isolated A/B/C/D reached 93.68%, 89.65%, 94.21% and 87.43%. All four matched U11.2 exactly in held accuracy and passed the −5 point noninferiority checks.
- The fresh six-task macro was 43.66% versus 43.79% for U11.2 and 47.02% for Fast, the highest matched macro. Against Fast the difference was −3.36 points [−4.39, −2.32], Holm p = .0161. Fast failed four-skill retention. After ABCD, U11.4's mixed macro was 40.99%. No mixed superiority test passed.
- U11.4 exchanged 135.82 contacts per primary endpoint on average and changed 271.27 mask bits. FixedMask changed none. U11.4 minus FixedMask was +0.14 points for the weakest retained ABC skill, −1.67 for D and −4.20 rewards. All three Holm p = 1. No independent rewiring benefit is established.

## Evidence and cost

The registered run took 722.01 seconds wall time, 3,727.95 user and 36.85 system CPU seconds. Maximum reported process RSS was 141.73 MiB. This is a per-process high-water mark. Simultaneous machine-wide peak was not sampled. Six workers executed 101,030,760 main and 32,773,260 additional matched actions, 680,364 frozen intervention actions and 901,632 stripped-input verification actions. Counts reflect prefix sharing. The historical investigation, pilot, clean reproduction and report checks are outside this timing.

Independent checks reconstructed 3,840 training histories, D acquisition including censored outcomes, 4,032 streams, 100,296 transitions and all 40 corrected comparisons. All 13,120 registered checkpoint hashes matched. A clean rebuild reproduced all 5,864 arrays and ten deterministic ledgers for seed 1935589529. Verification (private evidence) · Clean seed (private evidence) · Resource detail (private evidence).

Methods (private evidence) · Causal analysis (private evidence) · Failure analysis (private evidence) · [Statistical tables](U114_TABLES.md) · Reproduction (private evidence) · Source package (private evidence) · Raw data (private evidence) · Checksums (private evidence)
