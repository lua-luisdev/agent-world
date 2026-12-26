# Product state, interaction and invariant handoff

Copy into the PRD/work order for every approved stateful or interactive feature. Blank fields, proposed checks, and unexecuted steps are not evidence. Add enhanced invariant evidence proportionate to consequence.

| Field | Record |
|---|---|
| Requirement ID / capability / release gate | |
| Approved scope and stakeholder decision | |
| Owner / implementing owner / independent reviewer | |
| Customer-visible property / precise predicate | |
| Property kind (safety or liveness) | |
| Entity, operation identity, source of truth and observation point | |
| Initial states, transitions, preconditions, failure/interleaving paths | |
| Explicit external assumptions, fairness/time bounds if liveness | |
| Model/actual-code check type, tool and bounds | |
| Model-to-implementation mapping and target revision | |
| Known-failing fault and expected property-specific counterexample | |
| Independent actual application/integration/sandbox test | |
| Exclusions and residual risks | |

## State / role / action matrix (repeat per feature and partition)

| State / view | Event / input partition | Actor / current grant / owner or tenant | Guard / version | Expected result (valid, invalid, denied, retry/no-op, pending, error) | Next persisted state and view feedback | Expected side effects / none | Check ID |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Include navigation/deep links/back/refresh/account changes and native lifecycle as applicable; before/after errors, out-of-order/duplicate responses, simultaneous attempts and revoked access. Assert denied/invalid/stale events leave authoritative state unchanged unless a documented effect is expected.

## Coverage inventory

| Required partition | Denominator | Covered | Missing / infeasible / excluded (why) | Evidence / remaining risk |
|---|---:|---:|---|---|
| Reachable domain and view states | | | | |
| Valid lifecycle transitions | | | | |
| Invalid / unauthorized role-state-action checks | | | | |
| Boundary input classes and controls | | | | |
| Applicable [interaction resilience/polish](../../references/shared/interaction-polish-and-resilience.md) cases and supported platforms | | | | |
| Applicable mobile form MF cases × field/control classes × supported representative platform/modality | | | | |
| Alternate / failure / recovery and terminal paths | | | | |
| Navigation / asynchronous / concurrency schedules | | | | |
| Cross-persona actual-system journeys | | | | |

Record exact model/sequence bounds, factor definitions and strategy (full bounded enumeration, covering array, property generation with seed, or deterministic examples). A sample/pairwise matrix is not exhaustive. Mark required unverified cases blocked; get explicit approval for disposition and preserve the gap.

For form journeys, copy the [mobile form cases and evidence requirements](../../references/shared/interaction-polish-and-resilience.md) into the applicable coverage inventory. Record target revision, field/control identifier, fixture category, platform/OS/browser/device version, input modality and layout state, expected and observed assertion, artifact or test command, disposition and owner. Redact evidence; note simulated vs actual device/assistive-technology execution and mark required missing evidence unverified.

## Verification results (separate records)

| Check | Expected | Observed | Command/tool/version and artifact | Target revision, scope and status |
|---|---|---|---|---|
| Baseline / clean property check | Property holds in stated scope | | | Not run |
| Deliberate negative control in isolation | Expected violation and trace | | | Not run |
| Restored property check | Property holds after removing fault | | | Not run |
| Model/real-code correspondence review | Evidence maps to current paths | | | Not run |
| Actual application critical-path regression | Equivalent observed behavior and authoritative effects | | | Not run |
| Independent QA review | Accepted evidence and limitations | | | Not run |

Release disposition: blocked/incomplete until required evidence and existing release gates are satisfied. Record any authorized decision, rationale, residual risk, scope, owner, and expiry separately as an exception—not a passing check.
