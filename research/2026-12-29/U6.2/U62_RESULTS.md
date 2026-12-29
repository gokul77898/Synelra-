# U6.2 switched sooner, but failed the advancement gate

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Keep U6.1 as the reference.** Seven of fifteen preregistered requirements passed. The 16 independent diagnostic seeds are the full authorized evaluation after this failure. No 100-seed primary or 20-seed replication was launched. No coefficients were changed after registration.

![Performance](U62_PERFORMANCE.svg)

|Measure|U6.1|U6.2|Finding|
|---|---:|---:|---|
|Decisions from evidence to first decoded hit|6.99|2.95|Improved, fixed decay took 1.71 and threshold took 2.27|
|Stable false departures|0.08%|0.52%|Below 5% but more frequent|
|Controlled first choices|66.93%|65.76%|Preservation unresolved|
|Third skill|35.81%|41.08%|Improvement uncertain|
|Old pair after third skill|54.10%|51.92%|Preservation failed|
|Persistent mixed macro|46.46%|48.96%|Gain +2.50 points [1.13, 3.82] did not reliably clear +2|
|Persistent cumulative return|1314.46|1442.27|Gain +127.81 [108.87, 146.80]|
|Original mixed macro|42.35%|45.66%|Passed preservation|

The strongest supported result is faster post-evidence routing versus U6.1, disabled revision and temporally randomized revision. Stable false alarms, persistent return, original-order preservation and early reward versus disabled also passed. The other eight comparisons failed. Periodic reset lost on average but its corrected comparison missed significance. Early reward versus randomized revision also missed. Confidence intervals are pointwise bootstrap intervals across seeds. The gate additionally requires Holm-corrected sign tests against the registered margins.

The simplest fast trace won the latency comparison among autonomous routed models. It also preserved more old behavior numerically, while its persistent macro and return lagged U6.2. The mixed return gain mainly reflects alternation. Navigation and persistent recall declined. Motor transplants implicate interference in both grouped and common contacts. A successful routing signal alone cannot protect those weights. The most informative next comparison would hold the motor mixer fixed while contrasting fast decay with adaptive revision and isolate reward writes to the two groups.

## Scope and verification

The Apple M2 run took 138.72 seconds elapsed, 370.31 user and 1.93 system CPU seconds across the experiment, at most three workers. Maximum reported process RSS was 110,608,384 bytes, not aggregate machine usage. U62 averaged 1.85 measured CPU seconds per seed versus 1.83 for U61 across arms' probes and training, excluding shared setup and archive compression. See execution log (private record).

The 192 seed-arm combinations supplied 768 hashed checkpoints. Verification replayed frozen streams, recalculated scores and latency, and checked Holm probabilities against all 65,536 sign patterns. U62 training on 32 mixed tapes reproduced full state from recorded observations, clocks and feedback with world labels removed. All checks used the existing local simulators. This is internal verification, without independent external replication.

Methods (private record) · Protocol (private record) · [All tables](U62_TABLES.md) · Switching (private record) · Causal interventions (private record) · Shared knowledge (private record) · Retention (private record) · Reproduction (private record) · Corrected tests (private record) · Source (private record)
