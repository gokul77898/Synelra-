# SYNELRA U11 • Integrated continual learning

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**Stop after the 16-seed diagnostic.** One network reached the required mean accuracy on A, B and C in every order and learned D. Learning D displaced the motor associations for C. Zero of 16 seeds in every order passed the complete retention test. The 100-seed primary run and 20-seed replication remain closed.

## What the same network learned

| Skill | In isolation | After three skills | After D |
| --- | ---: | ---: | ---: |
| A · choice with delayed reward | 91.93% | 89.12% | 88.48% |
| B · opposed alternating rule, first action | 92.25% | 90.65% | 91.35% |
| C · temporal recognition | 93.10% | 92.26% | 29.98% |
| D · held-out cue comparison and action remapping | 88.67% | 26.48% before exposure | 87.43% |

D in isolation is the fresh control. Results after three skills and after D average all six orders within each seed. All held tests use frozen copies of the same complete state at that stage. The [order table](U11_TABLES.md) gives every order, acquisition checkpoint, individual outcome and paired comparison.

![Skill retention by training order](U11_ORDERS.svg)

## Five findings

1. **Three skills were learnable together, with uneven reliability.** All 18 order-by-skill means exceeded 85%, with a minimum of 86.78%. Across the six orders 12–15 of 16 seeds cleared the three final accuracy thresholds. Only 5, 5, 13, 13, 7 and 13 seeds also limited every prior loss to five points. The minimum required count was 14 in each order. Even before D, mean loss of A reached 5.21 points after AB.
2. **Prior experience slowed D learning.** Relative to fresh initialization, mean time to criterion was 2,362.5 versus 2,137.5 actions. The extra 225 actions had a descriptive paired 95% interval of 87.5 to 375. The registered cumulative reward difference was −73.39 [−85.14, −61.44] out of 1,200, Holm p = 0.00137. Related pretraining lost in all 16 seed pairs. Continuing plasticity clearly mattered. The live network earned 903.80 rewards versus 297.03 for its frozen counterpart, Holm p = 0.00137.
3. **A and B survived D. C did not.** After D, C lost 62.28 points [60.47, 64.06] from its pre-D score. C averaged 29.36–30.66% across the six orders. Frozen interventions localized the loss to shared motor weights. The largest mean loss relative to original acquisition reached 64.13 points. The failure analysis (private evidence) explains the distinction between these two loss measures.
4. **Rewiring helped one endpoint.** Matched fixed connectivity earned 878.53 D rewards. U11 gained 25.27 [17.23, 33.31], Holm p = 0.00934. Worst retained ABC accuracy was 87.59% versus 87.62% before D and 29.98% versus 31.10% afterward. The required improvement in retained knowledge failed. Ablations (private evidence)
5. **U11 did not outperform the strongest mixed-task reference.** U11 scored 43.14 on the 100-point macro scale versus 45.47 for Trace, a paired gap of −2.34 points [−3.40, −1.29], Holm p = 0.298. Event scored 45.43, with a corrected significant disadvantage for U11 of 2.29 points, p = 0.00934. All 21 isolated acquisition noninferiority comparisons passed. None of seven mixed superiority comparisons passed.

## D acquisition

![Learning D after different histories](U11_TRANSFER.svg)

D was specified before evaluation. Its two observed cues determine which of the two familiar motor permutations applies at the last action. Training used 1,200 encounters in every branch. Identical initial conditions, task tapes, exploration clocks and trial counts were paired within seed. The held test used a longer delay.

| Prior experience | Cold held | First 200 training | Last 200 training | Final held | Total D reward |
| --- | ---: | ---: | ---: | ---: | ---: |
| ABC in all six orders | 26.48% | 36.35% | 89.92% | 87.43% | 903.80 |
| Fresh | 29.04% | 58.62% | 89.78% | 88.67% | 977.19 |
| Unrelated, equal exposure | 26.76% | 57.41% | 89.94% | 88.67% | 986.62 |
| ABC, frozen throughout D | 26.48% | 24.53% | 24.94% | 26.11% | 297.03 |

The cold difference versus fresh was −2.56 points [−6.80, 1.17]. The first 200 training encounters widened the gap to −22.27 [−24.88, −19.59]. Late training scores converged. The related prior also lost 82.82 cumulative rewards to the exposure-matched unrelated control, Holm p = 0.00137. All live D histories reached two consecutive blocks of at least 85% by the end of training. No frozen history did. The time comparison is descriptive. Cumulative reward was the locked transfer test.

## Switching, cost and verification

Across unfamiliar durations and unpredictable ABC changes, accuracy was 81.85% frozen and 82.24% with learning. The first encounter after a change fell to 21.68% and 21.23% respectively. These scores measure behavior after a switch. They do not estimate a switch detector's sensitivity. Continuing from ABCD into the six-task benchmark yielded 39.07 points.

On the local Apple M2, 12 arms × 16 diagnostic seeds consumed 61,318,512 simulated decisions, 272.86 seconds elapsed and 1,083.11 worker CPU seconds. Peak reported resident memory was 111.41 MiB for one worker, with four workers. This is a per-process high-water mark. Serialized network arrays including padding and projection occupy 368,424 bytes per state. Timing covers the main simulation and archival work, with separate verification, reconstruction and exploratory interventions. The architecture kept 12 spiking neurons, 3,606 motor contacts and four event records.

A clean build reproduced all 12 arms for the first locked seed. Independent checks covered all 5,952 diagnostic state hashes, 1,677,312 held skill trials and all 45 statistical tests. The larger cohorts were conditional on the locked 16-seed decision. Verification and reproduction (private evidence)

Architecture (private evidence) · Methods (private evidence) · Protocol (private evidence) · Historical evidence (private evidence) · [Tables](U11_TABLES.md) · Raw evidence (private evidence) · Private source archive (private evidence) · Checksums (private evidence)
