# SYNELRA U9 · Autonomous motor memory protection

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**The controller failed the diagnostic. Keep the simple event-based controller as the reference.** No seed reached 85% on all three skills together in A → B → C. U9 passed 15 of 79 preregistered checks. The 100-seed primary and 20-seed replication cohorts remain unused.

## Main result

B was already weak when acquired alone. Its training pathway was selected on 97.59% of scored B decisions after ABC, yet opening accuracy was 64.19%. Forcing that pathway yielded 65.56%. Reliable access to the pathway did not produce the necessary first action. A and C reached the numerical threshold in ABC but missed the confidence requirement.

| Skill | U9 alone | U9 after AB | U9 after ABC [95% interval] | Event after ABC | U8.2 after ABC |
|---|---:|---:|---:|---:|---:|
| A · delayed reward | 91.21% | 85.09% | 85.55% [80.34, 89.26] | 85.42% | 62.50% |
| B · conflicting alternation | 65.76% | 65.62% | 64.19% [61.07, 67.38] | 66.15% | 63.15% |
| C · temporal recognition | 91.02% | — | 85.03% [77.99, 91.15] | 91.15% | 79.69% |

ABC training earned 10,074.06 per U9 seed, versus 10,207.56 for Event. A fell 5.66 points from acquisition, exceeding the 5-point budget. The paired 95% loss interval was 2.60 to 10.16 points. After two further live returns A then B, the three frozen scores were 86.26%, 66.08% and 83.85%. These are reacquisition results. The earlier frozen probes had no retraining.

![Learning curves](U9_LEARNING.svg)

| Order | A | B | C |
|---|---:|---:|---:|
| ABC | 85.55% | 64.19% | 85.03% |
| ACB | 85.42% | 65.23% | 87.96% |
| BAC | 74.67% | 64.39% | 89.78% |
| BCA | 78.91% | 60.87% | 85.16% |
| CAB | 85.29% | 64.00% | 89.26% |
| CBA | 84.57% | 62.76% | 90.56% |

## What the controls establish

* **Historical cause.** U8.2 A went from 82.29% before C to 64.45% afterward. Forcing its original pathway yielded 66.73%. Restoring its prior motor weights yielded 84.11%. Same-mask weight restoration was sufficient. The historical examiner found single-deletion irreducible sets of 3–149 changed weights. Global minima remain unknown.
* **Feasibility.** A diagnostic readout using separate known routes achieved 94.34% jointly at fixed capacity. This fit used privileged examiner information and is excluded from all autonomous learning comparisons.
* **Mixed learning.** U9 achieved 42.95% versus Event 44.60% and the best mixed comparator U5.5 at 48.39%. The U9 difference against U5.5 was −5.44 points [−7.08, −3.74]. The one-sided Holm-adjusted superiority p was 1. U5.5 retained only 45.05%, 34.24% and 56.58% on ABC. U9's mixed components were navigation return 1.464, delayed recall 47.20%, temporal recognition 46.09%, delayed reward 23.18%, alternation 81.43% and resource allocation 53.69%.
* **Unseen timing.** U9 scored 84.77%, 63.15% and 85.87% on novel lengths. A distractor reduced those scores to 26.89%, 27.02% and 5.79%. Frozen unexpected switching reached 49.87%. All ambiguous openings remain in the scores.
* **Transfer.** Related pretraining earned −760.70 on the new task versus −548.48 from scratch, −538.31 after unrelated experience and −796.55 after misleading experience. Paired differences were −212.22 [−261.45, −164.12], −222.39 [−281.72, −164.48] and +35.84 [−11.41, +83.22]. None passed corrected superiority.
* **Write ablations.** Suppressing conflicts without redirection yielded 85.55%, 67.71% and 91.60% after ABC. The full intervention failed to establish an advantage. Unused banks acquired provisional associations before being selected, sometimes impairing later learning. The branch audit (private record) quantifies this exploratory result.

## Evidence and resources

Sixteen paired seeds × 16 arms × 199,344 training decisions across separate experiments = 51,032,064 training decisions or matched disabled exposures. Each order starts fresh and remains continuous across its blocks. All 6,656 diagnostic checkpoint hashes and 18,432 frozen trajectories were verified. Feedback-only replay reproduced 16,697,776 frozen decisions and 1,824,000 training decisions on U9 order branches. The independent audit recomputed scores from actions, mappings and observed rewards. It shares the original neural simulator. A clean scratch rebuild of seed 391100 matched 2,927 arrays and non-time results for all 16 arms.

The trial runner logged 1,099.93 user and 6.79 system CPU seconds. It reported 6,685.49 seconds elapsed, including a long wall-clock gap unexplained by individual worker timings. Use CPU time for this run's cost. Maximum recorded worker RSS was 143.34 MiB. This is not a simultaneous machine-wide memory measurement. Three primary workers ran concurrently. U9 averaged 3.87 CPU seconds per seed across its branches versus 3.62 for Event, excluding packaging. Checksum verification matched 3,237 entries from nine historical manifests before and after the run.

Protocol (private record) · Methods (private record) · Architectural diagram (private record) · [Complete tables](U9_TABLES.md) · Causal audit (private record) · Failure analysis (private record) · Reproduction (private record) · Source (private record) · Raw evidence (private record) · Manifest (private record)
