# U5.5 · What wins credit and what changes an action?

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


[Results](U55_RESULTS.md) · [Mechanism](U55_METHODS.md) · Primary diagnostics *(local artifact not included)* · Replication diagnostics *(local artifact not included)* · Independent examiner *(local artifact not included)* · Motor interventions *(local artifact not included)*

## Reproducing the original failure first

The U5.4 kernel reproduced every element of each of the 100 full-exposure frozen logs. The separate examiner used the observed start and the last payoff frame in the original world, reconstructed the elapsed age and checked that the first action alone determined D reward. It did not call U5.4's attribution scoring function. The historical replay *(local artifact not included)* includes every trial, successful or unsuccessful.

| U5.4 on its original primary seeds | Source stored | Source won | Payment motor won | Mean source mass |
|---|---:|---:|---:|---:|
| Intact | 7,983 | 85 | 6,993 | 3.74% |
| Temporal predictor rows zeroed | 7,989 | 5,184 | 1,620 | 35.49% |

On 1,617 trials the source was missing. On 7,898 it was available but lost. The issue was primarily ranking among the available records. A stored candidate can be read by the network while receiving negligible credit. In U5.4 the temporal feature denominator is 1 + 6X, where X is spatial contrast energy. With X zero, the activity from earlier frames enters at full strength. A late action made while the network is still representing the cue is therefore associated with the reward. A learned action sensitivity on those traces can exceed the sensitivity at the actual source. The exponentiated competition sharpens that advantage. Removing those terms leaves the prospective readout unchanged. It changed no motor decisions during frozen replay. Its effect on admission is why the separate fixed-record intervention matters.

## What the examiner tested

* In every study arm the collection program recomputes the historical B, C, D and F payoff arrays. A second implementation independently walks the completed rows of both budgets for U5.4 and U5.5. It checks the recorded winning motor against the earlier decision, the elapsed time and the frozen success metrics. For D the causal action is first, both in the shorter training and longer held encounters. For B the final two actions are immediate causes. The audit reads the private environment only after action generation.
* In E the examiner strips the private columns and feeds back the observed scalar stream. On every held E trial it tests all four direct actions and four distractor actions twice. In the first test later decisions evolve normally. In the second the original source action is held fixed. It also varies the first and last actions of the first eight mixed D encounters per seed. The actual source must change the attainable payoff, and no distractor may change it with the source held fixed. A free distractor can have a real indirect effect through the subsequent neural trajectory.
* For every frozen D decision the examiner reconstructs the four event feature vectors, predicted reward, action ranges and winning time from the post-decision record and unchanged predictor. It divides out the post-payment availability correction. It then holds the candidate set and all actions fixed and removes the temporal rows, removes the spatial contrast and port-energy rows while retaining the mean and temporal terms, or removes U5.5 gain attenuation. These interventions change scoring only. They never supply the source to the network.
* During both U5.5 mixed training blocks the examiner reconstructs candidate motor indices, modulation from observed firing, competition weights and the largest absolute motor-weight change at each applicable reward. The motor check excludes exchange decisions because turnover can clear a weight, importance and trace. It inverts the importance update and verifies the resulting contact change. The raw stream still includes exchange decisions and zero-feedback steps. The examiner is independent Python analysis and uses the same native simulator for interventions. No external laboratory replication was performed.

## From a particular reward to a later choice

Use the following read-only commands in the evidence directory after setting up [the interpreter](U55_REPRODUCE.md). They print the first positive D outcome in the second block and the actual subsequent decision. The logged Δlogit measures the change in motor potential on the next factual features caused by the motor matrix alone.

```python
from study55 import *
_, r = get(329001)
t = gett(r,1)
l, x = r['u552train'], r['u552syn']
end, src, _ = panel(t)[-1]['D']
i = np.flatnonzero(l[end,2] > 0)[0]
a, b = int(src[i]), int(end[i])
print('source and action', a, l[a,1], 'firing', x[a,16:28])
print('payment and reward', b, l[b,2], 'error', l[b,17])
print('event times', b-l[b,24:28], 'motor choices', x[b,8:12])
print('ranges', l[b,36:40], 'credit', l[b,28:32])
print('contact, before, after, tag', x[b,33:37], 'applied eligibility', x[b,45])
print('next motor changes', x[b+1,40:44], 'probabilities', l[b+1,12:16])
print('next action and immediate outcome', l[b+1,1:3])
```

The next frame can belong to another task. To test a future choice under the same mapping, the supplemental examiner takes the first eight rewarded D updates of block two per seed and replays the actual training prefix up to each payment. It restores only the immediately preceding motor weights and connectivity mask in one copy. The new predictor, bank, other state and random clocks are identical. Each branch receives the same first 24 held D encounters with no further updates. The examiner also counts future first cues identical to the paid cue. The rollback isolates the latest motor change conditional on the post-payment neural state. It does not undo earlier learning, the current bank update, future online adaptation or the current change to Q. Correct and incorrect winner strata are observational and dependent within seeds. These are descriptive tests added after registration.

### Recorded decision chain, primary seed 329001

The example above uses the first qualifying payment, without filtering on successful attribution. At block-two step 145 the agent chose motor 2. The next two choices were 3 and 2. At 147 it received +1 with prediction error +.04725. The four ages 0, 1, 2 and 3 had predicted action ranges .01270, .02638, .13889 and .00214. Their credit shares were .23995, .25783, **.47173** and .03048. The correct source won. Both the winning and arrival motors were 2, which illustrates why matching only the motor could give a misleading attribution result.

The ordinary/retrospective blend coefficient was only .13401. The motor matrix changed by .02099 in L2 norm. The largest individual change was contact 3838 from .017481 to .021493 with eligibility .15809. This contact is outside the retrospectively blended rows. Its eligibility came from the ordinary trace. On the next actual input, the motor-weight update contributed approximately (+.00156, −.00024, +.00820, −.00780) to the four logits. The network still chose motor 3 with probability .97656 and received zero immediately. No conclusion about the value of that action follows from zero alone.

## Primary decomposition on fresh seeds

The candidate stored the source on 8,011 of 9,600 held D trials. It won 6,077. Of 1,589 missing-source trials, 1,588 credited a preceding encounter and one the payment frame. Among 1,934 losses with the source present, 1,769 credited a preceding encounter, 137 an intervening action and 28 the payment frame. The reference on these fresh seeds stored 7,892 and selected 82, with 7,193 payment-frame wins. These counts are distinct from the initial historical reproduction.

Removing temporal features from the candidate's frozen scoring, without changing admission, yielded 6,146 correct indices. Removing spatial rows yielded 2,640. Undoing the temporal gain while keeping the learned coefficients fixed yielded just 392. This shows dependence on the normalization used to train the predictor. It does not establish that learned timing was necessary. On saved rows where stale records are excluded by the examiner, the source outranks all remaining competitors 7,789 times. This **81.14%** post hoc diagnostic uses privileged boundaries only in arithmetic on previously saved probabilities. It is neither attainable policy performance nor a change to the evaluation. Primary error partition *(local artifact not included)* · Replication partition *(local artifact not included)*.

### Motor learning and ambiguity

All 39,470 rewarded primary D training decisions in block two produced some motor-weight change. The mean norm was .02697. A winner is a reporting convention and also supplies the response bank, while the distributed update acts through a narrower set of 468 of 980 motor feature rows. The retrospective blend averaged .2204 for these payments versus .4931 in the reference. Giving the correct event the highest share thus leaves most ordinary eligibility in place. The raw timing summaries *(local artifact not included)* store the sum of blend coefficients in the column named eligible.

Among 800 payments sampled for rollback, 536 selected the responsible event. Compared with rolling back the last motor update, keeping it increased mean rewarding-action probability by .000095 across 19,200 trials. Only 15 actions changed and signed net success increased by two. Among 4,738 repeated identical ports there were four flips and a net gain of four. These observations do not demonstrate a reliable acquisition benefit from one correctly timed update.

The candidate achieved 25.48% on 7,174 D trials where D and F required different motors for the same initial port and 56.27% on the 2,426 remaining trials. The corresponding U5.4 scores were 19.70% and 56.76%. A new task may be indistinguishable at the time the first action must be made. Cue conflict, stale competitors and modest motor updates are separate constraints. The data do not uniquely decompose their contributions to the total loss.

## Replication and examiner totals

Replication reproduced the error pattern. The source remained present on 1,610 of 1,920 trials. It won 1,239. Earlier encounters won 675 times, comprising 310 absent-source trials and 365 stored-source trials. Six payment-frame actions won. Removing temporal input left 1,239 correct indices. Removing spatial terms left 528 and undoing the gain left 108. Across 160 sampled motor rollbacks there were eight changed choices out of 3,840, with a net gain of two successes. In both cohorts the subset with correct attribution had zero net reward change across all subsequent probe ports. These small intervention effects are specific to rolling back one motor step.

The direct-action audit spanned 2,880 E and 960 D decisions across cohorts. Every E intervention spanned −1 to +1 and every D intervention spanned 0 to 1. No clamped distractor changed reward. One primary E free distractor changed a later motor and thus reward. None did so in replication. E timing agreed with the direct source on all audited trials. D timing agreed on 543/800 primary and 104/160 replication in the first-eight subset. Full D results use all trials. The Python examiner reconstructed 3,870,578 eligible nonzero motor updates across both blocks and cohorts, with maximum absolute contact residual below 2.4 × 10⁻⁷. Maximum absolute credit-mass residual was below 3.9 × 10⁻⁷. Examiner totals *(local artifact not included)* · Primary counts *(local artifact not included)* · Replication counts *(local artifact not included)*
