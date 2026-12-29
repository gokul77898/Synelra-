# SYNELRA U5.7 · Causal knowledge to behavioral correction

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Do not promote U5.7.** Correctly routing repeated feedback changed real behavior in a stable diagnostic. The proposed autonomous mechanism failed to improve mixed delayed reward. Nine of 13 registered tests passed. All were required, so the 100-seed primary and 20-seed same-implementation replication runs were withheld.

Methods (private record) · Causal analysis (private record) · Failure analysis (private record) · Registration (private record) · [Tables](U57_TABLES.md) · Reproduce (private record) · Source (private record) · Checksums (private record)

## Five answers

1. **Can correct feedback change future behavior?** Yes, in a restricted experiment. In the 16 fresh screen seeds, examiner-correct credit over 128 real encounters at a stable port earned 53.02% of available rewards versus 48.97% with wrong credit. Later held choices succeeded 57.52% versus 48.58%, a paired gain of 8.94 points [5.27, 12.89], Holm p = .00034. Correct routing also beat disabled learning. The native U57 arm reached 54.39%. The examiner does not run in the production controller.
2. **Why were there zero changes before?** Every corrected single-payment logit change left the original motor ahead after accounting for the actual sampling clocks. Partial blending, importance attenuation and the strength of existing associations all limited leverage. Weight clipping affected no sampled update. Removing protection alone was insufficient. No single global learning defect explains all failures.
3. **Does U57 improve competing skills?** No general advantage was established. The only learning change amplified the retrospective actor term when credit concentrated. Mixed D reached 36.46%, below U55 at 38.15%. The paired difference was −1.69 points [−5.21, +1.76]. The rule also amplified many wrongly ranked events.
4. **Did it preserve earlier abilities?** Navigation, recall, alternation and resource allocation passed the registered preservation tests against U55. Temporal recognition did not. These are frozen probes during continued mixed experience. Retention after a separate new skill was reserved for full evaluation and remains untested.
5. **Can the gain be assigned to the new rule?** The gain-off control reproduced U55 exactly. The stable-setting correct versus wrong comparison tests forced credit allocation within U57, not superiority of its new gain. U57 failed to establish mixed D superiority over either shuffled training or a salience heuristic. Ordinary eligibility reached 45.90% on D with substantially worse temporal recognition. Keep U55 as the research reference.

## Frozen performance after 65,280 mixed decisions

|Skill|U55|U56|U57|Ordinary eligibility|
|---|---:|---:|---:|---:|
|Navigation return|1.781|1.960|2.209|2.207|
|Delayed recall|59.08%|59.41%|60.35%|59.80%|
|Temporal recognition|65.76%|61.78%|64.97%|36.33%|
|Delayed reward|38.15%|38.87%|36.46%|45.90%|
|Alternation|91.47%|91.39%|91.18%|91.19%|
|Resource score|.536|.548|.543|.541|

![Mixed delayed-reward performance](U57_MIXED.svg)

The gate tests (private record) are directed comparisons against registered margins. The 18 other comparisons (private record) are two-sided and adjusted separately. Raw seed outcomes (private record) and intervals (private record) include all arms. [Repetition curves](U57_REPETITION.svg) distinguish the stable task from the mixed scores.

## Integrity and cost

The historical replay matched 1,024 intervention states and their saved future streams. All 1,421 U55 and 142 U56 manifest entries passed before and after testing. A fresh-screen verifier regenerated all 320 held checkpoints' trajectories (1,904,640 decisions), retrained 50 blocks including every U57 block, and recomputed 31 paired comparisons and adjusted probabilities. It regenerated all four causal streams across four ports for the first screen seed, and independently regraded all screen streams from saved actions. The first verifier attempt had a missing Python import, fixed without modifying locked files. This is computational verification on one machine.

The screen (private record) ran on the Apple M2 with three workers in 104.69 seconds wall time, 278.94 user seconds and 2.28 system seconds. Peak sampled sum of process-tree RSS was 421,376 KiB. Half-second sampling can miss peaks and count shared pages more than once. Per-seed U57 block-two simulation used .705 CPU seconds on average plus .096 for the held evaluation. Separate historical and diagnostic timings are recorded in reproduction (private record), trace (private record), interference (private record), repetition (private record) and audit (private record) logs. The model did not grow. No energy measurement or external replication.

Next research direction (private record)
