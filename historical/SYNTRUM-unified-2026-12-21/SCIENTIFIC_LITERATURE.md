# Scientific context

This is a targeted review of related mechanisms. No priority claim. Earlier notes on navigation, attention, policy gradients and continual transfer are in [DIVERSITY_LITERATURE.md](DIVERSITY_LITERATURE.md).

* [Mongillo, Barak and Tsodyks, Synaptic theory of working memory](https://pubmed.ncbi.nlm.nih.gov/18339943/) motivates retention in short-lived synaptic states. T1 instead uses explicit bounded primacy and recency traces and engineered multiplicative readout. It does not reproduce their network dynamics.
* [Memory for serial order across domains](https://pubmed.ncbi.nlm.nih.gov/24079725/) reviews primacy gradients and response scheduling. The T1 depletion state gives an advantage to earlier contrasts. Which action reads a trace is reward learned. No ordered answer queue is supplied.
* [Bellec et al., Long short-term memory and learning-to-learn in networks of spiking neurons](https://arxiv.org/abs/1803.09574) studies adaptive spiking memory. Our adaptive threshold arm is much smaller and lacks their trained recurrent optimization. Its failure is specific to this setup.
* [Bellec et al., e-prop](https://www.nature.com/articles/s41467-020-17236-y) and [Florian, reinforcement learning through reward-modulated STDP](https://pubmed.ncbi.nlm.nih.gov/17444757/) motivate local eligibility with additional learning signals. Our action scores are output-layer estimators. Timing-dependent contacts are a separate control.
* [Hochreiter and Schmidhuber, Long short-term memory](https://pubmed.ncbi.nlm.nih.gov/9377276/) motivates the gated comparison. We use an episode-trained recurrent policy and check every implemented gradient against central differences.
* [Schwarz et al., Progress & Compress](https://proceedings.mlr.press/v80/schwarz18a.html) motivates an online diagonal consolidation comparison. We use windows independent of task changes without their architecture. [Chaudhry et al., On Tiny Episodic Memories](https://arxiv.org/abs/1902.10486) motivates bounded replay. Ours stores motor response distributions on genuine features, without correct labels. This is response distillation and differs from supervised example replay.

The contrast gate, dynamic credit and contextual products are engineering hypotheses. Comparisons on these small tasks do not prove biological fidelity, originality or general architectural superiority.
