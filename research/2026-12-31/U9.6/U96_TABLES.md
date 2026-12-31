# U9.6 · Numerical record

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

All 16 historical seeds contribute to each mean. Brackets show pointwise 95% intervals. Rates are percentages. Loss and treatment differences are percentage points.

## Isolated frozen performance

| Intervention | Immediate | Three steps | Variable | Variable change from U9.5 | Holm p |
|---|---:|---:|---:|---:|---:|
| U9.5 | 93.75 [93.03, 94.40] | 88.18 [85.64, 90.49] | 69.40 [65.36, 73.05] | — | — |
| Withhold early penalties | 93.75 [93.03, 94.40] | 94.01 [93.49, 94.50] | 94.40 [93.68, 95.18] | 25.00 [21.35, 29.30] | 0.005127 |
| Force source | 93.75 [93.03, 94.40] | 87.01 [83.85, 89.78] | 72.95 [69.40, 76.30] | 3.55 [0.20, 7.88] | 1 |
| Both examiner changes | 93.75 [93.03, 94.40] | 94.01 [93.49, 94.50] | 94.47 [93.72, 95.25] | 25.07 [21.45, 29.33] | 0.005127 |
| Skip zeros | 93.36 [92.61, 94.08] | 94.01 [93.55, 94.43] | 94.24 [93.42, 95.05] | 24.84 [21.19, 29.10] | 0.005127 |
| Random matched | 93.36 [92.58, 94.11] | 41.44 [37.76, 45.21] | 56.97 [53.39, 61.20] | -12.43 [-17.97, -6.22] | 1 |
| Fixed window | 93.36 [92.61, 94.08] | 92.94 [92.25, 93.52] | 93.59 [92.77, 94.40] | 24.19 [20.74, 28.29] | 0.005127 |
| Event | 93.68 [93.03, 94.30] | 90.76 [89.00, 92.09] | 91.21 [89.75, 92.64] | 21.81 [17.74, 26.56] | 0.005127 |
| U9.4 | 93.62 [92.84, 94.34] | 74.41 [64.45, 83.20] | 48.11 [45.15, 51.63] | -21.29 [-26.53, -15.69] | 0.054474 |

## Variable-delay training

Mean return is per 1,200 encounters. First and last columns are success rates in the first and last 200 deliveries. The correction count requires a negative movement on the true source at a scored zero. Distributed Event traces have no unique selected record.

| Condition | First 200 | Last 200 | Return | Source credit | Early decreases | Corrected / failures across seeds |
|---|---:|---:|---:|---:|---:|---:|
| U9.5 | 49.66 | 69.06 | 759.69 | 95.87 | 28,962 | 6,773 / 7,045 |
| Withhold early penalties | 73.97 | 92.91 | 1080.81 | 98.57 | 0 | 1,842 / 1,907 |
| Force source | 51.19 | 71.00 | 768.38 | 98.20 | 28,962 | 6,810 / 6,906 |
| Both examiner changes | 73.78 | 92.91 | 1080.94 | 99.70 | 0 | 1,872 / 1,905 |
| Skip zeros | 65.44 | 92.50 | 1055.81 | 98.06 | 0 | 0 / 2,307 |
| Random matched | 35.09 | 57.25 | 591.75 | 93.17 | 11,505 | 3,566 / 9,732 |
| Fixed window | 67.84 | 92.12 | 1058.38 | 98.08 | 5,218 | 1,072 / 2,266 |
| Event | 49.41 | 89.44 | 947.12 | — | — | — |
| U9.4 | 35.97 | 47.56 | 505.44 | 24.91 | 19,373 | 2,709 / 11,113 |

## Same learned A start

Each branch starts at the original U9.5 checkpoint after A. Each entry gives old A and the subsequent frozen skill. The timing tasks use independent motor maps.

| Intervention | A then B | A then C | A then three | A then variable |
|---|---:|---:|---:|---:|
| U9.5 | 66.93 / 90.23 | 81.97 / 84.44 | 31.51 / 85.68 | 22.85 / 68.52 |
| Withhold early penalties | 66.93 / 90.23 | 85.35 / 93.62 | 34.05 / 94.08 | 24.02 / 94.34 |
| Force source | 80.73 / 91.41 | 82.03 / 87.43 | 33.20 / 87.92 | 23.37 / 70.12 |
| Both examiner changes | 80.73 / 91.41 | 85.48 / 93.75 | 34.05 / 94.08 | 23.96 / 94.34 |
| Skip zeros | 82.55 / 68.88 | 86.07 / 57.16 | 49.80 / 77.28 | 74.28 / 71.22 |
| Random matched | 78.32 / 82.03 | 85.61 / 70.90 | 29.49 / 41.63 | 37.24 / 58.79 |
| Fixed window | 69.27 / 77.99 | 84.96 / 84.51 | 33.79 / 93.29 | 25.07 / 93.42 |

## Frozen skills by training order

The loss is the largest mean drop from acquisition at any following stage of that order. A row passes the score threshold when all three means are at least 85%. The independent five-point forgetting criterion can still fail.

| Intervention | Order | A | B | C | Largest loss | Scores pass |
|---|---|---:|---:|---:|---:|---|
| U9.5 | ABC | 64.52 [55.34, 73.37] | 88.67 [86.78, 90.43] | 86.07 [83.53, 88.74] | 24.28 | no |
| U9.5 | ACB | 65.43 [54.82, 75.07] | 90.49 [88.93, 91.93] | 80.60 [77.54, 83.92] | 23.37 | no |
| U9.5 | BAC | 84.96 [81.64, 87.83] | 83.27 [77.47, 87.96] | 86.98 [84.18, 89.52] | 7.36 | no |
| U9.5 | BCA | 87.57 [82.88, 91.28] | 80.66 [71.22, 87.63] | 84.11 [80.40, 87.43] | 9.38 | no |
| U9.5 | CAB | 70.18 [61.52, 77.99] | 89.97 [88.61, 91.15] | 80.86 [76.82, 84.70] | 18.68 | no |
| U9.5 | CBA | 89.71 [87.57, 91.80] | 80.14 [68.55, 87.24] | 82.68 [79.88, 85.42] | 9.96 | no |
| Withhold early penalties | ABC | 76.95 [67.51, 85.09] | 87.76 [85.87, 89.52] | 94.01 [92.32, 95.51] | 19.08 | no |
| Withhold early penalties | ACB | 77.47 [69.73, 84.18] | 90.10 [88.28, 91.60] | 91.93 [90.62, 93.23] | 16.54 | no |
| Withhold early penalties | BAC | 90.56 [89.39, 91.60] | 72.72 [55.53, 88.54] | 93.62 [91.86, 95.25] | 22.59 | no |
| Withhold early penalties | BCA | 94.01 [93.10, 94.92] | 67.06 [49.02, 82.29] | 91.80 [90.43, 93.16] | 22.98 | no |
| Withhold early penalties | CAB | 75.65 [66.99, 83.14] | 90.43 [89.19, 91.60] | 91.73 [90.23, 93.10] | 18.55 | no |
| Withhold early penalties | CBA | 93.88 [92.97, 94.79] | 73.18 [59.96, 83.66] | 91.99 [90.49, 93.36] | 16.86 | no |
| Force source | ABC | 82.49 [77.99, 86.26] | 90.17 [88.87, 91.41] | 88.35 [86.07, 90.76] | 6.97 | no |
| Force source | ACB | 78.58 [72.79, 83.46] | 91.93 [90.89, 92.90] | 86.00 [83.98, 88.02] | 10.48 | no |
| Force source | BAC | 85.68 [83.01, 88.09] | 89.52 [88.02, 90.82] | 86.91 [84.57, 89.39] | 4.62 | yes |
| Force source | BCA | 90.10 [87.96, 92.19] | 82.75 [72.92, 89.52] | 85.42 [83.01, 87.76] | 9.18 | no |
| Force source | CAB | 82.49 [79.04, 85.16] | 91.80 [90.76, 92.84] | 85.09 [82.81, 87.50] | 6.84 | no |
| Force source | CBA | 89.91 [88.54, 91.08] | 86.85 [84.57, 88.87] | 86.72 [85.03, 88.48] | 4.56 | yes |
| Both examiner changes | ABC | 90.82 [90.04, 91.67] | 90.43 [89.39, 91.47] | 93.82 [92.06, 95.44] | 4.75 | yes |
| Both examiner changes | ACB | 89.06 [88.02, 90.10] | 91.60 [90.43, 92.71] | 91.54 [90.17, 92.84] | 4.95 | yes |
| Both examiner changes | BAC | 90.89 [89.91, 91.80] | 76.69 [60.87, 89.91] | 93.75 [92.06, 95.31] | 17.77 | no |
| Both examiner changes | BCA | 93.88 [92.90, 94.86] | 72.53 [55.53, 87.63] | 91.67 [90.23, 93.10] | 19.40 | no |
| Both examiner changes | CAB | 89.58 [88.61, 90.62] | 91.93 [90.82, 93.03] | 92.12 [90.62, 93.42] | 4.56 | yes |
| Both examiner changes | CBA | 93.75 [92.84, 94.66] | 79.69 [70.83, 86.65] | 92.51 [90.89, 93.88] | 11.78 | no |
| Skip zeros | ABC | 90.95 [90.04, 91.73] | 37.17 [22.20, 51.89] | 55.01 [51.43, 58.66] | 3.06 | no |
| Skip zeros | ACB | 91.99 [90.89, 93.03] | 41.54 [24.48, 58.40] | 54.95 [50.78, 58.79] | 2.80 | no |
| Skip zeros | BAC | 77.41 [61.52, 90.76] | 61.72 [49.28, 71.81] | 57.88 [53.78, 62.30] | 9.24 | no |
| Skip zeros | BCA | 79.75 [63.28, 93.75] | 61.33 [48.76, 71.61] | 55.79 [51.43, 60.29] | 9.11 | no |
| Skip zeros | CAB | 91.67 [90.49, 92.84] | 43.42 [25.65, 61.00] | 52.93 [48.18, 57.42] | 2.54 | no |
| Skip zeros | CBA | 91.67 [87.30, 94.34] | 55.66 [41.73, 68.16] | 53.65 [48.76, 58.20] | 11.46 | no |
| Random matched | ABC | 47.01 [43.29, 51.24] | 81.71 [79.04, 84.24] | 69.08 [66.15, 72.20] | 6.64 | no |
| Random matched | ACB | 47.14 [42.97, 51.76] | 81.05 [77.34, 84.24] | 66.80 [61.91, 71.61] | 6.45 | no |
| Random matched | BAC | 44.08 [40.89, 47.33] | 80.08 [77.41, 82.55] | 68.95 [64.97, 72.92] | 3.39 | no |
| Random matched | BCA | 55.08 [50.59, 59.44] | 79.75 [77.08, 82.29] | 68.68 [65.56, 71.94] | 1.63 | no |
| Random matched | CAB | 47.92 [44.47, 51.37] | 81.05 [78.26, 83.92] | 64.52 [61.85, 67.25] | 5.92 | no |
| Random matched | CBA | 49.22 [45.44, 53.13] | 80.79 [77.99, 83.14] | 65.82 [62.96, 68.75] | 1.82 | no |
| Fixed window | ABC | 80.47 [71.55, 87.30] | 78.26 [75.39, 80.79] | 82.03 [78.97, 84.96] | 16.08 | no |
| Fixed window | ACB | 78.45 [71.48, 84.77] | 78.52 [75.39, 81.58] | 82.55 [79.36, 85.55] | 15.62 | no |
| Fixed window | BAC | 90.69 [89.71, 91.67] | 57.10 [39.52, 72.72] | 83.14 [79.88, 86.59] | 23.31 | no |
| Fixed window | BCA | 94.14 [93.16, 95.05] | 56.12 [39.00, 71.42] | 83.59 [80.86, 86.39] | 23.31 | no |
| Fixed window | CAB | 80.47 [74.41, 85.81] | 77.34 [74.74, 79.95] | 80.47 [77.60, 83.20] | 13.67 | no |
| Fixed window | CBA | 93.88 [92.90, 94.86] | 68.23 [57.55, 76.17] | 81.84 [79.43, 84.11] | 8.79 | no |
| Event | ABC | 87.57 [86.46, 88.54] | 66.02 [63.61, 68.36] | 91.67 [89.52, 93.68] | 5.86 | no |
| Event | ACB | 86.65 [85.22, 87.96] | 66.47 [63.67, 69.40] | 89.32 [87.83, 90.89] | 5.34 | no |
| Event | BAC | 85.94 [83.85, 87.76] | 63.02 [56.84, 67.64] | 93.68 [92.32, 94.92] | 5.86 | no |
| Event | BCA | 90.56 [89.71, 91.34] | 60.87 [51.69, 67.38] | 90.17 [87.76, 92.25] | 5.34 | no |
| Event | CAB | 85.22 [82.75, 87.43] | 67.06 [63.61, 70.77] | 89.39 [87.83, 90.76] | 4.82 | no |
| Event | CBA | 91.28 [89.65, 92.71] | 66.08 [62.24, 69.53] | 89.84 [88.22, 91.47] | 2.34 | no |
| U9.4 | ABC | 81.84 [77.41, 85.81] | 89.00 [87.57, 90.36] | 93.82 [92.32, 95.25] | 5.08 | no |
| U9.4 | ACB | 78.26 [70.51, 84.90] | 90.17 [89.00, 91.28] | 91.54 [89.91, 93.03] | 8.66 | no |
| U9.4 | BAC | 83.85 [80.21, 86.98] | 89.13 [87.70, 90.49] | 93.68 [92.12, 95.12] | 3.78 | no |
| U9.4 | BCA | 89.58 [84.64, 93.10] | 86.07 [83.01, 88.67] | 91.41 [89.78, 92.97] | 4.30 | yes |
| U9.4 | CAB | 84.24 [81.45, 86.72] | 90.23 [89.13, 91.21] | 91.60 [90.10, 93.03] | 6.05 | no |
| U9.4 | CBA | 87.89 [84.90, 90.49] | 88.74 [86.59, 90.43] | 92.25 [90.76, 93.55] | 1.50 | yes |

Full stage matrix (private evidence) · Seed outcomes (private evidence) · All paired tests (private evidence) · Descriptive intervals (private evidence) · Exploratory interventions (private evidence) · Training bins (private evidence)
