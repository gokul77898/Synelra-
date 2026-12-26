# SYNTRUM U5.3 · What the controller can see and change

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Equations](U53_EQUATIONS.md) · Information audit *(local artifact not included)* · [Trial definitions](U53_PROTOCOL.md) · Generator *(local artifact not included)* · Native controller *(local artifact not included)*

## Information path

1. In brain53.cpp *(local artifact not included)* lines 23–38, each of four ternary ports drives three existing spiking sensory cells over three ticks. Voltage, recurrent current and fatigue persist. No supplementary preview is read. The unused legacy listen function is present in the included source, never invoked in the new native loop.
2. Lines 98–139 retain competitive prototypes of the previous pooled activity, present activity and last feedback. An action-conditioned linear sensory forecast updates from the actual subsequent firing. This is the original synaptic delta rule. Lines 137–215 form the context gates and 980 motor features. These include engineered interactions between recent history, activity, action and reward.
3. The existing motor weights and matched past response patterns provide currents to the four motor scores (lines 216–253). A common temperature can reduce overconfidence. The smallest exponential race time selects an action, using independent clocks shared across arms. This is a hybrid spiking sensory circuit and continuous readout. It has neither a fully spiking motor layer nor a separate planner.
4. policy53.hpp *(local artifact not included)* lines 8–88 preserve up to four activity-contrast events in temporal order, even when two choices use the same motor. The new mechanism estimates how much each past event's predicted payoff would vary across actions. It produces a distribution over events, selects a top event for the response reservoir and mixes past local drives for motor updates. Selection occurs before feedback. It cannot consult future events.
5. The examiner in policy53.hpp lines 113–149 computes the actual consequence only after selection. World variables, cue order, true causal indices, correct motor mapping and delay are never passed to choose, attribute, credit53 or teach. The examiner-only intervention array is rejected during training. Existing worlds use the unmodified World at experiments/diversity.cpp lines 22–82. The custom task generator is lab53.py *(local artifact not included)* lines 25–72. It supplies neutral, missing and sensory frames plus separate private examiner metadata. Exposure to feedback is part of the task.
6. brain53.cpp *(local artifact not included)* lines 255–315 apply reward-modulated motor plasticity and activity-dependent rewiring. policy53.hpp *(local artifact not included)* lines 89–108 learn the shared consequence predictor from the aggregate observed error. All updates are forward, local products with global modulators. There is no differentiation through past neural states. The controller receives neither an alternative-action payoff nor a simulator query.

## Capacity accounting

| Resource | U5.2 | U5.3 |
|---|---:|---:|
| Spiking sensory cells | 12 | 12 |
| Motor outputs | 4 | 4 |
| Motor features | 980 | 980 |
| Live motor contacts / possible | 3,606 / 3,920 | 3,606 / 3,920 |
| Positive-feedback records | 64 | 64 |
| Event traces | 4 | 4 |
| Active transition prototype slots | 192 | 128 |
| Persistent doubles | 25,632 | 25,632 |
| Transient doubles | 4,549 | 4,549 |
| Full state plus 192 fixed projection doubles | 242,984 bytes | 242,984 bytes |

The new predictor reuses storage previously occupied by 64 ten-component prototypes. Of those 640 doubles, 604 encode a distributed response map, two hold the mean outcome and exponentially weighted error, and 34 are unused. The corresponding 64 prototype counts also remain idle. This trades prototype capacity for prediction. It introduces no new hidden population or task-specific motor pathway. The actor uses the same contacts. A fixed projection, original action-conditioned sensory model and 64-slot associative memory remain. The four traces now store four recent contrasting events in place of U5.2's one trace per motor. The previous spare activity array supplies 48 firing indicators and, only for the feedback-shuffle control, 64 buffered outcomes. Temporary arithmetic arrays are allocated on the stack. No transient candidate or predictor state grows with the number of encounters. No world data are cached in the policy.

## Frozen versus adapting

Ordinary training starts once per independent comparison. The causal worlds are separate acquisition tests. In the six-task mixed and sequential studies one controller continues across all tasks, including revisits. The evaluator copies the full current state for each probe. It never calls an external reset between encounters, including the train-to-test transition. The policy can change voltage, fatigue, recurrence, fire rates, sensory errors, traces, previous action, previous reward, novelty, activity gates and candidate priorities while frozen. Predictor parameters, motor weights, masks, support statistics, prototypes and response bank all remain fixed. Every frozen decision compares the learned struct byte for byte. Each probe also hashes the entire persistent prefix and fixed projection. The learning-disabled arm still exhibits transient activity.

## Controls and interpretation

The two legacy variants share a compatibility kernel. U5.1 retains the current event at payment. U5.2 chooses the most salient surviving motor-specific trace. They are checked against the independently built U5.2 simulator and selected original U5.1 runs. The experimental variants use the reduced prototype bank and compute the same auxiliary scores, even in arms that ignore them for selection. Exposure budgets and representational limits are matched. The number of arithmetic operations can differ. A scrambled policy permutes live motor weights in a clone after the same training. It leaves the learned attribution predictor intact. Thus a high attribution score after scrambling is possible. A separate intervention erases or permutes that predictor.

The names u51 and u52 here refer to the prior continuous combined controllers. The u52memory control retains the U5.3 credit mechanism and uses the original U5.2 continuity equation with the reduced bank. The inherited simulator combines spiking sensory computation with explicit feature engineering, kernel lookup, global competition and local updates. No claim of anatomical fidelity follows. These environments have an explicit action and feedback channel, small sensory alphabets and externally specified reward functions.
