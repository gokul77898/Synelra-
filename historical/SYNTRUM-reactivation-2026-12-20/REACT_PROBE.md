# Does loss of a recorded response imply loss of a skill?

This is a separate preregistered diagnostic. An increase in discrepancy from old neural responses might indicate interference, or it could reflect a useful correction. Test the sign of this discrepancy against the sign of actual navigation changes. No branch outcome, held return, rule or classifier enters the learner. Use only development seeds 181000–181002 before the lock. Use all 100 paired seeds 182000–182099 after the lock. These overlap the main validation cohort by design. There is no claim of independent replication across those studies.

## Live samples

The examiner runs the same 24, 16, 16, 16, 16 and 16 episodes of 24 decisions under mappings A → B → A → B → C → A. The two-pathway importance controller records genuine experience with replay learning disabled. The examiner chooses one uniform decision in each of the two 192-decision halves of every stage after the first. Each seed contributes ten proposals. There is no sampling on update size or reward. Save the complete controller immediately before reinforcement, including memory, stochastic state and the ongoing neural response, and record the actual subsequent state hash. The external log includes movement and position for verification. Those fields never enter memory.

Clone the controller twice and take the actual reinforcement step, checking both copies against the recorded state hash. In one copy restore both motor banks to their pre-update state. Keep the normal change in the other. Predictors, importance, memory and all other learning are identical. Freeze learned arrays in both branches and check protected-state hashes against saved values. This is a test of the whole motor write, as distinct from a lesion of one contact.

## Response reactivation and comparison

Use all 192 prior reservoir slots as they stood **before** the update, with no filtering on age, task, reward or future outcomes. Use the decision frame of each slot once. For stored sensory firing vector x, routing shares c and motor distribution p, replay the stored activity through bank matrix W and the existing exponential motor race distribution. Its response probability vector is q = softmax(sum_k c_k x W_k). The route and sensory activation come from the historical experience. Holding those activations fixed tests transmission through the motor contacts. It does not test whether the network can reproduce the old activations autonomously.

For a branch calculate the mean across records of KL(p || q), the sum over motor outputs of p log(p / q) in nats. Define the memory score as post-update minus pre-update mean KL. An increase predicts harm. The simple comparator sees no memory and predicts harm when the sum of squared motor weights increases. Equal scores get half credit. There is no fitting. The archive includes each reactivated distribution. Report mean total variation between branch distributions and sign agreement of the KL differences computed separately for even and odd storage slots. Slot splitting is a descriptive reproducibility check on the score, with shared history and potential dependence across the two subsets.

## Actual effects and inference

For each proposal test current and all distinct previously encountered mappings other than the current mapping, separately. Average earlier effects equally over those rules. Also report the effect on the most recent previous rule descriptively. Evaluation starts at a new episode, retaining the learned routing share and allowing it to evolve. The historical frozen simulator evaluates 100 held decisions over four 24-step episodes and four decisions of a fifth, with eight independent blocks of five new layouts and 16 different clocks and replacement tapes per block. Groups start at 10300 + 8 times event number + block. Tapes use independent RNG stream 83. Both doses and all rules share the same layouts, motor race clocks and replacement ranks. The mapping affects only the environmental consequence after motor selection. The original cost, collision penalty and next-step food payment are preserved.

The effect is the full minus suppressed cumulative return averaged over 128 trajectories. Sign calculations count food and collisions in fifths to ensure exact return ties cancel. Keep ties in all means and report their count. Sign discrimination conditions on nonzero effects and uses balanced accuracy, the mean of the fractions correctly identifying harm and benefit. The reference for any constant sign is .5.

Use 20,000 paired whole-seed bootstrap resamples (NumPy seed 1828301), preserving the ten events in each cluster and recalculating class denominators per draw. Report pointwise 95% percentile intervals. Compare memory balanced accuracy to .5 and to the comparator on each of earlier and current skills. Use centered two-sided bootstrap tests with plus-one correction and Holm adjustment across these four contrasts. Require both signs to appear in at least 20 distinct seeds each and defined bootstrap scores throughout for inference. Otherwise assign p = 1 and no pass. The earlier-skill hypothesis requires both earlier-skill contrasts to have positive lower bounds and Holm p below .05. Current-skill results are separate. Do not change replay, sampling or selection after seeing these results. Intervals condition on the finite matched trajectory estimates. A useful signal here need not improve an actual controller. A frozen single-write contrast cannot identify the effect of sustained training.

## Reproduction

Run from the study root after checking the source lock. Use a fresh output folder. Never overwrite an old cohort.

~~~sh
env/bin/python -m experiments.react_probe dev --workers 3
env/bin/python -m experiments.react_probe final --workers 5
~~~

Under experiments/reactivation/probe the dev and final directories contain per-seed zlib-compressed protocol 5 archives, events.csv and summary.json. Open only trusted archives. Reconstruct the branches using doses(event). Unpack paired receptor, action and reward tapes with unpack(event). Axes are mapping, dose (suppressed then full), block, replicate, step and field. The first field is a base-three receptor code, least significant port first. The second is command + 4 × collision + 8 × paid food. Recover the actual scalar reward as paid food − .03 − .2 × collision. The summary gives hashes, costs, per-class support, estimated effects and all tests. The runner verifies recorded memories against the actual history, clock and sensory patterns, all proposals and branch hashes, response and payment arithmetic, layout overlap, full reference training trajectories and complete paired rollouts on every 25th seed. Retain results of any failed development attempt separately.
