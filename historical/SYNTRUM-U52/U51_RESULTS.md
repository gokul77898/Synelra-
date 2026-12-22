# SYNTRUM U5.1 · Adaptive memory regulation

**The combined controller failed the six-skill objective. Keep the historical baselines.** The main diagnostic finding is a specific retrieval failure. In the independent temporal task, learned behavior was still usable, but a longer quiet interval triggered suppression of the cue. Removing that suppression during a frozen probe raised accuracy from 29.1% to 80.1%. This follow-up is exploratory and is not a new controller score.

[Local registration](U51_PROTOCOL.md) · [Policy and audit](U51_METHODS.md) · [All paired comparisons](evidence/u51-stats.csv) · [Reproduction](U51_REPRODUCE.md)

100 fresh seeds 318000–318099 completed without exclusions. Each registered comparison uses paired seeds, pointwise 95% bootstrap intervals and two-sided sign randomizations corrected together by Holm across 176 tests. There are three distinct designs below. Their scores must not be combined into one claim.

## 1. Frozen switches after ordinary training

The examiner joined 180 unfamiliar pairs per seed without a second pause. The first member still began with ordinary relaxation. C denotes temporal recognition on the first member. D denotes delayed reward on the second. In D only the first action determines success. A late alarm cannot rescue that decision.

| Frozen intervention | Onset | Within-world alarms | First C | Second D |
|---|---:|---:|---:|---:|
| Both pauses | — | — | 65.0% | 97.3% |
| Joined without regulation | — | — | 65.0% | 38.3% |
| U5 | 29.8% | 3.9% | 62.7% | 53.4% |
| Suppress weak responses | 29.8% | 3.9% | 64.1% | 50.5% |
| Accumulate into pulses | 36.1% | 5.9% | 60.6% | 53.9% |
| Enhance accumulated error | 28.2% | 4.8% | 60.5% | 53.3% |
| Feedback prototypes | 55.9% | 9.6% | 45.1% | 65.3% |
| Stronger discount without accumulator | 37.0% | 4.3% | 59.5% | 56.8% |
| U5.1 regulated | 35.2% | 3.0% | 61.4% | 52.7% |
| Regulated plus reactivation | 35.1% | 3.0% | 61.1% | 51.8% |
| Regulated plus permuted values | 35.0% | 3.0% | 61.2% | 52.2% |

Regulated onset was 35.17% [34.39, 35.95], up 5.37 percentage points [4.81, 5.96] over the paired U5 run, d_z 1.81, adjusted p=.00176. Only 37.1% triggered within three actions. Matched onset selectivity was +14.59 points [13.42, 15.80] on about 108 of 180 transitions with identical sensory bigrams available. Within-world alarms averaged 2.96% [2.80, 3.13]. These criteria passed. Both 80% targets failed. D was 52.73% [50.43, 55.10], a change of −0.70 points [−2.00, 0.57] from U5, adjusted p=1. Ordinary C missed its preservation margin.

The error accumulator cost 4.03 points on D [−5.03, −3.03] while improving first C by 1.93 points [1.43, 2.43] against the otherwise identical detector. Both adjusted p=.00176. Removing subthreshold U5 events helped ordinary C but cost D 2.90 points. Reallocating the exact recorded attenuation total into pulses reduced C by 1.70 points [−2.43, −1.00] with no supported D gain. The float replay of the source reproduced all original actions. Reactivation did not reliably improve D versus permuted values.

Exploratory breakdown in [errors51.csv](evidence/errors51.csv) shows why the average can mislead. Regulated B→D triggered on 100% of onsets with 82.3% accuracy. C→D triggered on zero with 38.7% accuracy. A→D triggered on 1% with 44.2% accuracy. Different predecessor observations offer different evidence.

## 2. Learning temporal recognition after navigation

Every branch started from the same A checkpoint in each seed. Independent ordinary acquisition reached 3.681 return on A and 92.9% on C. Frozen post-C probes here turn reactivation off. Damage is A return with the old motor matrix and mask restored minus intact A return.

| C training | Retained A | C acquired | Motor damage | Reduction vs ordinary |
|---|---:|---:|---:|---:|
| Ordinary | 2.607 | 72.4% | 1.168 | — |
| Slower | 2.791 | 71.1% | .983 | 15.9% |
| U5 utility | 3.135 | 69.2% | .643 | 45.0% |
| Slow selective | 3.053 | 69.6% | .722 | 38.2% |
| Strong selective | 3.274 | 65.4% | .497 | 57.5% |
| Reactivation | 2.807 | 66.0% | .969 | 17.1% |
| Permuted reactivation | 2.551 | 71.6% | 1.222 | −4.6% |
| Selective plus reactivation | 3.238 | 63.6% | .534 | 54.3% |

Selective protection reduced damage by .447 [.370, .522] against ordinary, adjusted p=.00176, but was worse than U5 utility by .079 [.036, .122], adjusted p=.03648. C acquisition fell 2.76 points versus ordinary and failed the two-point preservation test. The historical 74.2% absolute threshold was retained even though ordinary learning on these fresh seeds reached 72.4%. No arm reached 70% damage reduction. Reactivation reduced damage by .253 [.172, .340] versus permuted associations, with a 5.56-point C acquisition cost. This is an interference tradeoff.

## 3. Continuous training and frozen retrieval

The policy receives no pauses or boundary signals in this test. All mixed arms train for 65,280 decisions over 11,040 encounters. The held test uses 96 encounters per skill, with longer delays and shifted worlds. The full arm includes regulation, eligibility attenuation, selective slow protection and reactivation.

| Skill | Plain mixed | Full independent | Full mixed [95% CI] | Full retention | 90% supported |
|---|---:|---:|---:|---:|---|
| A navigation | 1.280 | 2.982 | 1.526 [1.407, 1.647] | 51.2% | No |
| B delayed recall | .617 | .616 | .595 [.591, .600] | 94.5% | Yes |
| C temporal recognition | .503 | .291 | .454 [.441, .467] | Denominator failed | No |
| D delayed reward | .277 | .506 | .272 [.249, .296] | 9.8% | No |
| F alternation | .947 | .969 | .912 [.908, .915] | 92.0% | Yes |
| G allocation | .525 | .530 | .529 [.521, .536] | 96.4% | Inconclusive |

Ratios use group means after subtracting the same measured random floor except for A. C missed the independent denominator test, so a division by a tiny advantage would be misleading. G's 90% margin was .0030 [−.0026, .0084]. Only B and F passed both gates. B passes relative to a weak independent score. That fact does not imply strong absolute recall.

Full versus plain increased A by .246 [.169, .321] but reduced B, C and F by 2.14, 4.88 and 3.49 points respectively, all four adjusted p=.00176. D did not reliably exceed random or lagged feedback after correction. Fixed connectivity was competitive. Rewiring improved only F after correction by .72 points [.46, 1.01]. All full mixed runs made 510 exchanges. There is no evidence here to justify expansion.

The continuous detector fired at just 0.83% [.73, .95] of actual family changes, 1.74% of same-family restarts and 2.40% of within-world events. All 192 centers filled. Unlike the paired test, continuous learning includes transitions between worlds in the familiarity distribution. These results are consistent with learning to treat routine changes as familiar. The training regime and evaluation distribution differ, so that explanation is still a hypothesis.

## 4. Why temporal retrieval failed

These are **post-registration diagnostic interventions** on the same final checkpoints. They do not alter registered outcomes. The examiner varied the delay on C while keeping the two cues and the motor race clocks at the response fixed. Training used three decisions. The first and last carry cues. The network had never observed three successive blank frames during independent C acquisition.

| Decisions | Alarm in trial | Full frozen | Same weights with regulation off |
|---|---:|---:|---:|
| 3 | 0% | 79.9% | 79.9% |
| 4 | 0% | 72.6% | 80.1% |
| 5, original held horizon | 100% | 29.1% | 80.1% |
| 6 | 100% | 26.0% | 80.2% |

At five decisions, the third blank arrived on decision four. Mean attenuation was .916 there. It weakened the remaining cue before the relation had to be read out. Replaying the recorded sequence while omitting only that event raised accuracy to 69.7%, a paired gain of 40.6 points [39.3, 41.9] by descriptive seed bootstrap. Applying only that event yielded 30.3%. Removing all attenuation yielded 80.1%. The original recorded schedule reproduced every action. The same issue affected regulation alone, where removing attenuation raised accuracy from 30.3% to 88.2%. This demonstrates a recoverable retrieval failure on independent C. It does not explain all mixed-stream failures. Disabling regulation on the mixed full checkpoint gave just 45.8% on C versus 45.4% intact.

The reactivation bank has a separate temporal credit problem. Of 193 retained D entries across all 100 full mixed banks, just 51 (26.4%) had the same motor choice at payment as at the initial rewarded decision. The stored state is also from the later time. In the complete stream, 17,304 of 64,251 paid D events had matching actions. This verifies misalignment. Its contribution to performance remains unmeasured in isolation.

[Event intervention](evidence/locate51.csv) · [Length controls](evidence/duration51.csv) · [Bank audit](evidence/audit51.csv)

## Verification and cost

The local source and protocol lock predates final testing. The run took about 444 seconds of monitored elapsed time, 1,760 summed worker CPU seconds and 1,105 MiB peak sampled training-process-tree RSS. Full mixed training averaged 1.47 kernel CPU seconds per seed versus 1.07 plain. Timing includes shared tracking overhead. Concurrent verification, development and post-hoc work are outside this process tree. Energy and device-wide peak were not measured.

All 100 archives passed their digests, 3,500 checkpoint hashes and 1,200 frozen probes were verified. Three seeds also reproduced midstream training restarts and original U5 training. All 100 older U5 probe logs and detector signals replayed exactly. This is local replication with shared code. No historical controller was changed and no general intelligence or novelty claim is warranted.

## Decision and next diagnostic

Do not promote U5.1. Preserve the locked models and use the independent delay failure to test whether a novel gap can be distinguished from a real change using past evidence alone. Do not add a fourth-step exception or a task identifier. Start with `python duration51.py` and `python locate51.py` in a working copy. Require any future solution to preserve useful cues and handle true switches under the same uninterrupted training regime on new seeds.
