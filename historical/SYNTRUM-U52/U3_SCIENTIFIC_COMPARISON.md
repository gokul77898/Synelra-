# Scientific comparison

## Precedents

* [Masse, Grant & Freedman, 2018](https://pubmed.ncbi.nlm.nih.gov/30315147/) investigated context-dependent gating together with synaptic stabilization. U3 has no supplied task key to choose a mask. Sensory evidence influences a continuous distributed multiplier. The informative preview nevertheless gives it a strong process cue.
* [Iyer et al., 2022](https://arxiv.org/abs/2201.00042) studied active dendrites and sparse representations in changing task contexts. Their work makes the combination a prior research direction. Our independent branch and threshold experiments use a much simpler fixed partition and individually tested activation thresholds.
* [Cheung et al., 2019](https://arxiv.org/abs/1902.05522) stored multiple mappings in shared parameters by context-dependent transformations. Signed modulation is closely related algebraically. U3 derives its context from sensory transitions and updates a single online motor policy through reward. No stored task keys or separate models are selected.
* [Polsky, Mel & Schiller, 2004](https://pubmed.ncbi.nlm.nih.gov/15156147/) measured branch-dependent integration in pyramidal neurons. The development kernel groups incoming currents by feature index and uses fatigue or a saturating function. It has no reconstructed morphology or ion channels.
* [Gerstner et al., 2018](https://arxiv.org/abs/1801.05219) reviewed three-factor plasticity and eligibility. This implementation combines a local feature and selection residual with later reward. The motor softmax and global contact budget are engineering choices.

The particular preview transform, error attenuation and adaptive centering are experimental choices. No scientific priority claim or inference of biological equivalence follows.

## Independent development tests

Eight common development seeds with quarter exposure. Columns are A, B, C, D, F, G. Scores are development means. See pilot3.npy for individual measurements and first/make3.py for the original kernel.

| Arm | A | B | C | D | F | G |
|---|---:|---:|---:|---:|---:|---:|
| U1 | 0.362 | 0.641 | 0.488 | 0.889 | 0.797 | 0.514 |
| 12 fatigue-regulated branches | 0.580 | 0.657 | 0.484 | 0.872 | 0.817 | 0.537 |
| 12 tanh branches | 0.369 | 0.664 | 0.499 | 0.875 | 0.825 | 0.534 |
| Local context gain | 0.081 | 0.541 | 0.504 | 0.909 | 0.733 | 0.542 |
| Recurrent excitability | 0.215 | 0.633 | 0.469 | 0.892 | 0.793 | 0.543 |
| Lateral competition | 0.241 | 0.631 | 0.504 | 0.913 | 0.832 | 0.543 |
| Sparse activity | 0.247 | 0.501 | 0.471 | 0.878 | 0.798 | 0.535 |
| Error-dependent eligibility | 0.358 | 0.674 | 0.492 | 0.868 | 0.797 | 0.530 |
| Surprise-scaled learning | 0.229 | 0.643 | 0.462 | 0.923 | 0.783 | 0.530 |
| Surprise-scaled motor confidence | 0.385 | 0.590 | 0.461 | 0.849 | 0.844 | 0.543 |
| Prediction residual with past activity | 0.236 | 0.685 | 0.503 | 0.863 | 0.800 | 0.547 |
| Initial fixed signed | 0.150 | 0.552 | 0.335 | 0.682 | 0.638 | 0.510 |
| Initial fixed nonnegative | 0.260 | 0.654 | 0.458 | 0.882 | 0.754 | 0.525 |
| Initial adaptive signed | 0.259 | 0.484 | 0.286 | 0.607 | 0.622 | 0.510 |

Branch trials accumulate into 12 compartments per action and divide current by 1+.55 fatigue or use 1.5 tanh(current/1.5) before somatic summation. Other interventions separately change feature amplitude with receptor adaptation, inhibit motor logits in proportion to competing positive drive, drop feature magnitudes under .21, scale eligibility by surprise or vary the learning rate with the magnitude of reward residual. These affect real motor activity or learning. Their trace update is a local heuristic, without differentiating the nonlinear transfer. Only the selected combination proceeded to registered testing. A pilot win alone is insufficient.

First signed modulation harmed temporal relations and delayed reward. The second version emphasized presence of transitions, the third attenuated persistent uniform states and the fourth reduced the magnitude of gating on the direct branch and attenuated temporal terms during prediction error. Changed features are confounded across versions. Logs refine.log, refine2.log, refine3.log and val3.log preserve the successive tests. There was no final tuning.

## Benchmark scope

Names in the tables follow execute3.py. orig is U1, second is error-dependent U2, third is U3. U2 also removes the whole new contextual transformation, leaving the inherited U1 context. plain suppresses all 432 contextual products during training and evaluation, leaving fewer functionally active features. randomgate uses the fixed random sensory transform without adaptive means. positive rectifies the signed gates. static removes rewiring. regulated adds temporary surprise-based gain. shuffled delivers a randomized earlier reward drawn from a 64-entry replacement buffer after 64 zeros. The last 64 undelivered rewards and warmup are a limitation of this causal shuffle. Frozen off reverts to U2 feature computation, perm permutes gate channels at fixed seed, and blind removes the passive stimulus. reset clears transient state only at probe entry. norec disconnects recurrent receptor drive and its direct motor features, leaving temporal traces intact. notime removes those traces from the readout. No single lesion cleanly identifies every mediator.

For conventional comparators, [peers3.cpp](peers3.cpp) uses episodic backpropagation through time, discounted reward-to-go (.97), an exponential baseline and Adam. The inherited header comment on rewards is out of date. The 33 inputs include current 12-way encoding, bias, 15 U1-style passive statistics, last action and last reward. Unlike U3, hidden state starts anew per episode. They receive the same raw exposure but different inductive biases. Both Adam rates .01 and .001 were tried in validation. The latter was retained for both after poor high-rate navigation. The width-50 RNN allocates 4,354 coefficients and the width-25 GRU 4,454. Uniform fixed masks retain 4,194 trainable coefficients each, equal to U3 when the 12 adaptive means count as parameters. First and second moments and mask each use the full dense count. With age and scalar baseline this uses 139,344 and 142,544 bytes respectively, plus 127,680 bytes of frame workspace and a 4,800-double gradient buffer during training. Finite differences checked every coefficient in a short sequence with maximum discrepancies under 4e−11. These are small policy-gradient baselines with limited tuning. Findings do not generalize to optimal recurrent networks.

Count matching applies to the mixed RNN/GRU comparison. All mixed arms see the same trial tapes and counts, though navigation diverges with actions. CPU-prefix measurements compare a separate stopping point on these same trajectories. They include world simulation and all native policy and update computations. Cost caps do not imply equal training samples, exact operation counts or equivalent instrumentation overhead. The clock-limited snapshots can vary by host and temperature. Curves and matrices describe U2 and U3 in depth. RNN and GRU were not run in separate sequential curricula.

## Registered outcome

At full exposure U3 beat fixed random modulation by .227 return on A and .038 on C, and the nonnegative arm by .459 on A, .045 on C and .036 on D, after correction. The estimated D difference versus fixed random modulation did not survive correction. At quarter exposure adaptive centering actually lost .016 on D against fixed random modulation. The experiment does not establish unique multi-skill contact specificity. The calibrated lesion results are in [interference analysis](U3_INTERFERENCE_ANALYSIS.md). Absolute scores, compute-prefix performance and corrected tests are available in [full tables](U3_TABLES_4.md) and [quarter tables](U3_TABLES_1.md).
