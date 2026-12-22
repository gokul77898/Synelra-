# U5.2 · Memory continuity and delayed credit

[Protocol](U52_PROTOCOL.md) · [Collection correction](U52_CORRECTION.md) · [Neural loop](loop52.hpp) · [Synapses](brain52.cpp) · [Environments](lab52.py) · [Experiments](trial52.py)

## What was actually wrong in U5.1

In experiments/diversity.cpp lines 41–42, 66–67, temporal recognition C depends on two observations and the last response. Delayed reward D instead scores the first action and pays on the last event. The mapping is permuted separately for every seed. The network has no access to the permutation. In brain51.cpp lines 231–269 a motor race replaces the current motor indicator on every event. Lines 277–287 then sample the **current** motor response and features at positive feedback. There is no reference to the earlier decision. Replaying the integer reservoir replacement sequence from 100 historical archives reproduced every retained motor index. Of the 193 D entries, 51 matched the earlier output by value and zero referred to its actual timestamp. Thus the historical measurement was accurate. This is a temporal recording design defect. It does not imply all earlier synaptic credit was lost. Lines 289–310 carry a separate decaying eligibility trace.

The other failure concerns novelty. U5.1 learns the distance to the nearest of 192 observed ten-component patterns of three pooled sensory frames and prior feedback. Independent C training supplies one blank frame. A five-step C trial contains three consecutive blanks. At the fourth decision a novel triplet can produce an almost complete attenuation of active cue traces even when the current observation provides no contradicting content. The old attenuation multiplies stored activity and tags, so subsequent removal of inhibition cannot restore them. The frozen event interventions test this explanation without adjusting the controller to position four.

## Same-size implementation and limits

The runner preserves the U5.1 OPEN kernel as an independent library. Every C reference training trajectory checks the common state for exact equality with that library. U5.2 reclaims the unused U5 distance bank (48 × 9 centers plus 48 counts). That distance was overridden by the later 192-center bank in U5.1. Its six history values are still maintained. The recovered 480 doubles contain four 59-double event traces indexed by motor output, one evidence value and 243 unused slots. Memory sizes are enforced by static assertions. Learned state now contains 25,632 doubles, transient state 4,549. Total remains 30,181 doubles plus 192 fixed projection values, 242,984 bytes. There are still 12 spiking sensory cells, 980 engineered features, four motor races, 3,606 live contacts out of 3,920, an unchanged 64-entry retrieval bank and the original bounded turnover rule. The new traces are transient activity. They have no learned parameters. Features, competitive centers, reservoir lookup and motor races are conventional numerical mechanisms. There is no backpropagation or claim of a fully spiking motor layer.

The policy observes four ports through the same three-tick spiking integration and predicts the next rates from earlier activity and the selected motor output (brain52.cpp lines 23–38 and 117–136). It computes context, temporal features and the race using lines 137–252. The OPEN loop never calls listen. It passes no horizon, trial counter, transition indicator or rule id to neural computation. The data arrays are shared only with the examiner. In loop52.hpp lines 114–124 neural selection and assignment occur before the environment computes the consequence. The custom examiner alone reads a past event index and the hidden payout condition. A replay replacing all private targets with observed payments tests whether hidden columns affected action selection. All probes start with complete copies of the acquired activity and weights. There are no resets between encounters or at the training-to-evaluation transition. The examiner clones checkpoints for comparisons. Within each frozen decision a byte comparison guards persistent state. Before and after each probe a SHA-256 guard also covers the projection.

## Continuity equations

Let X be total across-port variance in binary firing indicators summed over the 12 cells, I = X/(X+.15), e prior smoothed prediction MSE, r current residual MSE against the clipped predictor, d nearest sensory pattern squared distance, and clip a clamp to [0,1]. H is the U5.1 running surprise, Z an additional transient.

    x = r / (.025 + e)
    g0 = clip((d/(1+12e) − .065)/.06) / (1+H)
    H_next = .8 H + .2 clamp(x−1, 0, 2)
    c = I clip((x−.65)/1.2)
    Z_next = .7 Z + .3 c
    g = clip((.5 g0 + .72 c + .45 Z) I / (1 + 2e))

The existing motor-activity precondition on g0 remains. The factors are designed. The residual is an uncertainty proxy. A high c means sensory contrast and prediction disagreement, not semantic contradiction. Z and H use their previous values for the current decision. A switch alarm means g above .5. Continuous effects can occur below that threshold.

The disabled control uses zero attenuation. The reversible control reads both traces with gain 1−g0. The selective variant inhibits the first trace where cells are silent and the second where active. The combined controller applies that mask with g. The random control rotates the mask by a fresh random offset, preserving how many channels are inhibited given the current frame. The unsuppressed write from the old temporal vectors a and b, pool P, current transformed features f and v=X/(X+.12) is

    a_next = clamp(.998 a + P f, −1, 1)
    b_next = .998 (1−v) b + v f

This prevents the read inhibition from directly erasing stored traces. Gate activity, feedback and density may still change. The two-timescale control changes those two coefficients to .9997 and .95 with reversible read. Compare it with reversible to isolate the added timescale. Separate frozen interventions use g0/(1+16e), clip(.45 g0+1.25 Z), or g0 c with the original storage dynamics. All use identical C checkpoint clones. Random schedule relocation, omission or isolation of an event are examiner-only interventions and are never policy inputs in regular runs.

## Temporal credit

At every motor decision record the 36 sensory and temporal motor features, 12 gates, four race probabilities p, four output indicators u, age and two eligibility magnitudes. Each action's current trace is a candidate to be overwritten by the latest event for that same action. Fresh priority is .015+I. Decay existing fast and slow priority by .90 and .998 per event. Replace the chosen motor's trace when fresh priority is at least its decayed mixture. Select the largest .25 fast + .75 slow score h across outputs. Use the present event if h ≤ .04. Use the winning event otherwise, before the reward arrives. The fast and slow controls use only their corresponding scores. The random intervention chooses a random occupied trace under the same trigger, with the same blend coefficient computed from h. The code enum DUAL is the slow-only control and RETRO is the dual-rate intervention. This is a recency and sensory salience hypothesis. No trace is labeled as causally correct by the learner.

For motor contact i,a, update the ordinary trace at every step using

    drive = f_i (u_a − p_a)
    E = .94 (1−density)/(1+novelty) E_previous + drive
    E_used = (1−b) E + b f_source,i (u_source,a − p_source,a)
    b = .70 min(1,h) if h > .04, otherwise 0
    W_next = clamp(W + .043 R E_used/(1+300 importance), −4, 4)

U5.1 can additionally attenuate E_previous before this recurrence. The original E is retained for the next step. Only the first 36 and 432 context-product features receive the retrospective mixture. The latter reconstruct .56 times the past feature and its stored gate. Other features retain ordinary E. Masked contacts do not transmit updates. Slow importance follows the same U5.1 local rule and the weight matrix remains plastic during training. Bank-only changes the key and response recorded at positive reward, leaving E_used equal to E. Update-only keeps the original bank recording. Both operate on current weights, so previously rewired contacts are not separately reconstructed. See brain52.cpp lines 253–307.

## Measurement limits

The clean grid has one spatially distinctive observation among blanks. Selecting the most salient recent event can identify that event without learning a causal model or the length of the delay. A finite sequence of stochastic motor choices still occurs at every intervening step. The distractor adds a second comparably salient input plus a separate random signed reward. Supplementary ablations remove these one at a time. Ordinary six-world returns are never modified. Delayed accuracy scores the initial action. Performance at long delays reflects training, the state carried from earlier trials, and the outcome assignment mechanism. A high first-action score alone cannot demonstrate maintenance of a cue until payment. Temporal C is the direct test of maintaining a cue to a later response.

The C missing-observation condition supplies no matching channel on any port in the middle frame. This differs from a legitimate all-zero input, which stimulates zero-valued channels. Noise replaces that frame with random ternary values. The conflicting cue points to a different port. True switches are transitions between different families in the continuous mixed stream. These are operational test conditions. No policy receives their categories.
