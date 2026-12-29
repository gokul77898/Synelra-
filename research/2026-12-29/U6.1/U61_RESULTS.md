# SYNELRA U6.1 · Context controls first choices, but retention and overall reward still fail

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Stop at the diagnostic gate.** U6.1 passed 9 of 15 necessary comparisons on 16 fresh independent seeds. It demonstrates learned context-dependent control on distinguishable opposing histories. The first registered failure was learning a third skill while protecting the earlier motor associations. The original and persistent six-task benchmarks also failed. Keep U5.5 and U6 unchanged. The 100-seed primary and 20-seed replication cohorts were withheld.

Architecture and equations (private record) · Routing (private record) · Causal evidence (private record) · Interference (private record) · Retention (private record) · [Tables](U61_TABLES.md) · Protocol (private record) · Reproduction (private record)

## What changed

The new readout selects up to two of the twelve existing learned context groups. It normalizes their collective motor contribution separately from the common contribution, adjusts their relative influence using prototype separation and limits reward-dependent writes to currently active or retrospectively participating groups. All controllers use the same neuron count, structural motor budget, observation format and interaction counts. The proposal introduced no additional trained model, task router labels or backpropagation.

The historical U6 reproduction confirmed the 6.582-fold motor contribution imbalance. Removing the bound contribution preserved the highest-scoring motor on 97.27% of the historical inputs. Eliminating the common pathway instead damaged full-task performance. The design kept both.

## What worked

After 60 steps of informative prior experience, the network had to respond to the same current cue under opposing private motor maps. U6.1 earned **68.10% [65.10%, 71.09%]** on the first decision. The matched U6 baseline earned 47.01%, normalization alone 56.90%, routing disabled 38.80% and random routing 36.33%.

Swapping the two histories' context states reduced accuracy to 13.15%. Silencing the strongest active group reduced it to 36.46%. Silencing an unused group left it unchanged. The intact advantages over swapping, relevant silencing, U6, normalization, routing off and random routing all passed the registered comparisons with Holm-adjusted p = 0.000229 each. These are behavioral interventions under frozen learned parameters. They show that a learned route changed actual decisions.

![Paired behavioral results](U61_ROUTING.svg)

## Where it failed

|Test|Reference|U6.1|Interpretation|
|---|---:|---:|---|
|Opposing pair across continuing and changing runs|U6 48.54%|65.49%|Aggregate improvement|
|First encounter immediately after an unannounced change|U6 35.49%|14.93%|Old mapping often persisted|
|Third skill acquisition|U6 59.83%|41.41%|Failed preservation margin|
|Opposing pair after the third skill|U6 39.13%|53.68%|Higher absolute retention|
|Loss from pre-third-skill accuracy|U6 9.41 points|11.82 points|No reduction in forgetting|
|New timing, frozen first-choice score|Fresh U6.1 25.07%|44.40%|Descriptive near transfer|
|Original six-task score × 100|U5.5 49.55|42.85|−6.70 points [−7.44, −5.96]|
|Persistent six-task score × 100|U5.5 48.55|45.99|−2.56 points [−4.31, −0.99]|
|Persistent six-task raw return|U5.5 1,543.81|1,289.84|−253.96 [−293.01, −214.02]|

On 79 of 114 unexpected changes the network selected the previous mapping's response to the current cue. The new situation is unannounced and the first cue can be identical. The 68.10% result depends on distinguishable earlier history. The original ambiguous benchmark still has an information limit.

After C training, restoring the previous grouped weights alone recovered 5.70 points of opposing-pair accuracy. Restoring the entire earlier motor array recovered 8.20 points. The reduction in motor interference versus U6 did not pass the gate. The routed contacts themselves were vulnerable to subsequent experience.

![Mixed-task changes](U61_MIXED.svg)

The largest raw deficit came from alternating actions. On the persistent schedule delayed reward rose from 35.74% to 58.33%, but later alternating actions fell from 91.23% to 69.34%. The competition that increased contextual influence on the first cue weakened behavior on decisions that rely on temporal activity. Even the privileged routing control struggled on later alternating actions. The evidence does not justify another gain change.

The six failed requirements were motor interference, forgetting, third-skill acquisition, original composite, persistent composite and persistent raw return. The fresh runs were locked together. No additional hypothesis or parameter adjustment followed those results. Corrected comparisons (private record) · Paired seed effects (private record)

## Verification and cost

The M2 host had 8 GiB RAM and 66 GiB available storage at preflight. The fresh diagnostic used three workers, 124.63 seconds wall time and 333.48 aggregate CPU seconds. Peak sampled process-tree RSS was 349,168 KiB, about 341 MiB, with two-second sampling. This can miss brief peaks and includes shared pages. The historical diagnostic took 15.48 seconds wall time. The separate audit took 23.95 seconds. Timings exclude compilation, pilots, rebuild and report generation. No energy claim.

All 1,840 U55 and U6 manifest entries verified. Every routed mixed training stream on both schedules reproduced the complete trained state from observation codes, delivered feedback and identical sampling randomness with private rows, family codes and source labels removed. The audit reloaded all 704 main checkpoint states, validated the sparse amplitudes, checked the paired motor probabilities and actions, and independently recomputed the 15 statistical tests. A clean build reproduced all 481 arrays of seed 349100, tables apart from measured CPU times and all four figures. These checks are internal reproduction. Historical files stayed in place.

Source package (private record) · Source diff (private record) · Raw evidence (private record) · Checksums (private record) · Rebuild log (private record) · Audit log (private record)
