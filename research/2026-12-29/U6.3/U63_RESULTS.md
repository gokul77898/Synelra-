# SYNELRA U6.3 · Motor protection failed the diagnostic

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Keep U6.1 as the primary reference and U5.5 as the historical mixed-task reference.** Two of seventeen registered requirements passed, both concerning switching. Evaluation stopped at 16 fresh independent seeds. No primary or replication outcomes were generated.

![Performance](U63_PERFORMANCE.svg)

|Fresh paired metric|U6.1|U6.2|U6.3|
|---|---:|---:|---:|
|Controlled rewarding choice|68.23%|72.79%|65.89%|
|Pair before C|63.90%|67.35%|64.03%|
|Pair retained after C|53.58%|53.94%|53.61%|
|Third skill C|40.82%|45.77%|38.09%|
|Forgetting, points|10.32|13.41|10.42|
|Persistent six-task macro|47.15%|48.63%|45.21%|
|Decisions after evidence|7.24|3.13|3.15|
|Stable false departures|0.08%|0.44%|0.70%|

The old-pair difference versus U62 was −0.33 percentage points [−4.07, +2.77], paired dz −0.046. The third-skill difference was −7.68 [−11.98, −3.78], dz −0.895. Neither of the +10-point thresholds was exceeded by even one seed. Persistent macro fell 3.42 points [−4.61, −2.16] versus U62. U55 scored 49.52%. All six mixed family means were lower than U62. The windowed EWC approximation reached 50.08% mixed but retained only 50.81% of old-pair decisions. These descriptive comparisons are not a winner selection procedure.

Early post-change payoff fell from 7.41 to 6.85 per 17 decisions. Speed passed one-decision noninferiority (adjusted p=.00415), and stable false departures passed the 5% bound (adjusted p=.000259). The other fifteen gates failed. Intervals are pointwise 95% bootstrap intervals over paired seeds. The registered sign tests assess improvement or noninferiority in one direction, so failed superiority is not a multiplicity-corrected test of harm.

## Decision

Protection reduced plasticity at the expense of acquiring the new association. The architecture retained partial access to old mappings. It did not reliably combine acquisition and preservation under the permitted observations. Restoring earlier weights improved old choices while damaging the new skill. Faster detection alone did not remove that conflict. Do not promote the new rule or infer that more neurons are necessary.

![Conflict](U63_CONFLICT.svg)

## Cost and evidence

Apple M2, native ARM64, three workers maximum. The 304 fresh seed-arm runs took 277.73 seconds elapsed, 732.26 user plus 5.30 system CPU seconds. Peak reported process RSS was 187269120 bytes, about 179 MiB per peak process, not aggregate RAM. Average measured CPU per arm per seed was 2.560 seconds U63, 1.719 U62 and 1.698 U61. The allowance, active contact budget and interaction counts matched. Actual runtime differed. U63 used 125440 extra persistent bytes for statistics. No energy measurement.

Protocol (private record) · Methods (private record) · Historical interventions (private record) · Retention (private record) · Transfer (private record) · All comparisons (private record) · Failure analysis (private record) · Verification (private record) · Reproduction (private record) · Code (private record) · Raw data (private record) · Intervals (private record) · Gate effects (private record) · Implementation diff (private record)
