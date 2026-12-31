# SYNELRA U11.1 · Can one learner use its old knowledge to learn D?

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**No reliable positive transfer. The allocation change did preserve substantially more of C.** U11.1 learned D from feedback and sometimes retained all four behaviors autonomously. It failed the joint requirement in every order. Stop after the 16-seed diagnostic. Keep the primary and replication cohorts unopened.

## What one persistent network retained

These are matched new seeds, averaged over all six learning orders within each seed. Final A, B, C and D were probed from the same frozen checkpoint per history. The pre-D column for D is a cold test. All percentages are behavioral accuracy. Brackets give pointwise 95% seed bootstrap intervals.

|Skill|U11.1 before D|U11.1 after D|U11 after D|
|---|---:|---:|---:|
|A · delayed response|90.89%|90.45% [89.46, 91.47]|90.21%|
|B · opposed alternation, opening choice|86.62%|87.40% [86.02, 88.77]|87.83%|
|C · temporal comparison|91.57%|83.40% [76.99, 88.64]|31.07%|
|D · combined cue and action rule|26.53%|84.77% [82.04, 87.28]|85.66%|

Across 96 histories, 56 finished with all four scores at least 85%, compared with zero for U11. Including all earlier stage thresholds and the five-point loss limit, 48 passed. **Only 2 of 16 seeds passed all six orders.** Counted in order ABC, ACB, BAC, BCA, CAB and CBA, the joint passes were 7, 10, 9, 9, 6 and 7 of 16. Each required at least 14. These are shared-seed histories, not 96 independent experiments.

![All orders and final scores](U111_RETENTION.svg)

U11.1 increased the mean of each history's weakest prior skill by **48.84 points** versus U11 [42.82, 54.03], Holm p=.00073. C still lost 8.17 points overall, and CAB lost 12.63 points. In 15 histories the fourth slot was still free after D. The central failure was inconsistent detection of incompatible learning. See allocation feasibility (private evidence) and failure analysis (private evidence).

## Did experience help acquire D?

|History|Initial held|D reward / 1,200|Actions to criterion, capped|Final held|
|---|---:|---:|---:|---:|
|Related ABC|26.53%|924.48|2,306.25|84.77%|
|Fresh|25.00%|969.50|1,950.00|88.02%|
|Equally long unrelated experience|26.56%|988.25|1,781.25|89.39%|
|ABC with learning disabled|26.53%|304.19|3,600.00|26.24%|

The related network earned 620.29 more rewards than its frozen copy [568.26, 658.95], adjusted p=.00073. This establishes learning during D. Relative to scratch it earned 45.02 fewer rewards [−89.22, −8.60] and took 356.25 more actions [121.88, 587.50]. The raw reward comparison failed its paired sign test after correction. Mean intervals and sign tests address different statistics. After adjusting for initial held accuracy, there was no advantage on D or the held-out exchanged-map variant. Only 81/96 related histories reached two consecutive 85% blocks, versus 16/16 fresh, 16/16 unrelated and zero frozen. An unsuccessful history counts as 3,600 actions.

![D training over all blocks](U111_TRANSFER.svg)

## Other required checks

- **Isolated performance and corrections.** A 93.55%, B 88.28%, C 92.58%, D 88.02%. All cleared the five-point noninferiority margin versus U11. On real D mistakes, motor updates reduced repeat probability by 5.67 points [5.21, 6.13], Holm p=.00073.
- **Unexpected switches.** Across uninterrupted four-skill runs the frozen mean was 76.50%, with only 33.43% on the first encounter after changes. With updates, 75.96% and 32.59%. In reverse DCBA training, final A/B/C/D scored 93.62%, 85.55%, 83.98% and 84.05%.
- **Mixed learning.** Original six-task macro 41.72%, equal to U11 and below Event at 44.07%. The new linked routing was inactive on the fresh mixed stream. No independent rewiring advantage was established.
- **Gate.** Six of 17 primary statistical tests passed. Seven additional mechanistic comparisons were in the same Holm family. No post-test substitutions. Exact comparisons (private evidence) · Every order (private evidence) · Individual seeds (private evidence) · [All tables](U111_TABLES.md) · Registration (private evidence).

## Execution and verification

Local Apple M2. Main experiment 161.84 seconds wall, 639.09 CPU seconds. Extended probes 95.70 seconds wall, 252.99 CPU seconds. Maximum reported main process RSS 106 MiB, excluding any sum across concurrent workers. Main exposure was matched within each seed. These costs exclude development, historical interventions, separate auditing and packaging.

The state auditor validated 4,528 checkpoint hashes, including 3,472 in the main cohort. The label-stripped replay matched 652,800 training and control decisions and 248,832 held decisions. These checks replayed observed inputs, feedback, clocks and coins without world rows, task IDs or causal target indices. The source archive rebuild reproduced 1,918 arrays and eight deterministic ledgers for the first seed. All statistical and graphical outputs checked by the build matched byte for byte. This is internal verification on the same simulator. The failed gate stopped the 100-seed run and independent replication.

Methods (private evidence) · Architecture (private evidence) · Controller changes (private evidence) · Source archive (private evidence) · Commands (private evidence) · Raw evidence (private evidence) · Audit (private evidence) · Clean build (private evidence) · Checksums (private evidence)
