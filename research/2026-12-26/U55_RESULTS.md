# SYNTRUM U5.5 · Causal event competition

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments. The report references a source ZIP and checksum manifest; those two final package files were not present in the inspected local directory at publication time.


**Keep U5.5 experimental.** The network stopped assigning most delayed rewards to the action at delivery. Correct event selection rose from 0.85% to 63.30% in the primary cohort and from 1.88% to 64.53% in replication. The gain in mixed delayed-reward accuracy did **not** survive replication. A simpler recency/salience rule identified more correct D events. The evidence does not support promoting U5.5 or claiming that it learned a general causal assignment rule.

[Protocol](U55_PROTOCOL.md) · [Methods and equations](U55_METHODS.md) · [Causal audit](U55_CAUSAL_ANALYSIS.md) · [Failures](U55_FAILURE_ANALYSIS.md) · [Paired decisions](U55_DECISIONS.md) · [Reproduction](U55_REPRODUCE.md) · [Next experiment](U55_NEXT_RESEARCH_DIRECTION.md)

[Primary outcomes](U55_FINAL_OUTCOMES.svg) · Primary acquisition and frozen retrieval *(local artifact not included)* · [Replication outcomes](U55_REP_OUTCOMES.svg) · Replication curves *(local artifact not included)*

## Evidence before modification

All 1,178 entries in the U5.4 manifest passed verification. Running the original native library on all 100 historical primary checkpoints exactly reproduced 7,983 stored causes, 85 winners and 6,993 delivery-time winners among 9,600 frozen D encounters. Zeroing temporal predictor rows increased wins to 5,184 with no action or reward changes. This showed that a later action was competing using neural activity inherited from an earlier cue. The original recount *(local artifact not included)* and the new paired comparisons use different seeds.

U5.5 reduces the amplitude of temporal predictor features when the sensory population repeats and fits observed zero feedback at 4% of the nonzero learning rate. Both hypotheses have separate ablations. The gain is an engineered feature. Ranking uses the learned action-dependent predictor and distributes uncertainty across four records. No hidden labels, feedback-time flags, pretrained controller, extra neurons, backpropagation or external memory reset were introduced.

## Registered outcomes

All rates are percentages. Brackets are pointwise 95% seed bootstrap intervals. The ten-world macro measures independently trained, controlled signed-feedback skills. D and C are delayed reward and temporal recognition in the continuously mixed six-task network. Recall credit counts positive responses during block two.

| Endpoint | Target | Primary U5.5 | Replication U5.5 | Decision |
|---|---:|---:|---:|---|
| Controlled event attribution | ≥90 | 95.35 [94.67, 95.99] | 95.69 [94.38, 96.88] | Passed |
| Controlled rewarding action | ≥90 | 92.48 [91.86, 93.10] | 92.81 [91.69, 94.02] | Passed including preservation margin |
| Mixed D attribution, all trials | ≥90 | 63.30 [61.61, 64.99] | 64.53 [60.00, 68.75] | Failed |
| Paid delayed-recall credit | ≥90 | 83.14 [81.23, 84.94] | 82.97 [78.91, 86.59] | Missed |
| Mixed D accuracy | ≥80 | 33.26 [30.77, 35.79] | 32.50 [27.50, 37.81] | Failed |
| Mixed C accuracy | ≥80 | 66.30 [64.07, 68.52] | 63.18 [58.80, 67.03] | Failed |
| Unexpected switch onset | ≥80 | 48.98 [48.79, 49.17] | 48.87 [48.28, 49.46] | Failed |
| Within-encounter false alarms | <5 | 3.34 [3.27, 3.41] | 3.12 [2.95, 3.30] | Passed |

Both attribution measures had to pass. The combined attribution target failed. Controlled rewarding choices declined by .75 and .58 percentage points relative to U5.4. Both passed the two-point tolerance, with adjusted p = .00233 and .01420. For the historical skills the full preservation requirement was unconfirmed. No successful ablation was substituted for the locked candidate.

## Frozen six-task comparison

Each network trained continuously for 65,280 decisions under the U5.4 schedule. Rates are percentages except navigation return. Resource score is normalized return. The final columns show paired differences in points or return units. The full ledger *(local artifact not included)* includes corrected p values and paired standardized differences.

| Task | Primary U5.4 → U5.5 | Replication U5.4 → U5.5 | Primary difference [95% CI] | Replication difference [95% CI] |
|---|---:|---:|---:|---:|
| Navigation | 1.991 → 1.630 | 1.682 → 1.418 | −.361 [−.475, −.250] | −.263 [−.438, −.089] |
| Delayed recall | 59.67 → 59.82 | 59.53 → 59.56 | +.15 [−.20, .49] | +.03 [−.96, .91] |
| Temporal recognition | 62.18 → 66.30 | 59.84 → 63.18 | +4.12 [2.28, 5.98] | +3.33 [−.78, 7.34] |
| Delayed reward | 29.06 → 33.26 | 30.26 → 32.50 | +4.20 [2.71, 5.74] | +2.24 [−.57, 5.26] |
| Alternation | 91.99 → 91.49 | 91.52 → 91.20 | −.51 [−.81, −.19] | −.32 [−1.22, .46] |
| Resources | 54.10 → 53.93 | 53.18 → 53.39 | −.17 [−.66, .33] | +.21 [−.85, 1.25] |

The primary D accuracy comparison had Holm p = .00233, replication p = 1. The attribution comparison rose 62.45 points [60.68, 64.22] and 62.66 [56.30, 68.13], both adjusted p = .00233. Attribution replicated. Higher mixed D accuracy did not. Ordinary eligibility scored 39.84% and 38.91% on D. The comparison with ordinary eligibility did not pass correction in both cohorts.

## Where the improvement stopped

1. **Storage.** U5.5 retained the D source in 83.45% and 83.85% of held trials. The small increase over U5.4 was unconfirmed. Even a perfect choice among the retained records could not reach 90%.
2. **Competition.** Payment-frame winners fell from 74.93% to .30% and from 70.52% to .31%. Earlier encounters now won 3,357/9,600 and 675/1,920 trials. The temporal gain was responsible for much of the change. Removing it during training reduced correct D timing to .38% and .52%. Removing weak-zero learning left 63.52% and 62.19%.
3. **Learning evidence.** The heuristic achieved 76.43% and 76.25% D timing, beating U5.5 in both corrected tests. Shuffled feedback gave 60.82% and 56.82%, with no confirmed difference from U5.5 on this metric. In contrast, controlled rewarding choices fell to 33.45% and 31.88% with shuffling and 24.85% and 24.90% with no feedback. Experience clearly mattered for the controlled policy. The D timing result alone is confounded by sensory structure.
4. **Motor update.** Restoring one immediately preceding motor matrix changed 15 of 19,200 subsequent choices in primary and 8 of 3,840 in replication. Both cohorts gained just two net successes with the update included. This diagnostic isolates the latest motor matrix change, leaving the updated predictor and response memory intact.
5. **Ambiguity.** Independently trained D reached 97.41% and 98.07%. In the mixed stream, U5.5 succeeded on 25.48% and 23.68% of D starts when D and alternation required different first actions for the same input. Where they agreed it reached 56.27% and 59.24%. Feedback arrives too late to identify the rule before this first decision. The observed association does not establish an exact information limit.

On the E two-cue grid both cohorts selected the correct event on all tested unfamiliar lags of 16–256 steps, with 98.50% and 97.25% rewarding choices. On immediate clean trials success was 99.04% and 99.17%, clean delayed 98.42% and 98.75%, hidden random causes and targets 24.62% and 26.46%. All worlds and controls are in the [primary tables](U55_FINAL_TABLES.md), [replication tables](U55_REP_TABLES.md), primary diagnostics *(local artifact not included)* and replication diagnostics *(local artifact not included)*.

## Validation and costs

The local source lock *(local artifact not included)* was created at 14:15:43 UTC on 26 December 2026 before collecting the new primary seeds. Development used 328000–328003 and 328050. All 100 primary seeds 329000–329099 and 20 independent replication seeds 330000–330019 completed on the same Apple M2. There was no external replication. Each cohort had 233 planned paired contrasts in a single Holm family with 99,999 randomized signs plus the observed configuration. Both cohorts had to support the desired direction with adjusted p below .05 and a pointwise 95% interval excluding zero. The intervals use 10,000 bootstrap draws. The independent examiner and exploratory decompositions were completed after registration. No data from them entered learning or changed the decision criteria.

The integrity log *(local artifact not included)* covers 7,200 research checkpoint digests, including all mixed arms at both budgets, six independent skill states per seed and the two main policies in 15 controlled worlds. Frozen learning state was checked on every step. Replays of the original U5.4 kernel matched its paired frozen logs at both exposures on every seed and both mixed training blocks on the five research seeds divisible by 25. The [audit](U55_CAUSAL_ANALYSIS.md) distinguishes full replay from digest checks.

| Measurement | Primary | Replication |
|---|---:|---:|
| Collection CPU seconds, summed over jobs | 4,118.65 | 1,122.88 |
| Sampled collection wall span, seconds | 1,045.30 | 296.54 |
| Peak sampled collection tree, MiB | 1,400.05 | 1,247.03 |
| Mean U5.4 mixed training CPU seconds | 2.133 | 3.073 |
| Mean U5.5 mixed training CPU seconds | 2.427 | 3.202 |

The monitored concurrent process trees peaked at an estimated 1,955.73 MiB. Sampling used approximately .75-second intervals with last observations retained for at most 1.5 seconds. Timing includes different logging loads. Collection job CPU includes setup, training, probes and compression through writing each archive. Ancillary CPU, short-lived memory peaks, energy and hardware operation counts are unmeasured. Primary and replication raw files plus interventions total 6,001,444,088 bytes.

Raw seed archives *(local artifact not included)* · Interventions *(local artifact not included)* · Source ZIP *(local artifact not included)* · Checksums *(local artifact not included)* · [Reproduction commands](U55_REPRODUCE.md)
