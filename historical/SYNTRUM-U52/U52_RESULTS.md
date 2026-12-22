# SYNTRUM U5.2 · Memory continuity and temporal credit

**Keep U5.1 as the reference. U5.2 demonstrated a recoverable memory failure and improved learning when one event stands out. It failed to distinguish a causal action from an equally salient distractor. It also missed the continuous switch and preservation targets.** No additional neurons, motor contacts or hidden task inputs were introduced.

[Registration](U52_PROTOCOL.md) · [Collection correction](U52_CORRECTION.md) · [Equations and implementation audit](U52_METHODS.md) · [Primary tables](U52_FINAL_TABLES.md) · [Replication tables](U52_REP_TABLES.md) · [Commands](U52_REPRODUCE.md)

## Primary results

100 fresh paired seeds 320000–320099. Entries below are seed means and pointwise 95% bootstrap intervals. Tests use paired sign flips with Holm correction across 138 comparisons. C is temporal recognition and D is delayed reward. Only the first motor choice earns the D payoff. Switch detection and false positives use the same threshold, above half attenuation.

| Endpoint | U5.1 | Combined U5.2 [95% CI] | Registered criterion |
|---|---:|---:|---|
| Switch onset, continuous stream | 0.85% | 26.41% [25.46, 27.34] | Missed 80% |
| False alarms inside worlds | 2.31% | 6.59% [6.39, 6.79] | Missed <5% |
| D after a switch | 27.85% | 38.66% [34.74, 42.51] | Missed 80% |
| Independent C, unfamiliar delay | 28.80% | 66.77% [65.54, 67.99] | Missed 80% |
| Fourth-event C false suppression | 100% | 0% | Reduced |
| Correct event on the clean delay grid | 0% | 100% [100, 100] | Cleared 90% only under the clean condition |
| Correct event with distractors | 0% | 11.11% [11.11, 11.11] | Failed whenever a distractor was present |

The clean and distracted rates were constant across seeds. Their degenerate empirical intervals describe this finite design. They do not convey certainty about new environments. The historical controller stores the current event, so it cannot obtain a positive index match at any nonzero lag through that recording mechanism. Its ordinary eligibility can still propagate a reward backward.

## What the frozen interventions establish

Independent C training used three decisions and the held trial used five. On the same original U5.1 checkpoint, omitting just the fourth attenuation raised accuracy from 28.80% to 70.68%, a gain of 41.87 percentage points [40.78, 42.95]. Turning attenuation off throughout raised it to 81.47%, a gain of 52.67 points [51.53, 53.81]. Both adjusted p=.00138. Keeping only the fourth attenuation yielded 30.15%. The old finding replicated. A third consecutive blank creates an unfamiliar three-frame pattern, although no cue has contradicted the memory. The old rule weakens the stored cue on that event.

Reversible read inhibition reached 75.21%, selective inhibition 78.59%, conflict gating 78.67%, two trace timescales 70.15%, uncertainty discount 53.36% and evidence accumulation 35.67% on these same pretrained states. Applying the complete continuity rule to old weights reached 73.64%. Training U5.2 throughout reached only 66.77%. Disabling regulation throughout training and evaluation reached 81.08%. The combined controller trailed this control by 14.31 points [13.31, 15.31], adjusted p=.00138. Eliminating one false alarm therefore does not eliminate learning interference.

On matched, frozen U5.1 weights, continuity scored 73.64% on the quiet delay and 74.27% with a missing observation, but 28.53% under temporary random noise and 8.93% with an incompatible cue. Within-trial alarm rates were 27.55%, 2.15%, 71.34% and 6.03% respectively. A conflicting cue can contaminate the trace even without triggering a large alarm. These are distinct perturbations of the same held task. The gap-specific fourth-event measure in the first table does not count other false alarms.

## Temporal credit and the 26.4% audit

An independent reconstruction of U5.1's historical reservoir matched all stored motor indices. At delayed reward it always saved the current state. Of 193 D entries, only 51 had the same action value as the originating decision and none stored that event. This was a recording design defect. The eligibility trace was a separate learning mechanism. On fresh mixed seeds, 49/183 old stored D responses matched the original motor value and 0/183 matched the original event. U5.2 matched 266/273 values and 261/273 events. These are pooled descriptive counts from different trajectories. The seed-level event match across all paid D decisions in mixed training was 94.73% [94.48, 94.98] for U5.2.

On the independent short-training D test, ordinary learning achieved 49.42%. Changing just which event entered the reservoir achieved 69.43%. Changing just the eligibility used by the motor update achieved 85.72%. Changing both reached 94.00%. The respective gains over ordinary were 20.01, 36.30 and 44.58 points, all adjusted p=.00138. Slow priority alone reached 94.07%. There was no supported advantage for two timescales over slow alone. Using both credit and the continuity rule reached 97.71% on this isolated test.

The first 126 decisions before rewiring allow a separate numerical check. Averaging over paid D events within each seed, the projection of the update onto the original masked sensory drive was .01050 under U5.1, .01850 with credit only and .01994 with both changes. Ordinary eligibility still had a signal. Different arms earned different payments, so these projections are descriptive. The direct bank-only and update-only interventions provide the causal comparison.

## Why success at long delays can mislead

All four motor outputs competed at each intervening step. Clean event identification reached 100% during the extended training stream and the frozen grid, for lags 1, 2, 4, 8, 16, 32, 64, 128 and 256. Yet the shuffled-feedback control also achieved 100% clean event identification while only 26.90% of its first decisions succeeded. The selector is a designed recency and sensory contrast rule. It did not learn the causal relationship. Reward-dependent motor performance was learned.

Across those lags the combined network earned 97.83% clean and 97.82% distracted delayed rewards. That reward scores the first decision, already made before the distraction. In each lag from two through 256, introducing a second localized cue drove true source identification to **zero**. Lag one had no room for a distraction and explains the entire 11.11% aggregate. In a supplementary frozen intervention, unrelated reward alone preserved 100% index accuracy, while the extra cue alone produced the same failure. All eligible distracted trials selected the later cue. The two cue events have equal initial contrast, so decay favors the more recent one. Correct reward attribution under competition remains unresolved.

## Uninterrupted learning

On genuine family changes U5.2 gained 25.56 points in onset detection [24.61, 26.49] and 10.81 points in D performance [8.13, 13.63] over U5.1. Both adjusted p=.00138. However, alarms also rose 4.28 points within worlds. Same-family restarts triggered 23.29% of the time, close to the 26.41% true-change rate. Only 14.67% of switches into D triggered at onset. Randomly relocating exactly the same attenuation values reduced onset detection but made no reliable difference to D performance, adjusted p=1. Combined D also failed to beat the matched random targeting control after correction. Event detection cannot be credited with the entire behavioral gain.

| Mixed skill | U5.1 | Combined | Preservation test |
|---|---:|---:|---|
| Navigation return | 1.436 | 1.382 | Inconclusive |
| Delayed recall | 59.92% | 56.54% | Failed |
| Temporal recognition | 46.40% | 34.95% | Failed |
| Delayed reward | 27.94% | 38.50% | Passed |
| Alternation | 91.63% | 92.87% | Passed |
| Allocation per unit | .529 | .540 | Passed |

Margins were .10 return for navigation and .02 elsewhere. Independent performance and mixed retrieval remain very different. There was no external memory reset, trial cue or supplementary sensory preview.

## Independent fresh-seed replication

The locked study ran again on 20 disjoint seeds 321000–321019. This is independent sampling with shared local code. It is not a separate laboratory replication. No pooling or retuning.

| Endpoint | Replication mean [95% CI] |
|---|---:|
| U5.1 C intact | 29.27% [27.19, 31.25] |
| Same weights, fourth inhibition omitted | 72.08% [69.64, 74.43] |
| Same weights, attenuation off | 82.03% [79.69, 84.27] |
| Combined independent C | 69.58% [67.29, 71.77] |
| Combined switch onset | 25.13% [23.10, 27.01] |
| Combined within-world false alarms | 7.12% [6.53, 7.68] |
| Combined D after switch | 33.85% [24.05, 44.44] |
| Clean versus distracted event match | 100% versus 11.11% |

Both frozen interventions replicated, adjusted p=.00138 each. The increase in onset detection also replicated. The D gain of 10.13 points over U5.1 had a pointwise interval of [3.39, 17.85] but failed correction, adjusted p=.33418. The combined controller again had lower mixed temporal recognition (34.37% versus 48.39%). The cue-only credit failure repeated at every tested lag with room for an intervening cue.

## Provenance, repairs and cost

The local protocol and source lock preceded primary training. A smoke analysis during collection exposed missing isolated shuffled-feedback control fields. A separately locked collector filled the seven fields per seed with the same inputs, controller and feedback randomization. The original analysis stopped at the missing field after all 100 primary records had been written. Both cohorts used the repaired merger and the same 138 planned comparisons. The [dated correction](U52_CORRECTION.md) and original error logs are retained. A verifier variable shadowed a function on its first attempt. Renaming the variable restored the check. The live watchers stopped on the known aggregation error and the remaining verification was completed from saved files. The initial development kernel had a last-bit rounding discrepancy due to division versus reciprocal multiplication. The U5.1 evaluation order was restored before the lock.

The primary training and evaluation process tree ran for approximately 542 seconds, with 2,123 summed seed CPU seconds and 753 MiB peak sampled resident memory. Replication took 109 seconds, 432 seed CPU seconds and 779 MiB peak. The supplemental collector ran concurrently for 111 seconds with 108 CPU seconds and 75 MiB peak. These are separate process-tree measurements. Concurrent verification, compilation, analysis and compression outside the seed workers are excluded. Device energy and system-wide peak were not measured. Individual mixed training took 1.88 CPU seconds per seed for both changes and 1.75 for U5.1 in the shared instrumented kernel. Actual neural state size remained fixed.

Across the two cohorts all 240 archives, 4,080 persistent checkpoint digests and 1,680 checks of frozen trajectories and label-free replays passed. The 120 original U5.1 C training trajectories matched exactly on the common state and held actions. Five additional mixed trajectories reproduced the original simulator and midstream restart. Across sampled sensory contacts the maximum absolute update reconstruction error was 1.39 × 10⁻¹⁷. A clean build reproduced both locked libraries and passed the seed 320000 restart and replay checks. [Verification records](evidence/verify52.csv) · [Bank audit](evidence/payment52.csv)

## Decision

The cue-loss diagnosis is supported. The combined change trades that failure for poor handling of competing cues and reduced mixed skill retention. Do not promote the controller. The next narrow diagnostic is to replay the saved clean and competing-cue credit decisions, keeping the external payment and the observations separately controlled. From the documented environment run `python -c 'from payment52 import audit; print(audit(320000))'`. A future rule needs evidence that separates the contribution of two equally salient decisions. No rule can infer that distinction from identical observed histories before evidence arrives.
