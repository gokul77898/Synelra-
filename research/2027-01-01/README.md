# SYNELRA — January 1, 2027 research release

Research documentation only. No new source code, model weights, raw files, implementation diffs or checkpoints are included. The original local result manifests for U11.4, U11.5 and U11.6 were checked; prior releases remain unchanged.

| Study | Outcome |
|---|---|
| [U11.4](U114_RESULTS.md) · [tables](U114_TABLES.md) | 70/96 four-skill endpoint passes; related D 969 vs fresh 2,100 actions. Delayed switching failed against three misses. |
| [U11.5](U115_RESULTS.md) · [tables](U115_TABLES.md) | Three misses helped switching and preserved transfer; new credit rule rejected. |
| [U11.6](U116_RESULTS.md) · [tables](U116_TABLES.md) | 77/96 endpoint passes; 62/96 strict histories; only 4/16 seeds passed all primary orders. Related D 919 vs 2,250 actions from scratch. |
| [Tiny Transformer comparison](TRANSFORMER_COMPARISON.md) | Matched exploratory M2 benchmark. SYNELRA 77/96 vs Transformer 0/96 all-four endpoints. Real, repeated measurements; no broad superiority or cost claim. |
| [U12 development status](U12_DEVELOPMENT_STATUS.md) | Historical 51/52 gate, stopped; 84.375% D versus 85% floor. No fresh evaluation. |

[Prior release through U11.3](../2026-12-31/README.md) · [Research dashboard](https://syntrum-research-board.slatestrawberry129.chatgpt.site)

Figures are measured study outputs. Tables give per-order and seed-level summaries, not raw checkpoints. The full research reproducibility bundles are retained privately. Positive transfer on related simulated tasks is supported; robust autonomous continual learning and an independent rewiring or energy benefit remain unproved.
