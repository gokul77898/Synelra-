# SYNTRUM | Learning across eight task families

**The current architecture failed the general continual-learning test.** Both circuit reuse and no-growth passed independent acquisition on navigation and resource allocation. Neither passed final frozen retrieval on any of the eight families. They retained some useful behavior on the context and causal tasks, but the evidence fell short of the registered criteria. Prior training did not reliably speed learning on a new family.

The strongest actionable finding concerns navigation. After retraining on navigation, three subsequent tasks destroyed most of the return. Restoring **three sensory-predictor coefficients** at the final checkpoint recovered most of that loss, while restoring the earlier motor weights alone did little. The result shifts attention from motor protection to the learned sensory model and how it controls transmission.

[Original-success audit](DIVERSITY_AUDIT.md) · [Preregistration](DIVERSITY_PROTOCOL.md) · [Complete tables](experiments/diversity_data/tables.md) · [992 corrected comparisons](experiments/diversity_data/contrasts.md) · [Literature](DIVERSITY_LITERATURE.md) · [Reproduction and implementation](DIVERSITY_REPRODUCE.md)

## What was tested

Five development seeds preceded a [local source and protocol lock](experiments/diversity_data/registration.json). All 100 fresh paired seeds 252000–252099 entered analysis. Each of 14 conditions trained in isolation and on **A → B → C → D → E → F → G → H → C → A → F → B → H** with 240 episodes per block. Each checkpoint was tested on 48 shifted episodes per previous family. Four ternary channels and four motor choices were common to all families. No task number, action map, correct response or future signal was passed to motor selection. Each network had one policy across the sequence.

The independent and final criteria each required beating random, beating disabled learning and exceeding a task-specific minimum. All three tests required the positive direction and a Holm-adjusted p below .05. Intervals are pointwise 95% paired-seed bootstrap intervals. Effects use the original task units. All quoted p values are adjusted across 992 registered paired tests. An individual p of .00992 often reflects the Monte Carlo resolution after adjustment. The full family is conservative. Failed tests do not establish equality.

## Shifted environments

Each pair shows **circuit reuse / no-growth**. A is episode return. G is successes per available budget unit. The remaining scores are percentages correct.

| Task and held change | Independent | First sequential acquisition | Final frozen | Minimum |
|---|---:|---:|---:|---:|
| A Navigation, new obstacle layouts | +3.006 / +4.029 | +3.006 / +4.029 | −0.525 / −0.597 | 0 |
| B Sequence recall, longer blank gap | 25.6 / 25.5 | 25.7 / 25.6 | 25.0 / 24.8 | 25% |
| C Temporal relation, longer interval | 25.1 / 25.0 | 24.3 / 24.8 | 24.6 / 24.5 | 25% |
| D Delayed association, later payment | 26.3 / 26.1 | 24.2 / 24.7 | 24.9 / 25.4 | 25% |
| E Context switch, unfamiliar nuisance value | 43.0 / 42.5 | 40.1 / 39.7 | 38.5 / 38.6 | 50% |
| F Alternation, longer sequence | 25.2 / 24.9 | 25.5 / 24.8 | 25.2 / 25.0 | 25% |
| G Allocation, longer uncertain horizon | .519 / .519 | .513 / .511 | .499 / .496 | .487 |
| H Two-step intervention, added gap | 18.0 / 17.8 | 23.3 / 24.5 | 21.3 / 21.1 | 50% |

The modest G effect deserves caution. Reuse beat random by .0269 [.0181, .0357] independently, p = .00992. At the end the advantage was .0064 [−.0041, .0169], p = 1. On E the independent advantage over random was 18.36 percentage points, yet ignoring context permits 50% accuracy. H has a 50% ceiling if the first command ignores the symbol. Reuse scored 37.4% on H without an added delay versus 18.0% with it. These controls distinguish partial cue learning from mastery.

## What the navigation result means

![Frozen navigation trajectory](experiments/diversity_data/navigation.svg)

The historical 96% result covered 24 different permutations within one navigation family. Command-specific routing inferred which receptor port predicted an unchanged observation. The predictor logits and shared motor preferences were learned. The categories, shared weights, leaky likelihood competition and assumption that a command can be explained by one port were supplied. This allows adaptation with fixed weights and does not require 24 distinct memories. See the [mechanism audit](DIVERSITY_AUDIT.md).

Circuit reuse fell from +3.006 [2.845, 3.161] to −0.514 after B alone. Retraining A raised return by 2.907 [2.607, 3.206]. It subsequently fell from +1.837 to −0.525 [−0.684, −0.365]. First-to-final backward transfer was −3.530 [−3.773, −3.279] for reuse and −4.625 [−4.929, −4.307] for no-growth. Peak-to-final losses were 3.676 and 5.078 respectively. Both had genuinely acquired A before losing it.

| Frozen transplant from the second A checkpoint | Reuse return gain [95% CI] | No-growth gain [95% CI] |
|---|---:|---:|
| Three sensory logits | +2.097 [1.749, 2.443] | +2.763 [2.314, 3.209] |
| Motor weights | +0.098 [0.036, 0.162] | +0.089 [0.033, 0.147] |
| Both groups | +2.164 [1.822, 2.504] | +2.849 [2.402, 3.293] |
| Transient route and regulators | −0.002 [−0.020, 0.016] | +0.031 [0.013, 0.050] |

The predictor-only and combined effects passed (p = .00992 each). Motor-only and transient-only did not. The earlier coefficients were supplied by an examiner intervention. The network did not retrieve them autonomously.

In the [descriptive follow-up](experiments/diversity_data/diagnosis.log), reuse's wall-logit contrast against the other two categories went from +2.25 after the second A to −1.20 after F and −1.07 after H. Mean gain on routed transmission fell from .781 to .156 across those three blocks. Dominant port agreement with the true mapping fell from 63.25% to 0.75%. Later environments contain repeated blank observations unrelated to blocked movement. The same persistence target now encodes different statistics. The transplant establishes a causal contribution from the coefficients, although it does not isolate every upstream cause or separate the gain and routing effects.

## Temporal learning, adaptation and reuse

* In 4,800 paired trials per task and arm, changing just the initial cue left the 12 sensory spike fractions identical at the specified B, C and F readouts in every pair. Other internal variables could still differ. The mean total variation distance between reuse motor distributions was .010, .008 and .051 respectively. This exploratory perturbation localizes weak temporal transmission. It does not prove that every internal neuron forgot.
* Fivefold independent exposure raised reuse's D accuracy from 26.3% to 36.5% (gain 10.2 points [7.7, 12.9], p = .00992). B and C stayed near 25%. The larger GRU reached 32.7% on B, 97.7% on D and 99.0% on H. No extended comparator demonstrated a corrected advantage over random on C. C therefore remains unresolved across the tested budgets. The weaker SYNTRUM result on that task cannot be uniquely attributed to its design.
* Neither primary arm passed both early and endpoint transfer criteria on any new family. After 48 separate shifted training episodes, reuse improved E by 7.28 points and H by 13.17 points (both p = .00992), reaching 45.8% and 34.4%. A did not recover with this short adaptation. These adaptations used separate branches and never modified the main checkpoints.
* In isolated navigation, silencing pooled motor contributions or imposing uniform routing cost 2.974 and 3.104 return respectively (both p = .00992). At the final checkpoint, silencing the direct motor group impaired E and H by 13.65 and 8.83 points. Shuffling previous-episode feedback impaired E and H by 13.84 and 10.00 points. Motor weight permutation cost 14.45 and 7.48 points. All six effects passed, p = .00992. Silencing the first three-cell receptor output group impaired E, while silencing other groups sometimes improved H. No individual tied coefficient met the registered cross-family reuse test. Group involvement is weaker evidence than an identified shared synapse supporting successful behavior.

## Competitive benchmarks and costs

All main sequence arms received 24,720 decisions. All-open reuse, masked RNN, GRU and causal attention each had 100 adjustable coefficients including the learned scalar baseline where used. No-growth and linear REINFORCE had 52 each. Reuse ended at 97.66 on average. The historical expansion averaged 248.06. Counts do not match memory or operations. Full [comparison tables](experiments/diversity_data/tables.md) include independent, sequential, equal-time, long-exposure and causal outcomes.

At matched interactions the 100-coefficient RNN beat reuse on final H by 23.44 points [18.58, 28.25]. Reuse beat the RNN on E by 10.21 [8.43, 12.00]. Expansion retained +0.871 on A, a 1.396 [1.214, 1.578] advantage over reuse. All p = .00992. At matched CPU, reuse finished A at −0.396 versus +0.924 expansion, +1.600 REINFORCE and +1.336 actor–critic. There was no uniform winner.

Full training kernels per seed took 10.58 ms for reuse, 10.49 ms no-growth, 12.57 ms expansion, 8.36 ms RNN, 8.51 ms GRU and 15.21 ms attention. The separate CPU-matched runs averaged 13.408–13.439 ms across arms, with no episode caps reached. These measurements include the actual environment, spiking, inference, routing, updates and logging. The native state uses 2,240 bytes for each primary controller and 13,072 for expansion. Additional common runner structures total 36,408 bytes before guard copies, other scratch, clocks, logs and runtime overhead. Final jobs used 164.56 summed CPU seconds and 43.14 seconds elapsed, including tape generation and compression. Highest worker RSS was 197.5 MiB. Whole-machine peak, energy and post-run verification cost were outside those measurements.

## Verification and limitations

[Readback](experiments/diversity_data/final-verify.log) checked 62,800 training checkpoints, 232,800 frozen calls and 106,204,800 frozen decisions. It independently reconstructed 36,200 logged evaluation or training batches and restarted 2,600 final blocks. [Replay](experiments/diversity_data/replay.log) repeated every saved exposure count and reproduced all 365,300 raw arrays across 100 seeds. Numerical gradient checks and exact agreement with the historical navigation simulator on five development seeds are in the [test log](experiments/diversity_data/check.log).

The study used one order, small models, one optimizer configuration per comparison architecture, short episodes, shifted versions of the same families and a shared four-symbol interface. Repeated held panels are paired measurements. They are not extra independent samples. Timing is local and the equal-time trajectories depend on hardware. The results warrant a substantial redesign of temporal state and sensory prediction before relying on this architecture for general continual learning. They do not establish that learning unrelated skills is impossible or that any new scientific principle was discovered.
