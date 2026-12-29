# SYNELRA U8 · Can selective motor pathways preserve competing skills?

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Decision — stop after the fresh diagnostic.** Eleven of 18 required comparisons passed. The candidate acquired a strong third skill and reused earlier motor knowledge on a composition test. It failed to keep conflicting skills reliably available in the same autonomous learner. Retain U6.1 and U5.5 as historical references. No primary or replication seeds were opened.

## The decisive result

When trained exclusively on delayed reward A and then the opposing alternation rule B, U8 fell from **92.19% to 25.65%** on A. Every B decision used A's existing bank. Forcing that same bank during the frozen return still gave 25.65%. Restoring its earlier motor weights and mask recovered **92.25%** while leaving the later shared state in place. This exploratory intervention (private record) localizes the main strict-sequence failure to the motor associations that were modified as the learned context moved.

## Registered diagnostic

Development used 364000–002. Sixteen fresh seeds 365100–115 were paired across 16 arms. Estimates below use 95% seed bootstrap intervals. The local protocol (private record) and controller lock (private record) required every test to clear both its interval margin and a one-sided Holm-corrected sign test. Seven failed. The two reserved cohorts of 100 and 20 require unanimous passage.

|Outcome|U8 result|Decision|
|---|---|---|
|Old pair correct after C|59.38% [56.64, 61.88]|Below 80%|
|Third skill C|91.86% [90.04, 93.62]|Above 70%|
|Additional loss after C|0.29 points, versus 11.46 and 12.66 for U6.1 and U6.2|Both relative loss tests passed|
|Old A and B versus U6.1|−0.52 [−5.01, +3.78] and +9.77 [+4.62, +14.58] points|Only B cleared the −2 point margin|
|Mixed macro versus U5.5 and U6.1|−6.79 [−8.69, −4.84] and +1.08 [−0.92, +3.01] points|Neither advantage established|
|Composition versus scratch|+8.51 [+7.31, +9.72] points|Passed on joint opening accuracy|
|Switching latency versus U6.2|3.93 [3.53, 4.33] extra decisions|Exceeded one extra decision|
|Conditional false departures|0.031% [0, 0.077]|Below 5%|
|Joint score versus seven controls|75.62%, versus 78.96% with locked centers and 76.74% without rewiring|Passed five, failed these two|

![Frozen and mixed scores](U8_PERFORMANCE.svg)

The pair test alternates runs of A and B before temporal C. The pair already scored only 59.67% before C. The strict A then B result above answers a different question. On the six-skill historical stream, U8 scored 43.15% mixed and 35.61% after sequential training. Mixed U5.5 reached 49.94%, U6.1 42.07%, U6.2 45.59% and U7 41.34%. The macro combines normalized navigation return and five task scores. It is not a probability of solving a whole task.

The composition test required both openings to succeed. Related experience reached 17.82% versus 9.31% from scratch. Most of that difference was already present with learning frozen. The advantage did not extend to total payoff. Likewise, stable routing and a low false departure rate coexisted with poor responses immediately after changes.

## Evidence and execution

- Historical replay and verification (private record) and modular feasibility (private record). Four historical diagnostic seeds supported a shared representation with examiner-selected banks. No expansion was needed for this bounded test.
- Mechanism and equations (private record) and architecture (private record). Twelve spiking cells, four preallocated motor banks, 3,606 active motor contacts and four event slots. Learning changes which banks are used and how their weights develop.
- All benchmarks and adjusted tests (private record), retention (private record), routing (private record), transfer (private record) and rewiring (private record). Contact turnover showed no reliable benefit.
- Per-seed measurements (private record), paired effects and adjusted probabilities (private record), intervals (private record), [learning curves](U8_CURVES.svg) and raw checkpoints (private record).
- Fresh diagnostic on the local Apple M2 used 259.23 seconds wall time, 678.62 user and 5.64 system CPU seconds. Largest reported process RSS was 222 MiB, not an aggregate of simultaneous workers. U8 averaged 2.16 CPU seconds per seed across branches before compression. This timing excludes development, historical replay, clean rebuild and post-test audit.
- Reproduction (private record), incremental source archive (private record), study checksums (private record). All 4,864 diagnostic checkpoint hashes verified. The clean rebuild matched 1,453 selected arrays. This is an internal reproducibility check. No independent replication or superiority claim is warranted.
