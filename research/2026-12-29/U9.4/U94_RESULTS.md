# SYNELRA U9.4 · A causal timing repair with limited generalization

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**The timing diagnosis passed. Autonomous continual learning failed.** U9.4 restored C after A and maintained isolated B. Five of six orders still missed the joint accuracy target. Delayed credit, subsequent choices at unfamiliar delays, and mixed performance fell short of stronger controls. Stop after the 16 diagnostic seeds. Preserve grouped U9.1 as the acquisition reference and Event as the mixed reference. The 100 primary and 20 replication seeds remain unused.

Protocol (private record) · Methods and equations (private record) · Historical causal audit (private record) · [All tables](U94_TABLES.md) · Failure analysis (private record) · Reproduction (private record)

## Four questions

1. **Did incorrect timing cause the C failure? Yes.** On the historical U9.3 seeds the current event existed at all 19,200 scored C deliveries after A. The controller selected it zero times. From the same pre-C states, correcting only the credit age on causal deliveries raised C from 28.65% to 92.90%, a paired gain of 64.26 percentage points (95% interval 58.79–69.27). A changed by +0.07 points. Imposing age two on successful C after B dropped C from 93.16% to 24.22%. This identifies the effect of the age decision including the missed writes it creates. The examiner never entered autonomous testing.
2. **Can the agent repair attribution autonomously? In the original reversal, yes.** On fresh seeds, C after A received correct credit on 92.39% of outcomes versus 0% for grouped U9.1. Frozen performance improved from 26.95% to 93.49% (92.32–94.73), a paired gain of 66.54 points (62.70–70.77, Holm p = .00102). C after B reached 93.62% (92.38–94.86). Isolated B reached 90.56% (89.00–91.99), −0.07 points versus grouped (−0.33 to +0.20), clearing the three-point noninferiority requirement. The adaptive rule still struggled with three-step delays.
3. **Can it retain all three in every order? No.** Only CBA cleared the three mean thresholds. Even though average prior-skill loss was 4.64 points, B lost 11.39 points immediately after A in BA. Five orders fell below 85% on at least one skill. No controller cleared all six orders.
4. **Does it beat simpler controls? No consistent advantage.** On the two unfamiliar stable delays, adaptive beat matched random on credit by 36.90 points and frozen choices by 20.96 points (both corrected p = .00102). Simple decay scored 99.42% credit and 94.09% frozen versus adaptive 67.82% and 89.93%. Immediate-only already achieved 93.75% C after A. The adaptive rule failed the superiority test.

## Frozen performance at the third block

A is a delayed opening decision, B the opening choice in an alternating sequence and C the terminal decision about a temporal relation. All trials count. Joint hits count individual seeds with all three scores at least 85%. The same seeds are paired across orders.

| Order | A | B | C | Joint hits |
|---|---:|---:|---:|---:|
| ABC | 82.81% | 89.39% | 93.49% | 8/16 |
| ACB | 81.51% | 90.30% | 91.47% | 6/16 |
| BAC | 82.75% | 82.10% | 93.62% | 10/16 |
| BCA | 88.02% | 80.53% | 91.80% | 9/16 |
| CAB | 77.99% | 90.23% | 91.15% | 7/16 |
| CBA | 89.65% | 86.98% | 91.80% | 12/16 |

Per-seed matrix (private record) · Intervals (private record) · Credit by stage (private record) · Learning blocks (private record)

![Acquisition and frozen retention across all six orders](U94_CURVES.svg)

## Locked decision

**36/67 passed.** The decision ledger (private record) includes every paired effect, standardized distance from margin, sign count, pointwise 95% seed-bootstrap interval, raw p, Holm p and disposition. Tests were directional. A failed superiority test does not establish equivalence or significant harm. No adverse-direction test was substituted.

| Requirement | Passed | Interpretation |
|---|---:|---|
| C after A and after B, isolated B noninferiority | 3/3 | Both transitions reached target |
| Final order × skill | 9/18 | 12 means reached 85%, nine passed both statistical rules |
| Intermediate and final retention | 8/18 | 11 mean losses were within five points |
| Unseen timing credit | 6/10 | Failed against U9.1, U9.3, salience and decay |
| Unseen timing behavior | 9/14 | Failed against U9.1, U9.3, Event, ordinary traces and decay |
| Mixed macro | 0/3 | No corrected improvement over any historical reference |
| Disable the change on AC | 1/1 | Reverting to grouped U9.1 removed the gain |

## Generalization, ambiguity and cost

* The mixed six-task macro was 43.66% (42.81–44.51) versus 46.22% for Event, a difference of −2.57 points (−3.87 to −1.30, adjusted p = 1 for superiority). Grouped reached 43.77%. The macro includes navigation return divided by 24. U9.4 navigation return was −0.43.
* Related experience yielded −761.47 versus −738.53 from scratch across 384 encounters. The paired difference was −22.94 (−43.13 to −4.70). Unrelated experience yielded −743.28. No positive transfer was demonstrated.
* In the 0→2→0→2 delay stream, all 48 transitions eventually showed the correct majority. Mean time to the first such window was 162.5 encounters (152.08–172.92), with 8.61% late-window preference changes (6.68–10.64). The separate frozen context switch test scored 51.11% (49.54–52.54). Live first-choice success rose from 4.58% to 78.33% over six encounters. This is slow recovery, with no autonomous switch alarm.
* Under independently randomized delays, credit was 24.51% and correct action performance 42.67%. Equal-amplitude distractors gave 82.09% credit and 70.47% behavior. In the ambiguous experiment 9,563 of 19,200 encounters yielded identical evidence under incompatible direct causes. The balanced single-guess credit ceiling on those encounters was 50%. Averaging the two possible causes for the actual selections gave 44.81% because some selections chose neither possible source or missed a slot. The realized hidden draws yielded 4,246 correct attributions on these 9,563 encounters. The other encounters scored 46.23% on average. See timing streams (private record) and uncertainty (private record).
* The locked run used 52,676,145 decision opportunities across all seeds, controllers and training branches. The four-worker run took 515.39 seconds elapsed, 1,828.88 user and 18.98 system CPU seconds, with reported peak process RSS of 98.80 MiB. This excludes historical diagnosis, separate verification and the clean rebuild. Concurrent work shared the Mac. CPU seconds per arm-seed averaged 8.03 for adaptive versus 6.68 grouped. The state allocation did not grow.
* The independent scorer checked 7,680 state hashes, 19,920 frozen replay streams containing 17,474,475 decisions and 2,146,239 training decisions with private environment fields removed. A second calculation matched all 240 arm-seed combinations and 67 gate decisions. The clean build matched all 3,015 regenerated arrays and untimed seed metrics for 431100. All 973 historical manifest entries still passed.

Run log (private record) · Replay checks (private record) · Clean build (private record) · Source (private record) · Raw evidence (private record) · SHA-256 manifest (private record)
