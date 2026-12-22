# SYNTRUM | Autonomous structural expansion

**Three and four conflicting rules passed the frozen retrieval criterion. Six and eight failed.** Extra capacity helped, and the new pathways carried useful motor associations. The experiments did not establish a general advantage for autonomous growth over fixed expansion. At eight rules a fixed protected network performed significantly better. Keep the unchanged motor lock-in controller as the reference.

[Preregistration](EXPANSION_PROTOCOL.md) · [Mechanism audit](EXPANSION_AUDIT.md) · [All estimates and corrected comparisons](experiments/expansion_data/tables.md) · [Reproduction](EXPANSION_REPRODUCE.md) · [Related research](EXPANSION_LITERATURE.md)

## Design and decision rule

The local [registration](experiments/expansion_data/registration.json) locked the protocol, sources and tests before final evaluation. Six development seeds preceded 100 independent paired final seeds 232000–232099, with no exclusions. Each rule received 240 episodes of 24 decisions except in the explicitly shortened compute control. The examiner drew distinct motor permutations without replacement and tested all architectures on the same sequence per seed. Each frozen skill score averages 24 held-out episodes. Layouts and race clocks were paired, with no overlap of starting layouts between training and evaluation. Rewards and delayed payment follow the historical simulator.

A skill passes when its mean frozen return is strictly positive. Joint success requires this for **every** rule in a seed. Reliability requires both a positive macro mean and joint success above 50%, each surviving Holm correction across 209 two-sided paired sign-flip tests. Three-rule reliability also requires confirmation in the Python simulator. Intervals are pointwise 95% bootstrap intervals over seeds. Reported p values are adjusted. A positive average alone can conceal failures.

![Number of seeds retaining every mapping](experiments/expansion_data/expansion.svg)

## Capacity and forgetting

The original fixed two-pathway network retained every rule on 81, 22, 5, 0 and 0 seeds as the number of conflicts increased across the five columns. At three rules, fixed three reached 71% and +0.795, fixed four 75% and +0.728, and fixed eight 70% and +0.734. All three passed. Fixed six reached 63% and missed the corrected threshold. No unprotected fixed width passed at four or more. Simply adding capacity solves much of the three-rule problem, with diminishing reliability thereafter.

| Rules | Adaptive return [95% CI] | All positive [95% CI] | Skills retained | Active paths | Episodes to positive window | First-to-final loss | Peak loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | +0.973 [0.875, 1.074] | 89% [82, 95] | 1.89 | 2.00 | 12.29 | 0.099 | 0.146 |
| 3 | +0.832 [0.744, 0.922] | 83% [75, 90] | 2.78 | 2.92 | 12.08 | 0.141 | 0.216 |
| 4 | +0.775 [0.700, 0.851] | 76% [67, 84] | 3.69 | 3.80 | 13.05 | 0.156 | 0.257 |
| 6 | +0.644 [0.566, 0.721] | 46% [36, 56] | 5.10 | 5.38 | 13.96 | 0.184 | 0.308 |
| 8 | +0.559 [0.501, 0.618] | 21% [13, 29] | 6.40 | 6.76 | 14.56 | 0.209 | 0.353 |

Latency averages the first positive five-episode training window across new skills. A brief improvement can precede sustained learning. Peak loss uses recorded checkpoints. The two-, three- and four-rule success tests each gave p = .00209 for both criteria. At eight, joint success was significantly **below** half.

An [exploratory readback](experiments/expansion_data/retention.log) separates learning and retention. Of 800 skill probes at eight rules, 704 were positive immediately after first training. Of the 160 final failures, 88 had initially succeeded and 72 had failed both times. Another 24 became positive later. These are correlated observations within 100 seeds. A failed probe could reflect routing, weak acquisition or damage to stored weights. The test cannot isolate each source. Only 17 seeds reached eight active pathways. Seven of those retained all eight rules, as did 14 of the 83 below the cap. This association cannot prove that forcing an extra pathway would help.

## What recruitment changed

The controller starts with two pathways. It monitors sustained errors predicting whether the local sensory pattern will persist after a command. Growth also depends on predictor experience, repetition with negative feedback, routing uncertainty, surprise and stalled reward progress. Each recruitment activates four dormant rate units and 30 motor contacts with zero initial weight. Existing spiking receptors and four motor neurons remain shared. Competition assigns a new circuit an exploratory initial share of .98. Experience determines the weights and later routing. The thresholds and competition equations are engineered. No task identity or mapping enters the controller.

After A and B, the adaptive mechanism recruited on 94% [89, 98] of genuine partial remappings, 2% of unchanged runs, 0% after one perturbation, 0% under brief actuator noise and 1% under sustained 10% actuator noise. All registered specificity and sensitivity thresholds passed. Error-only growth triggered on 97% of remappings but also on 78% under sustained noise. Its surprise bounds and thresholds differ, so the comparison cannot attribute specificity to a single signal. In the nine-block sequence the adaptive network averaged 2.57 births on first presentations of C, D and E and 0.27 on returns.

At three rules the mean number of distinct dominant pathways was 2.90, with mean top route mass 97.0%. Silencing recruited motor weights changed actions on 91 seeds and reduced mean return by 0.313 [0.266, 0.361]. At eight the reduction was 0.541 [0.495, 0.587], both p = .00209. This establishes functional use. Protection also mattered. Disabling the experience-dependent slowdown reduced mean return by 0.416 at three and 0.690 at eight, both p = .00209.

**Contact turnover hurt at eight rules.** The controller opened 163.53 motor sites on average after initialization, including 20.73 replacements and 1.48 reopenings of previously pruned sites. Suppressing replacements during training improved return by 0.126 [0.068, 0.183], p = .0084. Silencing contacts outside the original scaffold after training also improved return by 0.064 [0.029, 0.098], p = .0494. That intervention misses exchanges back to original positions. Growth and exchange have different effects.

## Frozen returns and preservation

After A → B, 240 frozen episodes of A followed by 240 of B gave +0.899 [0.816, 0.984] and +0.981 [0.869, 1.095]. The original achieved +0.924 and +0.975. Both passed the 0.20 preservation margin (p = .00222 and .031).

After A → B → C → A → D → B → E → C → A, frozen returns by rule were +1.034, +0.826, +0.742, +0.557 and +0.536. Mean retention was 4.52 [4.38, 4.65] skills. The macro return was +0.739 [0.668, 0.811] and continuous frozen replay of the same order on held layouts achieved +0.797 [0.747, 0.848]. Both p = .00209. All five passed independently on 63% [53, 72] of seeds, but the majority test failed correction (p = .870). Only 55% passed all nine continuous blocks. **The registered sequence target failed.**

Delayed old-cue accuracy was 44.33% versus 44.20% for the original. The two-point preservation margin passed (p = .00327). Initial and new accuracy were 57.94% and 38.28% versus 60.11% and 39.30%. Neither additional margin passed. This single-command assay cannot exercise recruitment across actions.

## Controls and resource use

At three rules the adaptive gain over the original was +1.009 [0.845, 1.175] and +61 percentage points [49, 72], both p = .00209. Against fixed eight, terminal parameter matching, scheduled, random, protected eight and error-only growth, no three-rule advantage passed both tests. At eight, protected fixed eight retained all skills on 46% of seeds versus 21% adaptive, a 25-point advantage [14, 36], p = .0104. Its return advantage was 0.263 [0.204, 0.324], p = .00209. Error-only also beat adaptive on both endpoints at eight. This is a tradeoff between resisting spurious growth and learning many conflicts.

The main pathway operation match favored adaptive on both criteria at two through six rules. At three, adaptive used 77,894 evaluations versus 77,926 for shortened fixed eight. That control saw just 4,974 decisions versus 17,280 and took 7.7 versus 11.8 ms of training CPU. Full fixed eight took 26.8 ms and 270,720 evaluations. The work match excludes overhead and changes exposure. The terminal parameter control selects the corresponding separately trained fixed width after observing adaptive width. Neither comparison establishes a universal efficiency advantage.

The eight-rule adaptive run averaged 570.32 active trainable scalars and 202.8 motor contacts versus limits of 672 and 240. All native variants reserve 13,072 bytes for controller state plus 192 bytes of sensory definitions. No whole pathway is deleted. Native final jobs used 310.5 CPU seconds and 89.0 wall seconds, Python checks 1,047.4 CPU seconds and 246.5 wall seconds. The launches overlapped. Maximum observed worker RSS was 100.3 and 39.1 MiB respectively. Whole-machine peak and energy were unmeasured.

## Verification and archive

[Readback](experiments/expansion_data/final-verify.log) checked 24,300 native checkpoints, 89,700 frozen calls and 58,924,800 frozen decisions. Every persistent hash matched. Native code checked protected bytes on every frozen decision. The verifier reconstructed structural events and reproduced third-block states and frozen actions from two-rule checkpoints for three controllers on every seed. The extracted source archive also reproduced development runs.

The original Python simulator confirmed the adaptive two- and three-rule results on all 100 paired seeds. Adaptive and fixed-eight training actions matched through three blocks. Original fixed two diverged on seed 232028, moving the triple mean from −0.177 to −0.167 without changing joint success. In the ten-seed Python sequence check one mean differed by 0.0233. These checks share seeds and are not independent replication. Larger random sets remain native-only.

The full archive is in `$HOME/Downloads/SYNTRUM-expansion-2026-12-21`. It contains raw trajectories, checkpoints, hashes, earlier failures and the source bundle. For the additional descriptive readback run `python expansion_retention.py` from that folder with the original final files present. That post-evaluation script is separate from the locked source ZIP. The project copy contains sources and summaries. No priority or biological neurogenesis claim is warranted.
