# Production reliability and release evidence

Load this reference for a release review, changes to runtime/infra/stateful dependencies, rollout verification, or incident recovery. Attach evidence to the exact build and environment; do not claim a test was run when it was simulated or unavailable. It complements stack guidance and [QA performance verification](../qa/load-k6-and-performance-qa.md), not a substitute for functional, security, legal or store gates.

## 1. Scope, ownership and proportional effort

| Role | Responsible evidence |
|---|---|
| Backend/Frontend and stack engineers (CTO for cross-system risk) | Production-compatible artifact, config diff, migration/message/client compatibility, test rehearsal, recovery procedure and instrumented critical journey. |
| QA | Independent executed checks, isolation proof, negative and recovery cases, candidate/control comparison and missing evidence. |
| Product/PM | Impact and acceptable service thresholds, release timing/dependencies, named operational owner, user-impact and residual risk acceptance. |
| Executive Council | For strategic launch plans, identify operational assumptions, risk and funding needs; route execution to an actual owner. A simulated CTO review is not operational approval. |

For a low-risk change (e.g. isolated copy), reuse the project runbook and capture identity, test evidence, rollback/disable path, focused smoke and owner. For changes to schema, auth, payment, messaging, dependencies, shared infrastructure or a major user flow, require the applicable deeper checks below. Never introduce a platform, new telemetry service, feature-flag system, or recurring paid monitoring just to satisfy this reference; use project facilities where adequate. Mark inapplicable controls with a concrete reason. Unknown mandatory evidence blocks a readiness recommendation; external actions remain separately authorized.

## 2. Before deployment: candidate and recovery

Use a project-owned release packet, not private data in Agent World. The [copyable example](../../templates/reliability/release-evidence.md) gives minimal fields.

- Identify environment, region/tenant scope, candidate commit plus artifact digest/version, current deployed revision, build/config/schema versions, dependency assumptions, immutable pipeline evidence, risk and on-call/rollback owner. Confirm the target account and endpoints without exposing credentials; use the real production-like runtime, persistent services and configuration contracts in an isolated environment.
- For a stateful change, map API clients (including older mobile releases), database schema, worker/job payload and event versions, cache keys and flags: old app/new schema, new app/expanded schema, mixed workers/clients, new writes/old readers, failed or partial deployment, and rollback/forward-fix after new writes. Add compatible fields first; deploy compatible readers/writers, backfill in bounded resumable checkpoints, check data parity and lock/bloat impact on realistic disposable data, then retire legacy paths only after all consumers and supported rollback windows clear. Confirm migrations run once under appropriate coordination.
- Record recovery objectives (acceptable data loss and recovery time), tested restoration or recovery evidence, retention, and compatibility of the exact last-known-good artifact with the current data. A successful reverse migration on an empty database is not proof of safe rollback. Verify recovery using a disposable restored copy, never assume deleting a new column or restoring an old snapshot is safe after real writes; use a vetted roll-forward/reconciliation/compensating action when reverting would lose or corrupt data.
- Plan a flag only if useful: owner, safe default on evaluation failure, intended cohort and expiry/removal, behavior with stale config and both flag states, dependent workers and permissions. Disabling a flag is not a rollback of committed data or a security boundary.
- Plan a bounded rollout with named hold, expand, and stop criteria, sample/dwell windows, comparison cohort, escalation owner and safe mitigation per failure. If canary infrastructure is unavailable, choose a documented small blast radius or maintenance window, direct verification, and a rehearsed recovery path; disclose limitations.

For public-facing or cost-bearing features, apply the relevant [cross-functional prelaunch risk checks](prelaunch-risk-checks.md) and record the results in the same release packet.

## 3. User-facing signals and rollout gate

Define meaningful service-level indicators (SLIs) and agreed objectives per critical journey: successful eligible operations/total, end-to-end latency, freshness/backlog and correctness. Tag by release/environment and bounded dimensions; exclude neither timeouts nor failed user-visible actions simply to make rates look better. If the project has SLOs, calculate error-budget consumption/burn against them and choose alert windows that reflect urgency. Do not invent broad universal availability targets; set acceptable thresholds from scope and baseline before inspecting candidate results, preserving existing project QA gates.

Use the existing observability stack (or OpenTelemetry where appropriate): correlated traces, metrics and structured logs across client/API/database/worker/provider hops, redacted correlation IDs (no secret, raw identity, authorization header or sensitive payload), bounded metric labels, collector health/sample coverage and a test event demonstrating delivery. Never interpret missing or stale telemetry as health. Use a known denominator; no traffic or inadequate minimum observations means HOLD, not success. Compare candidate versus concurrently running stable cohort over comparable traffic/windows, looking for localized tenant, region/device or dependency failures masked by aggregate rates. Monitor resource saturation, queue oldest-age and processing throughput as appropriate. Confirm alerts reach the responsible owner using a permitted non-production exercise.

Decision protocol:
- HOLD for insufficient evidence, stale/missing telemetry, incomparable workload, uncertain data compatibility or unverified recovery.
- STOP and escalate promptly for a confirmed security, financial or data-integrity breach; do not wait for a statistically adequate sample before mitigation. For ordinary performance/availability regressions use pre-agreed absolute and control-relative guardrails across the agreed windows.
- EXPAND-RECOMMENDED only after all applicable gates pass with sufficient samples and dwell; the operator's authorized rollout remains separate. No traffic shift based only on synthetic or static validation.
- Confirm the decision again on each stage using current observations. A deployment command succeeding, health endpoint returning 200, or green CI pipeline does not prove business operations work.

The optional [synthetic decision helper](../../scripts/evaluate_canary_evidence.py) illustrates only the error-rate/sample gate; it never approves, deploys, monitors, or calculates statistical significance. Use real project evidence and all other gates for release decisions.

## 4. Safe recovery and verification

| Scenario for the actual changed surface | Observable result in isolated rehearsal |
|---|---|
| Runtime restart during a critical journey | Version and config identify the intended build; a permitted synthetic operation completes or reaches a documented recoverable state; no duplicate effect. |
| Old/new versions overlap or partial migration/backfill fails | Mixed-version contracts and invariants hold; resume is bounded/idempotent, lock time tracked; old code only restored if compatible with new writes. |
| Provider timeout or queue worker dies after effect but before acknowledgement | Stable operation/message identity survives retries; unknown provider effect reconciled, not blindly retried; one durable business effect. |
| Duplicate/out-of-order message, poison payload, lost worker lease | Consumer verifies identity/version, rejects stale transition, quarantines poison messages with redacted evidence, bounded retry/backoff and no hot retry loop. |
| Backlog/failed job recovery | Track oldest age, count, throughput, retry limit and error reason; rehearse scoped redrive using known idempotent operations, bounded rate and pause trigger, reconcile authoritative state after drain. |
| Flag service failure and disable after writes | Intended safe fallback and authorization still hold; preserve or explicitly reconcile committed data. |
| Candidate regression and recovery | Rehearse stop/disable/revert/roll-forward in non-production, verify prior or corrected artifact plus data/critical journeys; measure elapsed recovery and any lost operations against the stated objectives. |

Fixtures must be isolated by environment, tenant and run ID, deterministic, resettable and external effects routed to authorized sandboxes or sink adapters; teardown only run-owned data. Deliberately simulate timeouts, concurrent retries and worker termination in isolation. Never execute destructive migrations, deliberate traffic floods, chaos injection, financial mutations or mass delivery in production as a default test. A limited production smoke, if separately authorized, must be low impact and avoid real funds, unsolicited messages and modification of customer accounts; otherwise use read-only signals and report the missing evidence.

## 5. Post-deploy closure and incident handoff

Confirm actual deployed artifact/flag/migration/worker state, execute the authorized low-impact smoke or observe verified production traffic, check critical journeys, data invariants and telemetry delivery at each agreed interval. Record observed baseline and current values, actual window and sample size, scope, anomalies, decision and owner. Keep rollout status distinct from post-deploy acceptance; if observation cannot be performed by the agent, mark it NOT RUN and hand off rather than declare success or arrange unsanctioned ongoing monitoring.

On incident: assign incident lead, mitigation owner and communication owner (may be one person for a small team); record UTC start, impact, evidence, recent changes, authorized action, boundaries and next check. Limit blast radius, preserve evidence, avoid speculative data repair, and follow the rehearsed mitigation; only reverse state when integrity is established. Recover the user journey and data/queue invariants, not just the server. Close with duration/impact and a blameless causal review, corrective actions, named owners, deadlines and regression scenarios; any external notification or operational action retains its normal approval boundary.

## Primary references

Checked 2026-12-26; verify current project/platform guidance at execution:
- [Google SRE Workbook: Canarying Releases](https://sre.google/workbook/canarying-releases/) — bounded exposure, evaluation and control comparison.
- [Google SRE Workbook: Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/) — user-experience objectives and error-budget alerting.
- [OpenTelemetry: Signals](https://opentelemetry.io/docs/concepts/signals/) — metrics, traces and logs; choose supported instrumentations.
- [AWS Well-Architected Reliability pillar](https://docs.aws.amazon.com/wellarchitected/latest/framework/reliability.html) — change management, recovery and testing.
- [Amazon SQS at-least-once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) — one example of why delivery duplication requires idempotent consumers; inspect actual queue semantics.
