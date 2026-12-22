# Statistical plan for experience-based memory protection

The experimental unit is a seed. Use 181000–181002 solely for development and 182000–182099 for the final comparison. Keep every completed seed, including negative returns. Stop on a failed integrity check, preserve the failure and record any correction. Follow the same seed across controllers, frozen probes, delay trials and offline branches. Neither episodes nor repeated probes count as independent agents. The intervention diagnostic has a separate protocol and multiplicity family. Its estimates do not select or calibrate the final controller.

## Controller endpoints

For A → B → A → B → C → A, index completed stages from zero. Before any retraining on each returning rule, evaluate A after stage 1, B after stage 2 and A after stage 4. R is mean frozen autonomous return per 24 decisions over those cells. H repeats them with just the two motor weight banks restored from their earlier trained checkpoints. D = H − R is signed motor deterioration. D can be small if the earlier banks were poor. Report R and H beside D. Also report first and last trained A returns.

Use positive-return episode fraction for acquisition because navigation has no supplied correct command. Average it over held episodes immediately after first B and first C. Report B, C and raw acquisition returns as well. Reversal is actual mean episode return in the first four episodes after each of the three A↔B switches. Delayed acquisition averages frozen diagonal cue accuracies after training on each of the two skill sets. Delayed retention is first-set accuracy after second-set training. Require preservation within two percentage points for acquisition fraction, delayed acquisition and delayed retention. A failed preservation test does not establish equivalence.

### Controller family

Use one Holm family of 72 tests.

* Test positive R and positive D for each of ten distinct behavioral conditions. They are original, independent importance, Online EWC, Synaptic Intelligence, uniform, reward, surprise, successful, interference-sensitive and proposed reactivation. Require the matched no-write arm to exactly reproduce independent importance on the behavioral endpoints for every seed. Show both sets of costs. The same behavioral comparison appears only once in inference.
* For proposed reactivation against each of original, independent importance, Online EWC, Synaptic Intelligence, uniform and interference-sensitive replay, test seven paired contrasts. Test R gain, reduction in D, at least halving D, reversal gain, and the three preservation endpoints. R and reversal contrasts use candidate minus reference. Reduction uses D_reference − D_candidate. Halving uses 0.5 D_reference − D_candidate. Each preservation test uses candidate minus reference plus .02 in fraction units. Report unshifted changes separately. Joint success against a named reference requires positive candidate R, demonstrated reference loss and all seven contrasts in the favorable direction. Original is the historical reference for the 50% target. Report the other five independently without changing the reference after testing.
* For uniform, reward, surprise, successful and interference-sensitive replay, test R gain and D reduction against the matched no-write arm. Give changes in all other measurements as descriptive estimates.

When the mean D of the reference and all its bootstrap denominators are positive, report 1 − mean(D_candidate)/mean(D_reference) and its paired percentile interval. This ratio can exceed 100% when the signed difference reverses. The formal halving test uses the linear paired contrast.

### Offline family

Use a separate Holm family of ten tests. Test offline reactivation against sham, uniform replay, equal-compute continued training and random stimulation. Also test uniform replay against sham. Use paired post-intervention differences for old-rule and current-rule frozen return in each comparison. A benefit for old rules may coexist with a cost for current rules. Confirm that the sham old-rule mean matches the no-write R within 1e−10 for every seed. Report the signed change in stored-distribution KL divergence, the L1 change and CPU seconds descriptively. Better agreement with stored responses alone cannot demonstrate improved return.

## Inference and records

Use NumPy default_rng(1828400). Draw 20,000 resamples of whole seeds with replacement via multinomial counts, then 50,000 vectors of independent fair signs. Reuse these draws within a cohort. Report means, sample standard deviations and pointwise 95% percentile intervals. Inferential contrasts use two-sided paired sign-flip tests of the centered null contrast. Compute p as one plus the number of absolute flipped sums at least the absolute observed sum (within 1e−10), divided by 50,001. These tests assume independent seeds and sign symmetry under the null. Report paired d as mean contrast divided by sample standard deviation, undefined for deviations at or below 1e−12. Apply Holm correction separately to the two prespecified families. A positive claim requires a strictly positive lower interval endpoint and adjusted p below .05. A significant result in the opposite direction counts as failure. Development outputs serve as pipeline checks only.

Report per-trial process CPU, elapsed seconds, peak worker resident memory, explicit array bytes and compressed result size. Worker high-water marks can reflect earlier jobs in the worker. Total simultaneous system memory and power use remain unmeasured. Wall time and processor cost need not be identical when mechanism operations are matched.

[Analysis code](experiments/react_stats.py) checks cohort completeness, identifiers, finite endpoints, paired derived values and matched controls before writing. From the study root use the commands below after the indicated trial outputs exist. The last command recomputes the reports against the archived inputs without writing. Run under the same Python, NumPy and BLAS settings as the original study.

~~~sh
env/bin/python -m experiments.react_stats dev
env/bin/python -m experiments.react_stats final
env/bin/python -m experiments.react_stats final --check
~~~

The output folder is experiments/reactivation. Each cohort has a controller seed CSV, a separate offline seed CSV, a statistics JSON with a digest over all input trial JSONs, and a numerical Markdown table. The digest hashes the concatenated binary SHA-256 digests in the arm order in the code, in ascending seed order within each arm. The runner's archive checks cover the underlying neural records separately.
