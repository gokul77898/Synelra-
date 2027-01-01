# SYNELRA — Brain-inspired continual learning research

> **Research prototype · Updated January 1, 2027 · Completed diagnostic cycles through U11.6; U12 historical development stopped**

Synelra (previously SYNTRUM in the experiment reports) explores whether a small spiking neural network can learn from experience through local, reward-modulated plasticity, preserve prior skills, and adapt to unfamiliar situations. The long-term goal is a sample-efficient, low-cost continuously learning system that discovers useful cause-and-effect relationships without being taught every task.

This is not a production model, a claim of human-like intelligence, or evidence of broad superiority over Transformers. It still learns through experience; avoiding backpropagation is not avoiding training. Local reinforcement learning is an established research direction.

## Latest research status · U11.6 and U12 historical development

**Positive transfer on related simulated tasks is supported. Reliable continual learning remains unsolved.** U11.2 and the three-miss controller remain references; U11.6 is a targeted retrieval repair, not a complete solution.

| Milestone | Measured result |
|---|---|
| U11.2 | Related D required 956 vs 2,325 fresh actions; 92/96 all-four endpoint histories; only 1/16 strict all orders. |
| U11.3–U11.5 | Transfer survived, but more elaborate retrieval/credit rules failed reliability; simple three-miss switching outperformed the proposed rules. |
| U11.6 | Final A/B/C/D 90.46/89.33/89.25/89.94%; 77/96 all-four endpoint histories, 62/96 strict, only 4/16 seeds passed all six primary orders. |
| First-time D transfer | 919 actions after ABC, versus 2,250 fresh and 1,969 unrelated. Related experience reduced required interactions by 59.2%, not measured cost. |
| Tiny Transformer comparison | Same 16 historical simulator seeds, six ABC→D orders, closely matched active parameter counts but not equal full memory/compute. 0/96 Transformer vs 77/96 SYNELRA all-four endpoint histories. D after related prior never reached sustained 85% in 3,600 actions on Transformer; SYNELRA 16/16 reached in the ABC→D transfer arm. Exploratory, not independent replication or general superiority. |
| U12 | Historical development screen 51/52 checks passed; stopped because D in ACBD reached 84.375% vs 85% floor. Fresh evaluation not opened. |

**Next research question:** Preserve existing skills even under conflicting learning and order changes, without impairing acquisition or transfer. Then compare against stronger baselines on independent tasks; measure full resource use before FPGA work.

[January 1 results, statistical tables and measured figures](research/2027-01-01/README.md) · [Transformer comparison](research/2027-01-01/TRANSFORMER_COMPARISON.md) · [U9.6–U11.3 research record](research/2026-12-31/README.md) · [Research dashboard](https://syntrum-research-board.slatestrawberry129.chatgpt.site)

## Central research questions

- Can one persistent network acquire multiple skills without backpropagation?
- Can useful circuits be retained and retrieved after new learning?
- Can previous experience make a related new skill cheaper to acquire?
- Can the network credit the action that actually caused a delayed reward, even with competing experiences?
- Does selective structural rewiring provide a measurable benefit versus an equal-capacity fixed network?

## Reported results at a glance

| Stage | Reported outcome | What remains unproved |
|---|---|---|
| Early spiking prototype | Local synaptic plasticity, firing dynamics, connection formation and pruning | Benefit of structural rewiring |
| Learning from mistakes | Repeated unsuccessful actions fell from 25.11% to 12.10% in a navigation comparison | Generalization beyond that environment |
| Rule changes | Improved behavior after reversals; repeated mistakes after second reversal 25.00% → 6.82% | Broad retention |
| Frozen recall | 99/100 runs had positive return on two previously learned navigation rules | Three or more rules and unrelated skills |
| Unified U1–U2 | One persistent network learned six tasks; shared-synapse conflict in 204/288 selected U2 interventions | Reliable lifelong retention and positive transfer |
| U3 | Context modulation reduced destructive motor interference by 45.2% vs U2 | All six skills retained; no independent rewiring benefit |
| U4 | Internal context decoding reached 62.8% at decision three vs 16.7% chance | Interference increased 38.5% vs U3; uninterrupted changes degraded delayed reward |
| U5.1 | Frozen-state intervention identified a memory retrieval failure | All overall research targets missed |
| U5.2 | 100 final + 20 replication seeds; clean delayed-credit attribution 100%, competing cues 0% | Causal credit under distraction, stable mixed-task performance and transfer |
| U5.3 | Controlled causal event identification 94.54% (94.87% replication) | Rewarding action only 53.61%; mixed skills deteriorated |
| U5.4 | Matched full-budget rewarding-action selection 69.07% → 92.93% | Delayed reward 39.26% → 27.82% |
| U5.5 | Mixed delayed-event attribution 0.85% → 63.30% (64.53% replication) | Mixed delayed-reward accuracy 33.26%; behavioral gain failed corrected replication |

These are **reported experimental measurements** from the project's research records, not independent replications by the author of this documentation. The individual benchmarks, unified-task experiments and later matched comparisons have different protocols; their percentages are not interchangeable.

## Earlier diagnostic: U5.2

The network sometimes retains useful knowledge but its regulation mechanism prevents retrieval. In the matched frozen-weight study, disabling regulation raised temporal accuracy from 28.80% to 81.47%. Removing just one erroneous suppression event raised it to 70.68%. These interventions support a specific retrieval diagnosis, not a universal cure for forgetting.

Correct delayed-credit recording was restored for tested clean delays from 1 to 256 steps. With an equally salient competing cue, correct attribution was 0%. This indicates a remaining dependence on recency and salience rather than demonstrated causal discrimination. The overall research objective remains unmet.

## Historical verdict: U5.5 (December 26)

That historical local cycle used 100 primary and 20 separate replication seeds. It improved **timing of event attribution**, but the learned timing rule did not beat a simpler heuristic and a shuffled-feedback control was competitive. On the six-task stream the behavioral gain was not statistically reliable on replication, navigation regressed, and one-event motor updates rarely changed the next choice. In isolation the delayed-reward task reached 97.41% (98.07% replication); the mixed context remains the bottleneck.

**Next diagnostic at that time:** determine whether the first motor decision has sufficient observable information to distinguish incompatible rules, and separately measure the effects of event storage, selection and motor modification. No network expansion is justified by U5.5.

[U5.3–U5.5 detailed release](research/2026-12-26/README.md) · [Actual U5.5 equations](research/2026-12-26/U55_METHODS.md) · [U5.5 results](research/2026-12-26/U55_RESULTS.md)

## Research roadmap

1. Solve causal credit assignment under competing cues without exposing ground-truth causal labels.
2. Preserve useful temporal traces and distinguish delays from genuine context changes.
3. Demonstrate reliable retention across all six skills without task labels or external reset instructions.
4. Demonstrate positive transfer on held-out tasks under equal experience budgets.
5. Isolate the contribution of structural rewiring and compare against strong local-learning and conventional baselines.
6. Measure wall-clock compute, memory, training interactions and energy where directly measurable.
7. Publish reproducible results, including failures, alongside exact methods and evidence.

## Release scope

The existing repository contains previously published historical source snapshots. The December 29, December 31 and January 1 updates add research reports, statistical tables and figures only; no new source code, implementation diffs, raw checkpoints or logs are released. Full original source archives, raw checkpoints, run logs and private evidence are not publicly included. The source has not been independently built or replayed as part of this publication. Do not infer a trained model, independent replication, broad general intelligence, guaranteed retention or a cost advantage from this README.

The project has not yet established a field-level novel method or superiority over state-of-the-art conventional architectures. The [original standalone U5 report](historical/SYNTRUM-U5/U5_RESULTS.md), U5.1 and U5.2 are preserved separately. U5.3–U5.5 have been completed locally; their public documentation is released separately, while their complete source archives and raw data remain private. U5.5 source ZIP and final checksum manifest were not present in the inspected local directory during publication.

## Research documentation

- [Research history](research/HISTORY.md)
- [Unified learning results](research/UNIFIED_RESULTS.md)
- [U5.2 retrieval and credit-assignment evidence](research/U52_RESULTS.md)
- [U5.3 original proposed protocol (historical)](research/U53_PROTOCOL.md)
- [U5.3–U5.5 completed results, methods, registered protocols and figures](research/2026-12-26/README.md)
- [U5.6–U9.5 research results, statistical tables and figures](research/2026-12-29/README.md)
- [U9.6–U11.3 research results, tables and figures](research/2026-12-31/README.md)
- [U11.4–U11.6, Transformer comparison and U12 development status](research/2027-01-01/README.md)
- [Evidence and reproducibility](research/REPRODUCIBILITY.md)
- [Related research](research/REFERENCES.md)

## Collaboration

Experimental contributions that emphasize testable mechanisms, reproducibility, negative results and fair comparisons are welcome. Start with the research questions and propose a bounded shared experiment. The project does not currently assert an open-source software license; public visibility does not constitute an open-source license.

## Historical source snapshots

[Reviewed historical source and original research reports](historical/README.md), including the standalone U5 report and U5.2 source. Raw checkpoints and original archives are private.
