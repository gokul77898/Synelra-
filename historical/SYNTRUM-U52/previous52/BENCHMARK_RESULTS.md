# SYNTRUM research results • 21 December 2026

**The network learned to use earlier sensory events. General continual learning remains unsolved.** Removing particular traces selectively impaired decisions. Cross-episode retrieval depended on how often the environment changed. Results below come from distinct controllers.

[Full tables](MEASURED_TABLES.md) · [Registry](EXPERIMENT_REGISTRY.md) · [Equations](MATHEMATICAL_FOUNDATIONS.md) · [Reproduction](TEMPORAL_REPRODUCTION.md) · [Next experiment](NEXT_EXPERIMENT.md)

All principal comparisons used 100 fresh paired seeds. T1/P1, T2, P2 and S1–S3 have separate 100-seed repetitions for their main findings using the same code. Intervals are pointwise 95% seed bootstrap intervals. Adjusted p values use Holm within each registered study and cohort. Full contrasts, effect sizes and failures are in the evidence folder.

## Independent acquisition

| Test | T1 dual traces | T1 repeat | T2 with feedback | T2 repeat |
|---|---:|---:|---:|---:|
| B Two-symbol recall | 99.19% | 99.02% | 79.76% | 79.20% |
| C Relative temporal pattern | 84.37% | 85.98% | 78.96% | 79.30% |
| D Delayed reward | 98.55% | 98.49% | 98.39% | 98.41% |
| F Alternation | 55.57% | 55.74% | 92.24% | 91.97% |
| H Two-step intervention | 97.84% | 97.35% | 93.71% | 93.14% |

The prior reuse controller averaged 24.9%, 24.6%, 48.9%, 28.5% and 25.4% on these T1 tests with matched exposure. Each row starts from scratch with a random mapping and 2,400 training episodes. The shifted tests change temporal length. Finite cues and mappings recur. These are narrow four-action problems. No parameters carry between rows.

### Where information survived

T1 trained on gaps of 1, 4, 16 and 64 with one intervening random symbol in half the training episodes. All nine clean and single-distractor gaps cleared 70%. At 256 steps clean accuracy was **94.86% [94.27, 95.44]**. With an intervening symbol it was **86.12% [85.25, 86.97]**, repeated at 84.66%. The matched final current-input contrast was identical across changed earlier symbols, yet the motor distributions differed by .821 mean total variation. Cutting both prior traces at readout cost 61.14 percentage points [59.94, 62.33], adjusted p = .00247. Training only with clean gaps cost 41.27 points on this test. The task has an explicit terminal response opportunity, so this test alone cannot establish autonomous timing.

On B, silencing the depletion-weighted trace reduced the first read to 25.61%, a loss of 73.48 points. Removing the recent trace reduced the second read to 24.98%, a loss of 74.31 points. Both adjusted p = .00247. Neither lesion appreciably impaired the opposite read. Removing products between traces and current spikes cost 40.02 points on C. Removing delayed credit cost 72.94 points on D. Eligibility alone cannot preserve a cue for future motor choice.

### Why alternating actions failed

T1 saw the same blank input repeatedly. The mean total variation between successive motor distributions after the first step was .000018 in the T2 reference. A slowly decaying cue carries identity with almost no change in phase. T2 uses a copy of the previous motor output and the experienced outcome, plus shorter eligibility after recent feedback. Motor variation rose to .913. Frozen F accuracy was **92.24% [91.03, 93.35]**. Removing outcome products cost 38.64 points [37.43, 39.77]. Relative to identical features and fixed credit the gain was 23.43 points [21.34, 25.45], both adjusted p = .00039. Immediate credit alone reached 97.11% on F but only 24.84% on D. The adaptive version passed .70 on each of the five independent tests in both cohorts. Its decline on B was about 19 points. Feedback after the first read can change credit for the second. This explanation needs further isolation. T2 was never substituted into the T1 delay curve.

### Predictor interference

P1 trained navigation A, then exposed the unchanged motor system to F, B, H, E and G. After H, original reuse averaged −.357 versus +2.739 for the contrast-weighted predictor. The gain was +3.095 [2.951, 3.245], adjusted p = .00247. Restoring three older logits in the original recovered +2.186 return. By G, contrast alone had fallen to −.804. Varied inputs can still supply the wrong statistics for estimating whether a command leads to unchanged observations.

P2 weighted updates by both recent heterogeneous persistence and category covariance. After G the product reached **+1.574 [1.343, 1.801]** and +1.729 on repeat. It beat a quarter-rate contrast control by +.817 [.536, 1.097], adjusted p = .00023, repeated at +1.035. The required preservation margin after H failed in both cohorts (adjusted p = .725 and .130). The full protection hypothesis therefore failed. The historical route model remains navigation-specific. Exposure to other tasks does not imply it learned them.

## Why skills still interfere

S1 used only the four independently acquired T1 families B, C, D and H, in random order. Equal exposure, different compute and memory. Each method also learned each skill in isolation.

| Method | Isolated | Acquisition in sequence | Final frozen | Early forward transfer | Backward transfer |
|---|---:|---:|---:|---:|---:|
| T1 | 95.09% | 73.38% | 62.96% | −15.82 pp | −13.88 pp |
| Online diagonal Fisher protection | 95.45% | 76.50% | 66.11% | −16.15 pp | −13.86 pp |
| Stored response reactivation | 90.89% | 82.04% | 67.55% | −3.24 pp | −19.32 pp |

No method had all four skills above .70 in any seed in either cohort. Relative to T1, reactivation raised the final mean by 4.58 points [3.33, 5.90] while worsening backward transfer by 5.44 points [3.13, 7.71]. Online Fisher protection raised the final mean by 3.14 points but its backward transfer difference was inconclusive. Both methods failed the joint criterion.

**Ambiguity is a real constraint.** D and H require a first move from the same four possible cues. With episode reset the saved controllers gave identical initial action distributions for each cue. The D-optimal move prevented H success on 48.75% of cues across the first cohort. Even granting perfect later behavior the balanced expected joint score is at most 1 − conflict fraction / 2, averaging 75.63%. The first-action distributions allowed at most 70.75%. Actual D and H were 76.50% and 37.88%, leaving a substantial further deficit. The bound concerns uniform cues and can differ from finite sampled percentages.

S2 intervened on compatibility, preserving uniform marginal mappings and original rewards. In compatible pairs the second skill reached 85.28% versus 10.19% under conflict. The difference was 75.09 points [72.62, 77.48], adjusted p = .00005. It repeated at 72.65 points. Even compatible pairs lost 13.72 points relative to independent acquisition. Compatibility explains only part of the failure.

S3 carried three pooled receptor states from the previous episode into the motor readout. Frozen accuracy with contiguous blocks was **90.75% [89.87, 91.56]** versus 67.39% constant modulation. On those same episodes randomly interleaved it was **64.98% [62.96, 67.04]**, 2.40 points below constant [−3.52, −1.21], adjusted p = .00009. The repeat scored 90.16% and 63.16%. A previous terminal pattern is informative when tasks persist. It becomes misleading when they change. No hidden task input was supplied. There is no demonstration of identifying an unpredictable switch before new evidence arrives.

## Established controls and limits

The 1,300-coefficient T1 model beat the tested matched-count recurrent and attention policies on B and C. GRU scored 99.9% on D and 99.7% on H. LSTM did better on F. At 5 ms training CPU, T1 dropped to 55.5% on C and GRU beat it on D. The tested attention network is small, causal and trained from scratch. Random masks, optimizer, interaction counts, engineering priors and limited tuning restrict generalization. T1 E scored 44.9%, below a 50% context-ignorant strategy. Positive A and G scores do not demonstrate reasoning. No evidence supports general superiority, autonomous planning, novel mathematical discovery or energy efficiency.

The H reproduction preserved frozen A/B mean returns of +1.032 and +1.069. Both were positive for 95/100 seeds. Adaptive expansion recruited 2.90 active banks on average and retained all three random rules in 67/100 seeds. Reuse and no-growth both retained all 24 mappings in 90/100 seeds, below the historical reuse count of 96. Removing prediction-based routing or shared transmission cost 2.703 or 2.001 return. Sparse and dense AdEx decisions matched across 2,400 steps. In H2 the first collision reduced the probability of selecting that same motor again from 25.12% to 23.34% on a reset identical observation. The paired reduction was 1.78 points [1.76, 1.80]. This verifies an immediate correction, with no inference about long-term retention.

## How much persistence is needed?

S4 tested a separate pair of 100-seed cohorts under controlled switch probabilities. Carrying previous sensory activity improved accuracy by **18.53 points [16.55, 20.54]** at a 10% switch probability, then cost **14.45 points [12.86, 16.00]** at 75%. Both adjusted p = .00008. The repeat gave +20.05 and −15.06 points. Differences were positive through .35 and negative from .50 on the tested grid. The mechanism assumes persistence. Even a perfectly alternating switch schedule hurt, although it was predictable. The controller did not learn the transition law. See [final](research_temporal/evidence/switches-stats.csv) and [repeat](research_temporal/evidence/switchesrep-stats.csv).

[Standalone implementation](research_temporal/README_TEMPORAL.md) · [Raw evidence]($HOME/Downloads/SYNTRUM-temporal-2026-12-21/evidence) · [Verification](research_temporal/VALIDATION.md)


## Unified research update • 21 December 2026

[Unified six-family results](research_unified/UNIFIED_RESULTS.md) and [all intervals](research_unified/UNIFIED_TABLES.md) extend the earlier temporal results with a separate controller and exposure protocol.

## Unified interference study • 21 December 2026

[U2 interference results](research_interference/INTERFERENCE_RESULTS.md) and [next executable diagnostic](research_interference/INTERFERENCE_REPRODUCE.md). 297000–297099 complete. Adaptive eligibility improved recall, failed overall retention and transfer. Retain U1. Raw checkpoints and traces at $HOME/Downloads/SYNTRUM-U2-interference. No background jobs scheduled.


## U3 • 22 December 2026

[Registered U3 results](research_u3/U3_RESULTS.md) and [next executable](research_u3/U3_NEXT_RESEARCH_DIRECTION.md). Primary 310000–310099, independent matched-prior supplement 311000–311099, complete. Full U3 measured motor damage .0558 versus U2 .1020. Navigation and temporal recognition improved but remain below 90% retention. Transfer failed. Do not infer robust multi-skill retention. Raw checkpoints and original manifest in $HOME/Downloads/SYNTRUM-U3. No scheduled work.


## U4 • 22 December 2026

[U4 results](research_u4/U4_RESULTS.md) and [next executable diagnostic](research_u4/U4_NEXT.md). Registered 314000–314099, 100 completed. Online context without preview improved mixed navigation and recall, increased motor interference by 38.5%, and remained sensitive to trial boundaries. Keep U3 as primary baseline. Raw evidence at $HOME/Downloads/SYNTRUM-U4. No scheduled jobs.


## U5 independent tests • 22 December 2026

[U5 results and next diagnostic](research_u5/U5_RESULTS.md). Final 316000–316099. Switch recovery improved but ordinary temporal preservation failed. Utility protection reduced motor damage in A to C but failed acquisition preservation. No candidate promoted. Raw archives at $HOME/Downloads/SYNTRUM-U5. No continuing jobs.


## U5.1 adaptive memory regulation · 22 December 2026

[Results and decision](research_u51/U51_RESULTS.md) · [Protocol](research_u51/U51_PROTOCOL.md) · [Reproduce](research_u51/U51_REPRODUCE.md). 318000–318099, 100 paired seeds, 176 Holm-adjusted contrasts. No promotion. Continuous full passed retention on B and F only. Independent C suffered a false alarm during the longer quiet interval. In exploratory frozen tests disabling attenuation restored C from 29.1% to 80.1%. Keep prior baselines. No pending jobs. Original data and locked binaries remain in $HOME/Downloads/SYNTRUM-U51. Next diagnostic from that folder with the documented Python environment is `python -c 'from duration51 import lengthcheck;print(lengthcheck(318000))'`.

