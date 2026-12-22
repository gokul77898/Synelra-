# Evidence and reproducibility status

This is a research-documentation release. Numerical values are transcribed from reported project experiments. It is **not** a reproducible computational release yet: the original source archives, checkpoints and raw artifacts are not present in this repository and have not been independently verified here. Do not treat these files as the original reports or the outputs of an actual rerun.

## Original artifact inventory (reported)

| Cycle | Expected research materials | Current repository status |
|---|---|---|
| U3 | U3_RESULTS.md, U3_ARCHITECTURE.md, U3_EQUATIONS.md, U3_INTERFERENCE_ANALYSIS.md, U3_FAILURE_ANALYSIS.md, U3_SOURCE.zip, runs, U3_NEXT_RESEARCH_DIRECTION.md | Not included |
| U4 | U4_RESULTS.md, U4_ARCHITECTURE.md, U4_TRAJECTORIES.svg, U4_INTERFERENCE.md, U4_TRANSFER.md, U4_SOURCE.zip, data4 | Not included |
| U5.1 | U51_RESULTS.md, U51_METHODS.md, U51_PROTOCOL.md, u51-stats.csv, U51_SOURCE.zip, runs51, U51_REPRODUCE.md | Not included |
| U5.2 | U52_RESULTS.md, U52_METHODS.md, U52_FINAL_TABLES.md, U52_REP_TABLES.md, U52_PROTOCOL.md, U52_SOURCE.zip, runs52, U52_REPRODUCE.md | Not included |

The file names in this table identify the reported original artifacts for later archival. They are not links to existing files in this repository. The summary U52_RESULTS.md in this documentation is not the original raw report.

## Before releasing an executable research package

1. Gather and review original source archives and data/checkpoints, licenses, dependencies and third-party assets. Remove credentials, personal file paths and unrelated private material; do not distribute restricted data.
2. Record version/commit, exact dependency versions, command lines and hardware, compute and memory budgets.
3. Archive development, final and independent replication seed lists and predeclared criteria. Preserve all failure logs and original artifacts; never replace failed results silently.
4. Record integrity manifests and verification hashes; publish only confirmed hashes generated from the actual files.
5. Test a clean installation and run small smoke tests, then run the locked U5.2 protocol and compare numerical results within justified tolerances.
6. Verify frozen learning, label-removal and shuffled-feedback controls. Distinguish actual learned behavior from recorded event accuracy.
7. Report confidence intervals, effect sizes, multiple-comparison correction, all failed experiments and any corrections.
8. Include code, data or sufficient exact reproduction instructions, subject to author authorization and licenses.

No raw code, data or checkpoints have been published as part of the current documentation. No software license has been selected or asserted. Future replication is important before any broad claim or peer-reviewed submission.

## Publication readiness

A top-tier algorithm contribution requires a precise new mechanism, a matched comparison against relevant prior research, demonstrated retention and positive transfer, causal ablations, and reproducible evidence. Narrow diagnostic findings about when a small network cannot retrieve already learned information may support a more modest findings paper. No universal formal readiness score or acceptance probability is claimed.

[NeurIPS reproducibility and research checklist](https://neurips.cc/public/guides/PaperChecklist).
