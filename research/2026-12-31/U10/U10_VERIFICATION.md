# U10 · Verification and measured costs

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

## Historical comparison

The before (private evidence) and after (private evidence) runs of the U9.2 through U9.9 manifests verified the same 2,845 entries with no mismatch. They cover manifested files in those studies. No historical implementation was edited.

- Replay (private evidence) reproduced the exact U9.9 ambiguity CSV. The 240 complete native states agreed with U9.6. U9.8 transition states and all available native frozen observation, action, payoff and bank logs matched.
- During the new training, the original, timing and fixed-age conditions matched the historical native, timing and age-control states and training choices respectively. The first two arms also reproduced the archived held traces. Full state and projection hashes are in lineage (private evidence).
- Information replay (private evidence) paired the same learner with each world and recorded 7,680 neural comparisons. The 69,632 simulator strings count each seed, cue and legal string once per timing, independent of the 15 prefixes. Each simulator observation and payoff in the enumerations was checked against an independent formula.
- Action audit (private evidence) reconstructed observations and payoffs from actual choices, including all forced responses. It verified the event's original bank and executed action where selected age was correct, intervention positions, suppressed steps, read-lag snapshot sizes, mask and lineage. The primary experiment had 2,160 unique training blocks, 12,096,000 training decisions and 4,752 frozen evaluations with 3,345,408 decisions. The supplementary frozen runs are separate.
- Metadata removal (private evidence) reran all 12,096,000 training decisions with task and world fields removed. The actual sensor stream, payoffs, fixed random draws and any assigned diagnostic interventions remained. All choices, bank and age records, displacement summaries, delay snapshots and network endpoints matched. This rules out an additional dependence on stripped fields in these replays. It does not make the examiner autonomous or validate altered choices against prerecorded rewards.
- Independent statistics (private evidence) reproduced the 96 effects, mean intervals, sign probabilities and Holm corrections. Every arm separately failed the final accuracy and maximum forgetting requirements.

## Local locks, corrections and rebuild

The protocol checksum (private evidence) was recorded after the historical replay and Stage 1 audit, before the nine-condition study. It covers the historical decision criteria. The first training runner attempted to retrieve a delay buffer for a non-delay condition on prefix AB, raising a KeyError. The initial runner (private evidence), lock (private evidence) and log (private evidence) remain available. The fix restricts buffer access to the delayed control. We renewed the kernel checksum (private evidence) before restarting the full run. No protocol thresholds, metrics, mappings or controller behavior changed. These are local records on historical seeds. They are not third-party registration.

The clean build (private evidence) regenerated and compiled the kernel from archived U9.8 in an empty private sibling. The additional analysis (private evidence) and final pass (private evidence) used the same directory with the analysis files added from the final archive. Across the complete source package 22 entries matched. The comparison (private evidence) found 144 byte-identical raw files containing 27,232 NumPy array entries across the archives, and 17 matching derived outputs including both plots, the tables and stop decision. Timings and memory were measured anew. The duplicate rebuild folder was removed after verification. The rebuilt conclusions apply to this local toolchain and these same seeds.

## Local resource use

| Run | Elapsed seconds | Sum worker CPU seconds | Largest individual worker RSS, bytes |
|---|---:|---:|---:|
| Paired information (private evidence) | 3.87 | 14.04 | 89,604,096 |
| Nine training conditions and primary probes (private evidence) | 85.61 | 330.77 | 154,959,872 |
| Independent measurement (private evidence) | 4.93 | 15.10 | 87,834,624 |
| Supplementary frozen retrieval (private evidence) | 27.60 | 93.00 | 87,572,480 |
| Stripped replay (private evidence) | 80.76 | 304.76 | 83,951,616 |

Jobs used four workers per batch on the M2. RSS is each job's largest worker high-water mark. It excludes the parent and concurrent jobs. Combined machine peak was not measured. Some verification jobs overlapped. CPU and elapsed times are separate and should not be added. The raw files occupy 424,734,194 bytes before filesystem allocation. Training costs (private evidence) · Information costs (private evidence) · Rescoring (private evidence) · Frozen branches (private evidence) · Metadata replay (private evidence)
