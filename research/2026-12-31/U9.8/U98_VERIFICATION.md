# U9.8 · Evidence integrity and limits

> Public evidence excerpt: original local report; links to unpublished files are disabled. No independent rerun was performed for this release.

## Historical inputs

- The original four U9.7 rows reproduced using the archived library before intervention code ran. Full replay (private evidence) · Gate output (private evidence). The original time utility reported a restricted kernel clock statistic after recording elapsed time. We used the simulator runner's monotonic wall clock, process CPU clock and worker resource usage for cost measurements.
- The U9.7 precheck (private evidence) and postcheck (private evidence) match for all 148 entries. The U9.6 precheck (private evidence) and postcheck (private evidence) match for 228. The earlier precheck (private evidence) and postcheck (private evidence) match for another 1,428 entries in U9.5, U9.4 and U9.1. These checks overlap the broader archive check.
- Historical manifest scan (private evidence) verified 26,026 entries across 39 manifests, covering 56,235,132,844 bytes with no mismatch. Metadata check (private evidence) found no modification since the start log in 26,437 prior study files excluding .DS_Store. The remaining 411 files, including manifests themselves and older unmanifested files, lack matching prior entries at those paths. Their timestamps alone do not demonstrate byte identity.
- The protocol and time are fixed in protocol.lock (private evidence). The source and generated kernel are fixed in kernel.lock (private evidence). These records are local and unauthenticated by any external registry. The experiment used known historical seeds. No new advancement cohort was opened.

## Independent reconstruction

Scoring audit (private evidence) reconstructed the observation codes and environmental payoffs from actual choices, compared per-step reference and control data and verified checkpoint lineage. The scorer uses the historical tape generator. Independent statistical check (private evidence) recomputed all 84 paired effects from integer counts in per-seed rows, used direct resampling for the intervals and enumerated the exact sign-test null distributions. All corrected comparisons matched. The decision (private evidence) follows the historical protocol.

The observation-only replays used archived feedback after generating the original trajectories and verified choices under matched random draws. They do not test changed decisions against fixed future payoffs. The intervention comparisons use the environment in closed loop. The first nine decisions are instrumented with detailed neural variables. Longer trajectories use compact action, reward and pathway logs plus learning endpoint states.

## Clean reconstruction

The clean execution log (private evidence) records an independent compilation and rerun in an empty private sibling directory. The runner compiled the kernel extracted from the source overlay by regenerating it from pristine U9.7 source and comparing the lock. The intervention run there took 443.65 wall seconds and 1,624.76 worker CPU seconds, with peak reported single-worker RSS of 169,754,624 bytes. The original intervention cost is recorded separately in run.log (private evidence). These are measurements on this computer, with no controlled timing comparison. The worker measurements exclude parent memory and do not measure the sum of simultaneous peaks.

The clean build used the original historical simulator dependencies. The analysis and reporting scripts were added to that clean tree from the source archive after the intervention process started. Their outputs were compared independently of the locked simulation. This is deterministic reproduction on one machine. It provides no new independent seed evidence.

The clean run matched all 85,120 main arrays and 1,774 smoke arrays byte for byte, including the NumPy headers, for a total of 86,894. The smoke subset is redundant by design. All per-seed CSVs, historical reproduction, step traces, paired histories, audit summaries, effects, matrix, tests, seed rows, report tables, figures and stop decision matched. After comparison the disposable sibling created for this run was removed. The original source, logs and data remain here.

Package check (private evidence) compares each source member with its local original, checks document references and SVG structure, and checks the eight summary rows against the generated numerical files. SHA-256 manifest (private evidence) covers the final study files except the manifest itself and system folder metadata.
