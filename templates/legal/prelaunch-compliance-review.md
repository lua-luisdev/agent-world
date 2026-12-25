# Prelaunch compliance review — template

Use after loading the [legal launch reference](../../references/legal/prelaunch-web-app-compliance.md). This is an internal risk review, not counsel sign-off.

- Legal operator/controller, product and release ID:
- Target markets, age eligibility and actual audience evidence:
- Operating mode, sector/payment/subscriptions/content:
- Data inventory, processors, transfer countries, consent/retention:
- Environment, source commit, date, QA reviewer:
- Human legal/counsel owner and release decision owner:

| Gate | Applicable law/official source & retrieval date | Applicability, reasoning & uncertainty | Owner & actual control | Test, environment, evidence & result | Release status/next action |
|---|---|---|---|---|---|
| Age/children | | | | | |
| Third-party assets, tracking, cross-border flows | | | | | |
| Analytics/session replay/sensitive payloads | | | | | |
| Promotional email and notification consent | | | | | |
| Pricing, renewal, cancellations & refunds | | | | | |
| Copyright, assets, user uploads and notices | | | | | |
| Additional sector/jurisdiction-specific obligations | | | | | |

Use explicit status (applicable / reasoned not applicable / unknown; verified for tested scope / not run / failed / blocked). Record synthetic boundary, denial, retry, state transition and negative-control tests; no actual account or sensitive data. Separate legal applicability from technical test evidence. Any unresolved material blocker requires a human decision; no blanket compliance claims. Record production/configuration differences, legal document version, privacy/marketing consent changes, responsible reviewer, review date and mitigation deadline. Maintain confidentiality; never commit personal data, contracts or secrets to a public repo.

## Long-session / full-product audit register

- Audit ID, requested scope, version and environment(s), authorized sources, completion condition, time/budget boundaries:
- Product coverage inventory (role, UI/route/API, state/journey, vendor, data lifecycle), missing surfaces and why:
- Tracks: jurisdiction/local law; privacy and transfers; sector/consumer/tax; IP/contracts; technical evidence/security/QA; marketing; additional product-specific risks.
- Work allocation: owner per track, actual delegated specialist or sequential reviewer, deliverable, dependencies and approved access; pending/completed/blocked; no claim of specialist involvement unless observed.
- Checkpoint: last completed evidence, source/retrieval date, decisions, changed assumptions, open tasks, next step, and date/version when review must re-open.

| Coverage / obligation ID | Product surface, role, action/state and environment | Source/country/applicability | Actual evidence, including negative and boundary paths | Impact/severity, fix, owner & acceptance test | Status, human/counsel decision |
|---|---|---|---|---|---|
| | | | | | |

At completion, reconcile all tracks and list coverage denominator and gaps. Mark absent feature as reasoned not applicable, unavailable test as not run, unresolved material requirement as blocked, and implemented/verified controls only for actual tested scope. Include residual risk and owner sign-off; legal uncertainty requiring qualified counsel is routed, not silently waived. Keep artifacts in a private authorized project workspace; no customer records or secrets in public deliverables.
