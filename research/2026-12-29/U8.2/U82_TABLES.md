# Matched fresh diagnostic · 16 seeds

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

Scores are percentages unless specified. Seed-level measurements (private record) · Intervals (private record) · All timing cells (private record)

## Strict sequence

| Arm | Initial A | Return A | New B | Final A | Final B | Final C | A bank during B |
|---|---|---|---|---|---|---|---|
| U8 | 91.08 | 19.27 | 56.84 | 19.53 | 56.38 | 91.54 | 100.00 |
| U8.1 | 91.08 | 73.76 | 63.54 | 74.80 | 62.89 | 31.45 | 0.58 |
| Fixed centers | 91.08 | 78.19 | 63.28 | 77.67 | 62.83 | 92.19 | 5.62 |
| Event only | 91.08 | 84.24 | 67.25 | 85.35 | 67.19 | 93.03 | 2.66 |
| U8.2 | 91.08 | 82.29 | 65.49 | 64.45 | 64.19 | 88.67 | 2.46 |
| Random | 53.26 | 12.50 | 62.30 | 13.61 | 59.51 | 41.41 | 24.99 |

## Alternating runs of A and B before C

| Arm | Pair before | Pair after | C |
|---|---|---|---|
| U8 | 59.86 | 59.51 | 92.97 |
| U8.1 | 52.08 | 51.86 | 41.41 |
| Fixed centers | 61.30 | 60.97 | 92.90 |
| Event only | 63.15 | 62.37 | 94.21 |
| U8.2 | 59.08 | 53.81 | 87.30 |
| Random | 38.54 | 37.30 | 41.60 |

## Six mixed tasks

| Arm | Navigation return | Recall | Temporal | Delayed | Alternation | Resources | Macro |
|---|---|---|---|---|---|---|---|
| U8 | 1.803 | 44.50 | 47.72 | 26.11 | 89.04 | 51.15 | 44.34 |
| U8.1 | 1.147 | 47.30 | 45.12 | 25.52 | 88.42 | 51.35 | 43.75 |
| Fixed centers | 1.703 | 46.65 | 47.72 | 25.46 | 88.60 | 51.48 | 44.50 |
| Event only | 1.594 | 50.55 | 52.28 | 24.48 | 87.35 | 50.87 | 45.36 |
| U8.2 | 0.776 | 46.78 | 52.54 | 26.24 | 88.10 | 51.09 | 44.66 |
| Random | -0.595 | 41.18 | 45.38 | 22.72 | 90.26 | 51.61 | 41.44 |

## Composition and switching

| Arm | Related frozen | Fresh frozen | Related live | Fresh live | Unrelated | Wrong | Gain pp | Switch openings | Lag in steps |
|---|---|---|---|---|---|---|---|---|---|
| U8 | 16.42 | 5.97 | 14.55 | 8.22 | 8.56 | 2.64 | 6.33 | 37.43 | 7.096 |
| U8.1 | 13.79 | 5.97 | 13.92 | 8.22 | 7.41 | 2.08 | 5.70 | 37.70 | 4.442 |
| Fixed centers | 6.25 | 5.97 | 6.30 | 8.22 | 8.19 | 2.23 | -1.92 | 45.57 | 7.196 |
| Event only | 8.41 | 5.97 | 8.90 | 8.22 | 7.85 | 2.08 | 0.68 | 43.16 | 6.883 |
| U8.2 | 7.29 | 5.97 | 7.76 | 8.22 | 8.59 | 2.78 | -0.46 | 35.42 | 8.925 |
| Random | 6.95 | 5.91 | 6.38 | 7.44 | 6.41 | 1.35 | -1.06 | 35.22 | 12.000 |

## Strict frozen examiner intervention

| Arm | A native | A forced | B native | B forced | C native | C forced |
|---|---|---|---|---|---|---|
| U8 | 19.27 | 19.27 | 56.84 | 56.84 | 91.54 | 91.54 |
| U8.1 | 73.76 | 89.65 | 63.54 | 63.54 | 31.45 | 92.84 |
| Fixed centers | 78.19 | 80.08 | 63.28 | 63.80 | 92.19 | 94.47 |
| Event only | 84.24 | 87.37 | 67.25 | 67.25 | 93.03 | 93.03 |
| U8.2 | 82.29 | 87.17 | 65.49 | 65.49 | 88.67 | 74.61 |
| Random | 12.50 | 11.91 | 62.30 | 60.29 | 41.41 | 42.64 |

## Distinguishable stress cells

| Arm | Same bank | Unique match | Autonomous | One choice forced | Stream forced |
|---|---|---|---|---|---|
| U8 | 73.27 | 26.31 | 44.86 | 51.11 | 51.12 |
| U8.1 | 34.90 | 34.90 | 35.06 | 77.27 | 77.09 |
| Fixed centers | 62.93 | 62.93 | 56.78 | 74.03 | 73.94 |
| Event only | 72.43 | 72.43 | 60.40 | 76.41 | 76.25 |
| U8.2 | 72.49 | 54.25 | 61.84 | 64.70 | 64.64 |
| Random | 25.83 | 17.60 | 38.79 | 38.90 | 38.89 |

## U8.2 timing conditions · all

| Pattern | Same bank | Unique match | Native | One choice forced | Stream forced |
|---|---|---|---|---|---|
| base | 79.45 | 63.32 | 69.70 | 67.47 | 67.47 |
| novel | 83.94 | 68.42 | 71.29 | 68.77 | 68.73 |
| long | 83.81 | 68.45 | 71.25 | 68.55 | 68.58 |
| jitter | 82.47 | 66.78 | 70.64 | 68.12 | 68.08 |
| gap | 79.64 | 63.95 | 69.79 | 67.77 | 67.82 |
| repeat | 54.69 | 33.38 | 52.89 | 66.82 | 66.64 |
| distractor | 48.22 | 20.12 | 36.37 | 48.09 | 47.94 |
| switch | 35.09 | 30.40 | 35.42 | 65.56 | 65.56 |

## U8.2 timing conditions · identified

| Pattern | Same bank | Unique match | Native | One choice forced | Stream forced |
|---|---|---|---|---|---|
| base | 80.89 | 64.42 | 70.32 | 67.39 | 67.43 |
| novel | 85.00 | 69.23 | 71.69 | 68.70 | 68.66 |
| long | 84.93 | 69.31 | 71.67 | 68.46 | 68.48 |
| jitter | 83.74 | 67.77 | 71.19 | 68.06 | 68.02 |
| gap | 81.08 | 65.05 | 70.43 | 67.76 | 67.81 |
| repeat | 55.45 | 33.88 | 53.32 | 66.86 | 66.66 |
| distractor | 48.98 | 20.62 | 36.72 | 48.07 | 47.92 |
| switch | 59.83 | 53.23 | 49.92 | 65.65 | 65.56 |

## U8.2 timing conditions · ambiguous

| Pattern | Same bank | Unique match | Native | One choice forced | Stream forced |
|---|---|---|---|---|---|
| base | 3.12 | 0.00 | 35.16 | 72.92 | 70.83 |
| novel | 3.12 | 0.00 | 30.73 | 70.83 | 70.83 |
| long | 3.12 | 0.00 | 32.55 | 70.31 | 70.31 |
| jitter | 4.02 | 0.89 | 35.68 | 71.91 | 71.91 |
| gap | 3.65 | 0.52 | 34.22 | 69.90 | 69.90 |
| repeat | 8.50 | 2.57 | 34.58 | 73.11 | 73.74 |
| distractor | 6.51 | 0.78 | 37.24 | 72.40 | 72.40 |
| switch | 4.36 | 2.55 | 18.12 | 65.19 | 65.25 |

Pattern means weight families equally within each seed. The switch row is one A/B stream. For ambiguous cases, only available families enter. The registered aggregate weights each of the 19 non-base cells equally. Forced-stream outcomes are measured on the same encounter indices classified from native history. Their later feedback can differ.

## Registered tests

Values are in raw units. Reuse and latency are sign reversed so larger values always favor U8.2.

| Test | Estimate | 95% low | 95% high | Margin | dz | Wins | Holm p | Pass |
|---|---|---|---|---|---|---|---|---|
| retainA | 0.82292 | 0.77799 | 0.86263 | 0.85 | -0.30472 | 8 | 1 | 0 |
| acquireB | 0.65495 | 0.63802 | 0.67122 | 0.7 | -1.309 | 1 | 1 | 0 |
| acquireC | 0.88672 | 0.82487 | 0.93424 | 0.85 | 0.31455 | 14 | 0.031357 | 0 |
| routing | 0.54252 | 0.40253 | 0.68066 | 0.9 | -1.243 | 0 | 1 | 0 |
| lowReuse | -0.024596 | -0.043477 | -0.01097 | -0.01 | -0.41948 | 8 | 1 | 0 |
| mixedGain | 0.0016357 | -0.010741 | 0.014162 | 0 | 0.062715 | 8 | 1 | 0 |
| preserveA | -0.038634 | -0.054959 | -0.023638 | -0.02 | -0.56365 | 5 | 1 | 0 |
| preserveB | 0.0013021 | -0.031576 | 0.03418 | -0.02 | 0.30906 | 11 | 1 | 0 |
| preserveC | 0.048177 | 0.013672 | 0.078125 | -0.02 | 0.99598 | 13 | 0.1489 | 0 |
| preserveD | 0.0078125 | -0.033854 | 0.048828 | -0.02 | 0.3202 | 10 | 1 | 0 |
| preserveF | -0.0049371 | -0.011068 | 0.0026584 | -0.02 | 1.0344 | 15 | 0.0041504 | 1 |
| preserveG | -0.0039062 | -0.01671 | 0.0086806 | -0.02 | 0.6066 | 11 | 1 | 0 |
| transfer | -0.0045573 | -0.027995 | 0.015951 | 0 | -0.099 | 7 | 1 | 0 |
| preserveTransfer | -0.061523 | -0.095215 | -0.029622 | -0.02 | -0.60313 | 6 | 1 | 0 |
| switch | -0.10156 | -0.13411 | -0.069661 | -0.02 | -1.1978 | 2 | 1 | 0 |
| latency | -1.7292 | -2.5126 | -0.94167 | -1 | -0.43699 | 5 | 1 | 0 |

