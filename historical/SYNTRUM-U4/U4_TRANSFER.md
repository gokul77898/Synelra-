# Transfer across unfamiliar mappings

[Full curves, trial counts, misses and paired intervals](U4_TABLES.md#transfer-to-e)

E is a context-dependent decision problem and H a two-step cause-and-effect problem, both outside the six-task curriculum. The related prior uses 480 episodes on a version with two motor associations exchanged. Two mappings remain shared. The uniform-action control learns from the same prior while sampling randomly, using a uniform distribution in the eligibility residual. The unrelated prior is brightness discrimination with matched exposure. The mixed prior is the much longer historical curriculum and is reported separately. Fresh has no prior.

First is the actual first target training episode, including any feedback within that episode. Zero shot is a separate frozen 96-episode shifted probe before target training. The first training observation alone cannot be scored against a hidden correct answer. Speed is earliest .50 shifted score at 80-trial checkpoints, timeouts charged 481. Branches continued to 480 to preserve learning curves. Actions count only through the measured first hit or timeout. E has eight active decisions per training episode and H two.

| Target / prior | First | Zero shot | Capped trial | Actions to stop | Misses | At 480 |
|---|---:|---:|---:|---:|---:|---:|
| E fresh | .299 | .249 | 395.43 | 3162 | 23 | .535 |
| E related | .390 | .341 | 391.83 | 3130 | 63 | .474 |
| E unrelated | .290 | .245 | 436.44 | 3488 | 44 | .505 |
| E random actions | .344 | .333 | 375.88 | 3002 | 68 | .496 |
| E mixed | .263 | .246 | 480.99 | 3840 | 99 | .396 |
| H fresh | .120 | .128 | 212.00 | 424 | 0 | .853 |
| H related | .580 | .579 | 93.60 | 187 | 0 | .874 |
| H unrelated | .120 | .129 | 219.20 | 438 | 0 | .842 |
| H random actions | .600 | .548 | 83.20 | 166 | 0 | .906 |
| H mixed | .130 | .115 | 449.67 | 898 | 87 | .250 |

Related training helped first performance relative to fresh on E by 9.1 points [4.3, 13.9] and H by 46 points [35, 57]. On E the mean speed gain was only 3.6 trials [−29.3, 35.7] with 40 more misses. A low capped mean can hide many failures alongside early hits. On H the gain versus fresh was 118.4 trials [106.4, 129.6], Holm p=.00259. The uniform-action control reached the threshold sooner on average and the difference against it was inconclusive. It also acquired useful associations. The related prior did not clear the preregistered speed criterion against all controls on either target.

The mixed prior impaired acquisition relative to fresh by 85.56 trials on E and 237.67 on H, both adjusted p=.00259. Favorable transfer between partial remaps cannot be generalized to six unrelated skills. No time-to-threshold estimate implies persistence after reaching it.
