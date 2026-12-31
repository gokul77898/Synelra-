# U9.9 · Numerical results

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

All 16 previously evaluated seeds are included. Percentages are means. Brackets give unadjusted 95% paired-seed bootstrap intervals. Loss and damage are percentage points. The worst cell and maximum loss can arise in different orders. Seeds count networks passing the three numerical requirements in all orders. Orders count final accuracy alone. See each cell (private evidence), raw opportunities (private evidence) and individual reliability (private evidence).

| Condition | Old skills | New skills | Mean final minimum | Worst | Largest loss | New damage | Orders / 6 | Seeds / 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Native | 79.45 [75.99, 82.71] | 88.42 [87.00, 89.65] | 71.23 [64.98, 76.99] | 64.52 ABC/A | 24.28 ABC/A | 0.00 AB/B | 0 | 0 |
| Examiner veto | 84.70 [82.69, 86.49] | 82.44 [77.47, 86.79] | 70.51 [60.63, 79.06] | 62.83 CAB/B | 6.64 BCA/B | 27.15 CAB/B | 0 | 1 |
| Examiner redirect | 83.81 [81.70, 85.80] | 84.33 [80.64, 87.69] | 72.24 [64.11, 79.35] | 68.95 ACB/B | 10.81 BCA/B | 21.55 ACB/B | 1 | 0 |
| Random veto | 81.24 [78.79, 83.67] | 88.85 [87.87, 89.83] | 75.26 [71.39, 78.94] | 70.31 ABC/A | 18.49 ABC/A | 1.37 BAC/C | 0 | 0 |
| Uniform reduction | 80.58 [77.82, 83.21] | 86.96 [85.07, 88.65] | 73.18 [68.32, 77.71] | 70.64 ACB/A | 18.16 ACB/A | 8.20 CAB/B | 0 | 0 |
| Timing only | 83.03 [78.48, 87.11] | 92.59 [91.88, 93.23] | 72.93 [63.76, 81.16] | 67.06 BCA/B | 22.98 BCA/B | 1.04 AB/B | 0 | 1 |
| Timing + veto | 84.53 [80.17, 88.32] | 82.95 [77.28, 88.50] | 60.96 [44.81, 76.06] | 50.91 ABC/B | 22.79 BCA/B | 38.80 CAB/B | 0 | 1 |
| Event | 79.99 [78.59, 81.13] | 83.36 [82.49, 84.20] | 64.89 [61.84, 67.51] | 60.87 BCA/B | 5.86 BA/B | 24.02 ACB/B | 0 | 0 |
| Grouped U9.1 | 78.31 [76.05, 80.70] | 80.88 [80.02, 81.72] | 56.81 [53.35, 60.09] | 25.72 ACB/C | 9.44 CBA/B | 60.03 BAC/C | 2 | 0 |
| U9.3 selective | 78.54 [75.30, 81.68] | 80.91 [79.93, 81.88] | 56.87 [52.01, 61.78] | 27.08 ACB/C | 9.90 CAB/A | 59.64 BAC/C | 1 | 0 |

## All frozen post-block measurements

Percent accuracy. Reading down a column follows every acquisition and return. Shared prefixes occur once.

| Prefix | Skill | Native | Examiner veto | Examiner redirect | Random veto | Uniform reduction | Timing only | Timing + veto | Event | Grouped U9.1 | U9.3 selective |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | A | 88.80 | 88.80 | 88.80 | 88.80 | 88.80 | 94.01 | 94.01 | 91.99 | 93.16 | 93.29 |
| AB | A | 66.93 | 88.15 | 84.57 | 71.29 | 73.50 | 74.93 | 91.21 | 86.13 | 88.02 | 88.35 |
| AB | B | 90.23 | 68.36 | 74.15 | 90.17 | 85.03 | 89.19 | 51.56 | 67.45 | 89.39 | 89.71 |
| ABC | A | 64.52 | 88.93 | 84.51 | 70.31 | 71.55 | 76.95 | 90.89 | 87.57 | 89.32 | 89.26 |
| ABC | B | 88.67 | 67.64 | 73.44 | 88.48 | 82.29 | 87.76 | 50.91 | 66.02 | 88.41 | 88.35 |
| ABC | C | 86.07 | 85.09 | 82.75 | 87.43 | 86.85 | 94.01 | 93.49 | 91.67 | 93.88 | 93.62 |
| AC | A | 81.97 | 86.33 | 85.22 | 82.23 | 82.10 | 91.08 | 91.21 | 88.80 | 90.23 | 90.23 |
| AC | C | 84.44 | 84.38 | 87.17 | 85.55 | 86.91 | 93.88 | 93.88 | 91.47 | 25.72 | 27.28 |
| ACB | A | 65.43 | 88.28 | 82.94 | 75.46 | 70.64 | 77.47 | 91.21 | 86.65 | 87.24 | 86.98 |
| ACB | C | 80.60 | 82.55 | 84.51 | 83.40 | 85.09 | 91.93 | 91.60 | 89.32 | 25.72 | 27.08 |
| ACB | B | 90.49 | 68.82 | 68.95 | 90.30 | 86.00 | 90.10 | 51.69 | 66.47 | 89.71 | 88.93 |
| B | B | 90.04 | 90.04 | 90.04 | 90.04 | 90.04 | 90.04 | 90.04 | 66.21 | 90.23 | 90.36 |
| BA | B | 82.68 | 83.92 | 83.66 | 82.42 | 77.86 | 67.45 | 67.51 | 60.35 | 81.90 | 82.16 |
| BA | A | 89.71 | 89.06 | 89.58 | 89.91 | 88.93 | 93.95 | 93.95 | 89.84 | 93.88 | 93.55 |
| BAC | B | 83.27 | 84.24 | 83.33 | 83.59 | 78.97 | 72.72 | 72.72 | 63.02 | 89.19 | 83.40 |
| BAC | A | 84.96 | 86.26 | 85.74 | 84.70 | 84.05 | 90.56 | 90.56 | 85.94 | 90.69 | 90.10 |
| BAC | C | 86.98 | 86.98 | 85.48 | 85.61 | 86.65 | 93.62 | 93.42 | 93.68 | 26.95 | 27.34 |
| BC | B | 88.87 | 89.26 | 89.13 | 88.80 | 88.74 | 88.74 | 88.93 | 65.30 | 89.00 | 89.00 |
| BC | C | 86.91 | 84.44 | 85.61 | 87.37 | 86.65 | 93.75 | 93.82 | 92.32 | 93.68 | 93.42 |
| BCA | B | 80.66 | 83.40 | 79.23 | 81.32 | 85.68 | 67.06 | 67.25 | 60.87 | 86.85 | 81.90 |
| BCA | C | 84.11 | 82.42 | 82.94 | 84.90 | 83.53 | 91.80 | 91.86 | 90.17 | 91.41 | 91.34 |
| BCA | A | 87.57 | 90.23 | 89.97 | 89.58 | 87.30 | 94.01 | 94.01 | 90.56 | 93.23 | 93.10 |
| C | C | 87.11 | 87.11 | 87.11 | 87.11 | 87.11 | 93.95 | 93.95 | 91.28 | 62.89 | 65.82 |
| CA | C | 80.40 | 84.24 | 83.40 | 80.34 | 80.08 | 91.34 | 91.47 | 89.19 | 60.74 | 63.54 |
| CA | A | 88.87 | 89.19 | 89.52 | 90.43 | 88.54 | 94.21 | 94.21 | 90.04 | 92.90 | 93.10 |
| CAB | C | 80.86 | 84.44 | 83.92 | 80.79 | 80.60 | 91.73 | 91.93 | 89.39 | 61.85 | 64.45 |
| CAB | A | 70.18 | 88.74 | 85.09 | 77.80 | 76.89 | 75.65 | 91.60 | 85.22 | 86.59 | 83.20 |
| CAB | B | 89.97 | 62.83 | 80.01 | 89.91 | 81.77 | 90.43 | 51.63 | 67.06 | 89.26 | 88.93 |
| CB | C | 83.20 | 85.22 | 85.09 | 83.20 | 83.33 | 92.12 | 92.12 | 89.91 | 60.94 | 64.71 |
| CB | B | 90.10 | 90.30 | 90.17 | 90.10 | 90.17 | 90.04 | 90.04 | 68.42 | 90.30 | 90.36 |
| CBA | C | 82.68 | 84.64 | 85.09 | 82.55 | 82.81 | 91.99 | 92.19 | 89.84 | 60.55 | 64.52 |
| CBA | B | 80.14 | 85.94 | 86.85 | 80.79 | 82.75 | 73.18 | 76.43 | 66.08 | 80.86 | 85.09 |
| CBA | A | 89.71 | 89.58 | 88.61 | 89.78 | 88.74 | 93.88 | 93.68 | 91.28 | 91.60 | 91.54 |

## First motor-induced losses

Among 16 seeds per row. The decision index starts at zero and refers to the incoming training block. The median includes only crossings. Flagged means the earlier-response examiner identified a conflict at that write. Rescue requires strict improvement for the old skill and no decline on any other, from the same edited state under autonomous routing. Final removes the same write at the third block endpoint.

| Stage | Earlier | First drops | Median step | Flagged | Rescue at block end | Rescue at final |
|---|---|---:|---:|---:|---:|---:|
| AB | A | 15 | 2 | 14 | 7 | 6 |
| ABC | A | 13 | 9 | 13 | 11 | 11 |
| ABC | B | 7 | 3 | 5 | 4 | 4 |
| AC | A | 12 | 3.5 | 12 | 8 | 7 |
| ACB | A | 12 | 23 | 10 | 7 | 7 |
| ACB | C | 13 | 4 | 10 | 8 | 8 |
| BA | B | 6 | 3.5 | 6 | 4 | 3 |
| BAC | B | 0 | — | 0 | 0 | 0 |
| BAC | A | 10 | 3.5 | 9 | 2 | 2 |
| BC | B | 4 | 10 | 3 | 1 | 1 |
| BCA | B | 7 | 41 | 3 | 2 | 2 |
| BCA | C | 11 | 2 | 9 | 4 | 4 |
| CA | C | 14 | 10.5 | 11 | 7 | 7 |
| CAB | C | 0 | — | 0 | 0 | 0 |
| CAB | A | 15 | 2 | 13 | 8 | 8 |
| CB | C | 13 | 3 | 9 | 4 | 5 |
| CBA | C | 0 | — | 0 | 0 | 0 |
| CBA | B | 10 | 16 | 9 | 5 | 5 |

## Comparisons specified in advance

Difference is first minus second in points. Weak is the average over six within-seed final order minima. W / T / L counts paired wins, ties and losses. Holm corrects all 45 exact two-sided sign tests together.

| First | Second | Metric | Difference [95% CI] | W / T / L | Raw p | Holm p |
|---|---|---|---:|---:|---:|---:|
| Examiner veto | Native | old | 5.25 [3.41, 7.17] | 15 / 0 / 1 | 0.000518799 | 0.0228271 |
| Examiner veto | Native | new | -5.98 [-10.30, -2.24] | 3 / 0 / 13 | 0.0212708 | 0.701935 |
| Examiner veto | Native | weak | -0.73 [-6.16, 4.36] | 10 / 0 / 6 | 0.454498 | 1 |
| Examiner veto | Random veto | old | 3.46 [2.12, 4.88] | 14 / 1 / 1 | 0.000976562 | 0.0390625 |
| Examiner veto | Random veto | new | -6.41 [-11.11, -2.26] | 2 / 1 / 13 | 0.00738525 | 0.251099 |
| Examiner veto | Random veto | weak | -4.75 [-12.14, 1.92] | 8 / 0 / 8 | 1 | 1 |
| Examiner veto | Uniform reduction | old | 4.12 [2.71, 5.64] | 15 / 0 / 1 | 0.000518799 | 0.0228271 |
| Examiner veto | Uniform reduction | new | -4.52 [-7.87, -1.56] | 3 / 0 / 13 | 0.0212708 | 0.701935 |
| Examiner veto | Uniform reduction | weak | -2.67 [-9.29, 3.28] | 10 / 0 / 6 | 0.454498 | 1 |
| Examiner veto | U9.3 selective | old | 6.16 [3.40, 9.10] | 14 / 0 / 2 | 0.00418091 | 0.163055 |
| Examiner veto | U9.3 selective | new | 1.53 [-3.15, 5.67] | 11 / 0 / 5 | 0.210114 | 1 |
| Examiner veto | U9.3 selective | weak | 13.64 [4.86, 22.01] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner veto | Grouped U9.1 | old | 6.39 [3.77, 9.18] | 14 / 0 / 2 | 0.00418091 | 0.163055 |
| Examiner veto | Grouped U9.1 | new | 1.56 [-3.53, 6.09] | 11 / 0 / 5 | 0.210114 | 1 |
| Examiner veto | Grouped U9.1 | weak | 13.69 [3.49, 23.25] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner veto | Event | old | 4.71 [2.80, 6.43] | 14 / 0 / 2 | 0.00418091 | 0.163055 |
| Examiner veto | Event | new | -0.92 [-5.39, 3.05] | 10 / 0 / 6 | 0.454498 | 1 |
| Examiner veto | Event | weak | 5.62 [-3.69, 13.91] | 11 / 0 / 5 | 0.210114 | 1 |
| Examiner redirect | Native | old | 4.36 [2.70, 6.16] | 15 / 0 / 1 | 0.000518799 | 0.0228271 |
| Examiner redirect | Native | new | -4.09 [-7.50, -1.03] | 5 / 0 / 11 | 0.210114 | 1 |
| Examiner redirect | Native | weak | 1.01 [-3.70, 5.81] | 11 / 0 / 5 | 0.210114 | 1 |
| Examiner redirect | Random veto | old | 2.57 [1.39, 3.82] | 14 / 0 / 2 | 0.00418091 | 0.163055 |
| Examiner redirect | Random veto | new | -4.51 [-8.29, -1.10] | 6 / 0 / 10 | 0.454498 | 1 |
| Examiner redirect | Random veto | weak | -3.02 [-8.79, 2.33] | 9 / 1 / 6 | 0.607239 | 1 |
| Examiner redirect | Uniform reduction | old | 3.23 [1.82, 4.71] | 14 / 0 / 2 | 0.00418091 | 0.163055 |
| Examiner redirect | Uniform reduction | new | -2.63 [-5.28, -0.16] | 6 / 0 / 10 | 0.454498 | 1 |
| Examiner redirect | Uniform reduction | weak | -0.93 [-6.12, 4.11] | 10 / 0 / 6 | 0.454498 | 1 |
| Examiner redirect | U9.3 selective | old | 5.28 [2.28, 8.43] | 13 / 0 / 3 | 0.0212708 | 0.701935 |
| Examiner redirect | U9.3 selective | new | 3.42 [-0.11, 6.59] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | U9.3 selective | weak | 15.38 [8.14, 22.42] | 13 / 0 / 3 | 0.0212708 | 0.701935 |
| Examiner redirect | Grouped U9.1 | old | 5.51 [2.72, 8.45] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | Grouped U9.1 | new | 3.46 [-0.53, 7.07] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | Grouped U9.1 | weak | 15.43 [6.61, 23.73] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | Event | old | 3.83 [1.77, 5.79] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | Event | new | 0.98 [-2.60, 4.20] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | Event | weak | 7.36 [-1.28, 14.84] | 12 / 0 / 4 | 0.0768127 | 1 |
| Timing + veto | Timing only | old | 1.51 [0.33, 3.10] | 15 / 0 / 1 | 0.000518799 | 0.0228271 |
| Timing + veto | Timing only | new | -9.64 [-15.14, -4.18] | 3 / 1 / 12 | 0.0351562 | 0.984375 |
| Timing + veto | Timing only | weak | -11.97 [-20.03, -4.45] | 5 / 1 / 10 | 0.301758 | 1 |
| Timing only | Native | old | 3.57 [0.99, 5.99] | 13 / 0 / 3 | 0.0212708 | 0.701935 |
| Timing only | Native | new | 4.17 [3.27, 5.12] | 16 / 0 / 0 | 3.05176e-05 | 0.00137329 |
| Timing only | Native | weak | 1.69 [-4.37, 7.30] | 12 / 0 / 4 | 0.0768127 | 1 |
| Examiner redirect | Examiner veto | old | -0.89 [-2.03, 0.00] | 5 / 1 / 10 | 0.301758 | 1 |
| Examiner redirect | Examiner veto | new | 1.89 [-0.40, 4.43] | 11 / 0 / 5 | 0.210114 | 1 |
| Examiner redirect | Examiner veto | weak | 1.74 [-2.16, 6.20] | 9 / 0 / 7 | 0.803619 | 1 |

## Supplemental B training from identical protected checkpoints

These comparisons follow the failed gate. They cannot change the decision. Every arm starts from the veto checkpoint immediately before B, using the identical held tests. New bank means one that the prior training blocks never used.

| Stage | B intervention | B | Earlier skills | Never used a new bank / 16 |
|---|---|---:|---:|---:|
| AB | Examiner veto | 68.36 | 88.15 | 4 |
| AB | Native | 90.23 | 66.93 | 0 |
| AB | Random veto | 90.17 | 71.29 | 0 |
| AB | Uniform reduction | 85.03 | 73.50 | 0 |
| AB | Examiner redirect | 74.15 | 84.57 | 3 |
| CB | Examiner veto | 90.30 | 85.22 | 0 |
| CB | Native | 90.10 | 83.20 | 0 |
| CB | Random veto | 90.10 | 83.20 | 0 |
| CB | Uniform reduction | 90.17 | 83.33 | 0 |
| CB | Examiner redirect | 90.17 | 85.09 | 0 |
| ACB | Examiner veto | 68.82 | 85.42 | 4 |
| ACB | Native | 90.17 | 77.25 | 0 |
| ACB | Random veto | 90.56 | 79.75 | 0 |
| ACB | Uniform reduction | 85.74 | 80.01 | 0 |
| ACB | Examiner redirect | 68.88 | 83.63 | 4 |
| CAB | Examiner veto | 62.83 | 86.59 | 5 |
| CAB | Native | 90.04 | 77.67 | 0 |
| CAB | Random veto | 89.52 | 82.00 | 0 |
| CAB | Uniform reduction | 81.45 | 81.38 | 0 |
| CAB | Examiner redirect | 89.58 | 84.11 | 0 |
