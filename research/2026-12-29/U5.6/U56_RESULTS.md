# SYNELRA U5.6 · Observable context, retention and causal learning

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Stop at the diagnostic gate. Keep U5.5 unchanged.** Learned inhibition kept almost every responsible event in memory but weakened the signal used to rank it. Delayed behavior did not improve. These are results from 16 fresh paired screen seeds, separate from the replay of 100 historical seeds. The proposed 100-primary and 20-replication study failed the registered gate and did not run.

Protocol (private record) · Methods and equations (private record) · [All results](U56_TABLES.md) · Causal audit (private record) · Failure analysis (private record) · Reproduction (private record) · Implementation diff (private record)

## Answer by stage

1. **What is observable?** In 7,174 conflicting pairs the same U55 neural state and observable history produced identical first actions every time. A balanced choice between two indistinguishable opposing goals has a 50% accuracy ceiling. Pair accuracy was 33.40%. A separate moving-stimulus test reached 99.49% when an earlier real position distinguished direction, versus 49.54% with an irrelevant position. No new signal was added to the historical tasks.
2. **What is retained?** Every historical first decision entered memory. Of 9,600 trials, 8,011 survived, 6,077 won credit and 3,357 credited a stale event, exactly reproducing the historical counts. The new rule cut stale wins but switched many errors to the action at payment.
3. **Does better credit improve actions?** Across 128 U56 paid pre-update checkpoints, examiner-only correct routing slightly increased the rewarding action's probability margin. It changed zero of 3,072 later D decisions on matched histories and gave no mean closed-loop D improvement. Suppressing the whole update did change choices. Correct event time alone had little leverage in these samples.
4. **Gate decision.** Only survival exceeded the required two-point improvement among the three principal endpoints. Attribution deteriorated and delayed reward failed both comparisons. No promotion, tuning or further testing on reserved seeds.

## Matched frozen results after 65,280 training decisions per arm and seed

|Controller|D reward|Source retained|Correct timestamp|Stale winner|Navigation return|
|---|---:|---:|---:|---:|---:|
|Historical U55 on fresh seeds|34.51%|85.61%|59.90%|36.91%|1.550|
|Ordinary eligibility|40.95%|84.18%|0%*|0%*|1.944|
|Salience and recency|33.40%|81.97%|76.76%|22.85%|1.732|
|U56 learned inhibition|32.94%|99.41%|19.14%|5.40%|1.674|
|U56 shuffled feedback|26.89%|100%|41.54%|1.63%|−1.493|
|U56 learning disabled|26.17%|83.53%|0%|0%|−.266|

\* Ordinary timestamps track a current-action bank write. Its decaying synaptic eligibility can still update earlier activity. Comparisons use the same fresh seeds, so the historical 33.26% D score is not the paired reference.

|Contrast after block two|Difference [pointwise 95% interval]|Holm p|
|---|---:|---:|
|D versus U55|−1.56 pp [−4.82, +1.76]|1.000|
|D versus ordinary|−8.01 pp [−13.35, −3.00]|.2041|
|Survival versus U55|+13.80 pp [+11.85, +16.02]|.00143|
|Correct attribution versus U55|−40.76 pp [−52.93, −26.30]|.00873|
|Stale selection versus U55|−31.51 pp [−35.48, −27.54]|.00143|
|Navigation versus U55|+.123 [−.087, +.325]|1.000|

The 47 paired tests share one Holm correction. The D disadvantage versus ordinary is uncertain after correction. No D improvement was established. U56 recall reached 60.45%, temporal recognition 70.31%, alternation 90.93% and resource score .546. Other skills stayed inside the screen's point-estimate loss limits versus U55. The intervals do not establish preservation on every skill. Recall timing rose to 98.11% without a comparable gain in recall behavior.

## Run record

Apple M2, three workers. The screen (private record) took 60.17 seconds wall time, 158.52 user seconds and 1.40 system seconds. The historical replay (private record) took 11.70 seconds, information experiment (private record) 18.40, branch experiments (private record) 8.93 and independent numerical checks (private record) 8.37. These separate job times exclude setup and packaging. U56 block-two mean recorded simulator CPU was .869 seconds for training and .097 for evaluation, including additional gate tracing. No compute parity or speed benefit is claimed. A second run (private record) regenerated every compact training log, full network state and held log exactly in 54.30 seconds. Its process tree sampled every .4 seconds reached 302,160 KiB summed RSS, which can double-count shared pages and miss brief peaks. No energy measurement.

All 192 checkpoint digests (private record) and the 1,024 post-intervention branch states reproduced. All historical checksums (private record) passed again. Historical archives remain in place. The source archive (private record), raw data (private record), statistical contrasts (private record) and checksums (private record) accompany this report.
