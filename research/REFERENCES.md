# Selected related research and comparison directions

These references establish relevant prior art, not endorsement of Synelra or evidence of its novelty. The project must compare specific mechanisms and claims rather than assert that brain-inspired learning, local plasticity, or learning without backpropagation are new.

## Local learning and delayed credit

- Izhikevich (2007), *Solving the distal reward problem through linkage of STDP and dopamine signaling*. [DOI](https://doi.org/10.1093/cercor/bhl152). Eligibility traces and delayed reward; clear precedent for local reward-driven updates.
- Frémaux and Gerstner (2016), *Neuromodulated Spike-Timing-Dependent Plasticity, and Theory of Three-Factor Learning Rules*. [Open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC4717313/). Explains how pre-/post-synaptic activity and a modulatory factor can drive learning.
- Bellec et al., *A solution to the learning dilemma for recurrent networks of spiking neurons*. [Preprint](https://arxiv.org/abs/1901.09049). Eligibility propagation and online recurrent credit assignment.
- Apolinario, Roy and Frenkel, *TESS: A Scalable Temporally and Spatially Local Learning Rule for Spiking Neural Networks*. [Preprint](https://arxiv.org/abs/2502.01837). Local learning rules; suitable context for assessing scalable, forward-local learning.

## Memory, contextual dynamics and continual learning

- Mante et al. (2013), *Context-dependent computation by recurrent dynamics in prefrontal cortex*. [Paper](https://www.nature.com/articles/nature12742). Recurrent context-dependent processing; distinguish supplied context from autonomous context inference.
- Kirkpatrick et al. (2017), *Overcoming catastrophic forgetting in neural networks*. [Preprint](https://arxiv.org/abs/1612.00796). Elastic Weight Consolidation, a reference retention baseline.
- Zenke, Poole and Ganguli (2017), *Continual Learning Through Synaptic Intelligence*. [Preprint](https://arxiv.org/abs/1703.04200). Synaptic-importance-based protection.
- Antonov, Sviatov and Sukhov (2022), *Continuous learning of spiking networks trained with local rules*. [Preprint](https://arxiv.org/abs/2111.09553). Direct prior work on catastrophic forgetting under local spiking learning.
- *Controlled Forgetting: Targeted Stimulation and Dopaminergic Plasticity Modulation for Unsupervised Lifelong Learning in Spiking Neural Networks*. [Paper](https://doi.org/10.3389/fnins.2020.00007). Localized plasticity and protecting earlier representations.
- Bellec et al., *Deep Rewiring: Training very sparse deep networks*. [Preprint](https://arxiv.org/abs/1711.05136). Structural reallocation under sparse connectivity constraints; not evidence that Synelra's particular updates work.

## Causal credit and transfer

- Arjona-Medina et al., *RUDDER: Return Decomposition for Delayed Rewards*. [Paper](https://arxiv.org/abs/1806.07857). Return decomposition for delayed rewards; conventional comparison concept.
- Harutyunyan et al., *Hindsight Credit Assignment*. [Preprint](https://arxiv.org/abs/1912.02503). Credits actions using observed outcomes; already established research area.
- Mesnard et al. (2021), *Counterfactual Credit Assignment in Model-Free Reinforcement Learning*. [ICML/PMLR](https://proceedings.mlr.press/v139/mesnard21a.html). Causal contributions and avoiding biases from hindsight conditioning.
- *Towards Causal Credit Assignment*. [Preprint](https://arxiv.org/abs/2212.11636). Causal structure and credit allocation; distinguish known causal structure from learning it.
- Pathak et al. (2017), *Curiosity-driven Exploration by Self-supervised Prediction*. [Preprint](https://arxiv.org/abs/1705.05363). Experience-driven exploration and prediction error.
- Mendez et al., *Modular Lifelong Reinforcement Learning via Neural Composition*. [Preprint](https://arxiv.org/abs/2207.00429). Reusable modules for transfer; compare to one shared persistent controller.

These works motivate comparisons but do not prescribe a particular solution for the U5.3 benchmark. Any claimed novelty must be supported by a dedicated prior-art review and direct evidence.
