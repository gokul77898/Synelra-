# SYNTRUM • Continuous learning in one spiking network

**One network learned usable behavior on all six tasks when episodes were interleaved. It did not retain 90% of independent performance on every task. Prior training also made the next two unfamiliar problems harder to learn.** The joint retention target was met by zero of 100 individual runs. There is no evidence of general intelligence or broad positive transfer.

[Registered protocol](UNIFIED_PROTOCOL.md) · [All estimates and intervals](UNIFIED_TABLES.md) · [Architecture and audit](UNIFIED_ARCHITECTURE.md) · [Reproduction](UNIFIED_REPRODUCTION.md) · [Registered contrasts](evidence/main-stats.csv)

## What was tested

A single U1 network was initialized once per seed and schedule. All six families used its same receptor cells, temporal traces, sensory predictor, active contacts and competing motor outputs. The controller received no task key, correct action or change notification. The examiner trained either in shuffled skill blocks or shuffled individual episodes. All learned state persisted across changes. Separate freshly initialized networks supplied the independent reference. Frozen probes were isolated copies. Eligibility, weight, topology and prediction updates were disabled in probes. Spike dynamics, recurrent activity and feedback-dependent transient memory continued. All learned fields and the fixed encoding basis were hash checked. Active training never received probe information.

Each full curriculum had 11,040 trials, 65,280 active choices and 264,960 passive sensory frames. In this experiment the agent could observe 24 frames from independent realizations of the current environment before every trial. Only visible observations were provided, without preceding decisions or rewards. This is a substantial information and computation allowance. The extra observations can reveal the rhythm of a process and cannot guarantee identification. The held tests used new draws, shifted episode lengths and unseen obstacle layouts. A blind training control removed passive input. Its presence is important because these six scores are not directly comparable with the earlier two-family history-only study.

## What remained after training

100 paired seeds, 292000–292099. All six independent tasks cleared their chance floors and beat both controls before joint training began. Values below are means. Navigation uses episode return. Allocation is successes per budget unit. Remaining scores are response accuracy. Retention uses the ratio of group means above measured random performance, except for raw navigation return as registered.

| Skill | Independent | Blocked final | Interleaved final, 95% interval | Interleaved retention |
|---|---:|---:|---:|---:|
| Spatial navigation | +3.735 | −0.078 | +0.973 [0.834, 1.102] | 26.0% |
| Ordered delayed recall | 75.6% | 72.3% | 73.2% [71.7, 74.8] | 95.3% |
| Temporal relation | 96.7% | 45.2% | 62.6% [60.7, 64.5] | 52.8% |
| Delayed reward | 99.0% | 79.3% | 93.6% [91.9, 95.1] | 92.7% |
| Alternating actions | 93.8% | 59.5% | 87.8% [86.7, 89.0] | 91.3% |
| Resource allocation | .549 | .534 | .545 [.537, .554] | 93.5% |

Each interleaved mean exceeded random behavior and disabled learning with Holm-adjusted p = .00183 for all twelve comparisons. In a descriptive check, 89 of 100 individual interleaved networks beat their own measured random comparator on all six. Four estimated retention ratios cleared 90%, but **no individual skill cleared the multiplicity-corrected 90% margin test**. Navigation and temporal relations were decisively below it. The allocation gain over random was only .064 [.055, .073]. Its high retention ratio reflects a small independent advantage.

Interleaving improved navigation by 1.050 [.795, 1.301] return over blocked training. It improved temporal relations, delayed reward and alternation by 17.4, 14.3 and 28.4 percentage points respectively. All four adjusted p = .00183. Recall and allocation had no corrected schedule advantage. The blocked schedule lost 2.092 navigation return after that skill's block. Temporal recognition was already down to 62.5% at acquisition in sequence and dropped another 17.3 points. Earlier skills interfered with both acquisition and retention.

## How prior context failed

Reanalysis of the archived S3 episode permutations matched each test episode to its original counterpart. After excluding the first shuffled episode, 50.36% of transitions switched families. Accuracy was 91.07% on repeats and 39.32% on switches. Those same switch episodes scored 90.89% under blocked presentation. In the repeat cohort, stay and switch scores were 90.46% and 35.81%. Holding the previous sensory signature helps only when the next task follows it. This accounts for the earlier fall from 90.75% to 64.98%. See [archived decomposition](evidence/history.json).

In U1, pre-exposure improved navigation by .546 [.413, .678] compared with blind training, but reduced B by 6.8 points. Both adjusted p = .00183. Mismatching the sensory windows after learning reduced A, B, C, D and F. An exploratory offline decoder could distinguish 98.1% of training-like processes from these sensory summaries but only 42.7% under shifted horizons. Its labels were never supplied to the controller. Replacing the shifted preview with a training-length one, leaving active trials unchanged, only raised C from 62.6% to 62.9%. Timing shift alone did not explain the loss.

## What actually contributed

* **Learned motor weights.** Permuting active weights reduced all six scores. Lagging feedback during training also impaired all six. Both controls passed all corresponding Holm tests. In exploratory examiner-only interventions, replacing the complete motor readout with isolated-task contacts recovered A to +3.762 and C to 96.7%. Swapping the predictor alone gave +.994 and 62.6%. Smaller group transplants did not recover the full loss. This implicates distributed motor interference without establishing that a single network can retrieve those isolated associations.
* **Temporal memory.** Training without both traces cost 47.1 points on recall and 37.3 on temporal relations, while improving navigation by .379. These effects passed correction. The same memory mechanism can impose a cost on another family.
* **Rewiring.** There were 510 exchanges, one at every available opportunity, with 3,606 active motor contacts throughout. On average 281.38 final contacts occupied initially dormant sites. Silencing these contacts impaired B, C and D against intact behavior, but did not outperform the equal-count lesion as a diagnostic. Fixed-connectivity training was not significantly worse on any family after correction. The rule selects sites by activity but failed to regulate turnover frequency in this test.
* **Prediction and recurrence.** Pre-update next-spike mean squared error was .081 versus .274 with prediction disabled. Reduction .193 [.192, .195], adjusted p = .00183. This is a weak zero-output predictor reference. Neither prediction nor recurrent modulation had a corrected behavioral advantage over independently retrained ablations. Removing recurrent activity at the frozen checkpoint cost .76 points on D. This small lesion effect differs from a training advantage.
* **Shared circuitry.** Cutting the same 32 calibration-selected contacts within each seed reduced B, D and F by 2.46, 10.83 and 2.79 points. Only D had greater damage than a magnitude-matched group. The single-site intervention failed the matched test. Shared substrate and group involvement are established here. The registered criterion for one specifically useful synapse supporting multiple skills was not met.

## Transfer

The interleaved checkpoint and two controls learned unseen context-dependent decisions E and two-step intervention H. The unrelated prior was an independent brightness discrimination world with matched episode, active-step and passive-step counts. Early performance is the mean after 48 and 240 new episodes.

| New problem | Prior minus fresh | Prior minus unrelated | Prior vs fresh after 1,200 |
|---|---:|---:|---:|
| E | −13.3 pp [−14.6, −11.9] | +1.0 pp [−1.6, +3.4] | 47.7% vs 62.0% |
| H | −21.4 pp [−25.3, −17.2] | −1.5 pp [−7.2, +4.5] | 39.2% vs 94.9% |

Both early losses versus fresh were significant (adjusted p = .00183). Neither advantage over unrelated experience was significant. The matched prior also slowed acquisition. This suggests an effect of prior learning in general. The prior tasks differ in feedback statistics, so the comparison cannot fully separate exposure, learned confidence and semantic conflict.

## Scope and uncertainty

Registration was local and timestamped. Tests used 10,000 paired seed bootstraps for pointwise 95% intervals, 99,999 sign randomizations plus the identity and Holm correction across 18 independent and 183 joint comparisons separately. Raw effects and paired standardized effects appear in the CSV files. No final seeds were excluded. A nonsignificant test cannot establish equivalence. Additional probe transplants and observational decoding are exploratory. No independent laboratory replication, open-ended competence, unlimited retention or energy efficiency is asserted.

## Follow-up • Is motor dominance sufficient to explain the loss?

A separate [locked comparison](GAIN_PROTOCOL.md) used 100 additional fresh seeds, 294000–294099. It reproduced negative early transfer versus fresh initialization on both E (−12.34 points) and H (−24.32 points). First-choice motor entropy was lower after pretraining. Reducing the spread of motor drive throughout experience still left deficits of 12.43 and 23.23 points and reduced frozen performance on **all six** original families. This variant is rejected. A diagnostic branch that imposed normalization only at transfer onset gained 2.44 and 2.29 points versus untreated transfer. That intervention used examiner knowledge of when to act, so it cannot be credited as autonomous adaptation.

Excessive motor concentration appears to contribute, but this test did not establish it as the sole cause. See [the 22 adjusted comparisons](evidence/gain-stats.csv), [the checkpoint and resource audit](UNIFIED_VALIDATION.md) and [the proposed next diagnostic](UNIFIED_NEXT.md).
