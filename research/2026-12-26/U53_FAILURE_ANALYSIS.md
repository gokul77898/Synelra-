# Why learning the relevant event did not solve continual learning

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


## Causal identification versus action selection

A payment arrives **after** the action. A model can estimate the action dependence of that payment accurately even when the actor is weak. Alternative predictions enter past eligibility and the stored positive response, with no direct path into the motor logits for a current choice. In particular, the predictor is queried after motor selection. A frozen predictor cannot directly correct a frozen motor weight. This explains why motor permutation left event identification intact and why identifying a new responsible cue in J coexisted with poor motor performance. A large range is possible even for a badly calibrated prediction.

The temperature adjustment multiplies all motor scores by a gain no greater than one. Persistent absolute prediction error widens action sampling even when a favorable action is already known. The plasticity multiplier is between .35 and 1, so low confidence attenuates both beneficial and harmful updates. The clean single omissions improved reward success in both cohorts. These interventions do not establish an optimal temperature or learning rate.

## A mismatch between reward semantics

In the new causal tasks a nonzero signed signal marks every outcome. In the original recall, temporal, delayed-reward and alternation worlds, a wrong response returns zero, as do many frames where feedback is pending. The U5.3 predictor skips learning on a zero signal. Its motor update is proportional to the scalar reward. The policy therefore has no explicit negative correction from these failures. It also treats a successful immediate response as potential evidence for earlier salient cues. Only the delayed-reward task D was designed to pay a different earlier action on an otherwise quiet final step. See environment code *(local artifact not included)* and the new update rule *(local artifact not included)*.

A positive reward reduces older candidate gains by 90%. Repeatedly successful actions within one encounter can suppress relevant records. A missed reward can leave stale candidates active. This interaction creates a dependence on reward frequency even with no explicit boundary labels. The randomized schedules and no-cause controls limit easy explanations. They cannot establish invariance to all reward frequencies or all cue features.

## Failure of the switch signal

The conflict readout is multiplied by contrast and divided by a function of recent forecast error. It is designed to ignore quiet gaps, including gaps in which a real change has not yet become observable. One thresholded scalar must discriminate a legitimate new cue from a new task. The result is a very conservative detector. Inside-world false alarms are below 5%, with true detections barely above the same-family start rate. Neither low false alarms nor the absence of a fourth-step false alarm implies strong memory. Compared with U5.2 the predictor also traded away one third of the transition prototypes. No intervention here isolates a pure prototype-count effect.

## Rejected interpretations

- Identifying 100% of E sources with long lags does not establish learning arbitrary delay schedules, many-event chains or hidden causes. Retaining a high-contrast sensory relation across quiet frames can suffice.
- The tested confidence surrogate does not represent the probability that any earlier action mattered. A highest-scoring event always exists in a nonempty candidate set. I and M expose this limitation.
- Smaller motor damage cannot establish preservation if the starting skill is poorer. Navigation, delayed recall and alternation must be checked separately. The combined policy fails the latter two.
- A consistent reduction in direct control errors cannot be inferred from the few observed mediated events. The complete E do-interventions probe one family. The fixed-order tasks are intentionally sensitive to rank. No general claim of causal reasoning follows.

## Implementation and operational record

Before locking, an overly strict disabled-control check also compared changing transient activity. It failed in initialCheck.log *(local artifact not included)*. The final verifier checks the persistent fields and projection exactly while permitting firing and recurrence. Initial compiler and local dependency issues were resolved before evaluation. The locked examiner assertion subsequently failed and was repaired in a separate file with its own lock. See failed run *(local artifact not included)*, reproduction *(local artifact not included)* and repair *(local artifact not included)*. The first supplementary development report attempted to read u51adapt instead of Ju51adapt. Its log *(local artifact not included)* and initial reader *(local artifact not included)* are retained. The corrected reader uses the J prefix for all reversal curves. It reads the same saved data and does not enter training or the locked inference.
