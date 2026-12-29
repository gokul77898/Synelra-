# SYNELRA U7 · Shared motor competition still limits continual learning

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Do not promote U7.** Three of 21 prerequisites passed. All sixteen locked fresh seeds completed across twenty arms. The larger cohorts were withheld under the stopping rule. The positive results were latency within its tolerance, low false departures and useful transfer on familiar mappings.

![Measured performance](U7_PERFORMANCE.svg)

|Fresh seed mean|U5.5|U6.1|U6.2|U6.3|U7|
|---|---:|---:|---:|---:|---:|
|Old pair after C|39.03%|54.88%|52.38%|52.90%|39.97%|
|Third skill C|51.76%|38.87%|42.97%|34.51%|48.83%|
|Equal-weight joint score|45.39%|46.88%|47.67%|43.70%|44.40%|

Compared with U62, retention fell 12.40 percentage points [−14.42, −10.19], paired dz −2.77. Third-skill accuracy increased 5.86 points [0.65, 10.87], dz 0.54. Both missed the registered ten-point gains. U7's mixed macro was 43.14% versus 47.88% for U55 and 45.76% for U61. Against U62 it improved recall, temporal recognition, navigation and allocation numerically, but lost 18.43 points on delayed reward and 29.39 points on alternation. All outcomes are in the baseline tables (private record).

## Scientific verdict

1. **Simultaneous representation remains unresolved.** The tested individual fits succeeded operationally. One native bounded joint fit across the skills missed the held and closed-loop thresholds on A and C. No optimizer run certified all inequalities. This is not proof that a permissible solution cannot exist.
2. **What blocked learning?** The original routed motor weight changes that improved C also reduced A's margin. The U7 pooled score additionally suppressed useful routed currents. Frozen readout substitution recovered 6.64 points of old behavior without synaptic training, at a cost of 7.03 points on C.
3. **Which constraints are established?** Identical prefixes with incompatible targets have a 50% balanced-pair ceiling. After meaningful evidence the limitations include motor competition and shared feature use. No hard neuron-count or connectivity bound was demonstrated, so scaling was not justified.
4. **Did the redesign solve the tradeoff?** No. Higher C performance came with substantially worse acquisition and retention of the old pair. Contact and memory capacity stayed fixed.
5. **Did rewiring help?** No supported independent benefit. Static connectivity scored 46.44% jointly versus 44.40% with rewiring.
6. **Did previous experience help?** Yes, narrowly. U7 achieved 39.10% versus 28.61% online from scratch under altered durations and schedules (Holm p=.00519). The preexisting advantage shrank during training. No faster learning of genuinely new rules was established.

![Independent and transferred performance](U7_TRANSFER.svg)

## Evidence and limits

The fresh experiment used an Apple M2 with at most three active workers. It took 321.07 seconds elapsed, 840.25 user and 6.92 system CPU seconds. Peak reported process RSS was 208551936 bytes, not aggregate RAM. Each learning arm received 101184 training decisions per seed across independent branches. U7 averaged 40661 nonzero feedback opportunities and 56.46 million direct scalar motor changes. Frozen-only controls saw matched worlds. Measured wall time differs across implementations. There is no energy-efficiency claim.

Intervals are pointwise paired bootstrap intervals. Registered decisions also use one-sided sign tests corrected together by Holm. Diagnostic fits, additional frozen interventions and descriptive rankings are separate from the gate. No held-out tuning or external replication.

Feasibility (private record) · Methods (private record) · Interference (private record) · Retention and transfer (private record) · Failure analysis (private record) · Protocol (private record) · Second lock (private record) · Effects (private record) · Intervals (private record) · Verification (private record) · Reproduction (private record) · Source (private record) · Raw evidence (private record)
