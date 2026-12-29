# SYNELRA U5.9 · Which neural changes help?

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Stop at the diagnostic gate. Keep U5.5 as the reference.** An examiner with access to future outcomes could select writes that improved delayed reward in the scoring sample. The improvement did not extend reliably to mixed learning or retained performance at the registered margin. No autonomous estimator was built or validated.

Protocol (private record) · Methods (private record) · Causal audit (private record) · Update utility (private record) · [Tables](U59_TABLES.md) · Failure analysis (private record) · Reproduction (private record) · Source (private record) · Manifest (private record)

## How much did choosing the best schedule help?

Each of 16 fresh seeds trained one U55 network for 32,640 real decisions before branching. For each measure the examiner could choose the best of 20 equal-coverage alternatives **after seeing the outcome**. The reference is the average of those same alternatives. The table gives score gains × 100 with 95% paired seed intervals. Only the delayed-reward row of the repeated experiment passed the two-point threshold after Holm correction.

|Outcome|Three of six individual writes|192 writes over 64 cycles|Repeated adjusted p|
|---|---:|---:|---:|
|Live mixed score|0.358 [0.180, 0.557]|0.996 [0.846, 1.147]|1.000|
|Frozen mixed score|0.372 [0.226, 0.523]|0.910 [0.739, 1.102]|1.000|
|Live delayed reward|1.095 [0.604, 1.606]|3.257 [2.731, 3.841]|0.01254|

No seed cleared two points for either mixed endpoint in either regime. The tests address the registered margin. A small positive best-of-20 gain is expected even with noisy outcomes. Using the schedule chosen on live mixed behavior for the separate frozen evaluation left **+0.108 points [−0.114, +0.357]**. Reselecting a winner on every endpoint overstates what one policy can achieve.

![Six primary comparisons](U59_SELECTOR.svg)

## What the prior checkpoints revealed

Eight historical seeds yielded 144 sampled decisions across U55, U57 and U58. Under new encounters with the same rules, 93 native writes were classified as neutral at the chosen resolution and 51 were unresolved. Of the neutral cases, 46 tied on all eight continuations. No individual write reliably exceeded the positive or negative one-point cutoff. Correct routing did change decisions and repeated routing improved stable-cue performance relative to wrong routing. That evidence did not supply reliable labels for beneficial and harmful changes on mixed tasks.

On the fresh seeds, isolated delayed-reward training reached 95.05% on a held D-only stream. Mixed training reached 30.73% on that same probe. Both received 1,200 D encounters per seed. Matched first-decision histories for D and alternating actions required incompatible choices in 1,248 of 1,536 pairs. Information limits coexist with a large gap below attainable performance.

## Scientific verdict

|Question|Finding|
|---|---|
|Can the system identify individually helpful changes?|Unestablished. The intervention sample did not resolve reliable individual benefit or harm.|
|Can it learn to do this autonomously?|No demonstration. The examiner uses future outcomes unavailable during operation.|
|Does selection improve mixed learning enough?|No under the locked criteria. The repeated live gain was under one point.|
|Does it protect old skills?|No reliable evidence from transferring a selected schedule to held performance.|
|Does it outperform simpler rules at equal budgets?|Unproven. The finite schedule experiment failed before a deployable comparison was warranted.|

The necessary condition failed. Phases C–E of candidate development and the 100+20 cohorts were intentionally withheld. No other gates were counted as passes. No change to network size, learning strength, rewards, event memory or production policy was made. Next diagnostic (private record)

## Resources and integrity

Local Apple M2, 8 GiB RAM, three worker processes maximum. The historical interventions took 54.40 s wall and 143.84 s aggregate CPU. The supplementary same-map continuation took 19.72 s wall and 52.16 s CPU. Fresh evaluation took 48.44 s wall and 129.47 s CPU. Together these three successful experiment jobs took 122.56 s wall and 325.47 s CPU. Verification took another 16.96 s wall. Times exclude development, a failed historical reconstruction, smoke jobs, packaging and readability checks. The largest reported process RSS among the three experiment jobs was 127,320,064 bytes. Verification reached 204,341,248 bytes. These are process peaks, not simultaneous machine-wide usage. No power measurement was made.

All 2,000 historical manifest entries passed. Historical raw files stay in their original directories. The new evidence (private record) occupies approximately 288 MiB. Per-seed outcomes (private record) · Statistical tests (private record) · Controls (private record) · Fresh run log (private record) · Source lock (private record)

A clean source rebuild reproduced all 153 arrays and the branch CSV for seed 341100. Recomputing the summary files and both figures from the saved data produced byte-identical outputs. An independent calculation reproduced all 1,440 event classifications. Rebuild log (private record)
