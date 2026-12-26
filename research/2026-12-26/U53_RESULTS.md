# SYNTRUM U5.3 · Learning which previous choice affected reward

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


**Keep the historical controllers. U5.3 learned to identify the responsible event on these controlled tasks. It is unsuitable as the new general controller.** Event identification averaged 94.54% on 100 seeds and 94.87% on 20 fresh replication seeds. The actual rewarding choice was made only about 54% of the time. The combined model missed the required temporal, switching, recall, alternation and calibration targets.

[Protocol](U53_PROTOCOL.md) · Examiner correction *(local artifact not included)* · [Architecture](U53_ARCHITECTURE.md) · [Equations](U53_EQUATIONS.md) · Information audit *(local artifact not included)* · Literature *(local artifact not included)*

[Primary tables](U53_FINAL_TABLES.md) · [Replication tables](U53_REP_TABLES.md) · [Causal analysis](U53_CAUSAL_ANALYSIS.md) · Interference *(local artifact not included)* · [Failure analysis](U53_FAILURE_ANALYSIS.md) · [Reproduction](U53_REPRODUCE.md) · Next experiment *(local artifact not included)*

## Locked outcomes of the combined model

Brackets show pointwise 95% bootstrap intervals over independent seeds. Percentages apply except to the motor damage measure. The attribution population weights the ten single-parent environments equally. No result below selects the strongest ablation.

| Outcome | Primary | Replication | Registered decision |
|---|---:|---:|---|
| Correct event | 94.54 [93.96, 95.12] | 94.87 [93.62, 96.17] | Passed 90% macro target |
| Agreement with motor at source | 96.17 [95.72, 96.61] | 96.44 [95.58, 97.31] | Descriptive |
| Rewarding action at source | 53.61 [52.41, 54.82] | 53.92 [51.44, 56.44] | Limited behavioral gain |
| Correct event on unfamiliar E delays | 100.00 [100.00, 100.00] | 100.00 [100.00, 100.00] | Passed 90% on this specific grid |
| Rewarding action on those delays | 80.10 [78.00, 82.15] | 78.50 [74.00, 83.00] | Different endpoint from C and D |
| Temporal recognition, unfamiliar duration | 41.20 [40.11, 42.28] | 41.56 [39.27, 43.85] | Missed 80% |
| Delayed reward immediately after change | 36.00 [33.94, 38.04] | 34.14 [28.07, 40.15] | Missed 80% |
| Genuine switch onset | 4.31 [3.94, 4.71] | 5.25 [4.31, 6.22] | Missed 80% |
| Within-world false alarms | 2.31 [2.23, 2.39] | 2.33 [2.16, 2.51] | Passed below 5% |
| Same-family first actions flagged | 2.27 [1.98, 2.58] | 2.63 [1.96, 3.38] | Descriptive |
| Mixed delayed recall | 33.23 [32.55, 33.95] | 32.11 [30.73, 33.57] | Failed both preservation margins |
| Mixed alternation | 62.72 [61.66, 63.74] | 63.83 [62.24, 65.45] | Failed both preservation margins |
| Motor restoration damage | .03456 [.03233, .03680] | .03435 [.02983, .03955] | Reduced, with weaker acquisition |

M confidence was .331 and .352, under the ceiling of .55. Its Brier errors .307 and .278 both missed .27. The action-independent I produced .344 and .304 mean confidence against an upper limit of .25. Appropriate uncertainty was not established. Perfect empirical rates have degenerate bootstrap intervals. They give no guarantee about other rule families, cue encodings, numbers of distractors or delays.

## Controlled comparisons

The paired differences below are in percentage points. Positive means higher for U5.3. The standardized difference is the paired mean divided by the sample standard deviation of differences. Full primary *(local artifact not included)* and replication *(local artifact not included)* statistics include every planned contrast, pointwise interval and adjusted probability. Both cohorts use the same implementation on separate seeds.

| Endpoint and comparator | Primary difference [95% interval] | Paired d | Holm p | Replication difference | Holm p |
|---|---:|---:|---:|---:|---:|
| Event vs U5.2 or most recent | +58.71 [58.13, 59.29] | 19.69 | .00151 | +59.04 | .00151 |
| Event vs random or salience | +53.63 [52.83, 54.45] | 12.99 | .00151 | +52.38 | .00151 |
| Success vs U5.2 | +4.04 [3.40, 4.66] | 1.27 | .00151 | +4.48 | .00272 |
| Success vs most recent | +4.23 [3.62, 4.83] | 1.38 | .00151 | +4.00 | .00158 |
| Success vs random or salience | +2.48 [1.98, 2.95] | .97 | .00151 | +2.73 | .06533 |
| Success vs learning disabled | +28.61 [27.48, 29.76] | 4.84 | .00151 | +28.15 | .00151 |
| Success vs shuffled feedback | +28.28 [27.12, 29.44] | 4.71 | .00151 | +27.25 | .00151 |
| Success vs shuffled motor weights | +14.75 [13.90, 15.61] | 3.35 | .00151 | +14.33 | .00151 |
| Success vs no temperature adjustment | −5.35 [−5.79, −4.93] | −2.40 | .00151 | −5.27 | .00151 |
| Success vs no plasticity modulation | −4.33 [−4.67, −3.99] | −2.48 | .00151 | −4.60 | .00151 |

The attribution advantage over recency, salience, random and U5.2 survived correction on both the primary and unfamiliar-delay endpoints in both cohorts. The action advantage over random and salience failed correction in replication. Do not infer improvement of every task or a unique contribution of counterfactual scoring. On E the range score advantage over factual prediction was 1.33 points (adjusted .00151) and 1.46 points (adjusted 1.0). Structural exchange gave no reliable attribution benefit. Comparisons against fixed connectivity and all component controls remain in the full statistics.

![Training curves on two-cue attribution and reversal](U53_FINAL_CURVES.svg)

[Replication curves](U53_REP_CURVES.svg) · Primary plotted values *(local artifact not included)* · Replication plotted values *(local artifact not included)*

## Scope and validity

- Original U5.2 replay first reproduced the six historical findings on seeds 320000–320099. This new six-task study uses 32,640 mixed training steps per policy, half the previous double budget. All within-study controllers share the same interactions, base initialization and random schedules. No cross-budget gain is claimed.
- The causal families use separate acquisition clones, with 144 training and 24 frozen outcomes per family, plus another 144 training outcomes after reversal in J. The six-task sequential and interleaved experiments each use a persistent network across all six skills. These designs test different questions.
- Development used 322000–005 and 322050–051. The local lock predates the 323000–099 primary cohort. The independent 324000–019 cohort is a same-code replication. No exclusions or new tuning. An incorrect examiner assertion stopped the initial run. The separate repair *(local artifact not included)* distinguishes direct and mediated effects, retains prior archives and rechecks all interventions. Supplementary predictor diagnostics *(local artifact not included)*, readout lesions *(local artifact not included)* and post hoc checks *(local artifact not included)* are descriptive.
- The analysis uses 10,000 paired seed bootstrap samples and 99,999 paired sign randomizations plus the observed result, with Holm correction across 151 contrasts separately per cohort. Sign randomization assumes exchangeability under the null. Intervals are pointwise. Claims of superiority require both a favorable lower interval endpoint and adjusted p below .05 in both cohorts. The paired sign-flip test may reject a target strongly in the wrong direction. Such a result is a failure.

## Why the controller failed to preserve prior capabilities

The strongest diagnostic evidence comes from cases where the earlier cue is informative but the **current** decision causes the reward. The retrospective buffer admits sensory contrast. On the original delayed recall task it credited the correct response time on **zero of 70,563** rewarded training choices. This counts the event assigned top credit. A residual ordinary synaptic eligibility is still active. A post hoc experiment disabling retrospective blending raised primary mixed recall from 33.23% to 41.06% and alternation from 62.72% to 72.56%, while reducing delayed reward from 36.22% to 27.03%. Changing only which response is stored had a much smaller effect on recall and alternation. The interference report *(local artifact not included)* includes both cohorts, the denominator and the limitations.

Conversely, disabling that blend during two-cue E training reduced frozen reward success from 78.54% to 52.42%. All responsible events still ranked first. Removing just the learned predictor coefficients after training cut that ranking to 50% and changed no motor choices. The predictor has a demonstrable role in training. It cannot command a different action retrospectively at retrieval. See [causal analysis](U53_CAUSAL_ANALYSIS.md) for the activation record, reversal learning, direct effects and matched lesions.

## Local execution and verification

All runs used the Apple M2 locally, with four concurrent collection workers at most and three for parallel verification. The sampled maximum resident set of a monitored process tree was 2,208.8 MiB (2.16 GiB) including the supplementary checks. The peak for the principal collection was 1,335.2 MiB. The RSS log *(local artifact not included)* records sampled sums, including child processes. This measurement may double-count shared pages and can miss brief spikes. It excludes the OS, unrelated applications and unmonitored serial analysis. No energy measurement or efficiency claim.

| Measured cost | Primary | Replication |
|---|---:|---:|
| Completed collection CPU seconds, all arms | 3,043.64 | 659.76 |
| Collection wall seconds, approximate | 806 | 169 |
| Mean causal training interactions per trained arm | 16,949.46 | 16,979.50 |
| U5.2 / U5.3 causal training CPU seconds per seed | .474 / .593 | .515 / .650 |
| U5.2 / U5.3 mixed training CPU seconds per seed | .959 / 1.220 | 1.036 / 1.308 |

The job CPU timer includes training, exams, six-task streams, raw serialization and compression up to publication. It excludes discarded partial work, verification, statistics and supplementary diagnostics. Wall values sum sampled active collection spans including the interrupted attempt, excluding the debugging pause. Mixed diagnostic retraining added 244.18 native CPU seconds over both cohorts. Full numerical state including the projection is 242,984 bytes per model. Controlled budgets cover state capacity and interactions. Native compute varies. Additional stack scratch and logging are included in process memory.

- The frozen learned prefix was compared bytewise at each evaluation step, with SHA-256 checks at probe boundaries. Independent reloading verified 30,000 primary and 6,000 replication checkpoint digests. All 120 halfway E restarts reproduced the rest of training and complete final state. Loaded checkpoints exactly reproduced all tested mixed streams and six E intervention/control streams. Two additional diagnostic checkpoints per seed passed replay.
- An independent Python calculation checked the first 126 training decisions in E per seed, totaling 15,120. Maximum absolute deviations were zero for the sampled drives, 1.65 × 10⁻⁸ for mixed eligibility, 8.92 × 10⁻¹⁰ for the monitored weight calculation, 2.98 × 10⁻⁸ for prediction and 6.67 × 10⁻¹⁶ for competition. This validates those quantities within 10⁻⁵. It is a sampled verification of the implementation.
- All legacy six-task frozen replays agreed with the compatible U5.2 implementation. A subset of five seeds also reproduced original U5.1 training state and the two compatible mixed training runs. Removing private metadata while replaying actual E payoffs preserved every logged U5.3 decision. Direct substitutions on 2,880 E trials found eight mediated effects and no distractor effect when the direct action was fixed.
- Primary verification *(local artifact not included)* · Replication verification *(local artifact not included)* · Source ZIP *(local artifact not included)* · Raw archives *(local artifact not included)* · Checksum manifest *(local artifact not included)*. The ZIP excludes the separately stored raw archives, post hoc binary checkpoints and native libraries. Source locks and build commands are included.
