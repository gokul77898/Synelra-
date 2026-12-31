# SYNELRA U9.8 · Autonomous memory selection

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**Stop after the causal experiment.** The network sometimes failed to recover a stored skill, but it also changed what a previously successful pathway did. Preventing the suspected evidence decay made retention worse in all 16 historical seeds. No native-feedback condition met both ordered thresholds.

Protocol (private evidence) · Methods (private evidence) · Decision trace (private evidence) · Information limits (private evidence) · Causal analysis (private evidence) · [Tables](U98_TABLES.md) · Failures (private evidence) · Audit (private evidence) · Reproduction (private evidence)

## Reproduction before interventions

The archived U9.7 simulator reproduced all four referenced rows. Orders count those with all three final means at least 85%. The individual U9.7 count also requires no more than five points of earlier loss and new-skill damage.

| Historical test | Worst final mean | Orders | Individual passes |
|---|---:|---:|---:|
| Native U9.5 | 64.52% | 0/6 | 0/16 |
| Restore first acquisition evidence | 79.69% | 5/6 | 6/16 |
| Restore that evidence and motor bank 0 | 58.66% | 2/6 | 4/16 |
| Restore by skill identity | 89.26% | 6/6 | 2/16 |

The last three rows used examiner-corrected timing and source. Individual networks may pass even when other networks drag down an order mean. In the corrected BCA example B first scored 91.93%, fell to 72.53% and reached 91.67% with its earlier evidence. Reproduction log (private evidence) · Individual assessments (private evidence)

## What the network actually did

The fourth decision in B → C was where one internal coordinate crossed .5. The controller compares seven coordinates. In the corrected condition only two of sixteen networks first switched banks at that decision. Some returned to the right pathway later, when successful actions supplied evidence. On balanced pairs with identical A/B opening histories, opposite correct actions impose a 50% first-action ceiling. Later errors persisted even with distinguishable histories.

In the original native benchmark the intact network matched its acquisition bank on 96.45% of scored choices after the first encounter, yet made the rewarding choice on just 80.13%. On A after ABC, an examiner replaying the entire acquisition route improved 64.52% to 66.41%. Restoring the original motor weights as well recovered 88.48%. On B after BCA, route replay alone recovered most of the gap, from 80.66% to 89.71%. These are different causal failures.

## Native feedback across all six orders

Accuracy averages the 18 earlier-skill positions, including intermediate and final frozen returns. Online includes new learning during the 96 encounters. Continued applies the intervention in blocks two and three before a frozen return. The last two columns use frozen returns to archived states. The historical route comes from the specific skill's acquisition probe and requires examiner information.

| Intervention | Frozen [95% CI] | Online | Continued | Worst final | Largest loss |
|---|---:|---:|---:|---:|---:|
| Intact | 79.45 [76.04, 82.71] | 75.08 | 79.45 | 64.52 | 24.28 |
| Hold evidence | 18.15 [17.43, 18.97] | 27.87 | 19.16 | 2.67 | 86.13 |
| Block x decay | 60.68 [59.25, 62.14] | 57.25 | 35.68 | 2.67 | 86.13 |
| Random omission | 79.22 [75.87, 82.43] | 73.87 | 79.96 | 64.65 | 24.15 |
| Faster decay | 76.82 [71.63, 81.54] | 73.89 | 68.47 | 62.37 | 28.32 |
| Random bank | 43.60 [42.21, 44.96] | 44.04 | 19.44 | 31.77 | 57.03 |
| Examiner route | 82.83 [80.13, 85.43] | 77.68 | 82.83 | 66.41 | 22.40 |
| Examiner route and weights | 88.47 [87.30, 89.54] | — | — | 84.38 | 0.39 |

All accuracy columns are percentages. Loss is in percentage points. The last row uses separate restored copies by skill. Its low loss does not demonstrate three intact memories in the same network.

![Paired historical outcomes](U98_OUTCOMES.svg)

Relative to intact, blocking x decay cost 18.77 points [16.52, 20.80] frozen and 43.77 [40.57, 46.90] after continued training. Both effects and both comparisons with matched random omission had Holm p = .00256. Historical route replay with real feedback improved the average by 3.38 points [2.38, 4.95]. Replacing the acquired weights on those same routes added 5.64 [3.85, 7.45]. Both had Holm p = .00256. Neither met the joint thresholds under native feedback. The [complete tables](U98_TABLES.md) include all 84 corrected comparisons, 66 summaries and each native final cell. The prefix matrix (private evidence) and seed ledger (private evidence) retain all conditions.

## What counts as evidence

The primary intervention run simulated 47,112,192 decisions across 38,880 paired experimental rows using 16 previously studied seeds. The run took 248.11 seconds elapsed, 980.29 summed worker CPU seconds and 292,143,104 bytes maximum observed single-worker RSS. Four workers ran concurrently. This memory figure excludes the parent and cannot be read as total machine use. Timing (private evidence) · Scoring audit (private evidence) · [Verification](U98_VERIFICATION.md)

The protocol required stopping before designing a new autonomous rule. The fresh diagnostic, mixed-task, transfer, primary and replication gates were never entered. The findings establish a failure of this proposed explanation and intervention on the historical cohort. They do not prove autonomous continual learning impossible.
