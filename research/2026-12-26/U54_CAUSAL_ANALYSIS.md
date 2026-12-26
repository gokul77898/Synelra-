# U5.4 · From a past action to a later outcome

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Results](U54_RESULTS.md) · Native model *(local artifact not included)* · Independent Python examiner *(local artifact not included)* · [Protocol](U54_PROTOCOL.md) · Detailed comparisons *(local artifact not included)*

## What the measurements mean

The choice at the event happens before credit is assigned. At payoff the agent can alter future actions only. An exact event hit refers to a time index, motor match can happen at a different time by coincidence, and success refers to the choice at the true source. The agent never sees those labels. The examiner uses the action history to recompute feedback after the motor race and after the credit weights for that decision have been computed. See brain54.cpp lines 681–750 *(local artifact not included)* and study54.py *(local artifact not included)*.

The signed controlled worlds and mixed benchmark use independent namespaces. In the mixed benchmark B scores the current action on the last two uniform frames, C the current action at the final cue, D the first action with payment on the final frame, and F each action. These definitions follow experiments/diversity.cpp lines 34–75 *(local artifact not included)*. The Python examiner recomputed all four for every mixed training and held stream. The signed tests pay +1 or −1 for the source choice. Controlled world D is a three-cue single-source experiment, distinct from mixed D. Mixed D pays 1 or 0.

## Independent check of the cause

For every final seed the examiner restored the original frozen checkpoint and the factual activity entering each encounter. It reran all four possible choices for the direct parent, four substitutions for a distractor with subsequent choices free, and four distractor substitutions with the parent held fixed. Each branch had identical sensory inputs up to intervention and identical exogenous race clocks.

| Probe | Primary | Replication | Result |
|---|---:|---:|---|
| Controlled E | 2,400 | 480 | Changing the source spanned −1 to +1 in every case |
| Mixed D, first eight per seed | 800 | 160 | Changing the first action spanned 0 to 1 in every case |
| Distractor changed reward with source fixed | 0 | 0 | No evidence of a direct distractor effect |
| E distractor changed reward with source free | 1 | 0 | One mediated effect, seed 326071 |
| D final motor changed reward | 0 | 0 | The last motor had no direct influence on the payoff |

Changing an earlier distractor can alter later activity and hence the actual source choice. Declaring that any such change invalidates the direct source would penalize a correct evaluator. The distinction was explicit before running the branches. On the audited E trials U5.4 selected the direct event 100% of the time in both cohorts. It selected the direct event on 9 of 800 and 0 of 160 mixed D trials. Those numbers measure model agreement, separate from the simulator checks above.

The E examiner removed all private source and goal metadata and replayed the scalar feedback stream. It reproduced the frozen log, the first 144 training payments and the complete first-budget E checkpoint on every seed. These are replay checks within the local implementation. Python separately reconstructed the predictor updates and selected motor synapses. A second full simulator written from scratch was outside this audit.

## Why knowing the event did not guarantee a rewarding action

The historical predictor chose credit after action selection. Its output could alter future motor weights and bank entries, but no term injected its four predicted action values directly into the ongoing motor race. Controlled full-exposure learning with the new temporal and credit machinery and this direct term removed (`nodrive`) achieved 97.43% event identification and only 72.70% success in the primary cohort.

U5.4 projects present firing through the same learned outcome coefficients, averaging the unknown rank features. The current enters the race before action sampling. In otherwise matched training and evaluation it improved the ten-world success average by 20.23 points [18.91, 21.52] primary and 19.13 [16.29, 21.98] replication at full exposure. At the smaller exposure the gains were 26.22 and 26.06. Each Holm p was .00369. In primary E the full-exposure mean probability assigned to the rewarding motor was .98679 and the largest predictor current pointed to that motor on all 2,400 source presentations. The resulting stochastic actions still made errors.

The frozen intervention below holds the learned actor, eligibility history at the checkpoint, connectivity, bank and exogenous noise fixed. It removes the prospective current starting at the first held decision. Later transient trajectories can therefore diverge.

| Cohort and exposure | Intact E | Current removed | Changed source choices |
|---|---:|---:|---:|
| Primary 1× | 98.21% | 73.17% | 25.04% |
| Replication 1× | 98.54% | 76.25% | 22.29% |
| Primary 2× | 98.92% | 76.38% | 22.54% |
| Replication 2× | 99.17% | 78.75% | 20.42% |

Erasing the predictor coefficients also eliminated exact E timing hits. At frozen evaluation this produced identical motor choices to removing the current alone. Credit selection can no longer modify future parameters at that point. In mixed D, turning off the current changed accuracy from 27.82% to 28.83% and from 33.23% to 33.75%. Thus keeping the direct readout does not explain a comparable benefit on that task. The training ablation and the frozen intervention answer different questions.

## Did a specific outcome modify later behaviour?

The examiner sampled every twelfth E payment beginning at the first, at 12 points per seed. It reconstructed prediction, the 151 × 4 coefficient changes, credit distribution, 48 applied eligibility values, the first 40 motor weights and four prospective currents from the saved state. The worst absolute residual was below 6 × 10⁻⁸ across both studies. It then restored just the immediately preceding motor matrix and mask in one branch. Both branches retained the same post-payment outcome predictor, bank and other state. Each faced the same 24 held trials without learning.

| Paired measurement | Primary | Replication |
|---|---:|---:|
| Sampled updates | 1,200 | 240 |
| Mean size of motor weight change, L2 | .0816 | .0811 |
| Changed source decisions | 72 / 28,800 | 8 / 5,760 |
| Better / worse outcomes with update | 35 / 16 | 3 / 1 |
| Mean probability change on identical cue | +.00195 | +.00172 |
| Identical cue outcomes better / worse | 20 / 2 | 1 / 0 |

These are descriptive dependent observations, with just 100 and 20 independent seeds. The small immediate motor effects show that a real parameter change need not alter the winning action. A few beneficial flips do not establish uniformly beneficial attribution. See primary branch totals *(local artifact not included)* and replication totals *(local artifact not included)*.

### Two recorded examples

Both examples were selected after collection to illustrate opposite outcomes. Times and motor indices start at zero. The contact shown has the largest absolute change among the first forty audited unchanged live contacts. The intervention restored the full matrix and mask, so a flip cannot be attributed to that particular contact alone.

* **Helpful penalty.** Seed 326018 chose motor 2 at step 111. The reward at 115 was −1. Credit selected 111 with mass .53549. Prediction error was −.89002. Contact 33 had eligibility −.33860 and changed from .01786 to .03240. On held probe 0 with identical source input, the rewarded motor's probability increased from .34895 to .36439. With identical race clocks, the updated branch chose 3 at step 4 and received +1 at 5. The rollback chose 0 and received −1.
* **Harmful flip despite correct timing.** Seed 326007 chose motor 0 at 462, received +1 at 463 and selected 462 with mass .75826. Prediction error was .36269. Contact 9 had eligibility −.11162 and changed from −.08147 to −.08619. On held probe 18 the rewarding motor probability increased from .88697 to .88914, yet the updated branch chose 1 at 139 and received −1 at 143. The rollback chose 0 and earned +1. The earlier actions matched. The competing motor 1 probability rose from .02283 to .02308, a larger proportional increase than motor 0 received. This was enough to reverse the race.

Every primary comparison *(local artifact not included)* · Every replication comparison *(local artifact not included)* · Branch arrays *(local artifact not included)* · Raw activity *(local artifact not included)* · Independent numerical checks *(local artifact not included)*

## Scope and counterexamples

The pooled 95.31% full-exposure identification rate hides 65.79% timing on world L, where the target motor is constant across ports. There the rewarding choice still reached 94.83%. In reversal world J it reached 98.46% with 87.96% identification. Both events appeared among the leading two candidates on 98.88% of two-parent G trials, with the larger parent first on 93.54%. In M the examiner chose a hidden random parent and independent random target, yielding 47.00% timing and 25.42% success. I has no parent and no meaningful attribution accuracy. These checks limit interpretation of the predictor as a general causal estimator.
