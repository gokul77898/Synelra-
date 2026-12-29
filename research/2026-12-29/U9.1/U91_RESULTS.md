# SYNELRA U9.1 · First-decision acquisition

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**U9.1 improved isolated B from 66.02% to 90.04%. It failed the required comparison with a simpler correction, which scored 90.43%.** The diagnostic passed 25 of 26 checks. Testing stopped before Stage B and replication. The result supports autonomous learning on this isolated problem and does not establish continual learning.

## Frozen opening choices

| Condition | First action | 95% seed interval |
|---|---:|---:|
| Event reference | 66.02% | 63.15–69.01% |
| Ordinary eligibility | 66.73% | 63.15–70.25% |
| Current motor drive | 75.13% | 72.20–77.80% |
| Matched magnitude correction | 87.04% | 85.68–88.35% |
| Ungrouped correction | **90.43%** | 89.26–91.67% |
| U9.1 | **90.04%** | 88.93–91.15% |
| Shuffled feedback | 32.81% | 25.85–40.30% |
| Learning disabled | 28.19% | 25.26–30.99% |

The paired gain over Event was **24.02 points** [20.96, 27.08], Holm p=.000397. Against the ungrouped rule the difference was **−0.39 points** [−1.56, +0.85], Holm p=.89494. All 1,536 original held openings were distinguishable given the preceding real training history. No opening was removed. Each network stayed frozen during its 96 held encounters.

![First-action learning curves](U91_CURVES.svg)

## Timing controls

| Feedback delay | Original timing | Unfamiliar lengths | Event, original timing |
|---|---:|---:|---:|
| Immediate | 90.04% | 90.04% | 66.02% |
| One decision | 90.62% | 90.49% | 33.40% |
| Two decisions | 90.36% | 90.17% | 32.03% |
| Three decisions | 90.82% | 90.56% | 30.21% |

Training at each fixed delay used an independent copy with paired initial conditions. The controller estimated the delay from neural activity and feedback. It never received the true delay. The separate examiner did. The tests do not measure adaptation to a midstream delay change.

## Mechanism

The network had enough pre-action information. A diagnostic classifier decoded the target from current sensory activity on all held development encounters. In the historical Event rule zero-reward mistakes produced no direct motor correction, and prior temporal interactions sometimes dominated a new cue. Silencing those interactions on identical development histories improved opening accuracy by 11.72 points. On the fresh sample Event changed motor weights on zero of 151 logged opening errors. U9.1 changed them on all 54 of its logged errors. It estimated the relevant lag, retrieved the eligibility of the actual decision, then corrected the chosen motor score against feedback. No new neurons or event slots were added.

Both U9.1 and the simpler ungrouped correction ranked the correct action highest on every original held opening. The stochastic policy still sampled alternatives. This explains the residual errors. Superiority of the additional normalization remains unproven.

## Evidence

The trial included 16 independent fresh seeds, 14 arms, four lags and 8,601,600 training or matched control decisions. The scorer verified 896 checkpoints and 1,792 frozen trajectories, including 2,438,576 decisions. The clean rebuild matched 513 arrays and all untimed metrics and curves for one seed. The trial took 65.80 elapsed seconds and 174.30 CPU seconds with three workers. The maximum recorded individual process RSS was 180.73 MiB. These costs exclude development and verification.

Protocol (private record) · Equations (private record) · Information limits (private record) · Causal evidence (private record) · [All statistical tables](U91_TABLES.md) · Failure analysis (private record) · Verification (private record) · Reproduction (private record) · Source (private record) · Raw checkpoints and traces (private record) · Checksums (private record)
