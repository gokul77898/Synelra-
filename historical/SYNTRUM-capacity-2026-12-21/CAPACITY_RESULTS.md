# SYNTRUM | Can the network learn a rule it later loses?

**Yes. The clearest bottleneck is interference in both directions.** With 240 episodes on each rule, a fresh controller learned reversed commands with a mean return of +1.027 on the exact second training segment where prior normal training led to −2.586. Meanwhile the old normal skill fell from +0.994 to −0.974. Replacing just the earlier motor weights brought it back to +0.952. The two-bank controller can acquire these behaviors separately. It struggles to revise a confident policy and loses earlier motor associations while trying.

![Independent acquisition curves and matched reversal probes](experiments/capacity_data/capacity.svg)

[Protocol](CAPACITY_PROTOCOL.md) · [Registered sources](experiments/capacity_data/registration.json) · [All 461 estimates and 137 comparisons](experiments/capacity_data/tables.md) · [Data and commands](CAPACITY_REPRODUCE.md) · [Implementation audit](CAPACITY_AUDIT.md)

The original two-pathway controller was the reference throughout. No memory-protection change was made. The study used 100 fresh paired seeds, 202000–202099, with development on 201000–201002. The local registration preceded final testing. Returns sum the original rewards over 24 moves, averaged over 12 unseen obstacle layouts per seed. Six additional unseen layouts per seed use the training layout distribution. All probes freeze learned parameters and allow ordinary neural activity and routing. Brackets are pointwise 95% seed-bootstrap intervals. All p values below use Holm correction across the entire registered family.

## 1 and 2. Independent acquisition and training budgets

Each row starts fresh. One training unit is the historical first block of 24 episodes, or 576 interactions. The 16-episode adaptation blocks from earlier work were shorter. Historical scores with different histories and test panels are not paired controls here.

| Fixed command mapping | Untrained | 1× | 2× | 5× | 10× | 20× | 20× positive seed means |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normal A | −.392 | .244 | .566 | .890 | .994 | .927 | 91/100 |
| Reversed B | −.282 | .254 | .462 | .857 | .942 | .874 | 93/100 |
| Partial C | −.389 | .294 | .419 | .862 | .978 | .923 | 85/100 |
| Random fixed R | −.288 | .204 | .349 | .969 | 1.058 | .990 | 94/100 |

**2× was the first common budget satisfying both criteria.** All four returns were positive and above untrained with corrected support. At 2× the positive-return intervals were A [.407, .727], B [.327, .596], C [.270, .570], R [.201, .498], all adjusted p ≤ .0026. At 1× the estimates for B and R were positive but failed correction (p = .070 and .171). Random mappings covered all 24 permutations, with 1–8 draws each. The test supports the pooled condition. It cannot establish a separate positive effect for every permutation.

The largest consistent improvement came between 2× and 5×. Every 1× to 20× gain was supported, ranging from +.620 to +.786 (p ≤ .0014). Every mean peaked at 10×. The drops of .055–.068 by 20× were inconclusive. Only A met the descriptive late flattening band. The B minus A contrast never showed a reliable difference. Permuting learned weights within their active masks at 20× cost 3.57–3.97 return across mappings (p ≤ .0014). The learned assignment of motor weights mattered.

## 3. What the circuit can represent and reinforce

**Local perception worked.** Over independent 16-cell training, a network averaged 597.5 distinct sensory spike-count vectors for 47.4 encountered observations. Empirical ambiguity was zero for reconstructing the current ports, identifying a unique adjacent resource direction, and predicting immediate wall contact from spike pattern and command within a fixed mapping. Across separate mappings, identical observations can imply different physical consequences. A rule switch is unavailable from a single unchanged sensory frame.

There was ambiguity beyond one cell. For observations with no adjacent food and one straight two-cell food direction through an empty cell, identical observations disagreed about that direction on 37.2% of samples under a best within-group prediction. With the recurrent spike counts the disagreement was 23.5%. These in-sample numbers can favor rare patterns. The distant direction is a geometric diagnostic, not an optimal action. Pending reward was ambiguous from current ports on 9.4% of records. Prediction R² went from −.049 in the first 24 episodes to .301 in the last 24. R² here compares the online prediction against the empirical constant mean within the window.

**The motors had usable range.** Sensory activation spanned rank 12. All four commands became most probable during training and held-panel relative log probabilities spanned rank three. Across complete fixed-rule runs there were zero never-firing or persistently full-burst sensory cells at all tested widths under the registered thresholds. The 16-cell motor weight bound was reached by .08% of active coefficients at the end. These results leave room for context-specific failures.

**Credit was imperfect.** Payment comes one move after collection. On payment steps, the actual weight change had a positive first-order projection on the collector's log-probability gradient 77.4% of the time. It also favored the current command 78.8% of the time. Mean projections were .065 and .133, respectively. An unpaid collision's command was weakened on 98.2% of collisions, versus 3.7% when the same step also paid for earlier food. Such collisions occurred on 6.2% of payment steps. The network receives one scalar, so this diagnostic cannot identify a uniquely correct update.

| Intervention during fixed-rule training | Held 1× | Held 20× | 20× difference from original [95% interval] |
|---|---:|---:|---:|
| Original eligibility decay .6 | .249 | .928 | Reference |
| Immediate score only | .051 | −.198 | −1.126 [−1.208, −1.045] |
| Previous score only | −.790 | −3.619 | −4.547 [−4.631, −4.463] |
| Longer trace .9 | −.626 | .333 | −.595 [−.741, −.454] |
| Twice the training race temperature | .063 | 1.110 | +.182 [.099, .266] |

All four 20× differences had p ≤ .0026. Dropping temporal eligibility was damaging. None of the tested timing alternatives improved on .6. The temperature intervention cost .186 at 1× and helped later. It also halves the score derivative, so this does not separate exploration from update magnitude.

On unseen obstacles, entropy fell from 1.151 to .416 nats between 1× and 20×. Visited positions fell from 8.12 to 6.22 per episode. The chance of collecting when food was adjacent rose from 33.6% to 53.5%, but the share of steps with visible food fell from 26.7% to 17.7%. Paid items changed little, 2.05 to 2.13. Most of the return gain came from fewer collisions, 22.6% to 10.1%.

## 4. Acquisition versus forgetting

Each block has the specified number of episodes. The fresh control receives exactly the second block's layouts and noise. The restored score is for the first rule, keeping the later predictors and routing state and substituting the earlier motor banks during a frozen probe. This is a diagnostic operation unavailable to the controller.

| Order | Episodes each | First skill before | First skill after | First skill restored | Second skill after | Second skill fresh |
|---|---:|---:|---:|---:|---:|---:|
| A → B | 24 | .244 | −.447 | .223 | −.159 | .328 |
| B → A | 24 | .254 | −.531 | .226 | −.236 | .133 |
| A → B | 240 | .994 | −.974 | .952 | −2.586 | 1.027 |
| B → A | 240 | .942 | −1.004 | .853 | −2.087 | 1.072 |

- **Failure to remember.** At 240 episodes per block, the old-skill losses were 1.967 [1.653, 2.292] for A and 1.946 [1.649, 2.251] for B. Restoring motor banks recovered 1.926 [1.616, 2.251] and 1.857 [1.569, 2.151]. Each p ≤ .0014. Continued same-rule training to 480 episodes gave +.927 and +.874. This implicates changes to the transmitting motor banks conditional on the rest of the network.
- **Failure to learn after conflicting experience.** The second-skill shortfalls against matched fresh training were 3.614 [3.244, 3.981] and 3.159 [2.757, 3.557] at the long budget (both p ≤ .0014). At 24 episodes the shortfalls were .487 [.299, .681] and .370 [.163, .581] (p = .0014 and .0273). The controller did adapt partially. For example, B immediately after 240 A episodes scored −4.405 before B training and −2.586 afterward. Increasing both blocks together confounds first-skill entrenchment with time available to adapt.
- **Alternation.** Averaging both starting orders, A and B scored −.590 and −.745 after 24 exposures each, then −.460 and −.456 after 240 each. All four deficits versus isolated training were reliable (p ≤ .0014). The same sensory ports serve incompatible mappings without a rule cue.

**Exploratory trace replay after the registered tests.** Re-executing the long A → B switch reproduced its records and end states. During the first four B episodes, the switched controller hit walls on 86.0% of moves versus 30.2% for a fresh B controller. It visited 2.92 versus 8.01 positions, and on 54.5% versus 0% of decisions one command held over 95% probability. Mean squared instantaneous motor score norm was .324 versus 1.344. A confident wrong winner has a small centered score and limits exposure to other outcomes. In the last four B episodes, collisions still occupied 53.9% of moves versus 4.8% for fresh B. This pattern suggests a mechanism for slow correction. It does not establish that changing exploration alone would fix switching. [Exploratory per-seed replay](experiments/capacity_data/exploratory.csv)

## 5. Width, generalization and compute

The additional sensory neurons read the same channels with heterogeneous input gain. Four motors and the two-pathway predictor architecture remain fixed. Sensory-to-motor contact density stays at 5/8, with inverse population scaling of the learning rate and inverse square-root scaling of initial weight spread. Width changes contact coverage and response diversity as well as cell count.

| Total cells | Held 1× | Held 5× | Held 20× | Fresh training layout 20× | CPU-matched return | Tick-matched return | 20× CPU ms | Matched CPU ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | .249 | .894 | .928 | 1.381 | .928 | .928 | 5.9 | 5.9 |
| 32 | .329 | 1.117 | 1.193 | 1.440 | 1.183 | 1.157 | 9.6 | 6.2 |
| 64 | .335 | 1.116 | 1.281 | 1.490 | 1.241 | .992 | 16.5 | 6.0 |
| 128 | .363 | 1.161 | 1.303 | 1.464 | .982 | .584 | 30.6 | 6.1 |
| 256 | .326 | 1.208 | 1.316 | 1.441 | .541 | .286 | 59.8 | 6.1 |

At equal 20× exposure, all expanded widths improved held performance by .264–.388 (p ≤ .0014). The 256-cell gain was .388 [.274, .502]. Gains on fresh in-distribution layouts were inconclusive. Development-calibrated CPU matching used 480, 303, 172, 93 and 48 episodes. Approximate sensory tick matching used 480, 206, 96, 46 and 23. These controls price sensory work differently from the fixed routing overhead.

**32 neurons was the only expansion with reliable benefits under both budget matches.** The CPU-matched gain was .255 [.158, .357], the tick-matched gain .229 [.141, .315], both p ≤ .0014. The 64-cell model had the highest CPU-matched mean, but its tick comparison was inconclusive. No test established an optimum or evaluated wider models on the sequential challenge.

## Verdict and evidence quality

The evidence favors a combination. **Proactive interference and catastrophic motor forgetting** best explain the switching failure. Limited early exposure, imperfect temporal credit, reduced exploration and ambiguous remote observations also constrain performance. The 16-cell circuit has adequate capacity for positive isolated learning. More cells improve generalization on unseen obstacles under some budgets. These findings do not establish that capacity, sensory inputs or trace timing alone explain the sequential failure.

The local final study took 22.96 seconds wall time using five workers and 108.63 summed worker CPU seconds, excluding verification and later analyses. Maximum reported worker RSS was 82.45 MiB. Training and frozen probes covered 47,577,600 and 12,096,000 decisions respectively, excluding repeated instrumentation and verification. Each of 100 raw archives passed checksum and reward checks. There were 23,600 serialized checkpoint arrays and 28,000 frozen probe groups. The verifier reproduced 500 checkpoint continuations and four complete seed runs exactly. A clean source extraction reproduced all three development archives. Cross-implementation agreement is numerical, with a documented long-run discrepancy in the [audit](CAPACITY_AUDIT.md). No energy or simultaneous whole-system peak memory measurement was made.

[Reproduction package](capacity-source.zip) · [Raw checkpoints and logs](experiments/capacity_data/final/) · [Paired values](experiments/capacity_data/final-statistics.csv) · [Machine-readable intervals](experiments/capacity_data/final-statistics.json)
