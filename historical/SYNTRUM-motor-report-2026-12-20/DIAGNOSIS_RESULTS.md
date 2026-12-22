# Why autonomous retrieval fails in SYNTRUM

**The network retained recognizable associations and usually favored the better pathway. The stored motor responses had also deteriorated.** Both effects matter. In the preregistered study on 100 fresh seeds, autonomous frozen return was **−0.453** per 24 decisions. Forcing the pathway that performed better on separate calibration layouts gained **+0.273** [0.182, 0.363], Holm p = .00148, but still averaged **−0.180**. No tested autonomous alternative produced a positive primary return or improved on the existing controller.

On a second set of layouts, restoring older motor weights improved autonomous return by **+0.412** [0.321, 0.503]. Restoring the older routing models alone changed it by **−0.038** [−0.128, 0.055]. This exploratory intervention tested the same saved networks. The examiner performed the restoration before freezing. The agent cannot do that itself.

## What was measured

The unmodified two-pathway controller trained on A → B → A → B → C → A. A uses the original actions, B reverses all directions and C swaps two. Only the environment examiner applies these mappings. Training used 24 episodes first, then 16 at each subsequent stage. A checkpoint was saved after each stage. At each checkpoint all previously experienced rules were tested on frozen copies, for 13 checkpoint–rule pairs. The primary mean gives equal weight to the three probes just before a familiar rule returned. Final A, B and C probes are separate, after the last A training. A positive final A score can include relearning.

Each seed used six matched held test layouts and eight separate calibration layouts. All 600 test layouts were distinct. None overlapped training, calibration or decoder layouts by grid and starting position. Across 10,400 training layouts there were 10,006 unique grid/start pairs. Matching across branches, stages and rules was deliberate. The 100 seed histories, not individual actions, are the sampling units.

The [preregistration](DIAGNOSIS_PROTOCOL.md) and [23-file lock](experiments/diagnosis/preregistration.json) preceded final evaluation on 19 December 2026. Seeds 152000–152099 were separate from development and decoder fitting. Uncertainty intervals are paired or single-condition 95% percentile intervals across seeds using 20,000 bootstrap resamples. The 74 prespecified comparisons use 50,000 two-sided sign flips and Holm correction as one family. Intervals are pointwise. See [all conditions, contrasts, effect sizes and corrected tests](experiments/diagnosis/tables.md).

## Where the failure occurs

| Frozen probe | Autonomous | Forced 0 | Forced 1 | Equal | Random route | Calibrated best path | Best held mean in hindsight |
|---|---:|---:|---:|---:|---:|---:|---:|
| First A return, after B | −0.045 | +0.046 | −2.030 | −0.558 | −0.451 | +0.188 | +0.259 |
| B return, after A | −0.767 | −3.105 | −0.820 | −1.776 | −1.284 | −0.646 | −0.586 |
| Last A return, after C | −0.547 | −0.295 | −2.569 | −0.823 | −0.630 | −0.082 | −0.032 |
| **Primary mean** | **−0.453** | **−1.118** | **−1.806** | **−1.052** | **−0.789** | **−0.180** | **−0.120** |
| Final A | +0.488 | +0.266 | −2.128 | −0.154 | −0.102 | +0.638 | +0.686 |
| Final B | −0.445 | −3.266 | −0.805 | −1.889 | −1.187 | −0.224 | −0.198 |
| Final C | −0.811 | −1.283 | −2.013 | −0.776 | −0.678 | −0.970 | −0.803 |

The calibrated oracle chose one of two forced paths per seed, checkpoint and rule using separate layouts. Its choice agreed with the better held path 91.5% [87.7%, 95.0%] of the time, with half credit for held ties. The hindsight column optimistically chooses from the same six test episodes used for scoring. Neither is an upper bound on a policy that can switch during an episode. The network never received either choice.

* **Storage exists.** Path 0 was generally more useful for A and path 1 for B. The change in the forced-path contrast between the first two returns was +4.361 [3.613, 5.070], Holm p = .00148. The calibrated path beat its opposite by +2.564 [2.298, 2.823]. Permuting the learned motor weights reduced autonomous return by 0.850 [0.657, 1.036]. These interventions demonstrate functional associations without proving that every seed stored both skills.
* **Later training damaged earlier behavior.** Holding pathway identity fixed at its previous calibration choice, A performance fell by 0.791 [0.529, 1.064] after training B. B fell by 0.509 [0.307, 0.722] after retraining A. Both Holm p = .00148. The mean Euclidean changes in those motor weights were 1.551 and 1.091. The same forced bank received identical initial layouts and motor noise before and after training.
* **The controller sometimes chose poorly.** Across returns, its majority route agreed with the calibration choice on 76.5% [72.7%, 80.0%] of steps. The assigned probability mass averaged 35.2% at the first decision and 75.2% during the last episode. The first three consecutive majorities ended after 8.96 [7.36, 10.85] decisions on average, counting failures as 145. A brief run of majorities can happen by chance. It does not establish sustained retrieval. Resetting routing at entry gave −0.445. Equal mixing and random one-hot routing scored −1.052 and −0.789, both significantly worse than autonomous routing.
* **Mixing is sometimes harmful, but sharper selection alone was insufficient.** Replacing the autonomous mixture with its current majority on identical sensory histories changed immediate wall probability by −0.14 percentage points [−0.33, +0.04] and food probability when visible by +0.04 points [−0.12, +0.20]. Both Holm p = 1. The separate calibrated choice had lower wall risk than the autonomous mixture, 27.5% versus 31.9%. These instantaneous readouts do not estimate long-run return. In final C, mixing actually had a higher point estimate than forcing the calibrated path, with no reliable difference.
* **B exposes the storage problem most clearly.** The gate agreed with the calibrated path 83.2% of the time on B's return. Even the calibrated path lost −0.646 [−0.873, −0.427], Holm p = .00148 against zero. It hit 8.115 walls per episode, including 3.20 repeated wall moves, and collected 1.697 credited items. The optimistic best held path remained negative. Final C showed a similar deficit with −0.970 [−1.207, −0.735] on the calibrated path. Final A was the exception, with +0.638 [0.423, 0.848] on that path after further training.

Autonomous return was −0.453 [−0.597, −0.315]. The calibrated mean of −0.180 [−0.340, −0.031] did not differ reliably from zero after correction (Holm p = .451). The optimistic hindsight mean was −0.120 [−0.269, +0.021]. No claim that all possible retrieval strategies must fail follows from these results.

## Why fewer mistakes still leave a deficit

The unchanged episode reward is credited food minus 0.72 in movement costs minus 0.20 per collision. Food is paid one decision later. The last action can leave an unpaid item.

| Primary condition | Paid food | Collisions | Repeated collisions | Distinct pre-move positions | Visible food taken | Return |
|---|---:|---:|---:|---:|---:|---:|
| Autonomous | 1.806 | 7.696 | 2.895 | 7.468 | 31.0% | −0.453 |
| Calibrated path | 1.902 | 6.809 | 2.571 | 7.598 | 32.7% | −0.180 |
| Opposite path | 1.046 | 15.349 | 9.573 | 5.362 | 19.4% | −2.744 |

Of the +0.273 gain, +0.177 came from avoiding collisions and +0.096 from extra food. At 6.809 collisions the preferred pathway needed 2.082 paid items on average to break even. It still took only about one third of visible food opportunities and averaged 5.61 immediate backtracks. The descriptive time course shows a gap in decisions 73–144 as well as at entry. Early uncertainty alone cannot explain the deficit. See the [supplementary analysis](experiments/diagnosis/supplement.json).

## Can observations distinguish the rules?

The initial snapshot was identical across matched rules. An examiner-only decoder trained on different development layouts scored 33.3% at entry, 63.0% after one random command and 91.75% [90.75%, 92.75%] after four transitions. Sensory transitions alone, conditioned on the command, yielded 90.96% at four. The joint score reached 99.83% by 12. At four transitions 3.42% of rule pairs still generated exactly identical observed histories.

Applied offline to the actual final-checkpoint autonomous histories, the same decoder scored 91.0% [89.7%, 92.3%] at four transitions. It had supervised rule labels during its separate development fit and never returned a signal to the controller. This establishes accessible information under these conditions. It does not show that a two-pathway circuit can identify three rules or achieve decoder accuracy. The existing predictors' one-transition relative losses favored the calibrated motor path 67.3% [64.7%, 69.8%] of the time. Agreement with a useful bank and three-way rule accuracy measure different things.

## Experience-based routing

The comparison used the original autonomous gate and eight separate readouts. Each readout used the existing learned models and motor synapses. One-step prediction error provided a common reference. The history comparison uses reward-only error as its control. No winning combination was constructed after seeing test data.

| Transient readout | Primary return | Change vs original | Mean decisions to three majorities |
|---|---:|---:|---:|
| Original autonomous routing | −0.453 | — | 8.96 |
| One-step prediction error | −0.773 | −0.320 | 12.53 |
| Reward error only | −1.004 | −0.550 | 14.22 |
| Reward-error history | −1.030 | −0.577 | 9.71 |
| Sensory consequence only | −0.822 | −0.368 | 13.56 |
| Temporal change in prediction errors | −0.867 | −0.414 | 9.56 |
| Winner-take-all competition | −0.488 | −0.035 | 12.17 |
| Recurrent evidence accumulation | −0.503 | −0.050 | 10.29 |
| Subtractive inhibition | −0.535 | −0.082 | 12.44 |

Competition, accumulation and inhibition improved over the one-step reference by +0.285, +0.270 and +0.238 respectively, all Holm p = .00148. None beat the original gate or improved its recovery latency. The delayed-response control retained 42.69% [40.97%, 44.41%] accuracy after training the second skill. Erasing cue activity reduced this to 24.69%, a drop of 18.0 percentage points [16.0, 20.0]. All eight readouts matched the original exactly because the delayed task resets outcome history before each single decision. It verifies within-trial memory preservation only.

## Exploratory cause test on 600 additional layouts

After the primary results, I [specified a separate intervention](DIAGNOSIS_ROLLBACK.md) and tested the same 100 histories on six new layouts per seed. I restored the two motor banks, the action-conditioned prediction models with their offsets and error references, or both from the last checkpoint trained on the returning rule. Each branch retained the later route and drive at entry and ran the original autonomous gate. I used the same initial layouts and motor noise across arms. There was no change to the controller's ability to access past parameters. The examiner assembled each diagnostic clone before freezing.

| Frozen components restored | Mean return [95% CI] | Gain over current [95% CI] | Exploratory Holm p for gain |
|---|---:|---:|---:|
| None | −0.476 [−0.617, −0.341] | — | — |
| Both motor banks | −0.064 [−0.194, +0.062] | +0.412 [+0.321, +0.503] | .00048 |
| Both routing models | −0.514 [−0.659, −0.374] | −0.038 [−0.128, +0.055] | 1.000 |
| Motor banks and routing models | +0.054 [−0.073, +0.181] | +0.530 [+0.419, +0.644] | .00048 |

The component interaction was +0.156 [0.060, 0.252], exploratory Holm p = .0288. Restoring earlier predictors was more helpful when paired with their earlier motor banks. Even restoring both left B at −0.510 [−0.721, −0.303]. The pooled interval for both includes zero. These 24 exploratory tests have their own correction and reuse the original networks. This is evidence that later motor changes impaired previous behavior and that predictor–motor compatibility matters. It does not prove that autonomous restoration is possible. [All intervention outcomes](experiments/diagnosis/rollback.json) and [raw trials](experiments/diagnosis/rollback/) are saved.

There is a direct route for interference in training. In [rule_adaptation.py, lines 133–141](syntrum/rule_adaptation.py#L133), each bank's eligibility is 0.6 times its previous eligibility plus its route share times the current sensory–motor trace. Both banks receive the same prediction error times their respective eligibilities. A pathway can carry a residual tag after the dominant route changes. Neither pathway is guaranteed protection from updates for a different rule. The interventions isolate the consequence of changed motor parameters. They do not apportion the damage between lingering tags, shared activity and noisy reward credit.

**Research verdict.** The network retrieves useful associations above chance, with measurable selection errors. The larger practical problem in these probes is that an old skill can be weakened at the motor synapses and the earlier skill may already have been inadequate. The results support keeping the two-pathway baseline and testing protection of the motor associations during conflicting training before investing in a more aggressive gate. No change to the production controller is justified by this study.

## Frozen state, audit and costs

* [Sensory activity](syntrum/mistakes.py#L41) drives the same twelve adaptive sensory cells. [Prediction and decision](syntrum/rule_adaptation.py#L55) use two learned bank predictors and the original exponential first-spike race across four motors. The bank masks share 30 occupied contacts. The [frozen subclass](syntrum/diagnosis.py#L50) receives only observations and experienced rewards. The [examiner](experiments/diagnosis_trial.py#L33) owns mappings and scores. [Oracle selection](experiments/diagnosis_trial.py#L111) and [readout diagnostics](experiments/diagnosis_analysis.py#L37) operate on completed trials. The [decoder](experiments/diagnosis_information.py) is a conventional statistical instrument, entirely outside the agent.
* [Parameter protection](syntrum/diagnosis.py#L21) hashes every field outside the transient allowlist, including structural masks, both banks, slow weights, tags, predictors, learned statistics, counters and drive. Persistent synaptic arrays are read-only. No learning, structural or consolidation call runs in a probe. Instantaneous efficacy is recalculated from route and bank weights and checked exactly. Episode resets zero the same transient state as the historical controller. Baseline probes matched the original frozen controller in development.
* [Verification](experiments/diagnosis/verified.json) passed on all 100 saved archives. The verifier replayed 249,600 training decisions, checked 2,500,800 frozen navigation decisions with matched clock draws and world replay, 32,000 delayed training decisions, 204,800 frozen delayed decisions and 57,600 decoder actions. There were 2,605,000 navigation and 409,600 delay hash checks at runtime. All 22,900 archived branch endpoint pairs matched reconstructed initial protected state. Only counts and endpoint hashes are archived for these checks, so intermediate checks depend on the executed code. The exploratory component study added 288,000 navigation decisions and 300,000 checks. [Verification from the portable package](experiments/diagnosis/copy-verified.json) agreed on the saved project copies.
* On this Apple M2, the five-worker main run took 111.53 seconds elapsed, 546.68 summed per-seed CPU seconds including archive creation, and at most 55.70 MiB measured process RSS per trial worker. Analysis took 5.34 seconds elapsed and peaked at 378.14 MiB. The first verifier took 21.68 seconds elapsed. The four-worker exploratory run took 71.93 seconds elapsed and 139.05 summed per-seed CPU seconds, with 55.69 MiB peak worker RSS. These are process measurements, not concurrent system peaks. Energy and iCloud transfer costs were not measured. [Run log](experiments/diagnosis/final-run.log) · [Intervention log](experiments/diagnosis/rollback.log)
* Development exposed two hash implementation issues. Resetting three zero arrays changed their writeability, and hashing a pickle included object identity relationships that could differ after restart. Those pilot runs are retained in [storage](experiments/diagnosis/storage/) and [dev_pickle](experiments/diagnosis/dev_pickle/). The locked study used canonical per-field value hashes. Four development tests covering the reference controller, protected state, interventions, motor noise and delayed-response reproduction passed. [Test log](experiments/diagnosis/unit-tests.log)
* The [historical iCloud audit](experiments/retrieval/reverification/README.md) is complete. All 400 original independent-initialization checkpoints, 400 metric records, 21,000 endpoint hashes and 3,532,800 recorded decisions passed checks. The older analysis script reused a dataset variable as a loop variable at line 15. A separate [read-only verifier](experiments/reverify_retrieval.py) bypassed that bug. Older files remain untouched. The historical two-pathway return was −0.459 [−0.620, −0.297]. Historical hashes cover endpoints only.

## Reproduction

[Source package](experiments/diagnosis/diagnosis-source.zip) · [100 primary archives](experiments/diagnosis/final/) · [Seed metrics](experiments/diagnosis/final-seeds.json) · [Corrected tests](experiments/diagnosis/final-comparisons.json) · [Summary intervals](experiments/diagnosis/final-summary.json) · [Full tables](experiments/diagnosis/tables.md)

The package includes the locked source, fit data, tests, protocols, verifier, supplementary analysis and rerun script. Use a fresh directory because the runner refuses to replace existing results. Run from the project root on the same Python and NumPy versions used for the study.

```sh
RUN="$(mktemp -d)"
unzip -q experiments/diagnosis/diagnosis-source.zip -d "$RUN"
cd "$RUN"
uv venv --python 3.15.3 env
uv pip install --python env/bin/python numpy==2.5.5
PY="$RUN/env/bin/python" sh rerun-diagnosis.sh
```

The rerun verifies the preregistration, runs the tests, trains and evaluates the same 100 seeds, replays the evidence, creates the tables and runs the exploratory checkpoint study separately. Timings vary. Results live in the new directory under experiments/diagnosis. To inspect already saved archives without training a new cohort, run the following in the original project root using the matching environment. Only load trusted local pickle archives.

```sh
python3 -m experiments.diagnosis_lock
python3 -m experiments.diagnosis_verify final --workers 3
```

The [supplement](DIAGNOSIS_SUPPLEMENT.md) describes the on-policy decoder, timing and reward decomposition. No feedback from this analysis reached training, and no failed case was removed.
