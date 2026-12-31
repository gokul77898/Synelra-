# SYNELRA research update · U9.6–U11.3

**December 31, 2026 · Diagnostic research, not a validated continual-learning system.** Eleven completed research cycles are added here, with original reported results, statistical tables, verification summaries where available, and experimental figures. No new source code, implementation diffs, methods archives, raw checkpoints, scripts or logs are released. Local research reports were reviewed; numerical outcomes are preserved. Privileged examiner interventions are distinguished from autonomous performance.

## Latest evidence

U11.2 is the current reference. In the reported 16-seed diagnostic, related prior knowledge improved D acquisition at matched exposure: 956 actions to criterion versus 2,325 fresh and 1,894 unrelated. Fixed-budget cumulative reward improved against both controls after multiplicity correction. The same final frozen checkpoint per history retained A/B/C/D at respective mean scores of 91.02%, 90.13%, 91.21% and 90.72%; 92/96 histories scored at least 85% on all four. Only 1/16 seeds satisfied every strict requirement across all six orders. No large-scale independent replication was run. U11.3 shortened retrieval latency but increased retention failures; it is not promoted.

## Research records

| Cycle | Result and limitation | Public evidence |
|---|---|---|
| U9.6 | Premature punishment was confirmed; examiner timing correction improved delayed feedback but did not recover all skills. No autonomous controller. | [CURVES](U9.6/U96_CURVES.svg) · [RESULTS](U9.6/U96_RESULTS.md) · [TABLES](U9.6/U96_TABLES.md) · [VERIFICATION](U9.6/U96_VERIFICATION.md) |
| U9.7 | Examiner-assisted routing and restoration improved retention; skill-specific privileged restoration is not autonomous success. | [FINDINGS](U9.7/U97_FINDINGS.svg) · [ORDERS](U9.7/U97_ORDERS.svg) · [RESULTS](U9.7/U97_RESULTS.md) · [TABLES](U9.7/U97_TABLES.md) · [VERIFICATION](U9.7/U97_VERIFICATION.md) |
| U9.8 | Preventing evidence decay worsened adaptation; retrieval failure and motor damage remain separate. | [OUTCOMES](U9.8/U98_OUTCOMES.svg) · [RESULTS](U9.8/U98_RESULTS.md) · [TABLES](U9.8/U98_TABLES.md) · [TRANSITION](U9.8/U98_TRANSITION.svg) · [VERIFICATION](U9.8/U98_VERIFICATION.md) |
| U9.9 | Examiner protection raised earlier-skill accuracy from 79.45% to 84.70%, but reduced new-skill acquisition to 82.44%. | [PERFORMANCE](U9.9/U99_PERFORMANCE.svg) · [RESULTS](U9.9/U99_RESULTS.md) · [SAME_STATE](U9.9/U99_SAME_STATE.svg) · [TABLES](U9.9/U99_TABLES.md) · [VERIFICATION](U9.9/U99_VERIFICATION.md) |
| U10 | Informed evidence-seeking could distinguish ambiguous histories; autonomous exploration was not established. | [PERFORMANCE](U10/U10_PERFORMANCE.svg) · [RESULTS](U10/U10_RESULTS.md) · [RETRIEVAL](U10/U10_RETRIEVAL.svg) · [TABLES](U10/U10_TABLES.md) · [VERIFICATION](U10/U10_VERIFICATION.md) |
| U10.1 | Autonomous probing did not beat immediate learning or matched random exploration; update attribution was frequently unrelated to the probe. | [CURVES](U10.1/U101_CURVES.svg) · [RESULTS](U10.1/U101_RESULTS.md) · [TABLES](U10.1/U101_TABLES.md) |
| U10.2 | Filtering irrelevant movement yielded negligible improvement; long-horizon examiner gained 1.37 points over immediate learning, but the gate failed. | [CURVES](U10.2/U102_CURVES.svg) · [EFFECTS](U10.2/U102_EFFECTS.svg) · [RESULTS](U10.2/U102_RESULTS.md) · [TABLES](U10.2/U102_TABLES.md) |
| U11 | ABC means exceeded 85% in all orders; learning D collapsed C to 29.98%. Prior experience did not accelerate D. | [ORDERS](U11/U11_ORDERS.svg) · [RESULTS](U11/U11_RESULTS.md) · [TABLES](U11/U11_TABLES.md) · [TRANSFER](U11/U11_TRANSFER.svg) |
| U11.1 | Alternative pathway allocation improved C retention from matched 31.07% to 83.40%; related knowledge still slowed D. | [RESULTS](U11.1/U111_RESULTS.md) · [RETENTION](U11.1/U111_RETENTION.svg) · [TABLES](U11.1/U111_TABLES.md) · [TRANSFER](U11.1/U111_TRANSFER.svg) |
| U11.2 | Related ABC experience required 956 actions for D versus 2,325 fresh and 1,894 unrelated; 92/96 histories retained all four above 85%. Strict gate failed. | [RESULTS](U11.2/U112_RESULTS.md) · [RETENTION](U11.2/U112_RETENTION.svg) · [TABLES](U11.2/U112_TABLES.md) · [TRANSFER](U11.2/U112_TRANSFER.svg) |
| U11.3 | Related transfer persisted (856 actions vs 2,044 fresh); retrieval sped up, but retention declined to 67/96 vs 88/96 matched U11.2. Keep U11.2 as reference. | [RESULTS](U11.3/U113_RESULTS.md) · [RETENTION](U11.3/U113_RETENTION.svg) · [SWITCHING](U11.3/U113_SWITCHING.svg) · [TABLES](U11.3/U113_TABLES.md) · [TRANSFER](U11.3/U113_TRANSFER.svg) |

## Remaining objectives

Distinguish an ordinary error from a change in environment, retrieve compatible stored knowledge without switching prematurely, preserve acquisition and positive transfer, pass the locked retention and mixed-task criteria, isolate a structural-rewiring benefit, and independently replicate. U11.4 is proposed, not a completed result.

[Earlier evidence through U9.5](../2026-12-29/README.md) · [Publication provenance](PROVENANCE.md)
