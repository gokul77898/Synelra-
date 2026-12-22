# Circuit reuse | computation and limits

## What is designed and what is learned

The original two-bank Persistence and expansion sources retain their registered hashes. The new [C circuit](experiments/reuse.c) and [Python implementation](syntrum/reuse.py) use the same twelve spiking sensory neurons and four escape-rate motor neurons. Each command has a competing population of four rate activities, one for each possible source port. The 16 possibilities exist before learning. A pathway for a whole task is never allocated. Several commands may attend to the same port. The code neither enumerates permutations for the network nor imposes a one-to-one assignment.

This is a strong engineering prior. The sensor format groups three categories per port and the controller assumes a motor's consequences can be explained by a port. Each receptor population drives all four motors and the same category coefficients are used across ports and actions. This exploits symmetry across the navigation tasks. The controller never receives a direction associated with a command, a correct action, category utilities, position, the goal, test score or a change signal. No known sign or meaning for a category is given. Tying, likelihood normalization, gain control, eligibility and thresholds are designed calculations. The action itself comes from stochastic neural competition. The results do not imply open-ended growth or transfer beyond this family.

## Sensory prediction and competition

For previous motor a and prior receptor category c_j at port j, the shared sensory predictor has three trainable logits b initially zero. The only target y is whether all four raw receptors remained the same. This is an imperfect predictor of blocked movement. With r initialized to 1/4, the full update in lines 12–36 is

    p_j = sigmoid(b[c_j])
    L_j = y p_j + (1-y)(1-p_j)
    r'[a,j] ∝ (.999 r[a,j]+.00025)(.01+.98 L_j)
    Δb[c] = .06 sum_{j with c_j=c} r'[a,j](y-p_j)
    g = min(1,1.25 (max_c sigmoid(b[c]) - min_c sigmoid(b[c])))

Normalize only the active motor row. Bound b to ±6. Recent surprise averages the prior-weighted likelihood shortfall at rate .18. Raw receptor patterns supply the same persistence observation as in the expansion baseline. Gates use all categories symmetrically. There is no update across an episode boundary. Route activity carries between episodes, including within frozen tests. It encodes recent evidence and is part of the working memory needed to interpret the results.

## Motor output and structural state

For receptor spike fraction x_i, port j=floor(i/3), and category c=i mod 3, each motor receives

    V_m = scale sum_i x_i [(1-g) D_im + g r[m,j] (W_c + R_im)]
    rate_m = exp(V_m)

The historical deficit and surprise regulator controls scale. The smallest exponential latency wins (lines 38–56 and 93–100). Only after this race does the examiner apply a hidden permutation, update the simulator and compute reward (101–114). Only the four receptor readings, the previous motor activity and experienced scalar feedback enter the learned dynamics. The scalar reward predictor is linear on current sensory activity and previous motor activity with learning rate .045.

D starts with the original 30 random sparse contacts and W and R start at zero. Each motor score x_i scale (onehot_m − probability_m) is weighted by 1−g for D and by g r[m,j] for W and R. Sum contributions to each W over all copies. Traces decay by .6. Add eligibility times signed reward prediction error times .38, .24 and .12 respectively. Clip D and W to ±5 and R to ±3. Each optional R site opens only after its accumulated x_i g r[m,j] reaches 25 (lines 58–79). It then receives real updates. This is permanent activation of reserved contacts. No new cells, circuits, arrays or task records are created. The locations and timing of effective connections, output preferences and routing distributions follow experience. The full 48-site scan stays dense.

A controller has 16 reward coefficients, 30 direct weights, three sensory logits, three shared output weights and up to 48 residual coefficients. The 48 tied output sites count separately for projection counts. They share three adjustable scalars. Reserved native state has 280 doubles, 2,240 bytes including masks, usage and transient routing. Historical native expansion reserves 1,634 doubles including dormant space. Both use 192 common bytes of fixed sensory definitions, temporary stack buffers, episode state and a guard copy in the simulator. For example, the new eligibility arrays use another 792 temporary bytes. RSS also includes Python arrays and log compression. These numbers do not estimate biological synapse cost. The original Python class inherits unused arrays from its parent. It is used for verification and the delayed task, outside native memory comparisons.

## Examiner checks and limitations

[Study](experiments/reuse.py) lines 25–67 define initialization, hashes and streams, 70–90 define the paired transfer tasks, 92–217 implement interventions and scoring. The physical rule only maps an already selected command. Frozen tests preserve the first 262 doubles plus sensory definitions. Native checks compare every decision (line 116) and use SHA-256 across calls. Only routing, deficit, surprise, current episode firing and simulation RNG may advance. In Python the protected-state digest covers the separate direct matrix as well as the pooled and residual weights, learned predictor, usage and active mask. The inherited weight array is recomputed scratch space. The reference uses the original World.step, sensation, RNG and frozen hash. Delayed trials use the historical response and delay functions, with gaps 3/5/6 in training and 4/7 in testing. Only the last command is reinforced. No within-trial command has intervening feedback to update the persistence predictor. That assay tests the direct path.

Equal active counts are matched by the examiner after the primary run using random contact identities, identical exposure and a separate fixed training trajectory. The all-open network evaluates the same dense loops with the same reserved parameters. Branches differ in writes, CPU and possibly active contacts. Fixed four matches only predictive evaluations. The historical no-pruning and error-only contrasts are complete controller interventions. Error-only changes several thresholds. Forced growth is applied by the examiner in a separate diagnostic branch, never in the main trajectory. It both resets evidence and changes initial routing.

The unregistered supplemental scripts are separate from the locked experiment. The shuffled control changes only training credit in a separately compiled diagnostic library using the previous episode's 24 observed rewards in random order, with zero motor and critic error for the first episode. Sensory prediction still learns. The world and all test returns use the original payment rule. This control changes both timing and correspondence. Donor swaps use the next seed cyclically regardless of performance. Selecting failure cases afterwards precludes confirmatory inference. Initial development included a failed multiprocessing launch from standard input and a verifier summary error for an empty reference arm. Their logs are preserved. Running from an importable module and skipping absent arm summaries fixed both.
