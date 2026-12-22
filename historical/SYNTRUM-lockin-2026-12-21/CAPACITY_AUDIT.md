# Implementation and evidence audit

The implemented policy is the historical two-bank Retrieval computation translated into C for repeated trials. Reference source is included. This is a spiking sensory and stochastic motor controller with conventional numerical predictors and routing. No local classifier, replay, new memory protection or planner is used.

| Source | Inspection |
|---|---|
| syntrum/connectivity.py lines 12–20 and syntrum/retrieval.py lines 6–21 | Seeded sparse contacts, initial motor weights and two paths. Historical initialization used directly. |
| syntrum/mistakes.py lines 40–101 and experiments/capacity.c lines 51–65 | Sensory channels, three-tick membrane evolution, threshold, reset, recurrent current and input shunt. No goal feature. |
| syntrum/rule_adaptation.py lines 52–115 and experiments/capacity.c lines 15–49, 66–83 | Learned observation and reward prediction, heuristic exponential routing competition, mixed motor potentials and exponential race. No trained gate classifier or action label. |
| experiments/capacity.c lines 84–111 | Signed prediction error, centered motor eligibility, persistent within-episode traces, bounded motor writes and predictor update. Diagnostic projections are computed after each proposed bounded write, invisible to subsequent decisions. |
| syntrum/world.py lines 25–47 and experiments/capacity.c lines 114–165 | Only outer loop interprets the mapping, sees grid and post-action tile, computes collision, next-step resource payment, spawn and cost. Energy omitted because a 24-step episode cannot exhaust 35 units. Straight two-cell indicator is logged by the examiner only. |
| experiments/capacity.py lines 34–75 | Historical world, generated held obstacles, matched spawn ranks and command clocks. Random permutation comes from an independent stream. Expansion retains all core receptors. Gain diversity adds temporal variation. Identical extra cells may still carry redundant information. |
| experiments/capacity.py lines 77–108, 182–213 | State shape, finite and count checks. The frozen receiver obtains a copy. Hash covers models, predictor, offsets, loss history, drive, motor weights, masks and cell definitions. Only route activity can persist inside a panel. Episode-local voltage, recurrent current, motor activity and pending observations reset. No probe writes or controller training RNG reuse. |
| experiments/capacity.py lines 109–165, 214–295 | Diagnostic functions and intervention schedules are examiner-only. Detailed instrumentation repeats original-width trajectories, checking identical packed events and end states. Only the standard kernel time counts toward width comparisons. |
| experiments/capacity_stats.py and experiments/capacity_verify.py | Prespecified seed-level statistics and archive readback. Independently recalculate returns from the packed logs. Exact restart checks rotate mapping across seeds. |
| capacity_followup.py | Post hoc descriptive reruns of both switches, with raw log and terminal state identity assertions. No inferential tests, altered decisions or candidate selection. |

## Fidelity and scope

The 16-cell development checks covered 13,248 training decisions and 1,152 frozen decisions. All actions, receptors, locations and rewards agreed with the untouched Python model in the tested runs. The first long comparison exceeded the original 1e−8 cutoff. Worst absolute state difference was 4.21e−7 at the long B endpoint. The revised development tolerance of 1e−6 passed. The initial failure and rerun are retained. Floating-point order, exponential race rounding and accumulated changes in nonlinear competition may produce different trajectories elsewhere. No claim of exact Python parity for untested seeds. Checkpoint reruns within the compiled implementation matched exactly. The expanded widths are experimental variants.

Calibration used five development passes, excluding the first warmup. CPU times include the native call, its instrumentation and boundary overhead. Main wall and total worker CPU include preparation, audit mirrors, probes and serialization. Peak RSS is the maximum process high-water mark in the main study. It excludes concurrent memory in other processes. Hardware energy and system-wide peak memory were unmeasured.

The baseline probe with no training is a frozen initial network. The motor permutation control disrupts learned weights within each mask. All feedback values remain those of the environment. There is no shuffled-reward arm. The temporal credit interventions vary eligibility only. The exploration intervention also scales the derivative, so it cannot isolate motor randomness from update magnitude. The study does not test whether increasing width would remedy sequential interference.
