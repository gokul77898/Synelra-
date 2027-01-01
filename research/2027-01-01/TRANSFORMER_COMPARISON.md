# SYNELRA vs tiny Transformer: matched exploratory benchmark

Executed locally on the M2, January 1, 2027. This is real computation on existing simulator environments, not a claim about all Transformer models. The comparator is a small custom Transformer with a 16-decision history, a single causal attention query, layer normalization, feed-forward residual block and Adam. It has 3,637 parameter slots (including a 21-parameter unused value head in the Q variant) versus 3,606 active motor contacts out of 3,920 in SYNELRA; total adaptive memory and optimization compute are not matched exactly. Both see the same observations and action-dependent rewards, no hidden task IDs or target labels. SYNELRA uses 368,424 bytes of neural state including projection; Transformer weights are 14,548 bytes, with optimizer, target-network, replay and temporary arrays. Primary comparator: three-step Q learning, recent 192-record replay, target-network copy, 32-sample minibatches every eight decisions, epsilon exploration during training, greedy frozen evaluation. SYNELRA native frozen evaluation uses its existing stochastic motor race. Two historical development seeds tuned three rates 0.0003, 0.001, 0.003; selected 0.003 before comparison seed tests. Expanded from four seeds/two orders to 16 seeds/six orders without retuning. These 16 archived U11.6 seed IDs are not independent fresh confirmation.

## Primary six ABC orders followed by D

All 96 histories expose the learner to 1,200 encounters per skill (20,400 actions total) and use separate held probes from the same persistent state. A/B opening and C/D terminal decisions are scored as in the original.

|Skill|Transformer acquired|Transformer final|SYNELRA acquired|SYNELRA final|SYNELRA final minus Transformer, paired 95% CI|
|---|---:|---:|---:|---:|---:|
|A|98.34%|55.23%|93.50%|90.46%|35.23 pp [31.26,38.77]|
|B|88.14%|38.24%|89.40%|89.33%|51.10 pp [45.95,55.96]|
|C|25.35%|26.49%|92.87%|89.25%|62.76 pp [59.60,65.56]|
|D|51.14%|51.14%|89.94%|89.94%|38.80 pp [34.86,42.42]|

Exploratory paired exact sign tests across seeds, Holm adjusted for four final metrics: A 0.00012207, B 0.00012207, C 0.00012207, D 0.00012207. No independent replication.
All-four ≥85% endpoints: Transformer 0/96; SYNELRA 77/96. Original SYNELRA strict gate failed (only 4/16 seeds passed every primary order). Transformer A acquisition was stronger; A and B lost substantial competence after later learning. C and D did not consistently reach criterion, so failure on those skills includes acquisition failure.

## Learning speed and transfer

Adam learning rate 0.003 for the Transformer. SYNELRA receive call base local rate 0.043, modulated by per-event confidence, gating and weight importance. Numerical coefficients are not comparable speed measures. Compare interactions and reward at equal exposure.

|Prior experience, first-time D after ABC|Transformer mean rewards /1,200|SYNELRA mean rewards /1,200|Transformer two ≥85% blocks|SYNELRA two ≥85% blocks|
|---|---:|---:|---:|---:|
|fresh|399.81|978.94|0/16|16/16 (mean 2250.0 actions among successes)|
|other|495.31|974.31|0/16|16/16 (mean 1968.8 actions among successes)|
|related|588.62|1071.12|0/16|16/16 (mean 918.8 actions among successes)|

Across the six primary orders, Transformer sustained D learning criterion in 0/96 histories. 3,600 action cap; censored failures are not successful learning times.

## Six-task mixed training and unannounced switching

|Condition|Transformer|SYNELRA U11.6|
|---|---:|---:|
|Mixed macro, fresh prior|25.38|43.42|
|Mixed macro, ABCD prior|26.30|40.45|
|Live switching, 0 step delay|36.78%|81.01%|
|Live switching, 2 step delay|37.70%|68.86%|
|Live switching, 4 step delay|34.93%|67.27%|
|Live switching, variable 1–5|36.93%|67.09%|

Switching scores use unannounced A/B/C/D runs, 384 encounters with unseen durations and identical transport schedules, from ABCD checkpoint. No discrete Transformer route, so false-route switches are not comparable. Mixed score is original SYNELRA macro, not a pure accuracy percentage. Generic adapter exactly verified against archived forced-action observations and earned rewards for two seeds (mixed training, test, unrelated prior); ABCD action/reward trajectory matches earlier Transformer runner on the same seed.

## Verdict and limits

The tested tiny Transformer learns A and B but substantially forgets them later. SYNELRA retains more and acquires C/D better. Evidence for this research approach on this particular family of simulations, not proof of superiority to every Transformer or continual-learning algorithm. Not a demonstration of general intelligence, reliable order-invariant retention, an independent rewiring benefit or energy advantage. Stronger literature-standard baselines (including long-term replay), new tasks, compute-matched comparisons and independent replication are necessary. Equal-ish motor weight count, not equal full adaptive state, FLOPs, or energy.


## First-time D training accuracy, 16 matched trials per prior

Each prior received 1,200 D encounters (3,600 actions). Each block reports actual successful encounters during training, not a held-out checkpoint score.

| Prior | SYNELRA final 100 | Transformer final 100 | SYNELRA overall | Transformer overall |
|---|---:|---:|---:|---:|
| Fresh | 90.50% | 37.69% | 81.58% | 33.32% |
| Unrelated | 91.25% | 47.88% | 81.19% | 41.28% |
| Related ABC | 89.31% | 59.88% | 89.26% | 49.05% |

SYNELRA's 918.75 actions to criterion after related experience versus 2,250 from scratch is a **59.2% reduction in interactions**, not a 59.2% reduction in measured energy or time. Transformer related experience improved cumulative reward and final training-block accuracy but did not reach the two-block threshold in any of 16 trials per condition.

![Measured final retention](TRANSFORMER_RETENTION.svg)

![Measured D-learning curves](TRANSFORMER_TRANSFER.svg)

## Evidence integrity

The 13-file original private benchmark manifest was verified locally. The evidence report was rebuilt from 384 measured skill/seed/order records and 1,152 measured D-training block records. Those original results and the implementation/reproduction bundle remain private. This public release contains summary measurements and figures only; no source, raw logs, checkpoints or reproducibility scripts.
