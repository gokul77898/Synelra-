# SYNTRUM | One learned policy across 24 motor permutations

**The circuit-reuse network achieved positive frozen return on all 24 mappings in 96 of 100 runs** (95% Wilson interval 90.2–98.4%). The same 96% passed with every optional motor contact open from the start or with all optional contacts suppressed. The main advance in this experiment was a shared motor policy that inferred the current mapping from recent sensory consequences. There is no evidence here that storing a separate motor memory for each rule was necessary.

[Protocol](REUSE_PROTOCOL.md) · [Source and equation audit](REUSE_AUDIT.md) · [Complete scaling tables](experiments/reuse_data/scaling.md) · [Confidence intervals and corrected tests](experiments/reuse_data/tables.md) · [Reproduction](REUSE_REPRODUCE.md)

## Design and evidence

The previous expansion results motivated a new implementation alongside the unchanged historical sources. After development on 241000–241005, the [local registration](experiments/reuse_data/registration.json) locked the protocol and code before final execution. All 100 fresh independent seeds 242000–242099 are included. Each seed randomized all 24 permutations of four motor commands. There are no additional distinct permutations in this world. Each block used 240 episodes of 24 decisions. All full comparisons paired layout, spawn randomness and action clocks. The examiner applied a mapping only after the neural motor race.

Frozen tests averaged return over 24 held-out layouts per mapping from independent checkpoint clones. Positive means strictly greater than zero. Joint success requires that for every mapping. Pointwise 95% intervals use paired bootstrap resampling over seeds, with Wilson intervals for rates. Reported p values use a single Holm correction across 181 registered two-sided sign-flip tests. The study required both a positive mean and joint probability above half. Resource and follow-up diagnostics are descriptive unless a corrected test is specified.

![Observed joint success counts](experiments/reuse_data/scaling.svg)

| Rules | Expansion joint | Protected eight joint | Reuse joint | Mean retained | Frozen reuse return [95% CI] |
|---:|---:|---:|---:|---:|---:|
| 2 | 88% | 88% | 99% | 1.99 | 2.722 [2.581, 2.858] |
| 3 | 83% | 82% | 98% | 2.97 | 2.481 [2.347, 2.611] |
| 4 | 73% | 75% | 97% | 3.91 | 2.366 [2.231, 2.490] |
| 6 | 42% | 55% | 96% | 5.89 | 2.274 [2.139, 2.396] |
| 8 | 30% | 54% | 96% | 7.75 | 2.253 [2.098, 2.391] |
| 12 | 2% | 13% | 96% | 11.73 | 2.296 [2.151, 2.425] |
| 16 | 0% | 0% | 96% | 15.57 | 2.327 [2.188, 2.448] |
| 24 | 0% | 0% | 96% | 23.22 | 2.366 [2.218, 2.495] |

The two-to-four preservation criteria and every reuse reliability criterion passed. Versus expansion, gains at six and eight were 54 [44, 64] and 66 [57, 75] percentage points, alongside +1.612 [1.474, 1.741] and +1.672 [1.516, 1.813] return. All four p = .00181. These are paired fresh comparisons. The historical 76%, 46% and 21% used other seeds.

## Why expansion failed to scale

- **Capacity.** In a supplementary intervention holding protection constant, joint success on eight rules rose from 0% with two or four paths to 15% with six and 54% with eight. On six rules, six paths actually beat eight descriptively, 75% versus 55%. More capacity helped, with no monotonic guarantee.
- **Recruitment.** At eight rules error-only growth improved mean return by 0.157 [0.100, 0.216], p = .00181. Forcing one available pathway just before the last skill gained 0.081 [0.035, 0.128], p = .05777. That intervention missed correction. Timing alone is an incomplete explanation. The error-only comparator also changes thresholds.
- **Routing and interference.** On [historical checkpoints](experiments/reuse_data/history.csv), a diagnostic pathway selected on separate layouts rescued 40 of 160 failed eight-rule probes. It also broke 35 previous successes. Restoring earlier motor weights and masks with current routing rescued 49 and broke 11. Combining restoration with the historically selected pathway rescued 67. The sets overlap. These interventions establish both routing and persistent motor contributions, without an additive decomposition or an oracle in the controller.
- **Acquisition.** Training the eighth skill alone yielded +1.081 versus +0.399 after the prior seven. The paired difference was +0.683 [0.473, 0.907], p = .00181. Interference already impaired incoming learning. No analogous corrected difference emerged at eight for reuse.
- **Pruning.** Preventing contact exchange improved expansion return by 0.134 at six and 0.138 at eight (p = .00944 and .01218). It still retained all eight in only 35% of runs.
- **Similarity.** A partial swap versus a full derangement from the same first checkpoint gave no corrected effect on either old or new score for either controller. This contrast cannot rule out other forms of similarity interference.

## What the new circuit learned

The controller shares three sensory-persistence coefficients and three motor coefficients across commands and receptor ports. Sixteen competing rate activities track recent evidence for possible command–port relationships. These modulate transmission from overlapping spiking receptor populations into four motor neurons. The architecture assumes reusable port structure. It has no supplied command mapping, category preference or task label. All four outputs compete through neural activity.

At 24 rules, forcing uniform gates reduced return by 2.855 [2.735, 2.967]. Removing the shared motor contribution reduced it by 2.099 [2.021, 2.172]. Both interventions also passed at eight, all p = .00181. Zeroing the learned sensory predictor gave −0.399 at 24. Removing all actor weights gave −0.283. The intervention effects are trajectory differences including subsequent changes of observations.

**Structural recruitment was unnecessary here.** The 16 competing activities and 48 optional local contacts are preallocated. Experience opens individual contacts after accumulated activity and learns their efficacy. No new neurons or whole pathways emerge. The initial pair opened 29.72 contacts on average, eight rules opened 47.03, and all 48 were open by 24. After one skill, unchanged exposure opened another 1.12 versus 10.20 after a rule change. The raw growth column is a count of available local contacts in factorized arms, including the 48 already present in the all-open arm. That arm has zero actual births.

At 24 the fixed active-parameter and all-open controls coincide. They reached +2.333, with no corrected difference from +2.366. Suppressing local residuals after training improved return by 0.492 [0.415, 0.572]. Training with no optional connections gave **+3.880** [3.646, 4.090], an improvement of 1.515 [1.359, 1.661], both p = .00181. This registered ablation is a strong candidate for future independent confirmation. It was never substituted for the primary controller.

## Transfer and the distinction from storage

For each seed, the target rule, training streams and probe layouts were held fixed. Two related predecessors collectively covered all four target command consequences. Two unfamiliar predecessors covered none. Transient evidence was cleared before target exposure. The same sensory categories and reward structure were shared in all arms.

| Previous exposure | Frozen before target training | First 10 training episodes | Episodes to first positive 10-episode window |
|---|---:|---:|---:|
| Fresh | −0.362 | −0.522 | 17.37 |
| Familiar components | +2.576 | +2.214 | 10.39 |
| Unfamiliar components | +3.386 | +2.551 | 12.19 |

Transfer relative to fresh passed all three tests, including 6.98 [5.89, 8.07] episodes saved (p = .00181). **Specific advantage from familiar components failed.** The unfamiliar condition actually had a 0.810 higher frozen score (p = .00181). The latency difference of 1.80 episodes was inconclusive. Shared weights helped experience transfer broadly.

In a [supplementary test](experiments/reuse_data/exploratory.log) on a different panel, training on just one mapping already gave +3.375 across the other 23 and 22.26 positive on average. A fresh controller gave −0.273 and shuffling previous-episode reward credit during training gave −1.597. With all mappings trained, return on the same 23 was +2.512. Resetting context before every episode reduced it to +0.722. Frozen tests allow ongoing inference within and across episodes. They provide limited evidence for individual stored mappings. Backward transfer at 24 was negative, −0.378 [−0.423, −0.333], despite forward transfer of +2.613 [2.474, 2.734].

Four seeds failed the full joint test (242016, 242072, 242084, 242088). Their dominant routes agreed with none of the true command consequences at 24, versus 99.88% among the other 96. The learned sensory and actor preferences were reversed. In an [exploratory cyclic donor experiment](experiments/reuse_data/failures.csv), swapping just the three predictor or actor coefficients reduced their average from −0.357 to −3.948 or −1.695. Replacing both together produced +2.389. This suggests a coupled failure of representation and policy. The post hoc four-seed subset cannot establish the initial cause or a validated repair.

## Resource costs, delay and integrity

At 24, reuse averaged 23.22 [22.36, 23.87] positive mappings, 96.75% of probes. Its state used 2,240 bytes with 100 trainable coefficients and 126 motor projections. Per positive mapping this was 96.5 bytes, 4.31 trainable coefficients and 5.43 projections versus expansion's 1,450.8 bytes, 74.58 coefficients and 26.64 projections. All three yield comparisons passed at eight and 24 (p = .00181). Part of the byte advantage reflects historical fixed reserve space. The no-growth ablation needed only 52 active coefficients, although it reserved the same memory. Native training CPU per acquired mapping was 3.26 ms for reuse, 3.28 ms for all-open and 15.20 ms for expansion. The matched loops do not ensure equal measured time.

Old delayed-response accuracy was 45.28% versus 44.58% for expansion. The difference was +0.70 percentage points [−0.47, 1.89], passing the two-point preservation margin (p = .00181). Initial and new accuracies were 59.83% and 38.62% versus 57.66% and 37.77%. The delay assay does not engage multi-command inference.

[Native readback](experiments/reuse_data/final-native.log) verified 32,618 training checkpoints, 192,136 frozen calls and 110,670,336 frozen decisions. Restarts at eight and 24 reproduced the tested states and actions. [Python verification](experiments/reuse_data/final-python.log) exactly matched reuse training and probe actions on all 100 seeds through eight and the first ten through 24. Historical expansion differed on one of ten Python checks at eight (242007), with no joint classification change. The Python checks share seeds and do not count as fresh replication.

Native and Python main jobs used 452.3 and 1,403.1 CPU seconds, 140.0 and 312.8 elapsed seconds with overlap, and maximum worker RSS of 92.1 and 38.9 MiB. These exclude supplemental runs and do not measure total system RAM or energy. The complete archive and source ZIP preserve historical evidence and failures. No scientific novelty or general continual-learning claim follows from this single symmetric environment.
