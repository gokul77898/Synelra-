# SYNELRA U8.2 · Autonomous retrieval under unfamiliar timing

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Keep fixed centers as the reference.** U8.2 recovered much of the temporal recognition lost by U8.1. It also damaged an earlier motor skill while learning C. Only **1 of 16** preregistered criteria passed, preserving alternation within tolerance. The 100-seed primary and 20-seed replication cohorts remain unused.

## Matched fresh diagnostic

Sixteen independent seeds (381100–381115) ran all six arms. Training observations, clocks, initial conditions and budgets were paired across controllers. Actions can change the subsequent experience. Strict A is delayed reward, B is a conflicting alternating mapping, C is temporal recognition. Each skill was trained for 1,200 encounters. A and B were tested on frozen copies after B. C was evaluated after the strict A → B → C sequence.

|Outcome|U8.1|Fixed centers|Simple event|U8.2 [95% interval]|Target|
|---|---:|---:|---:|---:|---:|
|A retention|73.76%|78.19%|84.24%|82.29% [77.80, 86.26]|≥85%|
|B acquisition|63.54%|63.28%|67.25%|65.49% [63.80, 67.12]|≥70%|
|C acquisition|31.45%|92.19%|93.03%|88.67% [82.49, 93.42]|≥85%|
|Unique correct routing on identified stress cases|34.90%|62.93%|72.43%|54.25% [40.25, 68.07]|≥90%|
|A bank reuse during B|0.58%|5.62%|2.66%|2.46% [1.10, 4.35]|≤1%|
|Mixed macro|43.75%|44.50%|45.36%|44.66% [43.12, 46.12]|Superior to fixed|
|Related transfer in points|+5.70|−1.92|+0.68|−0.46 [−2.80, +1.60]|Positive and preserved|

![Performance by arm](U82_PERFORMANCE.svg)

The mean for C exceeded 85% and its Holm-adjusted sign probability was .0314. The interval extended below 85%, so it failed the locked two-part criterion. The mixed macro difference was +0.16 percentage points [−1.07, +1.42], adjusted p=1. Navigation fell from 1.703 to 0.776. Switch opening success fell from 45.57% to 35.42% and historical latency rose from 7.20 to 8.93 decisions. No meaningful overall gain was established.

## What the causal tests showed

- **Historical reproduction.** All five requested parent measurements matched, including 66.41% A and 30.66% C, 92.97% and 93.10% under examiner selection, and 0.35% pathway reuse. The fresh cohort above is separate.
- **Timing.** C achieved 88.41% under reserved unfamiliar lengths. The router was vulnerable to extra events. On distinguishable B encounters with repeated cues, a one-choice examiner intervention lifted 20.95% to 64.74%. For C with distractors, the same intervention left performance poor.
- **Storage.** A dropped from 82.29% after B to 64.45% after C. C training used A's bank 46.21% of the time. Restoring just the earlier A motor array and mask returned A to 84.11%. Forcing A's bank without restoring the weights yielded only 66.73%.
- **Ambiguity.** Matched initial A/B observations produced identical decisions. With balanced opposite mappings the first-choice ceiling was 50%. The examiner separated 1,063 ambiguous from 28,121 distinguishable non-base encounters for U8.2. Original benchmark decisions were never removed. The causal analysis (private record) covers ranking, collisions, exact-state interventions and their limits.

## Integrity and cost

Each of the 96 seed-arm runs used 138,384 training decisions across independent branches. The local M2 diagnostic took 87.33 s wall time and 231.64 CPU seconds. Reported peak process RSS was 514 MiB, excluding a sum across workers. Timing probes took 30.76 s, corrected diagnostic replay 45.07 s and full checkpoint verification 90.51 s. These phases partly overlapped. No larger model was built.

All 371 historical checksum entries and 1,824 diagnostic checkpoints passed verification. Observations and scalar rewards reproduced the training states without task labels. Independent checks covered 202,752 timing encounters across arms and 245,313 label-free U8.2 timing decisions. A clean rebuild reproduced 679 training and 420 timing arrays on one seed. This is an internal reproducibility check. A trace-buffer repair (private record) changed only diagnostic action records. All registered comparisons were byte-identical before and after the fix.

## Evidence

Methods and equations (private record) · Protocol (private record) · [All controllers, six tasks and corrected statistics](U82_TABLES.md) · Failure analysis (private record) · Exact tests (private record) · Per-seed data (private record) · Timing probes (private record) · Confidence intervals (private record) · Reproduction (private record) · Source (private record) · Checkpoints (private record) · Checksum manifest (private record)
