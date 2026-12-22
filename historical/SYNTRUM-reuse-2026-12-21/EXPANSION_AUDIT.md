# What the controller computes

[Native implementation](experiments/expansion.c) · [Python implementation](syntrum/expansion.py) · [Trial examiner](experiments/expansion.py)

## Neural and synaptic state

The sensory population is unchanged. Twelve spiking neurons receive four local receptor readings and integrate for three ticks with the historical adaptive shunt. Each pathway has four action-conditional logistic rate units. At a transition, the previous motor spike gates the corresponding unit. Its input is the previous four active receptor channels and a bias. A pathway has 52 predictor coefficients and 30 active connections from the 12 sensory firing fractions to four shared escape-rate motor neurons. One shared reward predictor has 16 coefficients. k active pathways therefore have 16 + 82k trainable scalar values. Four extra rate units and 82 coefficients are activated at each birth. The rate units are functional, with an output that changes routing, motor activity and learning. There are no additional spiking sensory or motor cells and no biological cell generation.

Let x be the twelve current sensory spike fractions and c the preceding receptor pattern. Let a be the preceding motor command. The only prediction target is y, equality of consecutive receptor patterns. It can occur without a collision. Each recruited predictor computes

    p_k = sigmoid(b_ka + sum_i V_ka,i,c_i)
    L_k = y p_k + (1−y)(1−p_k)
    m_k = (.9998 r_k + .0002/K)(.01 + .98 L_k)^.85
    r'_k = m_k / sum_j m_j
    rho_k = (r'_k)^3 / sum_j (r'_j)^3

K is current active width. Initial shares are .98 and the rest split .02 equally. Early extra fixed predictors have small independent random initial coefficients to avoid a permanent tie. There is no permutation input. Update active predictor synapses and intercept by .28 rho_k (y−p_k)/(1+seen_k/900), with coefficient bounds ±6, bias bounds ±4. seen adds rho. The denominator is one in unprotected controls. Routing and averaging are designed numerical operations. The units learn their likelihoods online.

## Growth

For each active pathway accumulate

    E_k ← clip(.98 E_k + min(1.5, −log(.01+.98 L_k)) − .49, 0,24)
    pressure = min_k E_k + 1.8 R + 1.1 U + .8 S + 1.2 P

R tracks a repeated command with negative feedback (EMA rate .09). Even an ordinary step costs .03, so this imperfect proxy includes some successful movement. U tracks one minus peak route share (.08). S is clip(1−20 times the difference between fast and slow experienced reward, 0,1), with EMA rates .03 and .003. It measures stagnating outcomes only indirectly. P tracks the prior weighted likelihood shortfall (.18). The global minimum pools information from competing populations. This is locally generated experience with a shared competition signal, not a strictly single-synapse computation.

When all predictors have more than 320 accumulated responsibilities, minimum E exceeds six and pressure exceeds nine, open one dormant pathway if the pool permits. Give it initial transient route mass .98, shrink existing shares to .02 in total, clear eligibility and excesses, and copy only the current first-bank contact locations. Its motor and predictive weights start at zero. The new path has no prescribed mapping. The .98 exploratory prior is a designed recruitment bias. The first bank supplies a topology template without copying its policy. The operation can repeat within a rule or fail to occur. Recruitment cannot remove earlier banks. The hard limit is eight active pathways.

## Motor learning, maintenance and causality

Motor potential is the sum of x times the route-weighted motor matrices scaled by the prior controller's error-dependent attenuation. Four exponential first-spike clocks compete. The winner alone issues a command. The centered motor score is multiplied by activity, route share and attenuation. Each transmitting contact keeps an eligibility trace with decay .6. A signed reward prediction error changes weights by .38 times the error and eligibility, divided by 1 + cumulative route-weighted positive reward / 450. Clip at ±5. Protection in this experiment slows changes, it cannot guarantee retention.

When a pathway has over .9 routing share, accumulate an EMA of the absolute instantaneous score for potential contacts at rate .012. After 1,024 such decisions, consider dropping the smallest |W| plus demand and opening the absent contact with greatest demand. Exchange requires a drop score below .12 and growth demand above .002. Both contacts and traces reset to zero. A removed site can become eligible again. Previously used pathways are not recycled wholesale. This is dense candidate monitoring, not an event-driven sparse speedup.

The native implementation computes competition and growth in lines 14–73, motor selection in lines 74–90 and adaptation in lines 91–133. The examiner consumes the physical mapping only after the command at line 160. Persistent memory is byte-compared after each frozen decision at line 174, with route, deficit and surprise allowed to evolve. Before and after SHA-256 also covers fixed sensory definitions. The serialised state stores the reserve even when inactive. Native persistent storage including activity is 1,634 doubles or 13,072 bytes, plus 192 bytes shared cell definitions. This excludes stack scratch space, input streams and diagnostic logs.

The original Python path uses unchanged Persistence for two banks. Its separate extension inherits the original sensation, reset and escape-rate motor race. It computes the full instantaneous score for monitoring, with the distinct active mask applied to each pathway's trace. The original World.step supplies feedback. Probe hashes use the historical protected-state check after each episode.

## Controls and scope

The ratio of active work is a pathway-operation measure, counting one routed motor computation and one predictor computation when a preceding observation exists. Fixed-eight compute controls get a matched number of those operations per block, with fewer training interactions. The cap, terminal parameter and full-exposure controls address different questions. Equal trainable scalar counts do not imply equal optimizer history or equal physical memory. All native controllers reserve the same fixed maximum buffer. The scheduled and random variants use the same growth primitive and exposure as the adaptive controller but different event schedules. Neither control receives a task ID. The accuracy of these claims is limited to the tested schedules, mapping family, random starts, learning law and activation bound.
