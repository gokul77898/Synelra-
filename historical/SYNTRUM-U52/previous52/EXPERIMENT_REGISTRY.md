# Registered evidence

All ranges inclusive. Data under evidence/ in the standalone package. The project includes all statistics and protocols. Each study uses the seed as the paired independent unit. Cohorts in separate columns use different seeds. Conditional hypotheses and exact corrections are in the protocol files and locked analysis code.

| Cycle | Development | Primary | Repetition | Data folders | Lock |
|---|---|---|---|---|---|
| [H](research_temporal/HISTORY_PROTOCOL.md) | 261000 | 260000–099 | fresh historical reproduction | history | history.lock |
| [H2](research_temporal/CORRECTION_PROTOCOL.md) | 261015 | 265000–099 | fresh correction assay | correction | correction.lock |
| [T1 and P1](research_temporal/TEMPORAL_PROTOCOL.md) | 261000–012 | 262000–099 | 263000–099 | final, replication | temporal.lock |
| [T2](research_temporal/CREDIT_PROTOCOL.md) | 266000–005 | 267000–099 | 268000–099 | credit, repeat | credit.lock |
| [P2](research_temporal/RELIABILITY_PROTOCOL.md) | 272000–005 | 273000–099 | 274000–099 | reliability, reliabilityrep | reliability.lock |
| [S1](research_temporal/SERIES_PROTOCOL.md) | 269000–003 and 269010–013 | 270000–099 | 271000–099 | series, seriesrep | series.lock |
| [S2](research_temporal/AMBIGUITY_PROTOCOL.md) | 275000–003 | 276000–099 | 277000–099 | ambiguity, ambiguityrep | ambiguity.lock |
| [S3](research_temporal/CONTEXT_PROTOCOL.md) | 278000–005 | 279000–099 | 280000–099 | context, contextrep | context.lock |
| [S4](research_temporal/SWITCHES_PROTOCOL.md) | 281000–005 | 282000–099 | 283000–099 | switches, switchesrep | switches.lock |
| S5 forecast | 285000 smoke run | unregistered | none | forecastdev | development only |

Statistics use 10,000 bootstrap samples and 99,999 paired random signs plus the identity, Holm within cohort, no cross-cycle adjustment. H specified six tests but named seven individual quantities. Its analysis used the per-seed minimum of the two shared-controller means for a conservative joint positivity test. The individual means are descriptive. That interpretation and the H analysis code were recorded after H execution. H and H2 are mechanism reproductions. The other protocols were locked after pilots before their final runs. Repetitions share code and hardware. No selective seed exclusions. Per-seed CPU timing, held-out probes and accuracy are distinct endpoints.

Pilot records include pilot.log, development.json, predict_dev.json, feedback_dev.json, outcome_dev.json, reset_dev.json, credit_dev.json, development archives and logs. The first S1 compile had a macro collision. The first development summary assumed identical probe keys across task orders and raised KeyError. The corrected build tested every probe after every block on new development seeds. Both the failed source and the four earlier seed archives remain available. Development variants under temporal/v0 and v1 are archival snapshots. Early exploratory console-only probes did not retain every transient or full checkpoint. Their outcomes are excluded from confirmatory statistics.


## Unified research update • 21 December 2026

[U1](research_unified/UNIFIED_PROTOCOL.md) used 292000–292099, with 291000–005, 291010–015 and 291020–022 for development. Isolated hybrid audit 293000–009. [U2](research_unified/GAIN_PROTOCOL.md) used 294000–099, development 291030–035. Both locks, raw evidence references, controls and negative findings are preserved.

## Unified interference study • 21 December 2026

[U2 interference results](research_interference/INTERFERENCE_RESULTS.md) and [next executable diagnostic](research_interference/INTERFERENCE_REPRODUCE.md). 297000–297099 complete. Adaptive eligibility improved recall, failed overall retention and transfer. Retain U1. Raw checkpoints and traces at $HOME/Downloads/SYNTRUM-U2-interference. No background jobs scheduled.


## U3 • 22 December 2026

[Registered U3 results](research_u3/U3_RESULTS.md) and [next executable](research_u3/U3_NEXT_RESEARCH_DIRECTION.md). Primary 310000–310099, independent matched-prior supplement 311000–311099, complete. Full U3 measured motor damage .0558 versus U2 .1020. Navigation and temporal recognition improved but remain below 90% retention. Transfer failed. Do not infer robust multi-skill retention. Raw checkpoints and original manifest in $HOME/Downloads/SYNTRUM-U3. No scheduled work.


## U4 • 22 December 2026

[U4 results](research_u4/U4_RESULTS.md) and [next executable diagnostic](research_u4/U4_NEXT.md). Registered 314000–314099, 100 completed. Online context without preview improved mixed navigation and recall, increased motor interference by 38.5%, and remained sensitive to trial boundaries. Keep U3 as primary baseline. Raw evidence at $HOME/Downloads/SYNTRUM-U4. No scheduled jobs.


## U5 independent tests • 22 December 2026

[U5 results and next diagnostic](research_u5/U5_RESULTS.md). Final 316000–316099. Switch recovery improved but ordinary temporal preservation failed. Utility protection reduced motor damage in A to C but failed acquisition preservation. No candidate promoted. Raw archives at $HOME/Downloads/SYNTRUM-U5. No continuing jobs.


## U5.1 adaptive memory regulation · 22 December 2026

[Results and decision](research_u51/U51_RESULTS.md) · [Protocol](research_u51/U51_PROTOCOL.md) · [Reproduce](research_u51/U51_REPRODUCE.md). 318000–318099, 100 paired seeds, 176 Holm-adjusted contrasts. No promotion. Continuous full passed retention on B and F only. Independent C suffered a false alarm during the longer quiet interval. In exploratory frozen tests disabling attenuation restored C from 29.1% to 80.1%. Keep prior baselines. No pending jobs. Original data and locked binaries remain in $HOME/Downloads/SYNTRUM-U51. Next diagnostic from that folder with the documented Python environment is `python -c 'from duration51 import lengthcheck;print(lengthcheck(318000))'`.

