# SYNELRA U9.9 · Causal protection of learned motor connections

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

**Stop at Stage 2.** Preventing a fall in the probability of past successful actions improved average retention. It also blocked genuine corrections that the same network needed to acquire B. Neither examiner intervention produced reliable acquisition and retention together. No new autonomous rule was introduced.

Protocol (private evidence) · [Full tables](U99_TABLES.md) · Causal analysis (private evidence) · Failure analysis (private evidence) · Equations (private evidence) · [Verification](U99_VERIFICATION.md) · Reproduction (private evidence)

## Decision

The study used all 16 historical networks, seeds 441100–441115, with all six orders of A, B and C. Each acquisition used 1,200 training encounters. Every learned skill was tested on 96 frozen encounters after each block. A measures an opening decision with delayed payoff. B has an alternating mapping with immediate feedback and scores its first decision. C requires an ordered cue relation. Earlier and incoming scores below average over 18 and 12 positions per seed, respectively. They exclude isolated learning. All trials count.

For advancement, one protection method using ordinary feedback had to reach 85% on **every** final skill in **every** order, lose at most five percentage points on any earlier skill at any stage and cost at most five points on any incoming skill versus the unprotected learner. The examiner could use earlier successful responses for diagnosis. No autonomous controller had this information.

| Learning condition | Earlier skills | Incoming skills | Lowest final mean | Largest earlier loss | Largest acquisition cost |
|---|---:|---:|---:|---:|---:|
| Original | 79.45% | 88.42% | 64.52% A in ABC | 24.28 pp | 0.00 pp |
| Examiner veto | **84.70%** | 82.44% | 62.83% B in CAB | 6.64 pp | 27.15 pp |
| Examiner redirection | 83.81% | 84.33% | 68.95% B in ACB | 10.81 pp | 21.55 pp |
| Random suppression | 81.24% | 88.85% | 70.31% A in ABC | 18.49 pp | 1.37 pp |
| Uniform reduction | 80.58% | 86.96% | 70.64% A in ACB | 18.16 pp | 8.20 pp |
| Examiner timing correction | 83.03% | **92.59%** | 67.06% B in BCA | 22.98 pp | 1.04 pp |
| Timing correction with veto | 84.53% | 82.95% | 50.91% B in ABC | 22.79 pp | 38.80 pp |

Timing with veto uses timing alone as its comparator. Event, grouped U9.1 and U9.3 recorded 79.99%, 78.31% and 78.54% on older skills, respectively. See the 330 condition and skill measurements (private evidence), all ten conditions (private evidence) and individual outcomes (private evidence). The original, veto and redirection conditions were identical at isolated acquisition, with A at 88.80%, B at 90.04% and C at 87.11%. After training on all three, the veto met the final accuracy requirement in 0/6 orders and redirection in 1/6. Only 1/16 individual veto networks and 0/16 redirection networks satisfied all three numerical conditions across orders.

![Frozen accuracy, with 95% intervals](U99_PERFORMANCE.svg)

## What the statistical evidence supports

Relative to ordinary learning, the veto raised earlier-skill accuracy by **5.25 points** (95% paired bootstrap interval 3.41 to 7.17, 15 wins and 1 loss, Holm-adjusted sign-test p = .0228). The improvement versus random suppression was 3.46 points [2.12, 4.88], adjusted p = .0391, and versus uniform reduction 4.12 [2.71, 5.64], p = .0228. The comparison with U9.3 was +6.16 [3.40, 9.10], p = .1631. That comparison did not meet the corrected threshold.

The veto changed incoming accuracy by −5.98 points [−10.30, −2.24], adjusted p = .7019. Mean final weakest-skill performance changed by −0.73 [−6.16, 4.36], p = 1. Redirection improved average retention by 4.36 [2.70, 6.16] versus ordinary learning, p = .0228. The order-specific failures independently violate the locked requirements. Bootstrap intervals describe mean differences and are pointwise. The 45 corrected tests concern the balance of paired signs. All estimates and tests (private evidence)

## Why protection failed

In C → A → B, five veto networks scored below 50% on B. During B they used only banks already visited during C or A. They blocked 42,640 of 46,294 genuine error updates. We retrained B from exactly the same protected C → A states with the same environmental draws. Lifting the veto raised B from 62.83% to 90.04% while the earlier mean fell from 86.59% to 77.67%. Redirecting from those states gave 89.58% for B and 84.11% for prior skills. This follow-up isolates a causal contribution of the B update policy. It does not change the all-order result.

![B acquisition in each matched pair](U99_SAME_STATE.svg)

The examiner measured the probability of old responses on stored neural activity. It could not perfectly predict later closed-loop damage. Even true immediate damage often disappeared as learning continued. Also, 620 paired openings gave the network exactly the same experience and state while one world still owed feedback and the other had already signaled failure. An immediate local distinction is impossible for those pairs. See the first-loss ledger (private evidence), same-state interventions (private evidence) and limits of inference (private evidence).

**Scope.** This was a historical causal diagnosis. The stop rule leaves autonomous implementation, fresh 16-seed testing, new timing conditions, six-task mixed learning, transfer, and the 100 + 20 cohorts unopened. No claim of generalization or a solution to continual learning follows.
