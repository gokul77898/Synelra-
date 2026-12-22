# SYNTRUM | How many conflicting rules can be retrieved?

**The unchanged lock-in controller retrieved both original rules with every learned parameter frozen. Generalization broke down at the third random mapping.** All rules had positive return together on 86 of 100 random pairs, 19 of 100 triples, four of 100 sets of four and none of the six- or eight-rule sets. A separate change to the lifetime of motor regulation restored delayed-response retention to the historical controller's level.

![Learning each mapping alone and after other rules](experiments/general_data/capacity.svg)

[Protocol](GENERAL_PROTOCOL.md) · [Source audit](GENERAL_AUDIT.md) · [All statistics](experiments/general_data/tables.md) · [Reproduction](GENERAL_REPRODUCE.md) · [Code](general-complete-source.zip)

The preregistered evaluation used 100 fresh paired seeds, 222000–222099, after development on 221000–221002. Each return sums the unchanged rewards over 24 moves. Positive return means payments exceeded movement and collision costs. Intervals are pointwise 95% seed-bootstrap intervals. Reported p values include Holm correction across all 99 registered comparisons. The unit of analysis is a seed, including its rule order, initial weights, worlds and motor randomness.

## 1. Retrieval without retraining

Each network first learned A and B for 240 episodes apiece. We then froze it for 240 unseen episodes of A followed immediately by 240 of B. Routing and neuronal activity remained live. Every persistent parameter check passed. No frozen step could alter the motor weights, predictive models, statistics or connectivity.

| Controller or intervention | Returning A | Returning B |
|---|---:|---:|
| Historical two-bank controller | −1.037 | −1.955 |
| Unchanged lock-in controller | **+.940 [.847, 1.035]** | **+.973 [.842, 1.099]** |
| No prediction evidence | −1.653 | −.279 |
| Random routing | −.257 | −.368 |
| Shuffled experienced consequences | −.148 | −.081 |
| First bank forced | +.947 | −1.961 |
| Second bank forced | −1.887 | +.974 |
| Separate episode-local variant | +1.069 [.974, 1.164] | +1.042 [.939, 1.147] |

Both primary returns and the gain in average return over each causal control were supported (adjusted p = .00099). Both skills were positive together on 99 seeds for the unchanged controller, three for the historical controller and 96 for the separate variant. This longer frozen test uses 240 episodes per rule. It should not be compared directly with the previous study's 12-episode panels.

The first 20 frozen episodes already averaged +.894 for A and +.976 for B. The first positive five-episode window ended after a mean 5.92 [5.46, 6.52] episodes for A and 5.79 [5.23, 6.72] for B. Both passed the registered ten-episode threshold. Mean first-bank share changed from .997 on A to .002 on B. The opposite signs of the forced-bank contrasts show why routing mattered. Bank numbers were never assigned to rules.

For a separate matched test, networks experienced identical further A and B training worlds and motor clocks with updates enabled or frozen. Subsequent unseen return was +1.009 versus +.944 for A and +1.013 versus +.974 for B. The incremental advantages of training were +.065 [−.022, .150] and +.038 [−.039, .115], both adjusted p = 1. The frozen test establishes retrieval. These null comparisons do not establish that further training has no effect.

## 2. Random mappings and the capacity failure

We sampled eight distinct permutations per seed without replacement, randomized their order and varied each duration from 192 to 288 episodes. At each prefix we retested every rule from the same frozen checkpoint. Fresh networks also learned each rule alone on the exact same training segment. The forced column uses whichever bank performed better on separate calibration layouts. The controller never receives that selection.

| Rules | Trained alone | Frozen mean [95% interval] | Calibrated bank | All rules positive | Mean positive fraction |
|---:|---:|---:|---:|---:|---:|
| 2 | +1.135 | +.915 [.800, 1.027] | +.961 | 86/100 | 91.5% |
| 3 | +1.131 | −.244 [−.400, −.090] | +.055 | 19/100 | 57.3% |
| 4 | +1.110 | −.587 [−.740, −.440] | −.356 | 4/100 | 40.0% |
| 6 | +1.123 | −1.085 [−1.224, −.946] | −.801 | 0/100 | 22.3% |
| 8 | +1.108 | −1.260 [−1.396, −1.127] | −1.014 | 0/100 | 15.9% |

Only two rules passed both success tests, positive average return and all rules positive on more than half the seeds. The paired drop from two to three was 1.159 [.978, 1.338], adjusted p = .00099. The triple mean was below zero even after correction (p = .04125). Zero observed successes does not imply a zero population probability.

**The third mapping failed at both learning and selection.** The preregistered calibrated-bank gain at three rules was +.299 [.216, .386], adjusted p = .00099. Even that intervention left average return near zero. The average route share on the calibrated bank fell from 95.9% for pairs to 75.3% for triples and 61.7% at eight rules. Mean deterioration from each rule's immediate post-training score was .471 [.406, .537] at three rules. The evidence points to memory loss, failure to acquire under prior training and selection error.

A descriptive breakdown isolates the third skill. It averaged +1.124 when trained alone, positive on 96 seeds. As the third skill it averaged −1.368 immediately after learning, positive on 38 seeds. On 60 seeds neither individual pathway yielded a positive third-skill score. The first two skills also lost .597 on average following the third. Better selection alone therefore has limited potential within these learned banks. We did not test every possible mixture of their weights. These results locate a failure in this controller and schedule, not a universal limit of two memories.

## 3. Unseen worlds and unexpected changes

The examiner switched between learned A and B after randomly drawn intervals of 35–145 moves, including inside episodes. Average changes per 96-episode stream were 25.03. All perturbations used the same underlying schedules, initial layouts and motor clocks. Alignment means average route mass on the bank favored by separate return calibration.

| Frozen lock-in condition | Mean return [95% interval] | Alignment | Episode-local return |
|---|---:|---:|---:|
| Unexpected changes, clean inputs | +.825 [.747, .903] | 92.7% | +.958 |
| Moving obstacles | +.863 [.787, .939] | 92.5% | +.987 |
| 10% independent corruption per sensory port | +.435 [.366, .506] | 81.4% | +.458 |
| Payment three moves after collection | +.725 [.650, .800] | 92.8% | +.839 |

All four returns and alignment above .5 were supported (adjusted p = .00099). Noise cost .389 [.339, .439] and longer feedback delay cost .100 [.078, .122]. The delay also causes more terminal payments to expire. The experiment cannot attribute the full reduction to inference. No reliable moving-wall cost was observed.

A previously unseen swap of two commands scored −.564 [−.660, −.465] after training A and B. Training a different network on A then the swap produced +.725 on A and +.732 on the swap. The controller can learn the partial remapping as one of its two rules. It did not infer that new mapping from the earlier pair alone.

## 4. Restoring delayed responses

On the previous seeds old-cue retention declined from 45.81% to 43.69%. The current paired experiment reproduced the direction. The original scored 46.61% and the unchanged lock-in controller 43.70%. All delayed trials used the original Python simulator.

| Independent intervention | Initial accuracy | Old cue after conflict | New cue |
|---|---:|---:|---:|
| Historical controller | 61.81% | 46.61% | 37.41% |
| Unchanged lock-in | 58.44% | 43.70% | 37.75% |
| Disable motor attenuation | 61.81% | 46.61% | 37.41% |
| Disable transition evidence | 58.44% | 43.70% | 37.75% |
| Disable recurrent sensory current | 24.31% | 24.31% | 25.50% |
| Reset transient regulation at episode boundaries | 61.81% | 46.61% | 37.41% |

A delayed trial emits one command. The transition predictor has no within-trial history to process. Disabling it left every delayed training and probe record identical to lock-in. The prior trial's reward deficit could still attenuate the next motor race. Turning attenuation off reproduced the historical records exactly. Removing recurrent sensory current collapsed retention to near the four-way chance level.

The separate EpisodeLocal controller resets only the transient deficit and surprise at normal episode boundaries. The learned parameters and evidence-weighted pathway shares persist. It exactly restored the original delayed records across all 100 seeds, improving old-cue accuracy by **2.91 percentage points [1.36, 4.52]** relative to lock-in, adjusted p = .00646. This restores the baseline on this assay. Its absolute retention is still modest. The variant passed both frozen navigation margins and recovered within the latency criterion. No episode reset was triggered by a rule change.

**Independent navigation acquisition was only partially preserved.** For fresh A, the historical, lock-in and episode-local controllers scored +1.178, +1.037 and +1.078. Neither new condition cleared the registered .20 margin after correction. For independently trained B, the scores were +1.104, +1.104 and +1.240. Both cleared the margin (adjusted p = .03936 and .00099 respectively). The episode-local variant was not used for the multi-rule capacity experiment.

## 5. Simulator fidelity, costs and limitations

The reference Python and native A → B → frozen A → frozen B schedules matched all 2,304,000 step records, including observations, commands, positions and payment events. The first 20 preregistered Python triple checks included one trajectory divergence. Following that observation we extended the **descriptive cross-check** to all 100 seeds, with no parameter change. The original simulator gave −.247 mean return and 19/100 joint successes, compared with −.244 and 19/100 natively. One seed accounted for the gap. Python tests of the episode-local variant yielded +1.070 and +1.042. Some commands differed in one returning A trajectory and three returning B trajectories. The same seeds were reused, so this verifies implementation agreement on the main conclusions without providing independent replication.

Of 48,000 held layout draws, two in seed 222020 shared the same starting grid and position (indices 215 and 404). They had different spawn streams. No training grid and start overlapped the held set. We retained all outcomes. Repeated matched test panels were read-only, with no feedback into training. The comparison is specific to four-command permutations, recurrent sensory architecture, observation semantics and schedules tested. The two-bank result does not establish how to store additional conflicting skills.

| Run | Wall seconds | Summed worker CPU seconds |
|---|---:|---:|
| Registered native experiment | 30.81 | 103.45 |
| Registered Python verification and delayed trials | 105.71 | 457.62 |
| Additional Python cross-check | 94.40 | 457.09 |

Registered jobs overlapped on the local Apple M2. Maximum recorded worker RSS was 47.0 MiB native and 38.0 MiB for the registered Python run. No energy or simultaneous system-wide memory measurement. Native trials included 17,863,728 training and 24,307,200 frozen decisions, 3,100 checkpoint states and 18,400 frozen calls. Restart from each saved AB checkpoint reproduced every frozen A/B record and trace. Four complete native seed reruns and all six development archives from a clean source extraction matched. Both historical and current source registrations passed verification.

[Paired measurements](experiments/general_data/final-statistics.csv) · [Numerical verification](experiments/general_data/final-verification.csv) · [Additional simulator check](experiments/general_data/extra.csv) · [Descriptive third-skill analysis](experiments/general_data/exploratory.csv)
