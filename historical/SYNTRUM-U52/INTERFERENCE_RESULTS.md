# U2 interference study • 21 December 2026

**Reject this variant as a solution to destructive interference.** Delayed recall improved. The network still lost navigation, learned temporal relations poorly after other skills, and acquired unfamiliar skills more slowly than fresh networks. Keep U1 as reference. This study is separate from the historical motor-gain U2.

[Protocol](INTERFERENCE_PROTOCOL.md) · [All estimates](evidence/interference-stats.csv) · [Reproduce](INTERFERENCE_REPRODUCE.md)

## What changed

The selected U2 changes one factor in U1. Each active decision updates a common transient prediction-error average M with .88 M + .12 mean squared spike error (zero error when no preceding action). At variant.cpp lines 119–131 motor eligibility decays by .94 (1 − recent reward density)/(1 + M), then adds feature activity times chosen indicator minus policy probability, with the feature multiplying that entire difference. U1 omits the divisor. Both use the same clipped local reward update, sensory predictor, 12 spiking receptors, 4 competing actions and 3,606 active motor contacts among 3,920. No task labels cross the environment boundary at lines 173–194. No skill-specific modules or permanent freezes. The fixed random filters, engineered temporal products and exponential action competition remain architectural assumptions.

Development 296000–005 tested context gain, saturating context-gated inputs as a dendritic approximation, fatigue gain, sparse gating, adaptive eligibility, motor gain and prediction-conditioned context separately. Eligibility raised pilot C from .444 to .512. This small-sample gain mostly disappeared. Supplemental development reruns after registration tested local Oja-like filter learning and rectified lateral competition separately. Navigation dropped from .666 to .498 and .506. These are functional approximations, without detailed dendritic physiology. Only the eligibility candidate entered the registered comparison.

## Frozen performance

100 paired seeds 297000–099. The first two columns are interleaved. Solo, canonical sequential, random-order blocks, fixed topology and blind preview are U2. Last columns are interleaved divided by independent means after subtracting measured random performance except A, which uses raw return. Solo probes are separate per skill. Other main probes mix 96 shifted episodes per skill. G has a small above-chance denominator.

| Task | U1 | U2 | Solo | Sequential | Blocks | Fixed | Blind | U1 retention | U2 retention |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0.262 | 0.318 | 2.456 | -0.838 | -0.486 | 0.305 | -0.015 | 0.108 | 0.129 |
| B | 0.673 | 0.707 | 0.745 | 0.662 | 0.706 | 0.702 | 0.690 | 0.915 | 0.922 |
| C | 0.485 | 0.492 | 0.844 | 0.384 | 0.411 | 0.496 | 0.500 | 0.401 | 0.409 |
| D | 0.844 | 0.838 | 0.942 | 0.823 | 0.780 | 0.827 | 0.625 | 0.858 | 0.851 |
| F | 0.795 | 0.812 | 0.821 | 0.643 | 0.599 | 0.810 | 0.764 | 0.949 | 0.984 |
| G | 0.531 | 0.524 | 0.534 | 0.529 | 0.524 | 0.524 | 0.519 | 0.919 | 0.814 |

A navigation, B delayed recall, C temporal recognition, D delayed association, F alternating actions, G allocation. Equal interactions and parameter counts, same loops plus the U2 scalar division. Each mixed run used 2,760 episodes, 16,320 active decisions and 66,240 passive frames, a quarter of the historical exposure. Historical four-skill success therefore cannot be directly compared. At this budget B and F cleared .90 descriptively, only F cleared the corrected interleaved margin test. U1 G cleared .90 descriptively and U2 G missed. D missed for both.

Paired 95% percentile intervals from 10,000 seed bootstraps, two-sided 99,999 sign flips and Holm across 66 contrasts. Interleaved B improved 3.42 percentage points [2.11, 4.71], adjusted p=.00066. A gained .055 [−.053, .166] and C gained .69 points [−.81, 2.20], both adjusted p=1. No rewiring benefit survived correction in either controller. U2 growth versus fixed on A was .013 [−.092, .114] and C −.44 points [−1.79, .92]. This leaves small effects unresolved.

## Where interference occurs

* The existing U1 diagnostic showed opposing score changes in 251 of 276 matched motor reversion windows. 53 improved A while damaging C. In separate U2 development seeds 296030–035, motor_probe.py recorded every contact at each block boundary. For each stage it ranked absolute weight change times second-largest normalized task participation and reverted eight contacts individually with current connectivity. Of 288 selected interventions, 204 showed opposite signs across tasks and 122 helped multiple tasks. These are selected net changes and single matched trajectories, not estimates of the prevalence or reliability of harmful elementary updates.
* Sequential A reached 2.456 after training and fell to −.838 after other tasks. C reached .569 at acquisition versus .844 alone and fell to .384. Both impaired acquisition and later deterioration matter. Transplanting isolated motor weights and masks into frozen mixed networks recovered A to 2.471 and C to .844 on separated probes. This implicates motor associations. It does not prove old information is absent from every latent representation. Transplants require examiner knowledge and are excluded from performance.
* Altering only the first cue left final centered current inputs unchanged on B and C. Mean L1 differences in temporal features were 4.22 and 7.66 and motor probability differences .345 and 1.266. Temporal information reaches the readout. Changed intervening actions and feedback can mediate these effects. D and F share initial one-hot observations. A training-centroid examiner on passive sensory statistics classified shifted tasks at 42.72% versus 16.67% chance. Passive windows reveal partial identity through their generating processes. Removing them reduced A and D but did not recover C. Evidence supports ambiguity and shared interference, without establishing that insufficient context alone causes the failures.

## Transfer and causal localization

Mean episodes to first .50 shifted score checked every 80 episodes. Parentheses count misses out of 100 charged 481. E uses eight decisions per episode, H two. Prior experience covers all six families, with no guarantee of relevance to E or H. Unrelated training uses brightness discrimination. Random prior uses uniform actions while learning on matched tasks, which changes trajectories and policy-gradient statistics.

| Task | Fresh | Six skills | Unrelated | Random prior |
|---|---:|---:|---:|---:|
| E | 308.08 (8) | 455.90 (70) | 459.19 (79) | 481 (100) |
| H | 222.40 (0) | 411.03 (63) | 357.23 (43) | 463.32 (92) |

Prior experience cost 147.82 [126.97,168.68] and 188.63 [162.96,212.69] capped episodes versus fresh, both adjusted p=.00066. It beat random prior but did not reliably beat unrelated experience. Early first-action entropy over eight trials dropped from 1.377 to .830 nats on E and 1.385 to .539 on H. In exploratory clones scaling all previous motor weights to 25% before transfer restored entropy to 1.304 and 1.291 and improved 80-episode scores from .313 to .404 and .214 to .279. Zeroing those weights yielded .416 and .295. The original short-tape pilot differed slightly for E. matched.py uses the exact registered tape prefix. Prior motor drive causally limits acquisition. Exploration and loss of old biases are not separated here. Erasing knowledge or signaling transitions is unacceptable in the actual controller.

## Verification and costs

Frozen calls compare learned bytes every decision and hash learned fields plus projection at endpoints. All 800 main schedule checkpoint replays matched compact observations, actions and rewards. An original U1 training replay matched the complete mixed state at seed 297000. The lock hashes passed. Verification, motor interventions and sensory audits are exploratory. See checks.csv, matched.csv and traces in the working directory.

Training CPU averaged .226 s U1 and .228 s U2 per mixed run. The final harness used 602 worker CPU seconds before checkpoint compression, about 163 seconds elapsed including saves and sampled peak process-tree RSS 602 MiB. Brain array 162,448 bytes plus 1,536 projection bytes per controller. The monitor excludes separate verification and pilot processes. No energy measurement, exact instruction matching or efficiency claim. No historical implementation replaced.
