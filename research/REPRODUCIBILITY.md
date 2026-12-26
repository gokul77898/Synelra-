# Evidence and reproducibility status

This repository includes curated source snapshots, original reports and summary documentation from reported project experiments. This is not yet an independently reproduced computational release: the original archives, complete raw files and checkpoints are not public, and no clean computational replay was performed during publication. The summaries are not a substitute for the original reports.

## Original report and source index

| Cycle | Public curated source and reports | Original data |
|---|---|---|
| U3 | [Snapshot](../historical/SYNTRUM-U3/) · [Results](../historical/SYNTRUM-U3/U3_RESULTS.md) | Original source ZIP and runs kept private |
| U4 | [Snapshot](../historical/SYNTRUM-U4/) · [Results](../historical/SYNTRUM-U4/U4_RESULTS.md) | Original source ZIP and data4 kept private |
| U5 | [Snapshot](../historical/SYNTRUM-U5/) · [Results](../historical/SYNTRUM-U5/U5_RESULTS.md) | Original source ZIP and runs5 kept private |
| U5.1 | [Snapshot](../historical/SYNTRUM-U51/) · [Results](../historical/SYNTRUM-U51/U51_RESULTS.md) | Original source ZIP and runs51 kept private |
| U5.2 | [Snapshot](../historical/SYNTRUM-U52/) · [Results](../historical/SYNTRUM-U52/U52_RESULTS.md) · [Reproduction instructions](../historical/SYNTRUM-U52/U52_REPRODUCE.md) | Original source ZIP, runs52 and lag52 kept private |

The [historical source index](../historical/README.md) includes 17 experiment snapshots. The U5.2 guide states that the original source archive excludes runs52 and lag52; retain them separately for exact replay. The curated files deliberately omit binaries, raw checkpoints, logs, private manifests and certain other non-source artifacts. Personal absolute home paths in documentation were replaced with a portable placeholder. Original archive hashes apply to the original artifacts, not the curated public copy. No software license has been selected or asserted.

## December 26 documentation release (U5.3–U5.5)

[Public reports, methods, protocols, tables and figures](2026-12-26/README.md) cover the three subsequent local experimental cycles, each with 100 primary and 20 separate replication seeds. The recorded local preregistrations, corrected comparisons and integrity checks are described in each report. Complete original source archives, raw checkpoints and private evidence are not released here. The U5.5 report references final source ZIP and checksum manifest files which were not present in the inspected local directory during this publication; the methods, generated C++ file and results were present. This documentation is not an independently replayable artifact package.

## Before claiming independent reproducibility

1. Restore the original source archive and exact experiment evidence, including runs52 and lag52, and verify their recorded checksums.
2. Record version/commit, dependency versions, commands and hardware; the original U5.2 protocol used macOS ARM64.
3. Preserve development, final and independent replication seed lists, preregistered criteria, failed runs and corrections.
4. Test a clean installation and a development-seed smoke test, then run the locked U5.2 protocol and compare numerical results within justified tolerances.
5. Verify frozen learning, label-removal and shuffled-feedback controls. Distinguish learned behavior from recorded event accuracy.
6. Report confidence intervals, effect sizes, multiple-comparison correction, all failures and corrections.

## Publication readiness

A top-tier algorithm contribution requires a precise novel mechanism, matched baselines, demonstrated retention and positive transfer, causal ablations, and reproducible evidence. Narrow findings about when a small network cannot retrieve already learned information may support a more modest findings paper. No universal formal readiness score or acceptance probability is claimed.

[NeurIPS reproducibility and research checklist](https://neurips.cc/public/guides/PaperChecklist).
