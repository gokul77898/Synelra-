# SYNTRUM U5.4 · Unified temporal credit assignment

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


**Retain U5.4 as an experiment. Do not promote it to the general controller.** The learned outcome signal improved motor choices on the controlled signed-reward problems. In the continuously mixed network, it helped recall, temporal recognition and alternation while making delayed reward worse. The main failure is visible in the recordings. On 9,600 held delayed-reward trials, the first decision was still present at payoff 7,983 times. It won the competition only 85 times.

[Protocol](U54_PROTOCOL.md) · [Equations, information boundaries and controls](U54_METHODS.md) · Corrected decisions *(local artifact not included)* · [Primary tables](U54_FINAL_TABLES.md) · [Replication tables](U54_REP_TABLES.md) · [Causal audit](U54_CAUSAL_ANALYSIS.md) · [Failure analysis](U54_FAILURE_ANALYSIS.md) · [Reproduction](U54_REPRODUCE.md) · Next experiment *(local artifact not included)*

## What changed

The old recording rule skipped spatially uniform responses. The independent recount of all 100 historical seed archives found **0 of 70,563** rewarded delayed-recall responses selected at the response time. U5.4 always records the current motor decision and retains up to three older events. A shared linear consequence predictor learns from nonzero signed feedback. Its predictions distribute credit over competing choices and contribute motor current before the next action. The network has the same 12 sensory spiking neurons, four actions, 3,606 live motor contacts and bounded state as U5.3. No external reset, task label, cause index, answer key or backpropagation enters learning. The gain rule and feature construction are engineered. The measurements below test which parts actually helped.

## Two distinct tests

Each mixed arm trained a single persistent network on all six historical tasks. Separately, each controlled environment trained a fresh network with a single reward mechanism. The latter tests whether a skill can be learned in isolation. It cannot establish six-skill competence. All retrieval scores use frozen parameters and evolving transient activity. The first column of each pair uses 32,640 mixed decisions or 144 controlled outcomes per world. The second continues to 65,280 decisions or 288 outcomes. The reversal probe adds equal reversal exposure to each arm. The independent temporal test uses 1,200 then 2,400 encounters.

### Controlled performance

Each cell is the seed mean in percent with a pointwise 95% bootstrap interval. The first two rows average ten single-source worlds equally, including the difficult worlds. The last row scores the top event on rewarded training responses from the most recent mixed block.

| U5.4 measure | Primary 1× | Replication 1× | Primary 2× | Replication 2× |
|---|---:|---:|---:|---:|
| Responsible event | 92.83 [92.09, 93.55] | 93.46 [91.73, 95.06] | 95.31 [94.67, 95.92] | 96.44 [95.37, 97.42] |
| Rewarding choice | 87.08 [86.40, 87.79] | 87.79 [85.94, 89.60] | 92.93 [92.41, 93.46] | 93.54 [92.19, 94.81] |
| Temporal recognition alone | 92.54 [91.35, 93.70] | 93.91 [91.20, 96.25] | 99.10 [98.71, 99.44] | 99.37 [98.75, 99.90] |
| Recall credit timing | 73.75 [72.77, 74.72] | 72.41 [70.01, 74.84] | 78.97 [77.72, 80.23] | 77.66 [74.81, 80.47] |

Rewarding choice exceeded 80% at both exposures. The paired advantage over the fresh U5.3 reference was 34.09 percentage points [33.23, 34.96] at 1× and 23.86 [22.56, 25.17] at 2×, with 33.77 and 21.94 points in replication. All four adjusted p values were .00369. The reference scored 52.99% and 69.07% in the primary study. Comparing 2× directly with the historical 53.61% would confound model and exposure.

Event identification exceeded 90% descriptively throughout. The 1× replication missed the corrected criterion (p = .29435), so only 2× passed the two-cohort requirement. At 2× identification actually fell relative to U5.3 by 3.92 points primary and 2.90 replication, both adjusted p = .00369. For the two-cue delay grid, all unfamiliar 16–256 step event indices were identified at both exposures. Full-exposure rewarding choice on those trials was 98.35% and 98.50%. This grid uses sparse cues and blank intervening observations. It does not establish resistance to clutter.

### Frozen six-task performance

Values are U5.3 → U5.4, in percent except navigation return. The last column applies the prespecified noninferiority margins in both cohorts at both exposures. A failed preservation test can reflect insufficient evidence or observed harm.

| Skill | Primary 1× | Primary 2× | Replication 1× | Replication 2× | Preserved |
|---|---:|---:|---:|---:|---|
| Navigation | 1.653 → 1.708 | 2.289 → 2.013 | 1.835 → 1.919 | 2.558 → 2.252 | Unconfirmed |
| Delayed recall | 32.43 → 55.60 | 38.79 → 59.60 | 33.28 → 56.35 | 40.08 → 58.98 | Yes |
| Temporal recognition | 31.25 → 58.94 | 34.58 → 62.33 | 31.04 → 61.77 | 33.59 → 67.03 | Yes |
| Delayed reward | 36.96 → 27.78 | 39.26 → 27.82 | 40.99 → 32.34 | 45.26 → 33.23 | Failed |
| Alternation | 63.19 → 88.01 | 76.49 → 91.72 | 62.56 → 87.86 | 75.98 → 91.71 | Yes |
| Resources | 51.94 → 53.36 | 52.62 → 53.82 | 52.85 → 55.50 | 53.80 → 55.36 | Yes |

The 2× delayed-reward deficit was 11.44 points [9.24, 13.60] primary and 12.03 [7.19, 16.72] replication, adjusted p = .00369 and .04000 against zero. The separate comparison against the two-point preservation margin did not clear correction in replication. Doubling training added 0.04 points [−1.06, 1.17] to primary U5.4 delayed reward. Temporal recognition rose by 3.40 points [2.39, 4.41] and remained below 80% in the mixed network. Neither isolated scores nor favorable controls substitute for these failures.

### Unannounced switches

At 2× primary onset sensitivity increased from 3.83% to 48.99% [48.79, 49.19]. Precision was 51.17% [50.70, 51.66]. Within-encounter false alarms rose from 2.29% to 3.28% [3.21, 3.35], below 5%. Counting every non-switch step gives 4.11%. On same-family restarts the gate fired **50.59%** of the time. Disabling learning still gave 49.06% switch sensitivity. These results support a response to sensory changes and give no convincing evidence of learned task-change recognition. Replication gave 48.68% onset sensitivity, 51.96% precision, 3.14% within-encounter false alarms and 52.40% same-family alarms.

Primary detection within three steps reached 50.82%. By encounter end it reached 59.10%. Mean lag was 0.82 steps among detections and 4.53 with misses charged the full duration. Post-switch delayed reward was 27.79% [25.10, 30.55] primary and 32.81% [26.72, 39.63] replication. Both fell below 80%. The [failure analysis](U54_FAILURE_ANALYSIS.md) separates quiet delays, missing observations, noise, conflicting cues and ordinary unsuccessful choices.

## Statistical scope

The source lock *(local artifact not included)* records 26 December 2026 at 13:21:50 UTC, before primary collection. This was a local preregistration. Development used 325000–325007 and 325050–325051. All 100 fresh primary seeds 326000–326099 and all 20 fresh replication seeds 327000–327019 are included. Replication uses independent seeds with the same code and hardware. There was no external replication or pooling.

Each cohort used 369 contrasts in one Holm family, 99,999 paired sign draws plus the observed configuration and 10,000 seed bootstrap draws. The complete ledger *(local artifact not included)* includes paired standardized effects, confidence intervals and adjusted probabilities. The intervals are pointwise. A supported result requires a favorable interval and corrected p below .05 in each cohort. The study kept all 16 mixed arms, 13 primary controlled arms and the separate diagnostic worlds. Supplemental traces, counts and interventions are descriptive. See diagnostic timing *(local artifact not included)* and [post hoc files](U54_REPRODUCE.md#additional-descriptive-files).

[Primary figure](U54_FINAL_OUTCOMES.svg) · [Replication figure](U54_REP_OUTCOMES.svg) · Raw trials and checkpoints *(local artifact not included)* · Matched intervention arrays *(local artifact not included)*

## Verification and cost on the Apple M2

The integrity report *(local artifact not included)* covers 11,600 primary and 2,320 replication checkpoint hashes, plus 232 development hashes. Every frozen simulator step checks the learned state byte for byte. The examiner reloaded the two main policies at both exposures and reproduced the mixed and controlled E logs on all 120 research seeds. The original U5.3 native implementation reproduced the frozen historical logs at both budgets and the complete two-block training state on the five research seeds divisible by 25. Full native historical retraining was sampled. The 13,920 figure counts verified hashes, not full replays of every arm. The examiner lock *(local artifact not included)* is dated 13:24:17 UTC, after collection started. No registered metric or candidate was changed.

| Stage | Sampled wall interval | Summed job CPU | Maximum sampled process tree RSS |
|---|---:|---:|---:|
| Primary collection | 1,372.31 s | 5,322.39 s | 1,159.45 MiB |
| Replication collection | 271.60 s | 1,070.39 s | 1,026.70 MiB |
| Descriptive intervention verification including development | 100.57 s | Unmeasured | 2,096.59 MiB |

The U5.4 native mixed training kernel averaged 1.041 s for the first primary block and 1.053 s for the second. The full-exposure frozen mixed probe averaged .149 s. These are simulator timings. The collection totals include comparator runs, dataset generation, held probes, logging and compression. Process samples *(local artifact not included)* were taken about every .75 seconds. Values above are per tree, with concurrent descriptive jobs recorded separately. Sampling can miss short spikes. The raw archives, seed JSON and intervention arrays for both research cohorts total 5,566,920,436 bytes. Energy consumption, exact hardware operation counts, cumulative CPU for the ancillary analyses and whole-machine peak memory were unmeasured. No energy or throughput advantage is claimed.

## Reproducible evidence

Use U54_SOURCE.zip *(local artifact not included)* for an isolated build. Verify the manifest *(local artifact not included)* from the evidence directory at $HOME/Downloads/SYNTRUM-U54. The archive excludes multi-gigabyte raw records and local compiled libraries. The [reproduction guide](U54_REPRODUCE.md) maps arrays to events, neural activity and persistent parameters. Historical controllers and their evidence remain separate.
