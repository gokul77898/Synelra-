# SYNTRUM U5 • First independent tests, 22 December 2026

**Both interventions helped their intended outcome but failed their preservation requirements. Keep U3 as the primary historical reference and U4 as the no-preview control. Neither candidate is promoted.** U5 remains an experiment. No historical file was replaced.

[Protocol](U5_PROTOCOL.md) · [Methods](U5_METHODS.md) · [38 paired contrasts and all estimates](evidence/u5-stats.csv) · [Reproduction](U5_REPRODUCE.md)

## Unannounced switches

The same frozen U4 checkpoint per seed was probed on 180 unlike pairs. The following are second-member scores. A is navigation return, G is reward per budget unit and other scores are response fractions.

| Condition | A | B recall | C temporal | D delayed reward | F alternation | G |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary pause | 1.527 | .885 | .662 | .970 | .902 | .535 |
| Unannounced U4 | 1.558 | .611 | .417 | .383 | .637 | .515 |
| Prediction error alone | 1.667 | .264 | .482 | .524 | .725 | .531 |
| Prototype distance alone | .806 | .749 | .259 | .726 | .778 | .518 |
| Weighted, temporal traces only | 1.696 | .637 | .480 | .405 | .710 | .516 |
| Weighted, traces and feedback | 1.652 | .640 | .495 | .522 | .713 | .530 |

D improved by 13.9 percentage points [12.4, 15.4], paired d_z=1.84, Holm p=.00038. The full arm did not reliably exceed error alone on D, but error alone lowered ordinary recall to .264 versus .875 under the full arm. Distance alone increased D at severe cost to A and C. On ordinary first members the full arm reduced C from .640 to .614. Its two-point preservation margin was −.0057 [−.0123, .0010]. It missed the safety requirement. The other five first-member preservation tests passed.

The proposed full detector emitted a greater-than-half-strength response at 29.6% of switch onsets and 32.2% within three decisions. Mean delay 2.07 decisions with misses assigned 3. Within-world alarms were 3.80% [3.56%, 4.06%]. On average 106 of 180 onsets had exact two-observation matches within ongoing worlds. Alarm probability was 6.64 points higher [5.80, 7.50] for these switches than matched continuations. Selection and false-alarm criteria passed, but most switches went undetected. This is partial evidence for discrimination.

[Exploratory localization](alarms5.csv) found at least one false alarm in 49.3% of ordinary navigation and allocation episodes. Their within-episode event rates were 6.48% and 12.07%. Only 4.93% of switches into B were detected at onset. Continuous attenuation below .5 can alter memory even when the binary detector appears quiet. Pooled event rates obscure this problem.

## Learning C after A

A alone was 3.724 and C alone .933. Independent branches began with exactly the same acquired A checkpoint.

| Update policy | A after C | C acquired | A motor damage |
|---|---:|---:|---:|
| Ordinary | 2.527 | .742 | 1.265 |
| Uniform slowing | 2.717 | .723 | 1.074 |
| Utility protection | 3.047 | .707 | .744 |

Motor damage fell by .522 [.453, .591] versus ordinary, about 41.2%, d_z=1.47, adjusted p=.00038. It also fell by .330 [.268, .392] versus slower learning. But C acquisition was 3.53 points below ordinary on average. The lower bound for the two-point preservation margin was negative against both controls. The preregistered preservation claim failed. This is one direction of one task pair, separate from the frozen switch task. Do not extrapolate to all skills.

## Evidence and limitations

100 paired fresh seeds 316000–316099, no exclusions. Pointwise 95% intervals from 10,000 bootstrap samples, paired sign tests with 99,999 randomizations plus identity and one Holm family. The test harness and protocol were locally locked before evaluation. The exploratory per-task alarm summaries were added afterward. All 100 archived digests and 300 replayed probe logs and detector fields passed. Three sampled seeds reproduced original U4 training on the mixed, A and A-then-C trajectories, and original joined behavior. No independent external replication.

About 55 seconds monitored final elapsed time, 217 summed worker CPU seconds, peak sampled primary RSS 502 MiB on local M2. Verification, development, file hashing and analysis were separate. Pilot logs and the mislabeled smoke archive remain available. No live application or dashboard was changed.

## Next executable diagnostic

From a reproduced workspace run `python alarms5.py` to inspect per-world onset and false-alarm rates. The immediate research question is whether a continuous response weakens an important cue even below the nominal alarm threshold. Compare the same checkpoints with only subthreshold attenuation suppressed against an equal-total-attenuation control. Evaluate ordinary C and switches to D alongside per-family false alarms on new seeds. Separately require motor protection to match acquisition at equal experience before combining mechanisms.
