# Overcoming proactive interference in SYNTRUM

**The 16-neuron controller acquired reversed navigation and retained positive normal navigation on average.** After A → B, the original Python simulator measured frozen return **+1.142** on B and **+.764** on A. The baseline scored **−2.164** and **−1.037** on those same panels. Both returns were positive on 80 of 100 seeds for the proposed controller and 0 of 100 for the baseline. Performance varied by seed. Independent acquisition and delayed memory did not clear their preservation margins.

[Protocol](LOCKIN_PROTOCOL.md) · [Mechanism and source audit](LOCKIN_AUDIT.md) · [Complete statistics](experiments/lockin_data/tables.md) · [Reproduction](LOCKIN_REPRODUCE.md) · [Source archive](lockin-source.zip)

We kept the original controller and its reward function unchanged. The new controller learns to predict whether its last motor command will leave the four sensory readings unchanged. Each of the two existing pathways makes its own prediction. Repeated evidence shifts motor influence toward the better predictor. A separate, reversible gain reduction acts when recent outcomes are unexpectedly poor. Neither mapping, stage boundary, desired command nor actual collision is supplied to this mechanism. The sensory coincidence feature is deliberately engineered. Its usefulness may be specific to worlds where obstructed movement tends to leave inputs unchanged.

## Primary test and replication

Each network received four 240-episode training blocks in A → B → A → B order. Each episode had 24 decisions. The examiner tested both mappings on 12 matched, unseen obstacle layouts at each checkpoint with parameters frozen. A probe of A immediately after B measures retention before any further training on A. Only the transient neural and routing states can evolve. Baseline and new controller used the same 100 fresh seeds, 212000–212099. Development used 211000–211009. All confidence intervals below are pointwise 95% paired seed-bootstrap intervals. All reported p values use one Holm family of 139 tests.

| Python simulator after first B | Original | Proposed [95% interval] | Paired change [95% interval] |
|---|---:|---:|---:|
| Frozen B | −2.164 | +1.142 [.978, 1.308] | +3.306 [2.888, 3.731] |
| Frozen A | −1.037 | +.764 [.611, .917] | +1.801 [1.470, 2.122] |
| Collision fraction in first 20 B episodes | 83.06% | 27.46% [26.53%, 28.42%] | −55.60 percentage points |

Both positive returns, both gains and the below-40% collision criterion passed in both implementations (adjusted p = .00139 each). The historical −2.586 came from a different seed panel. All comparisons use the new paired baseline. The accelerated implementation measured +1.144 on B and +.764 on A, with paired changes of +3.308 [2.890, 3.733] and +1.801 [1.471, 2.122]. The collision reduction was 55.60 [53.68, 57.47] percentage points.

## Why the trained baseline repeated harmful actions

![First 20 episodes of B training](experiments/lockin_data/first20.svg)

| First 20 episodes of B | Baseline after A | Fresh baseline | Proposed after A |
|---|---:|---:|---:|
| Wall collisions in first four episodes | 84.8% | 30.8% | 33.9% |
| Wall collisions in first 20 | 83.1% | 25.9% | 27.5% |
| Repeating a collision command on the next move | 84.3% | 24.1% | 27.6% |
| Dominant command share per episode | 81.5% | 40.1% | 42.6% |
| Mean maximum command probability | 86.2% | 45.2% | 46.8% |
| Choosing a command other than the most likely | 13.8% | 54.7% | 53.3% |
| Entropy in nats | .362 | 1.213 | 1.174 |
| Positions visited per episode | 3.40 | 8.21 | 7.87 |
| Active weights exactly at bound | .022% | 0% | .015% |
| Accumulated negative error magnitude | 22.94 | 40.06 | 47.63 |
| Mean prediction error on collision | −.035 | −.141 | −.149 |
| Mean squared instantaneous score norm | .398 | 1.194 | .996 |
| Mean eligibility norm | .520 | 1.264 | 1.109 |
| Mean motor write norm during collisions | .0175 | .1368 | .1157 |
| Collision writes locally weakening the emitted command | 65.3% | 92.3% | 88.1% |

The previous 86% versus 30% observation replicated closely over four episodes. The problem was concentrated motor probability, with very few weights at their numeric bounds. An obstructed move leaves the agent in place. The old policy repeatedly wins the next motor race on similar activity. Its centered score contains the factor 1−P for the selected motor. This becomes small as P approaches one. Repeated poor outcomes also become predictable. The signed error on collisions was much smaller than in fresh B training, leaving little corrective signal to multiply by eligibility. The result was a nearly eightfold difference in mean weight-change magnitude on collisions. The paired repeat-rate excess was 60.3 [57.9, 62.6] points, and the trace norm shortfall was .744 [.698, .790], both adjusted p = .00139. Write projections measure a local change in log probability, not an exact future action value.

## Seven independent perturbations

The diagnostic interventions were externally clamped for 20 episodes after normal training. They were removed for the next 220 episodes. The autonomous versions received no timing cue and used the leaky signed deficit from the first decision onward. Every row below tests one change alone.

| Intervention | Clamped early walls | Clamped repeat | B after release | A after release | Autonomous early walls | Autonomous B | Autonomous A |
|---|---:|---:|---:|---:|---:|---:|---:|
| Attenuate motor current | 42.2% | 37.3% | −1.150 | −1.343 | 81.6% | −2.166 | −.658 |
| Adaptive threshold | 39.8% | 21.8% | −.718 | −1.028 | 79.4% | −1.796 | −.564 |
| Increased exploration | 35.2% | 28.7% | −1.381 | −.949 | 78.5% | −1.687 | −.401 |
| Suppress leading motor | 51.9% | 61.9% | −1.313 | −.990 | 80.9% | −2.002 | −.899 |
| Increase learning rate | 83.0% | 90.3% | −2.717 | −1.321 | 84.5% | −2.658 | −1.301 |
| Reset transient activity | 74.0% | 72.9% | −1.875 | −1.145 | 82.8% | −1.805 | −.924 |
| Normalize motor strengths | 56.7% | 53.5% | −1.125 | −1.084 | 82.5% | −1.482 | −.570 |

A temporary exploration increase demonstrated that movement could be unlocked. Its benefit did not produce positive frozen performance after release. None of the seven autonomous single interventions supported a B gain after multiplicity correction. This motivated testing whether learned sensory consequences could guide reversible competition between the existing pathways.

## What drove the improvement

| Autonomous condition | Early walls | Frozen B | Frozen A |
|---|---:|---:|---:|
| Original | 83.1% | −2.164 | −1.037 |
| Attenuation with reward deficit alone | 81.6% | −2.166 | −.658 |
| Learned routing without attenuation | 27.2% | +.838 | +.992 |
| Preregistered primary, routing and attenuation | 27.5% | +1.144 | +.764 |
| Same predictor with no recurrent routing prior | 73.0% | −1.942 | −.668 |
| Instant error response with recurrent routing | 28.6% | +1.332 | +1.362 |

The strongest evidence points to **accumulating pathway evidence**. Removing the route prior cost 3.085 [2.722, 3.456] B return and 1.432 [1.274, 1.597] A return, both adjusted p = .00139. Adding attenuation to routing improved B by .306 [.138, .474], adjusted p = .0385. The estimated A difference was −.228 [−.428, −.027], adjusted p = 1. Early collisions barely changed. The instant-error arm retained recurrent routing and scored higher on A by .598 [.419, .779], adjusted p = .00139. There is no support here for claiming the chosen slow attenuation is necessary. The instant variant remains a secondary result, with no separate Python replication or delayed-memory test.

Three causal checks distinguish reversible regulation from stored learning.

1. Freezing every learned parameter throughout B exposure gave −.293 on B and +.757 on A. Permitting training improved B by 1.437 [1.262, 1.616], adjusted p = .00139. A gain adjustment by itself could not supply a learned B skill.
2. Removing attenuation only at frozen evaluation still gave +1.120 B and +.793 A. Neither difference from ordinary testing was significant. Recurrent routing remained active.
3. Replacing both transmitting motor banks with copies of bank 0 gave +.808 on A and −2.325 on B. Copying bank 1 instead gave −2.207 on A and +1.140 on B. The two forced contrasts passed at adjusted p = .00139. Functional specialization emerged under this order and asymmetric initial routing. The association of a bank number with a rule is not an intrinsic identity.

### Sensitivity to noise

The mean absolute change in first-bank share from the A checkpoint over 20 episodes was .0003 during stable navigation, .0004 with one reversed execution, .0022 with a 10% chance of random actuator remapping each move, and .9849 with persistent reversal. The respective regulator drives were .044, .044, .068 and .175. The persistent-change condition cleared all registered discrimination thresholds (adjusted p = .00139). The isolated execution perturbation does not always cause an observable error. This test does not establish robustness to arbitrary disturbances.

## Returning skills and remaining costs

| Python frozen probe after each block | A | B |
|---|---:|---:|
| A | +.869 | −.346 |
| A → B | +.764 | +1.142 |
| A → B → A | +.999 | +.963 |
| A → B → A → B | +.844 | +1.088 |

Time to the first positive five-episode window fell from 11.35 to 5.59 episodes for A and from 12.86 to 5.72 for B in the native run. Improvements were 5.76 [4.48, 6.95] and 7.14 [5.76, 8.61] episodes (both adjusted p = .00139). The Python replay gave 5.59 and 5.73 on return. This measure captures early success. It does not guarantee stable mastery. Fifty-four baseline seeds never achieved such a window during the first B block and were assigned the registered value of 241.

**Preservation targets remain unresolved.** Independent A moved from +1.096 to +.869, difference −.228 [−.450, −.020]. Independent B moved from +1.196 to +1.033, difference −.163 [−.337, .018]. Neither met the registered .20 preservation test after correction. Delayed-response retention went from 45.81% to 43.69%, a difference of −2.13 percentage points [−3.53, −.72]. Initial delayed acquisition fell from 61.98% to 59.08% and new-cue acquisition from 39.44% to 38.64%. None cleared the two-point preservation test. A single decision per delayed trial means the transition predictor has no prior event within that trial. The deficit-dependent modulation still operates across trials. Failure of a preservation test does not by itself establish harm beyond its margin.

The secondary 32-cell model achieved +1.254 [1.079, 1.431] on B, +1.182 [1.029, 1.338] on A and 26.4% early collisions. Both frozen gains over the 32-cell baseline were supported. The 32-cell results use only the accelerated simulator. Neither independent-skill margin test passed after correction.

## Integrity and cost

The native run completed 43,008,000 training and 8,524,800 frozen decisions across the control branches in 23.15 seconds wall time and 79.02 summed worker CPU seconds. The original Python run took 173.68 seconds wall and 762.24 summed CPU seconds across 200 controller runs, including delayed trials. Jobs overlapped. Peak measured worker RSS was 58.4 MiB native and 39.0 MiB Python. Native four-block controller time averaged 16.3 ms original and 12.9 ms proposed at 16 cells, and 26.1 and 23.7 ms at 32. A simpler prediction target replaces the historical predictive model. These timings cannot support a general efficiency claim. Whole-system memory peak and energy were unmeasured.

All 100 native archives and 200 Python archives passed readback. The audit covered 10,600 saved native states, 17,600 probe groups, 600 checkpoint restarts and four complete native reruns. A clean source extraction reproduced all 30 development archive hashes. The first development verifier failure is preserved. See the [audit](LOCKIN_AUDIT.md) and [per-seed comparison](experiments/lockin_data/final-verification.csv).

**Numerical limits.** All first A trajectories and baseline first B trajectories agreed on commands. In the new controller one seed diverged during the first B block, with 216 mismatched commands in 576,000. By the final B block 24 proposed and 14 baseline seeds had some command discrepancy. These nonlinear trajectories are not interchangeable. The Python implementation reproduced the main findings on the same seeds, which is an implementation check rather than an independent replication. The wider architecture and diagnostic ablations were evaluated natively.

The evidence supports learning and retaining both mappings on this benchmark. It does not establish complete preservation of knowledge, an optimal regulator, or transfer beyond the tested two-rule world.
