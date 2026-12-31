# SYNELRA U10.2 — Learning from actual causal consequences

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**The long-horizon examiner improved future decisions and total reward over immediate learning on 16 fresh seeds. The preregistered sufficiency test ended at Stage 2.** The examiner passed 10 of 14 required comparisons. Its training signal required simulating all four legal alternatives and observing up to 12 subsequent decisions. Autonomous causal learning remains an open question. Preregistered protocol (private evidence) · [Full tables](U102_TABLES.md)

## Which rewards could the probing action change?

The original U10.1 audit reproduced byte for byte. It assigned 54.79% of absolute synaptic change to a reward already determined by the preceding action, 36.56% to later encounters and 8.64% to subsequent decisions in the same B encounter. U10.2 then branched at 53,760 actual probe checkpoints. Each of the 215,040 main branches executed one of four legal actions and selected every subsequent action through the neural controller under matched randomness.

Of the 55,101 historical update occasions, **1,410** coincided with a payment that varied between the four actions. Those occasions accounted for **2.03%** of absolute synaptic change. Five were in a later encounter. On 935 responsive occasions the original action earned zero while another action would have earned a reward. These counts are conditional on each matched state and random stream. Counterfactual analysis (private evidence) · Effect distributions (private evidence)

## Did correcting credit improve behavior?

Each fresh seed supplied one common starting network, 13,200 closed-loop training actions per arm and 8,160 frozen evaluation actions per arm. The five tests covered ordinary timing, unfamiliar delays, reversed associations, misleading cues and unresolvable probes. The registered subsequent accuracy gives equal weight to all five tests. Total reward includes all probe outcomes.

| Training rule | Subsequent accuracy | Total reward | Reward outside probe positions |
|---|---:|---:|---:|
| U10.1 delayed credit | 56.34% | 3,018.00 | 2,792.13 |
| Immediate learning | 57.12% | 3,072.25 | 2,836.94 |
| Examiner removes payment-insensitive updates | 56.33% | 3,016.38 | 2,791.19 |
| Examiner assigns measured effects at ages 1–3 | 56.35% | 3,018.31 | 2,792.63 |
| Immediate and examiner-assigned delayed credit | 57.33% | 3,085.88 | 2,848.75 |
| Long-horizon examiner | **58.49%** | **3,157.25** | **2,915.19** |

For the long-horizon examiner versus immediate learning, the paired improvement was **+1.37 percentage points** in subsequent accuracy (95% bootstrap interval +0.12 to +3.74) and **+85.00 rewards** (+8.50 to +230.00). Both two-sided sign tests had Holm-adjusted p = .00659. Of the 85 additional rewards, 78.25 came outside the probe positions. On identical historical proposals, filtering reduced absolute synaptic movement by 97.97% while subsequent accuracy moved from 57.29% to 57.30%. Causal ablations (private evidence) · All fresh comparisons (private evidence)

The examiner's advantage was uneven. Thirteen seeds improved on both outcomes versus immediate learning. Median gains were +0.165 percentage points and +11 rewards. One seed accounted for 1,145 of the 1,360 additional rewards across the cohort. Its ordinary held B openings improved from 7/96 to 60/96, while A openings fell from 86/96 to 78/96. Swapping just the learned motor modulation into the immediate learner's frozen state recovered 55.25 of the 85 additional rewards on average. Per-seed outcomes (private evidence) · State and weight interventions (private evidence)

![Paired outcomes and seed-level gains](U102_EFFECTS.svg)

## Decision and verification

Immediate learning was the highest-scoring simple reference. Before evaluating fresh seeds, this study adopted the stronger requirement of superiority on both endpoints against all seven controls, with an accuracy margin of 0.20 percentage points and a total reward margin of four. The long-horizon examiner missed the corrected comparisons for subsequent accuracy against U10.1 delayed credit, finite decay and the short window. It also missed total reward against finite decay. The frozen retrieval, continual training, transfer and larger replication stages were conditional on passing this gate. Stopping decision (private evidence) · Failure analysis (private evidence)

The independent scorer verified 416 checkpoint hashes, 2,323,200 training actions, 2,872,320 held actions across both panels, 7,828,458 branch steps and both families of 56 corrected comparisons. A clean rebuild reproduced all 192 raw files, with measured CPU excluded from comparisons of timing-bearing CSVs. The before and after checks agreed on 3,361 historical manifest entries. The fresh batch took 36.11 seconds wall time and 140.53 worker CPU seconds on the local Apple M2. Verification (private evidence) · Clean rebuild (private evidence)

Methods and equations (private evidence) · [Learning curves](U102_CURVES.svg) · Raw evidence (private evidence) · Source archive (private evidence) · Reproduction guide (private evidence) · SHA-256 manifest (private evidence)
