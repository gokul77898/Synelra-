# SYNELRA U9.7 · Autonomous memory retrieval and protection

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**The historical causal test failed.** The fixed network sometimes retained all three skills, but no common combination of routing and motor restoration preserved them across every order and improved mixed learning. The original stop instruction applies. We did not build a new controller or use fresh evaluation seeds.

Protocol (private evidence) · [Tables](U97_TABLES.md) · Causal analysis (private evidence) · Failure analysis (private evidence) · Equations (private evidence) · Reproduction (private evidence)

## What the combined intervention established

The strongest ordered result needed an examiner to supply the feedback timing, the source of each scored outcome and the identity of the earlier skill checkpoint. The examiner copied B's previous routing evidence and A's earlier motor bank 0 only when that source preceded the current block. Each assessment scored all skills from the same edited network.

| Feedback during training | Orders clearing 85% on A, B and C | Worst skill mean | Largest earlier loss | Largest new-skill drop | Seeds meeting all ordered thresholds |
|---|---:|---:|---:|---:|---:|
| Native, no edits | 0/6 | 64.52% | 24.28 pp | 0.00 pp | 0/16 |
| Native, skill-specific edits | 2/6 | 70.18% | 18.68 pp | 3.71 pp | 0/16 |
| Correct timing, skill-specific edits | 5/6 | 75.65% | 18.55 pp | 3.91 pp | 1/16 |
| Correct timing and source, skill-specific edits | 6/6 | 89.26% | 4.75 pp | 3.91 pp | 2/16 |

In the last row, 14/16 seeds individually reached all final accuracy thresholds. Four met the earlier-loss limit and nine met the new-skill limit. Only two satisfied all three. The worst earlier loss was A in ACB at 4.75 points [4.23, 5.27]. Its interval crosses the five-point target. In BCA and CBA the skill-specific examiner only supplied earlier routing evidence. In CAB the prescribed bank substitution did not change any weight. These results cannot establish that both edits were necessary.

![Weakest skill in each of six orders](U97_ORDERS.svg)

**No fixed donor policy passed.** The primary first-checkpoint joint intervention with timing and source correction passed two orders. In BCA, restoring only B’s earlier routing scalar recovered B from 72.53% to 91.67% with A still at 90.30%. Also restoring the earlier motor bank left B at 91.86% but cut A to 58.66%. In native ABC, restoring that bank helped A instead, raising 64.52% to 85.94%. The same operation has different consequences depending on what was learned subsequently.

## Mixed behavior decides the gate

Event led the five matched historical references with 45.59 on the original six-task macro. Ordinary eligibility scored 45.27, U9.4 43.54, grouped U9.1 43.00 and decay 42.82. The independently replayed U9.5 noGate ablation scored 42.24, with weakest ordered accuracy 84.31%. The native U9.5 macro was 34.88. The macro includes scaled navigation return and is not an accuracy percentage.

| Mixed diagnostic | Macro × 100 | Difference from Event [95% paired interval] | Holm p |
|---|---:|---:|---:|
| Native, joint first donor | 33.79 | −11.80 [−13.14, −10.37] | .00916 |
| Correct timing, joint first donor | 37.82 | −7.77 [−9.21, −6.16] | .130 |
| Correct timing and source, joint first donor | 45.21 | −0.38 [−1.47, 0.78] | 1 |
| Highest observed fixed joint result | 45.60 | +0.014 [−1.13, 1.20] | 1 |
| Additional last-encounter examiner | 45.45 | −0.14 [−1.25, 1.10] | 1 |

The highest observed row used both second-third donors with bank 0 and examiner-corrected feedback. It is selected descriptively from the grid. No mixed result beat all five references after correction. No fixed joint combination passed the ordered criteria either. The locked decision (private evidence) was stop across 20 joint policies in each of three feedback conditions. The mixed stream has no ordered acquisition checkpoints. The last-encounter result is an exploratory sensitivity test, excluded from advancement.

## Scientific verdict

The stored network can express A, B and C together under some examiner substitutions. The experiment does not show how it could autonomously choose those previous values. We found that prior sensory contrast changes which bank wins the next decision. Selecting that first bank correctly did not sustain successful behavior. Earlier motor changes could help one skill while harming another. No single bank was consistently safe to revert. See the step-by-step evidence (private evidence).

## Execution and verification

All work ran locally on Apple M2 with the 16 complete historical seeds 441100–441115. The main experiment executed 5,598,720 training and 24,933,696 frozen decisions in 169.15 seconds wall time. Reported process peak RSS was 208.64 MiB. Verification reconstructed 15,312 intervention records from 864 saved training checkpoints and rescored 3,029,568 frozen encounters. The clean build reproduced 30,735 arrays byte for byte. Independent statistical checks reproduced two families of 300 corrected comparisons. The historical manifest checks matched before and after.

Run cost (private evidence) · [Verification](U97_VERIFICATION.md) · Gate ledger (private evidence) · Per-seed reliability (private evidence) · Raw states (private evidence) · Source archive (private evidence) · Checksums (private evidence)
