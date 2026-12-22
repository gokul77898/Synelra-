# Registered evidence

All ranges inclusive. Data under evidence/ in the standalone package. The project includes all statistics and protocols. Each study uses the seed as the paired independent unit. Cohorts in separate columns use different seeds. Conditional hypotheses and exact corrections are in the protocol files and locked analysis code.

| Cycle | Development | Primary | Repetition | Data folders | Lock |
|---|---|---|---|---|---|
| [H](HISTORY_PROTOCOL.md) | 261000 | 260000–099 | fresh historical reproduction | history | history.lock |
| [H2](CORRECTION_PROTOCOL.md) | 261015 | 265000–099 | fresh correction assay | correction | correction.lock |
| [T1 and P1](TEMPORAL_PROTOCOL.md) | 261000–012 | 262000–099 | 263000–099 | final, replication | temporal.lock |
| [T2](CREDIT_PROTOCOL.md) | 266000–005 | 267000–099 | 268000–099 | credit, repeat | credit.lock |
| [P2](RELIABILITY_PROTOCOL.md) | 272000–005 | 273000–099 | 274000–099 | reliability, reliabilityrep | reliability.lock |
| [S1](SERIES_PROTOCOL.md) | 269000–003 and 269010–013 | 270000–099 | 271000–099 | series, seriesrep | series.lock |
| [S2](AMBIGUITY_PROTOCOL.md) | 275000–003 | 276000–099 | 277000–099 | ambiguity, ambiguityrep | ambiguity.lock |
| [S3](CONTEXT_PROTOCOL.md) | 278000–005 | 279000–099 | 280000–099 | context, contextrep | context.lock |
| [S4](SWITCHES_PROTOCOL.md) | 281000–005 | 282000–099 | 283000–099 | switches, switchesrep | switches.lock |
| S5 forecast | 285000 smoke run | unregistered | none | forecastdev | development only |

Statistics use 10,000 bootstrap samples and 99,999 paired random signs plus the identity, Holm within cohort, no cross-cycle adjustment. H specified six tests but named seven individual quantities. Its analysis used the per-seed minimum of the two shared-controller means for a conservative joint positivity test. The individual means are descriptive. That interpretation and the H analysis code were recorded after H execution. H and H2 are mechanism reproductions. The other protocols were locked after pilots before their final runs. Repetitions share code and hardware. No selective seed exclusions. Per-seed CPU timing, held-out probes and accuracy are distinct endpoints.

Pilot records include pilot.log, development.json, predict_dev.json, feedback_dev.json, outcome_dev.json, reset_dev.json, credit_dev.json, development archives and logs. The first S1 compile had a macro collision. The first development summary assumed identical probe keys across task orders and raised KeyError. The corrected build tested every probe after every block on new development seeds. Both the failed source and the four earlier seed archives remain available. Development variants under temporal/v0 and v1 are archival snapshots. Early exploratory console-only probes did not retain every transient or full checkpoint. Their outcomes are excluded from confirmatory statistics.
