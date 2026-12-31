# SYNELRA U10 · Can the network obtain evidence before it learns the wrong thing?

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**Stage 2 failed.** On the same four legal actions, an informed examiner could separate the two candidate environments after an ambiguous opening. The network did not learn to reproduce this reliably unaided. Even with timing and action assistance throughout training, B fell from 90.23% to **73.44%** after B → C → A. The 16.80-point loss exceeded the five-point limit. We stopped before implementing another autonomous controller.

Protocol (private evidence) · Information audit (private evidence) · Causal and failure analysis (private evidence) · Methods and equations (private evidence) · [Full tables](U10_TABLES.md) · [Verification](U10_VERIFICATION.md) · Reproduction (private evidence)

## What was learned

All 960 historical A/B pairs reproduced, including the 620 identical zero experiences. Before an opening choice the same sensory cue and neural state can require opposite actions. Even a learner that knows both maps has a **50% balanced opening ceiling** in those pairs. No earlier action exists within that opening. Additional evidence can still inform a later correction or a future choice.

In the 620 zero pairs the original matched commands separated 151 before decision 2 (numbering starts at 0). A single different legal command at decision 1 separated the remaining 469. It required examiner knowledge of both reward maps. In the longer held timing condition the corresponding counts were 166 of 595 and another 429. Across the 595, the separating command changed the seven routing coordinates in every pair by decision 2, yet the selected bank and sampled choice were identical across both worlds in every pair at that decision. Detectable input can fail to influence behavior immediately.

## Main experiment

All nine conditions used the same 16 historical seeds, all six learning orders, the same initial network and 16,800 decisions per three-block sequence. A tests the opening action under delayed feedback. B has alternating immediate feedback and scores the opening. C tests a final action relating two cues. Each previously acquired skill was assessed after each block. Frozen scores below include every held trial and **no action or timing assistance during testing**. Scores reflect both trained weights and evolving transient state.

| Training condition | Earlier skills | Incoming skills | Worst final skill | Max forgetting | Total training reward |
|---|---:|---:|---:|---:|---:|
| Original U9.5 | 79.45% | 88.42% | 64.52% | 24.28 pp | 10,238.68 |
| Increased recency | 58.98% | 88.05% | 32.88% | 54.23 pp | 10,072.90 |
| Fixed age cutoff | 76.92% | 85.21% | 56.12% | 23.31 pp | 9,888.22 |
| One-step delay | 79.91% | 88.17% | 67.25% | 21.68 pp | 10,226.27 |
| Matched random actions | 80.45% | 87.28% | 71.81% | 17.84 pp | 9,404.67 |
| Examiner action | 83.00% | 88.28% | **80.99%** | **9.31 pp** | 10,438.51 |
| Examiner timing | 83.03% | **92.59%** | 67.06% | 22.98 pp | 10,466.96 |
| Both examiner interventions | **87.44%** | 92.52% | 73.44% | 16.80 pp | **10,718.71** |
| Random actions with examiner timing | 82.35% | 91.44% | 63.41% | 23.44 pp | 9,658.54 |

The joint arm reached the final accuracy threshold for ABC, ACB and CAB. It missed B in BAC (77.47%), BCA (73.44%) and CBA (79.88%). Only 3/16 networks in this arm met the individual numerical conditions across all orders, seeds 441106, 441109 and 441111. Timing alone had one, 441106. All other conditions had zero. Per-seed results (private evidence) · Every prefix (private evidence)

![Frozen learning and retention](U10_PERFORMANCE.svg)

## Strength of evidence

The joint arm improved earlier accuracy by **7.99 points** over native (95% paired interval 5.43 to 10.55, Holm p = .0306) and incoming accuracy by **4.10** [3.18, 5.06], p = .00293. Against random actions with the same timing privilege, the gains were 5.10 [2.16, 8.54], p = .0306 and 1.07 [0.83, 1.31], p = .00293. Against timing alone, the additional earlier gain was 4.42 [1.36, 7.97], p = 1, and the incoming difference was −0.07 [−0.26, 0.11], p = 1. The examiner action alone did not show a corrected retention advantage over ordinary learning or random exploration. Pointwise bootstrap intervals estimate mean effects. The 96 Holm-adjusted sign tests measure consistency of direction. All comparisons (private evidence)

The diagnostic action directly earned rewards in B. Joint training earned 480.03 more points per order than native [446.39, 514.21]. Excluding all second-command positions in both arms left +334.32 [302.53, 367.38], adjusted p = .00293. This includes changes to later behavior caused by the forced actions and their rewards. Without assistance, the joint arm's final frozen reward summed over the three tests averaged 1,164.73 versus 1,172.35 native. Improved opening accuracy does not guarantee better cumulative reward.

## Did the knowledge survive?

In a separate post-decision test we returned to identical frozen BCA states. Repeated examiner actions at the second step raised B opening accuracy from 73.44% to 87.57%. Repeated random commands reached 83.20%. A single examiner action reached 76.37%. None of these commands directly selected a scored opening. Older B behavior was partly accessible without retraining, but repeated privileged help was still needed for the best measured recovery. This supplemental test cannot reopen the gate.

![B retrieval with all weights frozen](U10_RETRIEVAL.svg)

**Conclusion.** The environment withholds some evidence until after consequential choices. The existing network also fails to use some available evidence reliably. The evidence does not establish an unavoidable conflict for every possible learning rule. We preserved U9.9 and all previous controllers. No Stage 3 implementation, fresh 16-seed test, mixed-task or transfer evaluation, 100-seed primary run or 20-seed replication was launched.
