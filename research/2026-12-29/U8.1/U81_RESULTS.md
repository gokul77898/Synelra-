# SYNELRA U8.1 · Stable context routing

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Keep fixed centers as the reference.** U8.1 protected A's motor weights more effectively but often selected the wrong bank when the timing changed. It missed all six registered joint statistical criteria. No promotion or larger evaluation.

## Matched diagnostic

Sixteen fresh seeds, 371100–371115, each ran the same six controllers or ablations. In this strict sequence A means delayed reward, B is an opposed alternating mapping and C is temporal recognition. Each training block contains 1,200 encounters. After A and B, the examiner returned to A on a frozen copy and independently probed B. Training continued with C from the unchanged AB checkpoint. Each held score uses 96 encounters per seed. No task identifier or change notification entered the router.

|Arm|A before B|A after B|B acquired|C after AB|Mixed macro|
|---|---:|---:|---:|---:|---:|
|U8|93.36%|23.18%|57.36%|92.77%|44.03%|
|Fixed centers|93.36%|82.55%|66.28%|91.99%|44.31%|
|Random routing|47.27%|14.71%|61.72%|40.36%|41.95%|
|U8.1|93.36%|66.41%|64.78%|30.66%|43.62%|

U8.1 frozen A after B had a 95% seed interval of 47.46–81.45%. B acquisition was 60.74–68.55% and C was 26.76–34.64%. The first result varied sharply across seeds. In the separate run-ordered A/B benchmark U8.1 scored 59.99% before C and 59.31% afterward, with C at 49.67%.

## Locked tests

Effects are candidate minus control, in percentage points. Intervals use paired resampling. Standardized effects use the sample SD of paired differences. Each one-sided exact sign test treats ties as non-wins. Holm correction covers all six tests. Success required positive lower interval bounds and adjusted p below .05 for both outcomes against all three controls. Mean-based bootstrap intervals and seed-win tests can disagree, especially when a few seeds have large effects.

|Outcome against control|Difference [95% interval]|dz|Wins / 16|Adjusted p|
|---|---:|---:|---:|---:|
|A vs U8|+43.23 [23.76, 61.00]|1.11|11|.4202|
|B vs U8|+7.42 [4.23, 10.68]|1.09|13|.0638|
|A vs fixed|−16.15 [−35.55, 0.72]|−0.43|10|.6817|
|B vs fixed|−1.50 [−4.43, 1.37]|−0.24|6|1|
|A vs random|+51.69 [31.32, 70.12]|1.27|12|.1920|
|B vs random|+3.06 [−1.56, 7.81]|0.31|8|1|

## What failed

Only 0.35% of B decisions used A's bank under U8.1, compared with 5.26% with fixed centers. Restoring the earlier motor array left U8.1's A score unchanged. Forcing its A training bank recovered 92.97%. C used the fourth bank for 99.36% of training, then selected the third bank for 98.96% of scored held decisions. Forcing the fourth bank recovered 93.10%. The failure analysis (private record) includes a separate timing intervention and explains why these examiner scores cannot count as autonomous success.

## Mixed tasks and transfer

In the [complete tables](U81_TABLES.md), strict preA, afterB and seqB are the three A/B measurements above. seqA, seqBend and seqC are the final frozen retests after C. The run-ordered benchmark reports the pair before and after C and the score of C alone. In the original six-task table A–G follow the historical convention of navigation, recall, temporal recognition, delayed reward, alternation F and allocation G. The macro averages return divided by 24 and the five rates. Its U8.1 interval was 42.24–44.94%.

Relevant experience raised combined-task joint opening success from 8.90% to 16.11%, a descriptive gain of 7.21 points [4.25, 10.40]. Unrelated experience reached 9.33% and misleading experience 2.47%. Cold columns show separate 384-encounter frozen passes. The first encounter alone succeeded in 1/16 related and 2/16 fresh runs. The live gain minus the frozen gain was +1.61 points [−1.69, 5.16]. Mean total reward favored scratch, 838.52 versus 702.20, because later actions also earn rewards. The result supports limited reuse on familiar mappings. Faster adaptation and general superiority remain unproven.

## Execution and evidence

The M2 diagnostic took 89.31 s wall time and 235.99 CPU seconds including system time. Reported maximum process RSS was about 512 MiB, not a simultaneous sum across workers. U8.1 averaged 2.30 CPU seconds per seed across branches before compression. Verification separately took 73.55 s. The study verified 1,824 checkpoints and a clean single-seed rebuild matched all 679 archived arrays. All 200 historical U8 checksums passed. No primary or replication cohort was run.

The prelocked statistics script omitted a metric argument for the control and stopped before producing contrasts. One-line correction (private record) supplies the same metric used on the candidate. The locked original remains intact. No controller, data, hypothesis, test or threshold changed. A separate checker verified the six results against the per-seed files.

Protocol (private record) · Mechanism (private record) · Source changes (private record) · Reproduction (private record) · Exact tests (private record) · Seed scores (private record) · Intervals (private record) · Raw checkpoints (private record) · Source (private record) · Checksums (private record)
