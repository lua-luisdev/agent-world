# Release evidence packet (copy into the project)

Use only applicable rows; an unresolved required check is a blocker. Every result records actual evidence or the reason unavailable. This is not deployment permission.

**Scope:** change / current version / candidate commit and artifact / target environment and scope / risk / operational owner / QA reviewer / Product owner / approval channel.

**Plan:** actual test entry point / fixture isolation / touched dependencies, schema, events, clients / mixed-version compatibility / recovery objective and tested mechanism / flags, safe defaults and expiry / rollout cohorts and timing / critical journeys and telemetry dimensions / stop conditions and safe mitigation.

| Gate | PASS / FAIL / BLOCKED / NOT RUN / NOT APPLICABLE | Observed artifact, command, query/window or concrete reason | Owner / next action |
|---|---|---|---|
| Candidate provenance, project functional/security/legal QA | | | |
| Applicable cross-functional prelaunch risk controls (evidence IDs, owner and gap) | | | |
| Correct target/config; real runtime, isolated rehearsal | | | |
| Stateful version coexistence and migration/backfill | | | |
| Restore, rollback or forward correction incl. new writes | | | |
| Queue/provider interruption and bounded recovery | | | |
| Flag on/off/failure behavior | | | |
| SLI thresholds, sample/dwell, telemetry/alert delivery | | | |
| User-critical smoke and recovery rehearsal | | | |

**Stage record (repeat for each stage):** artifact/config / group and stable control / UTC window / signal definition/threshold / sample sizes and outcomes / anomaly or gap / recommendation (HOLD, STOP, EXPAND-RECOMMENDED) / operator authorization if applicable / actual action / next check.

**Synthetic example (not a real release):** pre-agreed minimum 100 eligible requests per cohort, maximum 2% candidate errors and at most +1 percentage point versus stable. Candidate 4 errors in 100, stable 1 error in 100 = STOP (4% > 2%, excess 3 points). Candidate 0 errors in 10 = HOLD (sample inadequate), even if both logs show no errors. Confirmed duplicate committed transaction = STOP even when traffic is sparse. A passing example is only one limited signal; it cannot authorize deployment.

**Closure:** actual version / production signals or limits / critical journey & invariant outcomes / residual risks and owner / incident or recovery timeline if applicable / retrospective actions and due date.

Run the offline illustrative gate with `python3 scripts/evaluate_canary_evidence.py templates/reliability/canary.example.json` from repository root. The inputs are fictional; basis points (bps) are 1/100 percentage point. The helper compares exact aggregate error rates to the example's pre-agreed absolute and relative ceilings, checks explicitly provided freshness/comparability/dwell and counts, and yields SIGNAL_PASS only for that narrow gate. It does not validate provenance, estimate statistical confidence, check latency, approve or perform any deployment.
