# U5.5 · What remains unsolved

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Results](U55_RESULTS.md) · [Full paired decisions](U55_DECISIONS.md) · [Causal interventions](U55_CAUSAL_ANALYSIS.md)

## A large attribution improvement need not be learned causation

The old model allowed a quiet action to inherit a preceding cue's influence. U5.5 attenuates one block of temporal features when the population mean changes little. That bias makes it harder for a late blank-frame decision to defeat an earlier event. Both immediate and delayed events still receive learned, graded weights. The benchmark also makes the first D cue highly distinctive. Ranking it can therefore benefit from the input structure even with badly timed feedback.

The primary U5.5 D timing score was 63.30%, compared with 60.82% under shuffled feedback and 76.43% under the recency and salience control. The registered U5.5 minus shuffled difference was 2.48 percentage points [−0.61, 5.74], Holm p = 1. The control that removes temporal attenuation scored 0.38%. Removing weak-zero fitting alone left 63.52%. The zero-feedback treatment has no demonstrated independent timing benefit here. The signed ten-world task gives different evidence. Disrupting feedback reduced U5.5's rewarding choices from 92.48% to 33.45%. Removing feedback yielded 24.85%. The salience control retained the learned prospective readout and reached 92.10% rewarding choices with only 36.59% exact event timing. That dissociation rules out treating a high action score as proof of an accurate internal causal model.

## Acquire, store, rank, act

* **Acquisition.** In isolation the candidate scored 97.41% on held D and 99.04% on held C. It can acquire both mappings with the historical training exposure. Independent recall remained at 61.37%. Improving the time of credit for B cannot solve its incomplete acquisition.
* **Storage.** The full mixed learner still lost some causes from its four slots. Primary D availability of 83.45% sets a ceiling below the 90% event target for the recorded candidate set. A better ranker alone cannot cross that ceiling.
* **Ranking.** The payment frame rarely won in the candidate. Older encounters became a major source of false winners. Read the [causal breakdown](U55_CAUSAL_ANALYSIS.md) for a split between absent and stored causes. An external boundary reset would violate the information contract.
* **Policy.** Historical D requires a choice on the first frame. Payment arrives after intervening actions, too late to change that choice on the same encounter. At a fixed illuminated port, the initial B, C, D and F sensory patterns can coincide. D and F may require incompatible motors immediately. A newly sampled task is not uniquely inferable from this input alone. Conditional averages are diagnostic evidence of interference, not proof of a theoretical ceiling. A rule that always favored D could conceivably raise its score by sacrificing F.
* **Learning signal.** Mixed D pays one for the correct source choice and zero otherwise. Zero also occurs before a pending reward. Weak zero fitting updates the predictor, while the direct motor change still uses signed environmental feedback. On this task an error supplies no direct negative motor update. Changing the reward would obscure the comparison. The stored traces measure what actually happened on the original stream.

## Preservation, switches and exposure

In the primary cohort the candidate changed navigation return by −.3613 [−.4753, −.2496] compared with U5.4. This is larger than the .10 tolerance. The held D score after one block was 33.27%, then 33.26% after the second. The extended training budget did not repair mixed delayed reward. The primary ordinary eligibility controller reached 39.84% after two blocks despite always reporting the current decision as its bank-event proxy. That proxy reveals very little about the underlying decaying trace.

The U5.4 switch detector was intentionally left unchanged. Primary sensitivity was 48.98%, within-encounter false alarms 3.34%, false alarms on all non-switch steps 4.18%, precision 50.74% and alarms at same-family starts 50.47%. By encounter end 59.20% of switches triggered an alarm. The miss-inclusive latency was 4.51 steps. The detector appears sensitive to the visual structure of an encounter start. These data do not justify a claim of autonomous recognition of a new hidden rule.

## Failed attempts retained

Development used four seeds to explore binding temporal traces to sensory and recent-feedback populations, then modulation by population change. The first two representation changes improved delayed timing but substantially lowered paid recall credit. Linear attenuation recovered some recall and left a delayed timing deficit. The cubic attenuation with uncentered action deviations was locked for the main evaluation. The pilot logs *(local artifact not included)* preserve unsuccessful controls and source snapshots. This is engineering selection with substantial development uncertainty. Each fresh cohort evaluated the same version.

An initial compatibility check detected four changed spare values even in the historical arm. Gating these writes to the new variants restored exact U5.4 state equality. A development serialization error left a valid numerical archive and no JSON summary. Conversion to Python scalars fixed it, and rerunning produced equal arrays. The later descriptive rollback correction concerned examiner log-column semantics and did not modify any candidate, endpoint or comparator. The [reproduction guide](U55_REPRODUCE.md) records these details.

No task-specific rule or hardcoded event index was added to the learner. The gain, fixed sensory encoding, candidate admission priority, observation design and response bank are engineered assumptions. The shuffled mechanism introduces delay and discards queued rewards at call boundaries. The fresh-seed replication uses the same implementation and lab. These tests do not establish general causal inference.

## Which findings repeated?

Mixed D accuracy improved numerically from 30.26% to 32.50% in replication. The paired difference was +2.24 points [−.57, 5.26] with Holm p = 1. The mixed C and B credit gains also failed two-cohort confirmation. The primary navigation loss was followed by a smaller sample with the same direction but no adjusted confirmation. None of the six preservation margins passed in both cohorts. This is insufficient support for preservation and does not imply six demonstrated harms.

On the other hand, isolated D improved by 1.51 points in primary and 1.77 in replication, with Holm p = .00233 and .04968. Replicated gains in paid D timing, held timing and mass therefore coexist with an unconfirmed mixed behavioral gain. The recency/salience baseline won more correct D events in both studies, and shuffling feedback failed to show a corrected timing difference from intact U5.5. Even complete removal of the payment-time bias cannot by itself guarantee successful mixed behavior.
