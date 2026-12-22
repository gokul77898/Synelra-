# Does replay preserve learned motor skills?

**Replay changed synapses and decisions. The study did not establish reliable protection of old skills.** In 100 fresh paired seeds the proposed controller had the highest observed frozen return, −0.050 [−0.194, 0.095]. It reduced estimated motor deterioration by 21.4% against the original, short of the 50% target. No condition achieved positive mean frozen return. Keep the original two-pathway reference. The discontinued local predictor was never used.

The most informative result came from comparing the same remembered experiences with actual outcomes. Offline reactivation moved the network closer to stored response distributions on average. Returning-rule performance changed by only +0.007 [−0.032, 0.048]. **Preserving a motor distribution was an unreliable way to preserve a skill.**

[Local protocol](REACT_PROTOCOL.md) · [Implementation audit](REACT_AUDIT.md) · [All intervals and tests](experiments/reactivation/final-tables.md) · [Reproduce the study](REACT_REPRODUCE.md)

![Frozen navigation and deterioration across controllers](experiments/reactivation/final-memory.svg)

## What the controller learned from

The memory held a 192-packet reservoir and the last 24 packets, with each packet linking a decision to its immediate predecessor within the same episode. The network recorded observed receptors, firing, motor probabilities, active pathways, commands, predictions and experienced rewards. Delayed trials retained the observed cue and duration. The examiner alone knew the rule, movement mapping, grid and correct delayed response.

Every sixth live decision, the existing motor banks received recorded sensory firing and route activity. They recomputed motor probabilities with current weights. The proposed rule selected the largest increase in response discrepancy from eight sampled memories. It applied reward-modulated replay with a term pulling responses toward their stored distributions on positive outcomes. The interference-only arm removed that term. All seven memory arms shared the same storage, candidate calculations and replay opportunities. The matched no-write control discarded its proposed changes. Unmodified references were measured at native cost.

Reactivation here means applying actual recorded neural firing to the same transmitting motor weights. It does not reconstruct a whole sensory episode or autonomously generate a memory from a cue. No classifier, action label, planner, extra neuron or new pathway was added.

## Frozen navigation and acquisition

A → B → A → B → C → A used normal commands, opposite commands and a partial remapping. R averages autonomous returns when A, B and A reappeared, before relearning. H swaps the earlier motor weights into the later controller on the same test. D = H − R estimates motor deterioration. A small gap may also arise from poor initial acquisition. Scores use 24 decisions per episode with unchanged move costs, collisions and delayed food payments. Acquisition is the positive-return episode fraction immediately after first B and C. The benchmark provides no correct navigation action labels. Reversal is mean return in the first four episodes of each of the three A↔B switches.

| Controller | Frozen R | Earlier banks H | D | Acquisition | Reversal | Delayed acquisition / retention |
|---|---:|---:|---:|---:|---:|---:|
| Original | −.339 | .047 | .386 | 40.00% | −.660 | 46.56% / 41.84% |
| Independent importance | −.167 | .217 | .384 | 42.00% | −.512 | 42.89% / 41.81% |
| Online EWC | −.097 | .098 | .195 | 42.25% | −.552 | 40.09% / 47.25% |
| Synaptic Intelligence | −.119 | .001 | .120 | 41.25% | −.512 | 42.72% / 45.22% |
| Matched no-write | −.167 | .217 | .384 | 42.00% | −.512 | 42.89% / 41.81% |
| Uniform replay | −.216 | .071 | .287 | 42.63% | −.558 | 43.20% / 42.94% |
| Reward priority | −.106 | .232 | .337 | 41.38% | −.548 | 43.72% / 44.19% |
| Surprise priority | −.318 | .075 | .393 | 37.88% | −.591 | 43.80% / 43.72% |
| Previously successful | −.294 | .043 | .337 | 34.25% | −.695 | 43.89% / 44.38% |
| Interference priority | −.114 | .261 | .375 | 43.38% | −.565 | 43.39% / 43.38% |
| Proposed reactivation | **−.050** | .254 | .304 | 44.50% | −.459 | 43.59% / 42.69% |

The return gain over original was +.289 [.109, .472], Holm p = .112. The interval is pointwise. It does not account for multiplicity. The gain over the matched no-write parent was +.117 [−.041, .274], over uniform replay +.166 [−.009, .341], over interference priority +.064 [−.086, .214] and over EWC +.047 [−.110, .203]. All four corrected p values were 1. None of the five single-selector arms established a gain or deterioration reduction versus the matched no-write arm.

Of the .289 gain over original, .207 was already present with earlier motor weights restored. The remaining .083 [−.081, .252] is the smaller motor gap. This is an arithmetic decomposition. The relative reduction interval spans −29.2% to +51.9%. The registered half-loss contrast was −.111 [−.232, .009], adjusted p = 1. Versus independent importance the reduction estimate was 20.9% [−17.4%, 49.2%]. Synaptic Intelligence had a small D with earlier-bank performance close to zero. The ratio against SI or EWC was left undefined under the registered positive-denominator rule.

The proposed controller averaged −.165 return on the first B/C acquisition probes. Its acquisition fraction rose 4.5 percentage points versus original, but the two-point preservation test failed after correction (p = .265). Delayed retention met the margin versus original (p = .00456). Delayed acquisition fell 2.97 points and did not meet the criterion. Both delayed measures met the margin versus importance. Reversal improved by .201 [.024, .376] versus original, adjusted p = 1. No joint target passed.

**The largest remaining problem was B.** Proposed frozen return on the three returning probes was +.118, −.400 and +.133. First B acquisition itself averaged −.358. Restoring earlier B weights at its return still gave −.258. On the two A returns, restoring the earlier banks raised the means to .438 and .581. The B failure therefore involves weak acquisition as well as subsequent loss.

[Paired measurements per seed](experiments/reactivation/final-seeds.csv) · [Statistical plan](REACT_INFERENCE.md) · [Machine-readable results](experiments/reactivation/final-statistics.json)

## What did the stored responses reveal?

Each of 1,000 sampled live updates was replayed from a saved network state. The examiner separately suppressed the whole motor update and the largest individual contact change, keeping other reinforcement effects fixed. The full branch was shared. Actual performance was measured across 128 matched 100-decision trajectories per rule. Earlier effects averaged all distinct previous rules except the current rule. We tested whether increased KL divergence from pre-existing response distributions predicted harm. The comparison was increased squared efficacy of the affected contact, or the sum over both banks for a whole write. No outcome informed a subsequent training decision.

| Intervention and skill | Nonzero effects | Memory balanced accuracy [95% CI] | Weight comparison | Holm p vs chance | Holm p vs weights |
|---|---:|---:|---:|---:|---:|
| Whole update, earlier | 925 | 54.42% [51.30%, 57.44%] | 54.06% | .0138 | .858 |
| Whole update, current | 971 | 58.28% [55.25%, 61.34%] | 56.01% | .00020 | .551 |
| Single contact, earlier | 641 | 52.90% [48.79%, 57.02%] | 49.85% | .289 | .289 |
| Single contact, current | 813 | 53.47% [50.12%, 56.92%] | 50.22% | .182 | .255 |

The two halves of the reservoir agreed about the direction of response drift in 92.2% of whole writes. Even with that agreement, the signal missed 237 of 500 earlier-skill losses and raised 186 false alarms among 425 improvements. Whole-update earlier-skill discrimination exceeded chance by 4.42 points. Its improvement over the non-memory comparison was only .35 points [−3.52, 4.21]. For the single contact the advantage was 3.05 points [−.98, 7.26]. These results do not demonstrate that reactivation provides an advantage over the specified local comparison. They do not exclude every other possible use of episodic memory. Ties were retained in mean effects and excluded from directional discrimination. The frozen intervention estimates apply to these finite test tapes.

[Diagnostic protocol](REACT_PROBE.md) · [Whole-update records](experiments/reactivation/probe/final/events.csv) · [Whole-update statistics](experiments/reactivation/probe/final/summary.json) · [Single-contact records](experiments/reactivation/contact/final/events.csv) · [Single-contact statistics](experiments/reactivation/contact/final/summary.json)

## Offline consolidation

Five branches started at each of 300 identical pre-return checkpoints from the no-write arm. Each performed 24 candidate computations and zero additional environmental interactions before testing. Continued training repeated the latest episode's motor updates with the common replay rule. Random stimulation permuted sensory channels of recorded firing patterns while retaining spike counts and measured feedback. These are controls for additional motor training and disruption of sensory identity.

| Branch | Returning return | Current return | Change in stored-response KL | Mean motor L1 change |
|---|---:|---:|---:|---:|
| Sham | −.1667 | .1030 | .000000 | .000 |
| Uniform | −.1580 | .1233 | +.000996 | .540 |
| Proposed reactivation | −.1593 | .1348 | −.002304 | .576 |
| Continued recent training | −.1833 | .1453 | +.002797 | .399 |
| Random stimulation | −.1713 | .1212 | −.000367 | .800 |

Offline reactivation decreased the discrepancy from recorded distributions by .002304 nats on average [−.003406, −.001272 for signed change]. Returning-rule gains were +.007 versus sham, −.001 versus uniform, +.024 versus continued training and +.012 versus stimulation. No corrected offline performance comparison passed. In a descriptive breakdown of 300 returns, 162 showed closer response agreement. In 36 of those, task performance worsened. Another 25 improved on the task while moving farther from the stored distribution. Offline reactivation clearly altered motor weights. Its usefulness for retention remains unproven.

[Offline seed results](experiments/reactivation/final-offline.csv) · [Descriptive checkpoint breakdown](experiments/reactivation/final-offline-detail.csv)

## Causal checks and limitations

- All 600 active replay trials eventually changed a command relative to their no-write counterparts. At the first disagreement the receptors, spikes, routing and underlying motor noise were identical. Replacing only the replayed motor banks with the no-write banks recovered the original command and latencies in all 600 trials. The proposed arm's median first divergence was decision 62. Every proposed navigation trial installed 416 nonzero replay changes. Its selected-item motor distribution moved by .00333 total variation on average. These checks establish a causal motor effect. The return tests determine whether that effect helped.
- In descriptive measurements the proposed controller received 2.081 paid items and hit 7.053 walls per returning episode versus 1.981 and 7.138 for no writes. Only 45 of 100 proposed seed means were positive. Replaying positive experiences alone produced 2.098 paid items but 8.358 collisions. Next-decision payment means that the command receiving credit can follow the resource-collecting action. The two-frame approximation does not guarantee correct credit assignment.
- Recording and computation alone reproduced the historical importance controller exactly on 249,600 live decisions, 96,000 frozen navigation decisions and all its delayed trials. The independent verifier checked 5,600 buffer checkpoints, 1,775,900 navigation memory records and 280,000 delayed records. All 1,100 archives passed including 44 full reruns and 60 replayed offline forks. The 400 held validation layouts and 39,996 unique diagnostic layouts shared no fingerprints with each other or with training. Four of the 40,000 diagnostic starts were duplicates. All were retained.
- All tests used 100 independent paired seeds 182000–182099. The causal and controller studies share those agents. They are dependent measurements. Pointwise 95% intervals resample entire seeds 20,000 times. The controller and offline families use 50,000 paired sign flips and separate Holm corrections over 72 and 10 contrasts. The whole and single-contact diagnostics each use four Holm-corrected centered bootstrap tests. Payment and collision decompositions, consistency-versus-return counts and mechanistic checks are descriptive. No tuning or exclusions followed final testing.

[First changed decisions](experiments/reactivation/final-causal.csv) · [Descriptive measurements](experiments/reactivation/final-descriptive.json) · [Archive checks](experiments/reactivation/final-verified.json) · [Diagnostic checks](experiments/reactivation/final-integrity.json)

## Cost and reproducibility

The Apple M2 main run took 206.71 seconds with six workers and 1,153 CPU seconds summed across trials, including evaluation and serialization. Concurrent diagnostics took 60.95 seconds for whole proposals and 18.76 seconds for the additional single-contact branches. Main verification took 18.74 seconds, first-divergence interventions 4.31 seconds and inference .65 seconds. The registered launcher took about 231 seconds overall. Memory conditions added 75,442 persistent array bytes per controller beyond the independent importance parent, excluding Python objects. Average navigation training CPU per seed was .414 s original, .424 s importance, .535 s matched no-write and .537 s proposed, of which .065 s was replay. For total CPU the no-write job also paid for all five offline experiments. Peak worker RSS was 56.39 MiB in main trials and 216.25 MiB during diagnostic verification. Energy and simultaneous system-wide peak RAM were unmeasured.

The registration locked 59 files at 16:02:58 UTC on 20 December 2026 before final testing. A clean source extraction reproduced all development behavioral endpoints, event and intervention CSV values. The six dedicated tests passed. The main project retains the runnable source, reports and [clean source package](experiments/reactivation/reactivation-source.zip). The complete evidence folder in Downloads is SYNTRUM-reactivation-2026-12-20. It holds the successful and unsuccessful conditions, all raw neural checkpoints, observations, interventions, logs and checksums outside iCloud.

[Registration](experiments/reactivation/registration.json) · [Clean run log](experiments/reactivation/clean-check.log) · [Commands and data layout](REACT_REPRODUCE.md)
