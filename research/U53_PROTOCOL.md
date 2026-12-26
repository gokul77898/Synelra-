# U5.3 — proposed causal credit assignment protocol

**Historical proposal, retained unchanged in substance.** U5.3 was subsequently executed; see the [actual registered protocol](2026-12-26/U53_PROTOCOL.md) and [actual reported results](2026-12-26/U53_RESULTS.md). The following text describes the original proposal. Preregister after inspecting actual U5.2 source, protocol and raw data, before selecting or evaluating the final implementation. No new capabilities or network expansion.

## Research question

Can a bounded, locally learning spiking network distinguish the action that caused a delayed reward from equally salient or more recent distractors while maintaining access to prior knowledge?

## Phase 1: audit and reproduce

Preserve all previous controllers unchanged. Build and verify the U5.2 source and checkpoint artifacts, then replicate clean versus competing-cue results. Separate three outcomes: the logger identifies an earlier event; the neural update awards appropriate credit; the learned behavior improves. Merely repairing a recording defect cannot count as a learning breakthrough.

## Phase 2: identifiability and controls

Design a simulator in which repeated experiences can distinguish causal action from distraction. Counterbalance action identities, cue order, salience, delay (1, 2, 4, 8, 16, 32, 64, 128, 256 steps), rewards and distractor timing. Preserve deliberately indistinguishable cases as a chance/abstention control. Ground-truth causal IDs and oracle interventions belong only to the evaluator. No externally supplied task labels, boundaries or resets.

## Phase 3: candidate mechanisms

- Bounded action-specific eligibility traces at multiple timescales.
- A local prediction-error-driven estimate of the contribution of past candidate actions learned through repeated randomized experience.
- Reversible, selective inhibition that does not automatically destroy useful temporal information.

Treat these as candidate hypotheses, not established algorithms. Document exact update equations, observable inputs, persistence/compute costs, and budget controls. Do not supply hidden causal structure to the controller. Lock the mechanism on development seeds only.

## Phase 4: matched comparisons

Original U5.2, recency/salience heuristic, random choice, matched standard reward-modulated STDP, each candidate and combined mechanism, no-regulation, shuffled-feedback and no-reward controls. Also compare against a strong conventional learner with matched interactions. Test held-out cue arrangements, counterfactual absence of a causal event, irrelevant environmental changes, and causal mechanism ablations.

## Phase 5: predefined acceptance gates

- Primary target: ≥90% correct credit on identifiable competing-cue trials; compare against a tuned local-learning baseline with seed-paired uncertainty and correction for multiple comparisons.
- ≥90% clean-delay credit, and verified reward-dependent behavior rather than logging alone.
- Report false attribution, abstention, and chance-level impossible cases.
- Verify prior skills with persistent learned weights frozen during evaluation. Report six-skill retention, absolute acquisition performance, and post-switch reward; do not hide regressions.
- No increase in neurons, connectivity, total memory or supporting computational budget without a separately labeled experiment.
- 100 fresh final seeds plus 20 independent replication seeds, with failed runs included.

## Outputs

Versioned code and exact equations, frozen checkpoint and label-removal checks, development/final seed separation, preregistration, effect sizes and confidence intervals, full acquisition/retention/transfer curves, raw run records, hashes, runtime and peak memory. Report failed targets honestly and only expand the research scope after replicated evidence.

The long-term goal is continual learning and useful transfer through experience. A causal-credit result is a narrow step toward that goal, not proof of general intelligence.
