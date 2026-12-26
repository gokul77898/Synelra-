# U5.4 · Why repairing recall harmed delayed reward

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Outcome report](U54_RESULTS.md) · Mechanism tests *(local artifact not included)* · [Causal trials](U54_CAUSAL_ANALYSIS.md) · Next diagnostic *(local artifact not included)*

## Admission and competition are different failures

The old archive function *(local artifact not included)* at lines 9–19 returned early on a low-contrast frame. The original world implementation *(local artifact not included)* presents two spatially uniform response frames for delayed recall B. The correct time could never enter the competition on those frames. Ordinary eligibility could still update motor synapses. U5.4 fixed admission while keeping four slots.

During the second mixed training block all 139,058 rewarded primary B responses were present. The current response won 109,830 times. The mean per seed was 78.97% versus 0% in the matched U5.3 run. An earlier encounter still won 1.42% of the time. A control changing only the recording policy reached 17.57% on the timing measure. Recording alone did not establish a replicated recall performance gain. A disabled learner can select the latest entry on ties and obtain 100% top timing with 24.92% recall accuracy. Top timing alone cannot demonstrate learning. U5.4 achieved 59.60% recall while ordinary eligibility achieved 59.69%.

For delayed reward D, the source is the first motor choice. Of 33,879 rewarded D encounters in the second primary training block, the actual cause was still present 30,737 times, yet selected only 160 times. Seed-mean selection fell from U5.3's 74.84% to .42%. Graded credit mass fell from 55.88% to 3.64%. The top event and total mass describe the competition, separate from the remaining ordinary motor trace. See training coverage *(local artifact not included)*.

### Held delayed reward, including unsuccessful trials

The following breakdown uses every full-exposure frozen D encounter. We added this descriptive analysis after reviewing primary results. It has no additional significance tests.

| At the payment frame | Primary | Replication |
|---|---:|---:|
| Trials | 9,600 | 1,920 |
| First action present | 7,983 (83.16%) | 1,585 (82.55%) |
| First action chosen for credit | 85 (0.89%) | 0 |
| Last action chosen | 6,993 (72.84%) | 1,372 (71.46%) |
| Intervening action chosen | 1,925 (20.05%) | 438 (22.81%) |
| Earlier encounter chosen | 597 (6.22%) | 110 (5.73%) |
| Mean mass on first action | 3.74% | 3.01% |
| Mean source score range when present | .517 | .479 |
| Mean largest competing range when source present | 1.422 | 1.375 |

The first decision was absent on 16.84% of primary trials. On 82.27% it was stored but lost. The predictor gives strong action-dependent output to uniform frames containing recent temporal activity. The exponential competition magnifies their larger output range. On successful trials alone the primary mean range was .483 for the source versus 1.389 for its strongest competitor when present. Thus eviction by itself cannot explain the failure. The range measures sensitivity of a fitted additive reward model. It does not identify which action was necessary. The primary *(local artifact not included)* and replication *(local artifact not included)* summaries separate reward status.

There are two additional limitations. First, the historical mixed task pays zero for pending outcomes and failures. The outcome predictor updates only on nonzero deliveries. This stream lacks the explicit negative examples supplied in the controlled tasks. Whether this difference causes the loss requires a matched intervention. Second, the first frame of C, D and F uses the same single-port alphabet. Among primary D starts after the first encounter, 73.94% had a cue whose D and F mappings disagreed. D success was 17.72% for those cues versus 56.47% where the mappings agreed. Replication gave 20.23% versus 61.18%. This is an association across random mappings. At an identical start the controller cannot know a newly sampled family with certainty. An examiner seeing the goal code has more information. Primary overlap counts *(local artifact not included)* and replication counts *(local artifact not included)* exclude the initial encounter from this comparison.

## Which mechanisms helped?

These estimates concern the second budget. Full intervals, same-budget pairs and smaller-budget results are in the decision ledger *(local artifact not included)*.

* Immediate motor credit gave 59.97% B and 27.93% D. Delayed sensory credit gave 52.34% B and 32.82% D. Ordinary eligibility reached 40.77% D. Even the delayed control with 83.80% correct paid D timing had low task accuracy. Improving a timing label alone is inadequate.
* Relative to gain-only competition, action-specific weighting failed to show a consistent gain. The two-timescale weighting reduced controlled rewarding choice by 2.46 and 2.21 points across the cohorts. Learned competition improved that score by 28.10 and 30.04 points. Its contrast also includes learned admission priority. The random-credit arm achieved 53.65% primary controlled success.
* Adding uncertainty and confidence regulation helped D by 4.76 and 4.95 points, at a controlled success cost of 2.48 and 2.90 points. Randomizing initial admission priority did not establish an independent advantage for learned admission.
* The temporal feature and eligibility change lifted mixed C by 29.90 and 32.24 points. It coincided with D losses of 6.44 and 5.05 points, which did not clear correction in replication. Gain and trace changes were bundled, limiting attribution. The learned prospective current helped signed-world performance. The [frozen intervention](U54_CAUSAL_ANALYSIS.md) shows little benefit for mixed D.
* The estimates support tradeoffs across controls. They do not isolate a particular past skill's destructive update. The mixed learner saw a random interleaving, and only temporal recognition had a matched separate acquisition experiment among the historical tasks.

## Switches and distractors

The original attenuation required forecast surprise and novelty relative to prior error. An unfamiliar family can present a familiar observation. A quiet frame has no spatial contrast and the prior rule suppresses the gate in that case. At matched smaller exposure U5.3 detected 4.46% of switches, close to the historical 4.31%. The new continuous gain responds strongly when contrast rises abruptly. Replacing it with the old gain in U5.4 dropped full primary sensitivity from 48.99% to 3.67%. The new gain also increased within-encounter alarms by 1.14 points. The increase in post-switch D did not pass correction. The onset detector reacts strongly to what the preceding encounter looked like. D after another D triggered on 99.74% of starts, compared with 39.94% after another family. C after C produced zero alarms, compared with 60.37% after another family. Source counts *(local artifact not included)* are pooled over starts.

| Full primary temporal intervention | Alarm at intervention | Final response accuracy |
|---|---:|---:|
| Longer blank delay | 0% | 99.10% |
| One missing frame | 0% | 98.97% |
| One random sensory frame | 86.31% | 29.65% |
| Opposite-port cue during delay | 0% | 3.16% |

The perturbations use separate frozen copies of the isolated temporal controller. The middle frame varied and the original reward criterion stayed fixed. A random frame is an extreme false-alarm condition even though natural within-encounter alarms are below 5%. A contradictory cue can disrupt temporal processing without triggering the gate. The replication accuracies were 99.38%, 99.27%, 30.94% and 2.60%. In continuous mixed evaluation, the next eligible non-start frame triggered zero alarms following both successful and unsuccessful B, C, D and F responses. Final-frame responses have no such non-start successor and were excluded. After a negative reward and with no intervening start, the primary rate was 3.52%. These conditional measures do not test all mistakes or imply autonomous change recognition.

## Development record and boundaries

Before locking the study a native build had colliding enum names. The first invocation *(local artifact not included)* failed to find the resulting library. The collision was resolved with explicit suffixes. The first candidate emitted no switch alarms on its pilot. Later development versions traded false alarms, temporal recognition and navigation. Seven source snapshots and pilot outputs are retained in proof54. A development assertion *(local artifact not included)* caught flattened perturbation clocks. Reshaping the same clocks by encounter fixed the interface before registration. Both development runs *(local artifact not included)* then completed. The candidate was locked once for both final cohorts. No failed scientific arm was dropped. The separate examiner and post hoc scripts did not change training, evaluation or thresholds. No external model or backpropagation selected actions. The inherited generator constructs supplementary preview arrays, but the U5.4 simulator receives only current world observations and the motor race randomness at choice time. The experiment does not establish general-purpose causal reasoning.
