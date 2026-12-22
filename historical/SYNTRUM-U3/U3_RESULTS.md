# SYNTRUM U3 • 22 December 2026

**Context-dependent transmission reduced motor damage in the registered experiment. It did not solve continual learning.** The network improved frozen navigation and temporal recognition against both historical controllers. No seed cleared the joint six-skill point target at either budget. Transfer to unfamiliar tasks was negative.

[Architecture](U3_ARCHITECTURE.md) · [Equations](U3_EQUATIONS.md) · [Protocol](U3_PROTOCOL.md) · [Full tables](U3_TABLES_4.md) · [Quarter tables](U3_TABLES_1.md) · [Interference](U3_INTERFERENCE_ANALYSIS.md) · [Transfer](U3_TRANSFER_RESULTS.md) · [Benchmarks and literature](U3_SCIENTIFIC_COMPARISON.md) · [Failures](U3_FAILURE_ANALYSIS.md) · [Reproduction](U3_REPRODUCE.md) · [Next experiment](U3_NEXT_RESEARCH_DIRECTION.md)

## What the same network retained

100 paired final seeds, 310000–310099. Full training had 11,040 randomly interleaved encounters, 65,280 active motor decisions and 264,960 passive frames. Probe scores are frozen on shifted task variations. A is return per episode. G is reward per budget unit. Other values are response fractions. The independent column is a separate U3 trained on that skill alone.

| Skill | U1 | U2 | U3 independent | U3 mixed with 95% CI | U3 retention |
|---|---:|---:|---:|---:|---:|
| A Navigation | .967 | .919 | 3.318 | 1.433 [1.332, 1.532] | 43.2% |
| B Delayed recall | .741 | .795 | .831 | .835 [.821, .849] | 100.6% |
| C Temporal relations | .610 | .626 | .956 | .666 [.649, .684] | 58.8% |
| D Delayed reward | .934 | .922 | .980 | .978 [.974, .981] | 99.6% |
| F Alternation | .871 | .884 | .942 | .885 [.874, .894] | 91.7% |
| G Resource allocation | .539 | .543 | .548 | .539 [.531, .547] | 86.3% |

Retention is a ratio of group means above measured random behavior, raw return for A. All U3 denominators passed the registered minimum. G remains fragile because the solo advantage was only about .063. Above 100% means mixed performance exceeded the estimated independent mean. Only B and D reliably cleared the 90% margin at full exposure. F cleared it descriptively. Its registered two-point preservation test against U2 was inconclusive (adjusted p=.1333). G met the two-point preservation test against U1 and U2 while missing its own 90% point target.

Against U2, U3 gained .514 navigation return [.391, .640], paired d_z=.814, adjusted p=.00221, and 4.07 temporal percentage points [2.26, 5.97], d_z=.436, adjusted p=.00475. Against U1 the gains were .466 [.339, .596] and 5.68 points [3.63, 7.75]. The registered retention-margin contrasts also improved. Independent navigation fell from U2's 3.772 to 3.318, so a more favorable denominator contributes to the ratio improvement. The absolute mixed improvement remains.

At quarter exposure A reached .714 and C .522. The A gain over both controls survived correction. C did not. B, D and F cleared their retention margin. Budgets use the same seeds and are paired sensitivity checks. The [full](evidence/u3_4-stats.csv) and [quarter](evidence/u3_1-stats.csv) files contain all 221 corrected contrasts per budget plus descriptive estimates. Pointwise intervals use 10,000 seed bootstraps. Two-sided tests use 99,999 paired sign randomizations and identity, Holm per budget. No seed exclusions or failed final training runs. The [acquisition curves](acquisition.csv) are on-policy training rewards by task decile. The two tables include frozen stage matrices, forward and backward transfer, budget prefixes and transfer curves.

## Costs and verification

Five bounded workers on an Apple M2 with 8 GB RAM, macOS ARM64, clang 21, Python 3.15.3, NumPy 2.5.5. Primary elapsed time approximately 786 seconds, worker CPU 3,822 seconds across both budgets including training, probes, data preparation and compression. Full native mixed training alone averaged 1.108 CPU seconds for U3, 1.012 U1, .999 U2, .621 RNN, .679 GRU. U3 exceeded both tested recurrent implementations on all six scores at equal interaction count and at the separate .24 s prefixes (all full adjusted p=.00221). This is specific to these limited baselines. U3 averaged 2,456 trials at that cap, versus 4,325 RNN and 3,893 GRU. Actual U3 prefix time averaged .243 seconds.

Sampled peak primary process-tree RSS 839 MiB. The sum of separate primary, checkpoint, switch and supplementary tree peaks was 1,698 MiB. Sampling may miss short peaks, and small auxiliary analyses were outside these monitors. Free disk remained above 64 GiB during sampled runs. Runs occupy about 5.10 GB plus .64 GB for the separate transfer experiment. No energy measurement.

All 2,400 saved neural and recurrent probe replays matched their logs. All 2,000 spiking trace samples matched at the probe level. Private-map changes left first-decision neural fields invariant in 1,200 checks. The earlier U1 and U2 kernels reproduced eight complete trajectories and states. Six independent NumPy frozen replays reproduced 35,712 actions, including 576 episodes stepped in the original Python navigation world. Maximum sampled probability difference was under 3×10⁻⁸. This verifies inference on a subset. U3 training ran in native code. No independent laboratory replication is claimed.
