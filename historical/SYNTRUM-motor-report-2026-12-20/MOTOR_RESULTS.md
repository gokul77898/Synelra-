# Protecting learned motor associations

**No tested rule met the joint target.** After conflicting experience the original controller lost useful motor associations. Restoring its earlier motor weights improved frozen return by 0.375 [0.272, 0.481]. The preregistered selective protection rule failed. Independent synaptic sensitivity gave the best observed frozen score and faster initial adaptation, but its mean return remained negative and most of its gain was already present in the earlier motor checkpoints. Keep the original two-pathway controller as the reference.

[Protocol](MOTOR_PROTOCOL.md) · [Local registration](experiments/motor/preregistration.json) · [Causal synapse audit](MOTOR_AUDIT_RESULTS.md) · [All intervals, effect sizes and adjusted tests](experiments/motor/tables.md) · [Reproduction](MOTOR_REPRODUCE.md)

![Frozen return and motor deterioration by controller](experiments/motor/motor.svg)

## How much survived?

These results cover the three returns to old rules in **A → B → A → B → C → A** before any new training on the returning rule. Each entry averages 100 paired seeds. R is frozen autonomous return per 24 decisions on four held-out layouts. H repeats the test with both earlier motor weight banks in the later controller. The later predictors and routing state start identically and activity can subsequently diverge. D = H − R estimates how much performance a motor-weight restoration recovers. Positive D means deterioration. Forced loss follows the previously dominant pathway alone from its earlier to its later checkpoint. The two measures have different interventions.

| Training rule | R | H | D | Reduction in D | Forced loss |
|---|---:|---:|---:|---:|---:|
| Original | −0.515 | −0.140 | 0.375 | reference | 0.500 |
| Activity weighted | −0.363 | −0.135 | 0.228 | 39.2% | 0.421 |
| Fading pathway eligibility | −0.480 | −0.047 | 0.432 | −15.1% | 0.520 |
| Block inactive writes | −0.464 | −0.030 | 0.434 | −15.5% | 0.484 |
| Independent sensitivity | **−0.072** | 0.213 | 0.284 | 24.2% | 0.295 |
| One-sided success protection | −1.152 | −0.885 | 0.267 | 29.0% | 0.356 |
| One-sided shuffled | −0.820 | −0.499 | 0.320 | 14.6% | 0.336 |
| Symmetric success protection | −0.364 | 0.002 | 0.366 | 2.5% | 0.310 |
| Selective, primary candidate | −0.523 | −0.073 | 0.450 | −20.0% | 0.471 |
| Selective shuffled | −0.427 | −0.048 | 0.379 | −0.8% | 0.508 |
| Online EWC | −0.214 | −0.005 | 0.209 | **44.2%** | 0.220 |
| Synaptic Intelligence | −0.279 | −0.044 | 0.236 | 37.3% | 0.270 |

**Selective protection failed its main test.** Its paired return change was −0.008 [−0.192, 0.177], Holm p = 1. Its advantage over shuffling the protection values was −0.097 [−0.271, 0.074], p = 1. The half-loss contrast 0.5 D_original − D_selective was −0.263 [−0.375, −0.152], p = .00314, in the wrong direction. It met both delayed-task preservation tests.

**Independent sensitivity helped behavior.** R was −0.0715 [−0.216, 0.074] versus −0.5152 [−0.673, −0.360]. The paired gain was +0.444 [0.264, 0.625], paired d = 0.484, Holm p = .00314. Restoring earlier banks already gave a +0.353 advantage. The remaining +0.091 [−0.068, 0.252] came from smaller D, p = 1. This arithmetic decomposition cannot establish separate causal mechanisms. The reduction estimate spans −23.2% to +56.1%. The forced loss difference favored sensitivity by 0.205 [0.003, 0.412], p = 1 after correction. In descriptive checks, paid items increased from 1.746 to 2.024 and collisions fell from 7.705 to 6.878, accounting for the return difference at unchanged rewards. Positive seed means rose from 24% to 44%.

**Online EWC** had the largest estimated reduction, 44.2% [8.5%, 72.8%]. Its half-loss contrast was −0.022 [−0.134, 0.093], p = 1. Its absolute reduction of 0.166 [0.026, 0.308] also failed correction. No arm established a reduction of at least 50% or a reliable decrease on both loss measures. Some intervals include large benefits, so the evidence does not rule them out.

### Where the conflict remained

| Frozen rule at return | Original auto | Original path 0 | Original path 1 | Sensitivity auto | Sensitivity path 0 | Sensitivity path 1 | Sensitivity earlier banks |
|---|---:|---:|---:|---:|---:|---:|---:|
| A after first B | −0.290 | −0.248 | −1.943 | 0.025 | 0.131 | −1.233 | 0.318 |
| B after second A | −0.775 | −3.174 | −0.786 | −0.457 | −2.298 | −0.446 | −0.196 |
| A after C | −0.481 | −0.358 | −2.571 | 0.218 | 0.047 | −1.620 | 0.516 |

Rule B remained particularly weak. Even immediately after its initial training, sensitivity scored −0.188 autonomously and −0.029 with pathway 1 forced. At B's return neither forced pathway achieved positive mean performance. Restoring the earlier banks helped, yet the result remained negative. These aggregate pathway differences support both incomplete initial acquisition and subsequent damage. They cannot establish the best route for every seed. All 11 checkpoint-by-rule cells and both forced branches are in the [tables](experiments/motor/tables.md).

## Which changes were destructive?

The [contact audit](MOTOR_AUDIT_RESULTS.md) followed 14,976,000 occupied coefficient observations across 249,600 decisions in a separately instrumented run of the same 100 baseline histories. Its actions, logs and protected checkpoints matched the primary runner. Two additional layouts per seed were reserved for 13 causal conditions. All diagnostic interventions stayed outside training.

* The pathways share 30 sensory–motor addresses and the motor competition. Each pathway holds its own 30 coefficients and eligibility traces. No eligibility transfers directly between banks. Credit from a step with a different leading pathway contributed 2.62% of gross proposed movement. Weak pathways with activity at most .10 received 3.17% of absolute realized weight movement. Suppressing either source alone gave gains near 0.01 and failed correction. Restoring coefficients with conflicting contributions across rules did not reliably beat random same-bank restoration.
* Deleting high-support coefficients cost 0.418 [0.281, 0.557] more than matched random deletion, Holm p = .00022. Restoring coefficients with the most adverse cumulative changes helped by 0.177 [0.058, 0.299] versus the later checkpoint, p = .03486. The advantage over random restoration failed correction, p = .124. These are causal group tests. An individual update's projection measures a local probability change. Its lifetime effect on return remains unknown.
* Removing the most adverse individual updates on the recorded experience sequence **reduced** frozen return by 0.541. In an exploratory decomposition, 2.47 additional collisions accounted for 0.494 of that loss. The old rewarded actions became more probable than originally and weight distance from the old checkpoint increased. The targeted updates also included corrections that reduced collision risk. The [closer magnitude and sign match](MOTOR_MATCH_CHECK.md) gave a similar disadvantage on the same data.
* The live one-sided rule attenuated weakening of previously useful connections while leaving strengthening intact. Mean final absolute weight reached 1.491 versus 0.783 in the original. Mean maximum action probability during training reached .697 versus .553. Return fell by 0.637 [0.440, 0.831], Holm p = .00314. Its apparently smaller D coincided with much poorer earlier banks. Attenuating both directions improved return relative to one-sided protection. Historical success helps locate useful connections, but treating every opposing change as damage prevents necessary corrections.

## Did protection preserve future learning?

The preregistered preservation margins were 0.10 return on each navigation measure and two percentage points on each delayed measure. The first four episodes after each of five switches measured adaptation. The delayed task used a fresh controller per arm and seed for 160 trials on each of two conflicting cue sets with frozen tests at gaps 4 and 7. It tests within-trial memory separately from navigation.

| Rule | First A | First B and C mean | Early switching | Last A | Delay acquisition | Delay retention |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0.233 | −0.503 | −0.702 | 0.296 | 45.875% | 42.00% |
| Selective | 0.243 | −0.501 | −0.684 | 0.273 | 45.50% | 41.94% |
| Sensitivity | 0.312 | −0.178 | −0.427 | 0.772 | 42.45% | 41.69% |
| Online EWC | 0.144 | −0.280 | −0.316 | 0.729 | 38.95% | 47.22% |
| Synaptic Intelligence | 0.043 | −0.279 | −0.397 | 0.536 | 42.17% | 45.94% |

Sensitivity improved early switching by 0.275 [0.128, 0.420], Holm p = .0314. Mean B/C acquisition rose by 0.326 [0.146, 0.515]. The joint acquisition and last-A preservation tests passed. The separate first-A, B, C and delayed criteria remained unconfirmed after correction. Both established comparators improved early switching and retained delayed responses better on average, while delayed acquisition fell beyond the margin for both (adjusted p = .00314 and .0115). The data do not support replacing the reference controller. A rate-matched global attenuation control would be needed to separate contact-specific sensitivity from simply taking smaller steps. Only the success-based rules had shuffled controls here.

## Protocol, implementation and integrity

The earlier [diagnosis](DIAGNOSIS_RESULTS.md) motivated the motor-only intervention. Four development seeds 161000–161003 preceded the [33-file local lock](experiments/motor/preregistration.json) at 2026-12-20 10:57:45 UTC. Its SHA-256 was 378e9e6d3d154afa2e7da85c4fbecdce993c86f04e7e548e8243a61402abf0c4. This is a local timestamp, without external registration. The initial development identity test found a rounding mismatch from multiplication order. The implementation restored the original order, reran development, and retained the failed test and earlier implementations under experiments/motor/prelock in the evidence archive. The poor one-sided rule remained in the final set. No final seed or arm was excluded.

* [Motor rules](syntrum/motor.py), lines 10–39 and 41–117, use the unchanged Retrieval(seed, 2) for the reference. The other arms inherit sensing, routing and motor choice. Twelve sensory neurons and four competing motor neurons remain fixed. One actual efficacy per bank address participates in inference. Independent sensitivity tracks squared activity-weighted motor scores. Success protection estimates each coefficient's contribution to selected-action log probability by exact deletion at fixed activity, accumulating a decaying trace and strengthening protection after positive feedback. Both affect future updates directly. No compensating split of a weight into redundant terms. See [equations and ablations](MOTOR_PROTOCOL.md) and [windowed EWC and SI adaptations](MOTOR_CONTROLS.md).
* [Trial runner](experiments/motor_trial.py), lines 17–138, isolates training, old-weight swaps and frozen tests. The examiner maps A to normal actions, B to opposites and C to a partial exchange. The learner receives receptors and scalar reward. No rule identifier, correct action, route instruction or future outcome enters training. The environment retains the original move cost, collision penalty, one-decision delay for paid food and terminal handling. All arms used 24 first-stage episodes then 16 per stage, each 24 decisions. Four matched test layouts per seed gave 400 distinct layouts with zero training overlap. The audit's 200 layouts also had zero overlap with the 400 main tests.
* [Freeze checks](syntrum/diagnosis.py), lines 12–49, hash all fields outside the explicit transient list and check the instantaneous motor matrix against the bank mixture. Learning, consolidation, structural updates and protection updates stay off. Firing, clocks, short-term dynamics and routing continue. The runner asserted 4,560,000 navigation and 307,200 delayed checks. Endpoint hashes and counts were saved. The [verifier](experiments/motor_verify.py) reconstructed the endpoints. Intermediate checks were asserted at runtime only. It checked all 1,200 trial archives and recomputed 84,000 metrics, including checks of sensory activity, motor races, transitions and outcomes. Full navigation retraining and world replay covered seeds 162000, 162025, 162050 and 162075. [Verification record](experiments/motor/verified.json) · [10 passing tests from the clean source package](experiments/motor/portable-tests.log).
* [Synapse examiner](experiments/motor_audit.py), lines 33–217, saves per-contact states and implements lesions, historical restorations and omissions. [Inference](experiments/motor_statistics.py) uses 100 independent final seeds 162000–162099 as paired units, 20,000 bootstrap draws and 50,000 sign flips. Intervals are pointwise 95%. Positive claims require a favorable interval and Holm p below .05 across 157 controller or 11 separately registered audit tests. Exploratory breakdowns in [supplement](MOTOR_SUPPLEMENT.md), [write diagnostics](MOTOR_WRITE_DIAGNOSTIC.md) and [matching](MOTOR_MATCH_CHECK.md) use the same histories and provide no independent confirmation.

## Cost and evidence

The local Apple M2 run used Python 3.15.3 and NumPy 2.5.5. The six-worker [main run](experiments/motor/final.log) completed in 699.65 seconds, with about 3,040 CPU seconds summed over trials. Analysis took 1.38 seconds and verification 42.28 seconds. The concurrent two-worker [audit](experiments/motor/audit.log) took 88.35 seconds and its analysis 22.41 seconds. Main worker peak RSS was 43.31 MiB, audit worker peak about 58 MiB. The statistics process reached about 228 MiB. Worker high-water marks include process reuse. Total simultaneous system memory and energy were unmeasured.

Mean navigation training CPU per seed was 0.746 s original, 0.772 s sensitivity, 0.821 s selective, 0.797 s EWC and 0.820 s SI. Additional persistent arrays used 768 bytes for sensitivity, 1,536 for selective and 2,304 for each established comparator, excluding interpreter objects. The main experiment recorded 2,995,200 navigation training decisions, 4,377,600 frozen navigation decisions, 384,000 delayed training trials and 153,600 frozen delayed responses.

[Per-seed CSV](experiments/motor/seed-results.csv) · [All statistics](experiments/motor/final-statistics.json) · [Individual contacts](experiments/motor/audit/contacts.csv) · [Selected events and controls](experiments/motor/events.csv) · [Clean source package](experiments/motor/motor-source.zip)

The full evidence ZIP is in ~/Downloads/SYNTRUM-motor-memory-2026-12-20.zip to keep bulk checkpoints outside the iCloud-managed project. It contains the six checkpoints per run, delayed networks, traces, raw interventions, development history, reports, scripts and internal SHA256SUMS.txt. The archive's own checksum is stored separately in the project's experiments/motor/portable-checksum.txt. Follow [reproduction instructions](MOTOR_REPRODUCE.md) using a fresh directory. The optional address aggregation can be regenerated with the full archive's experiments/motor_addresses.py using python -m experiments.motor_addresses after audit analysis in a clean rerun.
