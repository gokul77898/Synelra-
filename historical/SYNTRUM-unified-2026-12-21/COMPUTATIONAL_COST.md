# Computational cost

Apple M2 MacBook Air, macOS 27.3, 8 GiB unified RAM. Audit measurements used Python 3.15 and NumPy 2.5.5. Conventional comparator training used the existing Python 3.12 CPU Torch environment. Wall and CPU include instrumentation, so interpret times as workload measurements.

| Fixed-topology AdEx audit workload | Neurons | Occupied contacts | Excitatory trainable weights | Delivered synaptic events | Weight-pair slots scanned | CPU s | Wall s | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 ticks / 500 simulated ms | 1,000 | 8,000 | 6,400 | 81,464 | 15,392,000 | 0.414 | 0.713 | 34.75 |
| 1,000 ticks / 500 simulated ms | 10,000 | 80,000 | 64,000 | 808,672 | 154,560,000 | 2.892 | 4.141 | 46.69 |

Delivered events count actual fired-source fanout. Pair slots count vector lanes entered on spike-containing ticks, including empty and inhibitory slots. These are different units and neither is an exact machine FLOP count. The AdEx engine also scans slot masks each tick and decays eligibility across all slots. RSS is process high-water and includes Python and NumPy. Rewiring was disabled for these measurements to keep topology counts exact.

The pure original has 12 sensory and four motor units, 48 possible motor edges with a seed-specific occupied mask, and 16 auxiliary predictor weights (64 in temporal). The continual controller preserves that sensory and motor population, adds 12 fixed self-feedback contacts when recurrent and stores another efficacy value per occupied edge when consolidating. Its training has 600 online trials per seed and condition, with replay arms scheduled for 300 offline updates. Historical hybrid benchmark uses 1,536 online interactions and a 1,000-cell engine plus tracked hybrid readout weights, dynamically sized Q/model tables and replay buffers.

Phase 4 counts n−4 sensory units and four motor units. The original report counts 75(n−4) allocated projection coefficients. Of those, 73(n−4) are trainable in the full controller and 2(n−4) are fixed context coefficients. Respectively for 16/32/64/128/256 cells, the allocated counts are 900/2,100/4,500/9,300/18,900; trainable counts are 876/2,044/4,380/9,052/18,396. These are dense coefficients including transition heads, not a claim about physical synapses. Its separate training tasks use 480 skill trials and 864 navigation interactions per seed. In a nonblank full-policy step, direct sensing and context use 15h nominal multiply-accumulate terms, initial motor readout 4h, and each of two rollout candidates uses up to 34h (13h transition, 15h re-encoding, 4h motor and 2h reward), for up to 87h forward terms at h=n−4, ignoring normalization and history operations. Training adds dense vector updates, and probes add further rollout passes. Above-chance accuracy per allocated coefficient is reported separately and depends strongly on the learning rule.

The fresh hybrid benchmark was about 7.47 training wall seconds against 0.06 for tabular Q-learning, with 36.2 versus 31.4 MiB peak RSS. This comparison is descriptive; hardware, concurrency and off-policy update counts matter. The earlier Transformer comparison used a different framework and model size. No task-matched computational or energy superiority is established. macOS powermetrics refused unprivileged access; no power or joule values are inferred.

[Raw simulator cost](audit-data/cost.jsonl) · [Fresh hybrid comparisons](audit-data/hybrid-fresh.md) · [Phase 4 scaling](experiments/phase4-results/report.md)

## Automated discovery study · 18 December 2026

The original audit above is preserved. This study used a MacBook Air M2 with 8 GiB unified memory, Python 3.15.3, NumPy 2.5.5, local CPU only. [Measured ledger](experiments/discovery/ledger.json) · [per-arm costs](experiments/discovery/statistics.md) · [profiling artifacts](experiments/discovery/profile/)

| Stage | Work | CPU seconds | Sum of worker wall seconds | Highest worker RSS, MiB |
|---|---|---:|---:|---:|
| GP | 1,600 × 2 compact trials | 192.32 | 213.03 | 51.58 |
| Random equation search | 1,600 × 2 compact trials | 190.21 | 210.56 | 52.14 |
| Parameter optimization | 1,600 × 2 compact trials | 189.71 | 210.05 | 51.44 |
| All discovery searches | 9,600 trials | 572.23 | 633.65 | 52.14 |
| Validation | 24 × 8 full trials | 48.06 | 56.69 | 39.33 |
| Final tests | 18 × 50 full trials | 232.52 | 275.62 | 36.28 |

Discovery including validation used **620.29 CPU seconds** across all methods. Adding final tests gives **852.81 CPU seconds**. Three workers ran concurrently, so sums of worker wall times exceed elapsed time. The two search waves ran from about 10:44:14 to 10:47:47 local time. Validation began at 10:47:57. The final lock and run began at 10:48:21 and the statistics were saved at 10:50:03. Search and trial clocks include instrumented training, probes and binary archiving. They exclude some setup, process launch, small metadata writes, the smoke test, analysis, later diagnostics, dashboard and documentation work. No total device energy was measured.

One full GP trial averaged .2821 process CPU seconds and .3348 elapsed seconds excluding archive creation. It includes 496 training and 544 frozen decisions across two networks. Random search's selected rule used .2729 CPU seconds, tuned score .2632 and the .38 reference .2353. The GP skill controller used 7,736 direct array and numerical state bytes, versus 7,728 for random and tuned. Payload excludes Python objects, histories held as lists and replay containers. In particular the replay arm's 5,808 bytes omits its reservoir. The process high-water column complements the payload. A maximum of three workers at the largest observed RSS gives a conservative worker-only sum of 156.43 MiB. This is well within the 4 GiB budget. Simultaneous system-wide memory including other apps was not instrumented.

The compact pilot spent about .021 seconds cumulatively in sensory integration of roughly .052 seconds profiled. The full pilot spent about .099 of .211 seconds there. These measurements motivated bounded process parallelism and keeping the existing small circuit. All search methods use 124 training decisions plus 136 frozen per compact trial, with 30 additional reference actions per search process. A search consumes 1,190,400 training decisions across the six runs plus 180 reference actions. Validation adds 95,232 and the final comparison 446,400 training decisions. Replay adds 248 offline updates per full paired trial. Hardware timing is descriptive. There is no matched accuracy, latency or energy advantage demonstrated.

## Temporal cycles • local CPU

Three-worker ceiling for each pooled run on Apple ARM64. See MEASURED_TABLES.md for summed per-seed CPU and peak worker RSS. The sampled tree maximum was 544.25 MiB at roughly .75 s sampling intervals in resources.log. Runs overlapped briefly, trees are logged separately. This is not a continuous whole-machine high-water measurement. H, H2, setup and some development jobs lacked tree monitoring. No energy meter was used.

T1 final took 90.15 seconds elapsed and 260.14 worker CPU seconds. Repeat took 36.88 elapsed and 106.95 CPU. T2 took 48.26 and 41.66 elapsed, S1 28.82 and 29.23 elapsed. S4 used 15.62 and 19.76 worker CPU seconds. Depending on study, per-seed CPU excludes final archive writing. Full kernel times include environment, neural state, decision, learning and logging. They are not inference-only microbenchmarks.

B at 2,400 episodes used 34.93 ms training and 1.35 ms per 128 held episodes for T1. The matched GRU used 31.32 and .94 ms. T1 stores 10,400 persistent bytes plus 13,928 bytes of cell workspace. The equal-coefficient GRU stores 42,384 bytes, including masks and optimizer. The shared conventional frame buffer is 77,760 bytes plus gradient scratch. Memory-capped GRU uses 9,424 persistent bytes. The memory cap matches persistent state only. T2 stores 16,800 bytes, S3 41,600 bytes of weights plus transient history. S1 reserves all buffers for every method, including 128 × 328 doubles for the replay reservoir. It is interaction-matched, not equal compute. No inference of energy efficiency.
