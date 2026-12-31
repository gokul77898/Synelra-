# SYNELRA U10.1 · Can the network learn to seek useful evidence?

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**No reliable behavioral gain from this rule. Stop before integration.** A shared second action revealed the missing context in every clean paired case. The autonomous rule did change motor decisions, but it did not outperform matched random exploration or simple immediate learning on later decisions or net reward. No seed cleared all comparisons. No 100-seed or replication cohort was run.

Protocol (private evidence) · Feasibility (private evidence) · Equations (private evidence) · [Tables](U101_TABLES.md) · Causal audit (private evidence) · Reproduction (private evidence) · Source (private evidence) · Checksums (private evidence)

## What proved feasible

The archived U10 examiner knew both payoff maps but selected the same response for either hidden case at the same cue. The opening itself has a balanced 50% ceiling on identical paired histories. After an opening zero, the examiner separated 620/620 training pairs and 595/595 held pairs before the third decision. On historical frozen checkpoints, a common response calibrated from observed second-payoff variance matched the examiner on all 96 seed/order combinations. Later B accuracy improved from 87.48% to 91.34% and reward outside those probes increased from 496.32 to 516.73. These were separate unmixed held streams with extra offline calibration, not autonomous learning results.

The historical isolation screen then used mixed streams and the native BCA checkpoints. The original zero-reward screen gave 33.66% separation for disabled versus 42.61% for ordinary immediate learning. Checking both possible opening payoffs identified some already informative zeros. On the genuinely matched ambiguous subset, scores were 28.72% and 38.24%. The examiner improved later B accuracy over uniform probing, 88.80% versus 82.55%. Thus there was both a trainable action preference and room to improve. Neither pilot result clears the fresh gate.

## Locked fresh test

16 new seeds, 13 arms, identical decisions available per arm. Outcomes average across the held, timing-shifted, reversed, misleading and unresolvable conditions. Each seed had 13,200 isolated training decisions and 8,160 test decisions per arm after common pretraining. Subsequent accuracy averages the five tape accuracies equally. Reward totals sum all five tapes. Direct reward counts every second action.

| Condition | Subsequent accuracy | Total reward | Direct reward | Reward outside probes |
|---|---:|---:|---:|---:|
| Native and both disabled copies | 57.26% | 3,076.06 | 229.56 | 2,846.50 |
| Uniform at every second position | 57.55% | 2,959.88 | 96.12 | 2,863.75 |
| Matched random | 57.67% | 3,101.44 | 230.56 | 2,870.88 |
| Immediate eligibility | 58.02% | 3,130.81 | 240.19 | 2,890.62 |
| **Delayed U10.1** | **57.29%** | **3,078.31** | **230.31** | **2,848.00** |
| Privileged examiner | 58.91% | 3,299.81 | 358.44 | 2,941.38 |

Compared with matched random, the paired difference in later accuracy was **−0.39 percentage points** [−1.32, +0.33]. Total reward changed by **−23.13** [−84.94, +24.44] and nonprobe reward by **−22.88** [−77.50, +18.75]. Each Holm-adjusted p was 1.00. Against immediate eligibility, later accuracy was −0.74 points [−1.20, −0.31] with adjusted sign p = .272. These results do not establish superiority or equivalence.

**3/27 requirements passed**, all for gross reward against constant actions. None of the later-decision or nonprobe comparisons passed. The average fraction of clean ambiguous pairs separated across held, timing and reversal was 32.54%. Zero of 16 seeds approached the 90% criterion. Two seeds reached 75% in at least one 200-encounter training block, compared with six for immediate reinforcement. The per-seed record (private evidence) includes every failure.

![Observed training and paired test results](U101_CURVES.svg)

## Why it failed

Of all absolute delayed changes, 54.79% followed A payments that were already determined before the probing action, and 36.56% crossed into a later encounter. The rule can reward a probe for something it could never have changed. On ordinary held trials it increased pair separation from 34.55% to 37.46% over native while subsequent accuracy went from 84.68% to 83.82%. Reversing the payoff maps also showed why even perfect information can fail to improve a frozen motor policy. See the causal audit (private evidence) for the update counts and control interventions.

## Evidence and cost

The source rebuild matched all 249 deterministic outputs selected for comparison, including 224 raw files. Replaying 4,442,880 isolate steps without simulator metadata matched all recorded traces and endpoints. The independent scorer reconstructed the 1,697,280 held actions and all 27 paired tests. The fresh execution (private evidence) took 22.94 seconds wall time and 82.99 worker CPU seconds on the local Apple M2 with four workers. Maximum reported single-worker RSS was 118.0 MiB. This excludes compilation, earlier stages and verification. Reproduction and data dictionary (private evidence)
