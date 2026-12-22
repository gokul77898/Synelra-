# SYNELRA — Brain-inspired continual learning research

> **Research prototype · December 2026 · Historical source and documentation release**

Synelra (previously SYNTRUM in the experiment reports) explores whether a small spiking neural network can learn from experience through local, reward-modulated plasticity, preserve prior skills, and adapt to unfamiliar situations. The long-term goal is a sample-efficient, low-cost continuously learning system that discovers useful cause-and-effect relationships without being taught every task.

This is not a production model, a claim of human-like intelligence, or evidence of superiority over Transformers. It still learns through experience; avoiding backpropagation is not avoiding training. Local reinforcement learning is an established research direction.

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

These are **reported experimental measurements** from the project's research records, not independent replications by the author of this documentation. The individual benchmarks, unified-task experiments and later matched comparisons have different protocols; their percentages are not interchangeable.

## Current verdict: U5.2

The network sometimes retains useful knowledge but its regulation mechanism prevents retrieval. In the matched frozen-weight study, disabling regulation raised temporal accuracy from 28.80% to 81.47%. Removing just one erroneous suppression event raised it to 70.68%. These interventions support a specific retrieval diagnosis, not a universal cure for forgetting.

Correct delayed-credit recording was restored for tested clean delays from 1 to 256 steps. With an equally salient competing cue, correct attribution was 0%. This indicates a remaining dependence on recency and salience rather than demonstrated causal discrimination. The overall research objective remains unmet.

## Research roadmap

1. Solve causal credit assignment under competing cues without exposing ground-truth causal labels.
2. Preserve useful temporal traces and distinguish delays from genuine context changes.
3. Demonstrate reliable retention across all six skills without task labels or external reset instructions.
4. Demonstrate positive transfer on held-out tasks under equal experience budgets.
5. Isolate the contribution of structural rewiring and compare against strong local-learning and conventional baselines.
6. Measure wall-clock compute, memory, training interactions and energy where directly measurable.
7. Publish reproducible results, including failures, alongside exact methods and evidence.

## Release scope

This repository contains curated historical source snapshots and original research reports, alongside the summary documentation. Full original source archives, raw checkpoints, run logs and private evidence are not publicly included. The source has not been independently built or replayed as part of this publication. Do not infer a trained model, independent replication, broad general intelligence, guaranteed retention or a cost advantage from this README.

The project has not yet established a field-level novel method or superiority over state-of-the-art conventional architectures. The [original standalone U5 report](historical/SYNTRUM-U5/U5_RESULTS.md), U5.1 and U5.2 are preserved separately. U5.3 is a proposed next experiment, not a completed result.

## Research documentation

- [Research history](research/HISTORY.md)
- [Unified learning results](research/UNIFIED_RESULTS.md)
- [U5.2 retrieval and credit-assignment evidence](research/U52_RESULTS.md)
- [U5.3 proposed protocol](research/U53_PROTOCOL.md)
- [Evidence and reproducibility](research/REPRODUCIBILITY.md)
- [Related research](research/REFERENCES.md)

## Collaboration

Experimental contributions that emphasize testable mechanisms, reproducibility, negative results and fair comparisons are welcome. Start with the research questions and propose a bounded shared experiment. The project does not currently assert an open-source software license; public visibility does not constitute an open-source license.

## Historical source snapshots

[Reviewed historical source and original research reports](historical/README.md), including the standalone U5 report and U5.2 source. Raw checkpoints and original archives are private.
