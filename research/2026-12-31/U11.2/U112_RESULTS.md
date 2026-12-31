# SYNELRA U11.2 · Positive transfer to D

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**A/B/C experience helped this network learn D faster. Reliable four-skill continual learning failed the registered test.** The diagnostic stopped at 16 fresh seeds. The 100 primary and 20 replication seeds remain unopened.

## Did prior knowledge help?

Yes, on this particular combination of familiar choices. The related network started slightly behind the fresh network. After 200 encounters it led by 26.92 percentage points [22.74, 30.94]. All 16 seeds earned more D reward with A/B/C experience than with either control, averaging the six orders within seed. All controls received the same D experiences and opportunities for feedback.

| Prior experience | Before D | First 200 | D reward / 1,200 | Actions to criterion | Reached | Final held D |
|---|---:|---:|---:|---:|---:|---:|
| A/B/C | 24.48% | 82.76% | 1,080.85 | 956.25 | 96/96 | 90.72% |
| Fresh | 27.02% | 55.84% | 967.94 | 2,325.00 | 15/16 | 85.87% |
| Unrelated, equal prior exposure | 25.33% | 55.81% | 981.06 | 1,893.75 | 16/16 | 87.04% |
| Frozen after A/B/C | 24.48% | 25.22% | 290.85 | 3,600 cap | 0/96 | 24.13% |

![Fixed-budget D learning curves](U112_TRANSFER.svg)

A/B/C earned **112.92 additional rewards** versus fresh [101.24, 123.23] and **99.79** versus unrelated [88.20, 110.83]. Both Holm p = .000732. Subtracting each learner’s own frozen performance at the identical training timing left a gain of **11.47 points** [8.97, 13.89] over fresh and **8.45** [6.14, 10.79] over unrelated, Holm p = .000732 and .006744 respectively. Learning exceeded the frozen related control by 790.00 rewards [777.57, 801.82]. The statistical tests concern rewards and learning above frozen performance. Capped time to two consecutive successful blocks is descriptive. Failed trajectories contribute 3,600 actions and count separately.

## Did one network retain all four?

Frequently. A single persistent state produced all four scores of at least 85% in **92/96 histories**. Twelve of 16 seeds achieved that endpoint in every order. Earlier losses and acquisition failures reduce the full pass count to **50/96**, with only **1/16 seeds** passing all orders. Each skill probe starts with an identical copy of the same post-D checkpoint and leaves its persistent state unchanged.

| Skill | Before D | After D, 95% seed interval | Matched U11.1 after D |
|---|---:|---:|---:|
| A · delayed payment | 91.09% | 91.02% [89.96, 92.05] | 91.00% |
| B · opposed opening decision | 89.06% | 90.13% [89.12, 91.18] | 89.55% |
| C · cue difference | 92.24% | 91.21% [90.02, 92.37] | 85.05% |
| D · combined rule | 24.48% | 90.72% [89.46, 92.08] | 83.24% |

Matched U11.1 and U11.2 used the same fresh seeds. The earlier published U11.1 results came from a separate cohort. D gained 7.49 points [5.20, 10.78], Holm p = .000732. C gained 6.16 points [2.62, 10.14] on average, but only 11/16 seeds favored U11.2 and the corrected sign test did not establish an improvement (Holm p = 1). The interval estimates the mean and the sign test evaluates consistency.

![Before and after D by order](U112_RETENTION.svg)

| Order then D | All four final scores ≥85% | Historical U11.1 criterion | Full U11.2 criterion | Largest mean loss |
|---|---:|---:|---:|---:|
| ABC | 15 | 14 | 5 | 4.95 pp |
| ACB | 16 | 16 | 6 | 4.62 pp |
| BAC | 15 | 14 | 11 | 3.52 pp |
| BCA | 15 | 12 | 11 | 3.52 pp |
| CAB | 16 | 14 | 5 | 5.013 pp |
| CBA | 15 | 13 | 12 | 2.67 pp |
| Same seeds passing all six | 12 | 10 | 1 | |

Each entry counts seeds out of 16. The historical criterion requires successful prefixes and limits losses across D. The new criterion also checks each retest against the skill’s initial acquisition. Under these three definitions, the matched U11.1 controller passed 43, 36 and 21 histories, with 1, 1 and 0 seeds passing all orders. The sole full U11.2 intersection seed was 1758554094.

## Why the experiment stopped

- Every order cleared the average 85% accuracy floor. Every order missed the 14/16 individual requirement. In CAB, A fell from 93.55% to 88.54% after B. The unrounded loss was 77/1,536, above the locked 5% limit. Forty-five of 46 failed histories had already failed before D. See the trajectory diagnosis (private evidence).
- Isolated A/B/C/D scored 94.08%, 90.43%, 93.36% and 85.87%. All four passed the five-point noninferiority tests. The six-task mixed score was **43.33%**, identical to U11.1 and below Trace’s **46.11%** by 2.78 points [−4.10, −1.61], Holm p = .006744. All seven mixed superiority tests failed. Overall, nine of 16 primary statistical tests passed.
- The candidate exchanged 133.76 motor contacts on average. Its extra reward over fixed connectivity was 1.44 [−2.89, 6.42], Holm p = 1. None of the four required rewiring contrasts passed. There is no demonstrated benefit from rewiring here.

## Scope and verification

Held D at new delays reached 91.11% [89.67, 92.58]. Exchanging the maps on independently sampled D after ABC produced 1,058.75 training rewards versus 974.38 fresh and 983.75 unrelated. Held performance was 87.50%, 88.41% and 89.58% respectively. Early learning and eventual accuracy can diverge. In four-skill streams, frozen scores averaged 80.13%, falling to 29.12% on the first encounter after an unannounced change. Reversing the curriculum to DCBA left C at 68.36% and D at 73.18%. These are descriptive probes.

The main experiment comprised 41,809,728 simulator decisions over eight arms including probes. Main and additional simulations took 198.87 and 104.05 seconds of wall time, respectively, with 778.83 and 383.87 CPU seconds summed over workers. Maximum reported worker RSS was 100.02 and 86.89 MiB respectively. These figures exclude development, recording audits and clean rebuilding. They are per-worker peaks, not a simultaneous whole-machine peak.

Independent rescoring checked 1,118,208 held trials. Metadata-free replay matched 248,832 held and 652,800 branch decisions. Checks covered 4,784 state hashes across 272 diagnostic archives, every transfer total, capped time, the joint gates and all 24 statistical comparisons. A clean build replayed the first registered seed across all arms, matching 2,280 archive arrays, 67 frozen intervention arrays and seven ledgers. Aggregate statistics, tables and figures reproduced byte for byte from all seed ledgers. The other 15 seeds were audited from their evidence without a second full rebuild run.

Protocol (private evidence) · Methods (private evidence) · Causal analysis (private evidence) · Failure analysis (private evidence) · [Full tables](U112_TABLES.md) · Reproduction (private evidence) · Evidence (private evidence) · Source (private evidence) · Checksums (private evidence)
