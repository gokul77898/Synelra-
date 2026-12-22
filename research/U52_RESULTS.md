# U5.2 — memory continuity and temporal credit assignment

**Reported completed December 22, 2026.** 100 fresh evaluation seeds plus 20 independent replication seeds. Earlier controllers preserved and network size unchanged. Overall objectives failed.

## Matched comparison

| Metric | U5.1 comparator | U5.2 | Target | Result |
|---|---:|---:|---:|---|
| Unexpected switch detection | 0.85% | 26.41% | 80% | Miss |
| False-positive detection | 2.31% | 6.59% | <5% | Miss |
| Delayed reward after switching | 27.85% | 38.66% | 80% | Miss |
| Independent temporal recognition | 28.80% | 66.77% | 80% | Miss |
| Premature fourth-step suppression | 100% | 0% | Reduced | Met |
| Correct credit on clean delays | 0% | 100% | 90% | Met |
| Correct credit with competing cues | 0% | 0% | 90% | Miss |

These U5.1 values are the U5.2 matched comparator, distinct from the original U5.1 evaluation. The post-switch reward gain did not survive statistical correction in replication. Mixed temporal recognition and delayed recall deteriorated.

## Frozen retrieval experiment

| Intervention | Temporal accuracy |
|---|---:|
| Original U5.1 | 28.80% |
| Remove one erroneous suppression event | 70.68% |
| Reversible inhibition | 75.21% |
| Selective inhibition | 78.59% |
| Disable regulation entirely | 81.47% |

With learned synaptic weights frozen, changing transient regulation substantially improved accuracy. This replicates the earlier U5.1 exploratory finding and supports a specific retrieval failure: the network can retain useful information yet suppress access to it. It does **not** establish that all forgetting is retrieval failure or that disabling regulation solves all tasks.

## Distinguishing reward causes

The original 26.4% stored delayed-reward action result was traced to a recording defect: U5.1 logged the action at reward arrival rather than the earlier responsible action. U5.2 recovered the responsible event across tested clean delays from 1 to 256 steps.

Adding an equally salient cue made credit assignment select the distractor every time. Thus, accurate clean-trial recording is not proof of causal learning. The mechanism appears to depend on recency and sensory salience. The next phase must demonstrate actual reward-dependent acquisition with competing experiences and evaluator-only ground truth.

## Reported integrity checks

- 120 independent seeds.
- 138 corrected statistical comparisons per cohort.
- 4,080 checkpoint hashes.
- 1,680 frozen trajectory and label-removal checks.
- 240 raw experimental archives verified.
- Peak monitored process-tree memory below 800 MiB.
- A missing shuffled-feedback control was discovered, collected separately using the original seeds and criteria, and documented along with the original failure logs.

## Limits

No claim of universal retention, genuine causal discrimination, positive transfer, new field-level algorithm, or lower cost relative to Transformers follows. Curated [U5.2 source and reports](../historical/SYNTRUM-U52/) are public; the original source ZIP, raw checkpoints and experiment evidence are not public. The above values are reported rather than independently reproduced here.

See [U5.3 proposed protocol](U53_PROTOCOL.md).
