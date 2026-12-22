# Can the network tell a useful correction from destructive interference?

**The tested local signals did not reliably predict damage to old skills.** At 100 decisions, the richer readout achieved 49.96% balanced accuracy on the direction of the earlier-skill effect [47.47%, 52.48%]. It had some information about the current skill. Its 54.85% score exceeded chance, but the four-input comparison scored 54.23%. None of the three directional targets showed a reliable improvement over the simple readout.

Only **two of six** preregistered 100-step criteria passed. The study therefore stopped before implementing an adaptive protection mechanism. Its matched random control has no realized protection schedule to match. Neither arm was run or assigned a result. All five existing controllers ran on a separate 100-seed validation sample. The two-pathway network and historical implementations are unchanged.

[All numerical comparisons](experiments/correction/tables.md) · [Counterfactual protocol](CORRECTION_PROTOCOL.md) · [Prediction criteria](CORRECTION_PREDICTION.md) · [Validation criteria](CORRECTION_VALIDATION.md) · [Reproduction and data dictionary](CORRECTION_REPRODUCE.md)

## What changed when one synapse was allowed to learn?

The experiment ran locally on an Apple M2. It used 100 fitting seeds, 100 separate prediction-test seeds and 100 further controller-validation seeds. Development involved three other seeds. In each prediction cohort, independent synaptic importance and Online EWC each supplied ten single-coefficient updates per seed across A → B → A → B → C → A. The sample mixed a uniformly timed opportunity with an error-enriched opportunity in each stage after the first. At uniform times the contact was drawn in proportion to absolute movement. At a large error the largest change was tested. This overrepresents large writes by design. No zero-change or fallback cases occurred.

At each opportunity the examiner saved the entire neural network before reinforcement. It replayed the same reinforcement on three independent copies, verified the checkpoint and varied only the chosen motor coefficient. The doses were its old value, the midpoint and the realized value. Common learning changes, including any EWC bookkeeping, stayed identical. Each branch then ran with frozen learned parameters, active neural firing and autonomous routing on the current rule and each distinct prior rule other than the current one. Rule selection happened in the examiner. Clocks, layouts and replacement draws were common across doses. Each estimate used 128 trajectories per rule in eight independent layout blocks. The horizons are cumulative held-out decisions starting from an ordinary episode reset. They measure immediate storage effects under frozen behavior. They cannot determine how continued training would amplify or undo a particular write.

### Classifications on 2,000 unseen opportunities

| Decisions | Both benefit | Current benefits, earlier harmed | Current harmed, earlier benefits | Both harmed | Either tied | Same nonzero class in both halves |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 243 | 282 | 247 | 278 | 950 | 174 |
| 50 | 320 | 322 | 321 | 416 | 621 | 391 |
| 100 | 358 | 366 | 330 | 459 | 487 | 484 |

Each of the first five columns uses the signs of full minus suppressed cumulative returns. Prior performance is averaged over distinct previous rules. A zero difference on either endpoint is inconclusive. Many nonzero estimates were also uncertain. At 100 steps only **24.2%** [22.5%, 25.95%] of all opportunities agreed on both directions in two independent halves of the rollout set. Those 484 events split into 122, 110, 76 and 176 in the first four categories. The strict analysis calls the other 1,516 inconclusive. These are finite-sample causal estimates, with no claim of statistical significance for any single contact.

### Return differences against suppression

| Decisions | Full, current | Full, prior | Half, current | Half, prior |
|---:|---:|---:|---:|---:|
| 10 | −.00050 | −.00066 | −.00027 | −.00031 |
| 50 | −.01328 | −.00333 | −.00556 | −.00117 |
| 100 | −.02638 | −.00794 | −.01105 | −.00338 |

At 100 steps, the full update changed the action sequence in 30.18% of matched current trajectories and 13.73% of previous trajectories. The full return effects were −.02638 [−.03556, −.01711], Holm p = .00024, and −.00794 [−.01136, −.00447], p = .00040. Both half-dose effects were also negative relative to suppression. No direct significance test of full versus half was preregistered.

**The average loss was concentrated in the large-error sample.** At 100 decisions its current and prior effects were −.05231 and −.01570. At ordinary sampled times they were −.00046 and −.00018, both with intervals spanning zero. In an exploratory [reward decomposition](experiments/correction/breakdown.json), the large-error sample incurred .179 extra current-rule collisions and .0165 fewer credited items. Together these account for the .0523 deficit at unchanged rewards. Error magnitude and selection of the largest contact vary together in this design. It cannot say which caused the difference or justify suppressing all large updates.

[Event-level estimates](experiments/correction/test/events.csv) · [Controller and sampling breakdowns](experiments/correction/effects.json) · [Individual rule contributions](experiments/correction/breakdown.csv)

## Can local information distinguish the signs?

The offline linear readout used 20 fields covering prediction-error history, importance, eligibility, coactivity, recent reward, routing responsibility, update history, sensory stability and local motor state. Its simpler comparator used signed and absolute error and proposed step. All coefficients and normalization came only from the fitting seeds. No fitted model, score, task identifier or branch outcome entered a controller.

| 100-step target | Eligible events | Full macro recall [95% CI] | Simple | Chance | Holm p vs chance | Holm p vs simple |
|---|---:|---:|---:|---:|---:|---:|
| Current effect sign | 1,747 | 54.85% [52.63, 57.10] | 54.23% | 50% | .00090 | 1 |
| Earlier effect sign | 1,612 | 49.96% [47.47, 52.48] | 52.67% | 50% | 1 | 1 |
| Four joint directions | 1,513 | 29.08% [26.99, 31.16] | 28.05% | 25% | .00255 | 1 |

Macro recall gives each outcome class equal weight. Single-direction tests omit ties for that skill. Four-direction tests require both effects to differ from zero. Joint performance exceeded chance, but the earlier-skill sign test did not. The improvement over the simple readout on joint recall was 1.03 percentage points [−1.37, 3.45]. No 10- or 50-step directional contrast passed correction.

On all 2,000 opportunities the full five-way classifier achieved 39.2% accuracy [37.1%, 41.3%] versus 37.95% for the simple classifier and 24.35% for the constant predictor. The stricter five-way classifier scored 75.9% versus 75.8% from always answering inconclusive. Its macro recall was only 20.9%. Counting that apparent accuracy as retrieval success would be misleading.

Leaving out one feature group at a time produced earlier-skill macro recalls from 49.44% to 51.08%. Performance on the four directions was 25.38% at uniformly sampled times and 30.17% for large errors, 28.34% for independent importance and 29.23% for EWC. These are descriptive checks. A small continuous prior-effect correlation of .188 also coexisted with unreliable sign predictions. Weak directional signal, infrequent changes in prior behavior and noisy labels all limit inference. This does not establish impossibility for other models or longer histories.

[Prediction lock](experiments/correction/fit/prediction/lock.json) · [Per-event predictions](experiments/correction/test/prediction/predictions.csv) · [Confusion matrices and feature exclusions](experiments/correction/test/prediction/report.json) · [All 18 corrected tests](experiments/correction/test/prediction/gate.json)

### Does measurement noise explain the result?

A [predeclared precision check](CORRECTION_PRECISION.md) repeated 200 large-error opportunities on fresh layouts with 2,048 rollouts per rule and dose. The original joint classification repeated for 56.9% [50.0%, 64.1%] of originally nonzero cases. On cases with nonzero estimates in both runs, current-sign agreement was 81.5% and prior-sign agreement 70.1%. The locked full predictor's joint recall was 30.95% [25.30%, 36.86%] versus 29.96% [24.08%, 35.98%] for the simpler predictor. The repeat shows substantial measurement noise and little observed separation even at higher precision. It reuses the same agents and cannot serve as independent replication. [Precision results](experiments/correction/precision.json)

## Independent frozen controller validation

The separate 100-seed comparison preserved the original motor-study training budget and used four fresh matched held-out layouts per seed. R is mean return per 24 decisions on A, B and A when they return, before relearning. Motor deterioration D is the return obtained by restoring earlier motor banks in the later controller minus R. A lower D can also reflect poor earlier skills. Navigation has no labeled correct command, so the preregistered percentage-point acquisition measure is the fraction of positive-return held episodes immediately after first B and C. Raw mean returns are also reported. Reversal uses the first four training episodes of each of the three A↔B switches. Delayed acquisition and retention come from separate fresh delayed-cue training.

| Controller | R [95% CI] | D | Reduction vs original | B/C positive episodes | Reversal | Delay acquisition / retention |
|---|---:|---:|---:|---:|---:|---:|
| Original | −.479 [−.661, −.304] | .391 | reference | 40.50% | −.825 | 46.73% / 43.84% |
| Independent importance | −.107 [−.264, .052] | .249 | 36.3% | 42.25% | −.455 | 43.30% / 43.38% |
| Online EWC | −.226 [−.385, −.069] | .309 | 21.0% | 46.13% | −.497 | 39.66% / 46.56% |
| Synaptic Intelligence | −.131 [−.278, .021] | .220 | 43.7% | 40.25% | −.504 | 42.64% / 45.25% |
| Activity weighted | −.402 [−.568, −.242] | .375 | 4.2% | 39.25% | −.701 | 46.77% / 44.19% |

Independent importance improved R by .372 [.173, .574] versus original, Holm p = .0108. Its advantage over EWC was .119 [−.052, .286], p = 1. Both improved reversal return versus original by .370 and .328, Holm p = .0118 and .0102. Their estimated reductions in motor loss had wide intervals, respectively [−6.9%, 67.5%] and [−23.3%, 51.3%]. Neither demonstrated halving. Mean acquisition returns were −.510 original, −.248 importance and −.175 EWC. Only EWC among those two cleared the two-point navigation preservation test versus original. Delayed acquisition fell by 3.44 and 7.08 percentage points, respectively. Both missed its margin. No tested arm achieved a positive frozen mean or all requested targets.

[Per-seed validation](experiments/correction/validation/final-seeds.csv) · [All 45 contrasts and intervals](experiments/correction/validation/final-statistics.json) · [Validation verification](experiments/correction/validation/final-verified.json)

## Integrity, costs and limits

- The validation, causal and prediction families were locally preregistered separately. See the [validation](experiments/correction/validation-lock.json), [sampling](experiments/correction/causal-lock.json) and [prediction](experiments/correction/prediction-lock.json) source manifests. The five existing reference jobs began independently before the prediction study. Their performance did not inform the prediction decision. Fitting used 172000–172099, held-out prediction used 173000–173099 and validation used 175000–175099. The initial sampling document miscounted its enumerated fields as 19. [The clarification](CORRECTION_CLARIFICATION.md) and the model specification document the 20 actual fields before test generation. No endpoint changed.
- The independent unit is the seed. The reported 95% intervals use 20,000 paired seed bootstrap draws. Directional contrasts use centered bootstrap tests with Holm correction across 18. Dose and controller families respectively use 12 and 45 two-sided seed sign-flip comparisons with 50,000 draws and separate Holm corrections. Subgroup estimates and exploratory decompositions do not support new confirmatory claims.
- The 400 final validation layouts were distinct and absent from training. The prediction test used 40,000 initial layout draws, with 39,995 unique fingerprints, zero overlap with its navigation training and six fingerprints shared by chance with the fitting probes. No seed was reused. The primary analysis retains all cases. Excluding the 12 affected contact samples descriptively yielded 49.93% prior-sign recall versus 49.96% for the complete sample.
- [Live sampling and branches](experiments/correct_trial.py), lines 23–131, read the unchanged training law and clone pre-reinforcement networks. Lines 133–193 generate matched tapes and outcomes. [Frozen simulation](experiments/correct_kernel.c), lines 10–107, computes sensory spikes, learned route evidence and the exponential motor race. The examiner applies the mapping only after motor selection at line 109. Cloned arrays are read-only. The compiled evaluator holds learned inputs constant, evolves transient activity and omits quantities used only for learning. Its outcomes matched all 5,400 Python reference decisions and firing fractions. The largest routing or motor-potential discrepancy was 3.61 × 10⁻¹⁵. [Offline fitting](experiments/correct_predict.py), lines 44–161, accepts only local fields. [Validation](experiments/correct_validate.py), lines 35–185, uses historical controller inference and frozen hash guards.
- [Verification](experiments/correction/verified.json) reconstructed 12,000 horizon records from raw traces, all 12,000 dose hashes and 6,000 prediction rows. It checked the observed tile, movement command, payment and collision consistency across both main cohorts. It replayed 160 entire sampled opportunities and 16 full training histories. Separate validation checked all 500 trial archives and 13,000 metrics with 20 full trial replays. All [16 tests passed](experiments/correction/clean-source.log) in a clean source extraction. The first precision run failed before producing outcomes because Python recorded the observer under the multiprocessing module name. The [failed log](experiments/correction/precision.log) is preserved. A reader mapping to the original class fixed deserialization, and the same locked snapshots and inputs were then used successfully.
- The fit and test interventions involved 368,640,000 frozen decisions, plus 196,608,000 in the precision check. Wall times were 32.54 s and 33.31 s with six workers, 16.90 s for precision with five workers and 83.30 s for the validation run including its checks with four workers. Corresponding process CPU totals from macOS time were 188.01, 191.58, 81.08 and 323.38 seconds. Peak worker RSS reached 52.23 MiB for main counterfactuals and 45.77 MiB during controller validation. The review process reached about 236 MiB. These timings exclude development, documentation and some offline analyses. Total simultaneous system RSS and energy were unmeasured.

The full study directory is ~/Downloads/SYNTRUM-correction-2026-12-20. The project holds the implementation, reports, small result files and [clean reproduction package](experiments/correction/correction-source.zip). The full directory keeps all raw neural checkpoints and tapes outside iCloud, with SHA256SUMS.txt. The original two-pathway controller remains the reference.
