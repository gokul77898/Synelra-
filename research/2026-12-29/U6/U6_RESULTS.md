# SYNELRA U6 · Context was available, but often lost the motor decision

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

**Do not promote U6. Keep U5.5 as the reference.** The redesigned controller passed 3 of 10 registered comparisons on 16 fresh seeds. It developed a context signal that could influence behavior, but failed to improve overall reward or reliably protect prior skills. The 100-seed primary and 20-seed replication cohorts were withheld. No additional candidate was tuned.

Architecture audit (private record) · Information limits (private record) · Layer probes (private record) · Interference (private record) · All baselines and gates (private record) · Decision (private record) · Equations (private record) · Protocol (private record) · Reproduction (private record)

## What failed in earlier versions

1. **Some decisions precede the evidence.** The original random-order benchmark contains observationally identical first cues with incompatible actions. On delayed reward versus alternation, even an examiner granted all prior task identities and maps had an estimated 60.52% first-choice ceiling under the actual depletion process. This does not bound other skills or later decisions. Rescoring synapses cannot recover an absent cue.
2. **Shared associations interfere after training.** Across the 30 ordered skill pairs per seed, U55 independently acquired delayed reward at 96.35%. After another skill that fell to 73.96%. Restoring only its previous motor weights and mask recovered 86.41%. Transient restoration recovered 75.10%. The positive actions remained accessible to an offline readout. Other skills showed different patterns. Motor conflict explains part of the loss.
3. **Recognizing a situation did not reliably select its action.** U6 reused the existing memory allocation for a competitive context representation and connected it to the shared motor features. In 1,024 paired frozen decisions after real, informative histories, current cues were identical. An external linear probe decoded context from U6 state at 99.61%. Actual U6 first choices earned reward only 41.21% of the time, versus 42.77% on U55. These are distinct measurements.

![Context and behavioral use](U6_CONTEXT.svg)

On the saved paired trials, the shared part of the motor scores had 6.6 times the centered RMS magnitude of the context-bound part. The highest-scoring action stayed the same in 97.27% of fixed-state calculations when the bound term was omitted. In a separate real behavioral intervention, rotating learned contact blocks reduced opposing-pair success by 6.87 points [5.92, 7.78]. The circuit mattered, but it did not consistently resolve competing associations. The strength decomposition is exploratory and gives no basis for another gain adjustment.

## Did U6 improve learning?

|Outcome|U5.5|U6|U6 minus U5.5, 95% paired interval|
|---|---:|---:|---:|
|Original mixed score × 100|50.06|47.53|−2.53 [−3.60, −1.37]|
|Persistent mixed score × 100|48.79|48.40|−0.40 [−1.17, 0.33]|
|Persistent held cumulative reward|1,554.53|1,497.08|−57.45 [−84.25, −31.20]|
|Mean normalized forgetting × 100, lower is better|6.70|6.06|−0.63 [−1.63, 0.25]|

The mixed score is an equal-family composite. It is not a percentage of decisions correct. The persistent schedule reorders identical encounters into random runs. It preserves all rewards and provides no new input channel. U6 temporal recognition rose from 51.37% to 56.90% on that schedule. It lost ground on the five other mean scores. These per-task differences are exploratory.

![Original and persistent mixed behavior](U6_BEHAVIOR.svg)

In the separate opposing-map test, U6 learned above its untrained 26.01% and reached 48.40%. It did not clear the 55% gate. Accuracy at switches was 39.34%. After C training it retained only 38.54% on the original pair. C itself reached 60.55%. In the longer-delay transfer probe U6 with prior experience averaged 39.84% versus 30.76% for fresh U6. Performance after prior experience fell from 41.93% early to 37.11% late, and trailed fresh U55's 64.42% overall. This narrow contrast does not demonstrate broad positive transfer.

The three passes were the rotation intervention and superiority over the two compact conventional controls on the persistent mixed score. U6 did not clear the ordinary-eligibility comparison. The coherent-history probability advantage over swapping recurrent context was 4.80 points [2.91, 6.91], but only 12 of 16 seeds exceeded the 1-point margin. Its multiplicity-adjusted sign-test p was 0.269. The registered sign test and the bootstrap mean interval address different estimands. Full tests (private record)

## Verification and limits

* All 2,148 parent manifest entries passed. The raw evidence (private record) includes the reconstructed historical histories, matched trajectories, checkpoints, intervention scores and activation samples. No historical archive was copied into the new source package.
* Every U6 mixed training trajectory on both schedules reproduced the complete learned and transient state from sensations, previously delivered scalar feedback and matched randomness with hidden rows and task codes removed. This verifies that direct label access was unnecessary. It does not rule out inferences from legitimate sensory regularities.
* The audit (private record) checked all 16 seeds, 960 sequential branches across both models, held scores, restoration results, checkpoint hashes and corrected tests. The clean rebuild (private record) repeated a full seed check and reproduced the tables and figures from saved records. This is internal reproduction.
* Apple M2 with 8 GiB RAM, three workers. The fresh cohort took 124.08 seconds wall time and 332.33 CPU seconds in aggregate. Maximum reported process RSS was 169,754,624 bytes. This is not aggregate machine memory. Verification added 15.89 seconds wall time. Preparatory runs, reports and packaging are separate. No energy efficiency claim.
* The candidate changes several linked readout components at once. The study cannot attribute its losses to one code change. Development decoding overestimated U55 generalization. The oracle has private states and more capacity. The conditional readouts diagnose access to known rewarded actions only. The full benchmark remains partially observable.

The next defensible research question is whether a decision rule can respect evidence already present in the context representation without suppressing a useful conflicting association. The preregistered stop prevents another design or tuning cycle here. The existing diagnostic can be rerun using the private reproduction instructions.

U6 source (private record) · Implementation changes (private record) · Manifest (private record) · Paired contrasts by seed (private record)
