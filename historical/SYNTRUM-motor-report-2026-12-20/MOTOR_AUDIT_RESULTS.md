# Which motor synapses were worth protecting?

The two-pathway baseline showed **real specialization**, but the sign of a change in old action likelihood was an unreliable guide to which updates to block. The analysis below covers 100 fresh seeds, all 249,600 training decisions and 14,976,000 individual efficacy observations across the 60 occupied bank coefficients. The controller saw the ordinary receptors and rewards throughout. Only the offline examiner could identify earlier successful moves retrospectively.

## Which contacts mattered?

For each action followed by a paid food reward, measure how much removing one occupied coefficient changes the chosen action's log probability on the recorded neural activity. The four addresses with the largest average contribution, conditioning on the address existing at initialization, reflected the experienced mapping.

| Prior experience | Path | Sensor → motor, from highest average support | Mean contributions in that order |
|---|---:|---|---|
| First A | 0 | 8→2, 2→0, 5→1, 11→3 | .0650, .0506, .0417, .0316 |
| First B | 1 | 2→2, 8→0, 5→3, 11→1 | .0224, .0211, .0206, .0196 |
| Second A | 0 | 8→2, 2→0, 5→1, 11→3 | .0992, .0790, .0751, .0621 |

Sensory indices 2, 5, 8 and 11 encode adjacent food at the four receptor ports. The motor commands supporting collection reversed in B. Direction and contact rankings were determined after recording behavior. The learner received neither these rankings nor command labels. These descriptive ranks pool different random masks. For example, bank 0 at 8→2 existed in 60 seeds. [All address averages](experiments/motor/audit/addresses.csv) and [per-seed measurements](experiments/motor/audit/contacts.csv) include support, update projections and intervention membership.

**Causal check.** Deleting up to five high-support coefficients from the earlier network cost 0.590 return [0.444, 0.734]. The same deletion cost 0.418 [0.281, 0.557] more than random deletion with counts matched per bank. Both Holm p = .00022. Thus measured contributions identify sets of behaviorally useful connections. The test does not establish a separate causal effect on return for every coefficient.

## Where interference occurred

The bank arrays occupy the same 30 addresses but store separate values and separate eligibility traces. A trace can outlive a change of leading pathway. The model does not transfer the trace from one bank to another. Each update was reconstructed numerically from the actual score, routing, stored eligibility and reward prediction error, including clipping. All training episodes started with zero bank eligibility.

* Pathway activity was at most .10 on 39.59% of bank-decision opportunities. Every such opportunity had some nonzero change, yet these updates accounted for only 3.17% [3.12%, 3.23%] of total absolute realized movement.
* Leadership changed on 2.09% of consecutive within-episode decisions. Contributions carried from steps with the opposite leader accounted for 2.62% [2.41%, 2.84%] of gross proposed movement. This ratio precedes clipping and allows cancellation between components.
* On average 31.91, 31.68 and 44.05 of the 60 coefficients had opposing successful-action slopes between an earlier skill and intervening training before the three returns. Co-use alone did not reliably identify which restorations helped more than random restoration.

The table gives changes in frozen return per 24 decisions. All use actual autonomous routing on two new matched layouts per seed, 20,000 bootstrap draws and Holm correction across 11 prespecified paired tests. The examiner applied changes to a copy. Replays of selected updates keep the original experience and error tape fixed, then run new closed-loop episodes. Retraining with different actions can give different effects.

| Intervention | Comparator | Mean difference [95% CI] | Holm p |
|---|---|---:|---:|
| Restore up to five coefficients with the worst cumulative projection | Later checkpoint | +0.177 [0.058, 0.299] | .03486 |
| Same | Random same-bank restoration | +0.143 [0.029, 0.264] | .12396 |
| Same | Same addresses in opposite bank | +0.081 [−0.040, 0.206] | .81102 |
| Restore coefficients with opposing successful-action slopes | Later checkpoint | +0.101 [0.013, 0.192] | .14480 |
| Same | Random same-bank restoration | +0.008 [−0.098, 0.111] | 1.000 |
| Omit all weak-pathway updates | Later checkpoint | +0.014 [−0.043, 0.075] | 1.000 |
| Remove contributions carried from the opposite leading route | Later checkpoint | +0.013 [−0.049, 0.075] | 1.000 |
| Remove the highest predicted harm events, up to 1% | Later checkpoint | −0.541 [−0.703, −0.377] | .00022 |
| Same | Same bank and magnitude decile control | −0.662 [−0.836, −0.487] | .00022 |

Restoring specific earlier values helped relative to leaving the later checkpoint intact. Superiority over the corresponding random-contact control did not survive correction. Weak-pathway and lingering eligibility contributions were measurable, but removing them alone did not establish a reliable benefit.

## Why deleting predicted harmful updates backfired

A positive projection means an update locally decreases the probability of previously rewarded motor choices. At the three returns, respectively 49.1%, 50.1% and 49.3% of intervening decision-level updates had that sign in aggregate. The prior success score measures consistency with earlier behavior. It does not price wall collisions, exploration or the utility of a changed action in a new state.

The supplementary analysis below was specified **after** the intervention results and uses the same seeds. It does not alter the registered contrasts.

| Later bank variant | Change in earlier successful action log probability from original | Distance from earlier weights | Mean max action probability | Paid food | Collisions | Repeated collisions |
|---|---:|---:|---:|---:|---:|---:|
| Untouched | −.129 | 3.196 | .541 | 1.728 | 7.617 | 2.627 |
| Restore high-damage coefficients | +.016 | 2.823 | .532 | 1.825 | 7.217 | 2.383 |
| Remove high-damage events | +.124 | 4.845 | .601 | 1.682 | 10.087 | 5.088 |
| Decile control | −.096 | 2.960 | .532 | 1.787 | 7.300 | 2.387 |

Removing only the updates opposing old success reinforced the old actions beyond their original likelihood. The resulting weights moved **farther** from the earlier values. Of the 0.541 return deficit relative to the untouched checkpoint, 0.494 came from 2.47 additional wall collisions and 0.047 from fewer credited items. On fixed earlier held activity, individually applying the targeted changes reduced mean immediate wall probability by .000169 and paid-food opportunity probability by .000126 per edit. Removing all of them also removed useful corrections. These instantaneous effects are conditional on the old neural state and cannot simply be summed to predict trajectory returns.

The decile control matched coarse size bins, leaving a mean absolute update of .04583 versus .07517 for targets. A second exploratory control matched within pathway and sign to the closest available non-target update, without replacement. Mean absolute size rose to .07099 and the mean absolute mismatch was .00476. Targeted deletion still scored −0.485 [−0.680, −0.296] below the more closely matched deletion. Matching is imperfect and this check is not an independent replication.

[Audit protocol](MOTOR_AUDIT_PROTOCOL.md) · [All measured contrasts](experiments/motor/audit/summary.json) · [Individual event indices and projections](experiments/motor/events.csv) · [Descriptive readouts](experiments/motor/write-diagnostic.json) · [Nearest-size check](experiments/motor/matched.json)
