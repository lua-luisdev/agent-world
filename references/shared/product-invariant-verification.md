# Product invariants and verification evidence

Use for **all in-scope product features and user interactions**: state changes, navigation, input, access, cross-role actions, side effects, asynchronous and failure paths. Add stronger invariant/model/proof evidence proportionate to the consequence of failure (money, access, records, privacy, inventory, or trust), especially where retries, concurrency, state machines, provider calls, and role boundaries introduce paths that scenario tests may miss. This complements—not replaces—the [engineering policy](engineering-and-agent-policy.md), [backend concurrency and idempotency](../backend/concurrency-idempotency-and-optimization.md), [QA test pyramid](../qa/e2e-playwright-and-pyramid.md), and existing release criteria. It is language- and framework-neutral. This repository's example is synthetic; it verifies no real venture, provider, or application.

## 1. Product owns the rule before implementation

In the PRD (and coordinated work order if used), write one stable, falsifiable requirement ID for each consequential business property. Product/PM owns meaning, stakeholder intent, and customer-visible consequences; engineering owns implementation and the verification design; QA independently inspects the checked property and counterexample; security, legal, or finance review their boundaries when relevant. Critical rules apply in the approved release gate from which the relevant capability is offered.

Record:

- ID and approved scope; customer-facing sentence and precise predicate, with the entity, ownership/tenant, operation identity, amount/currency, lifecycle, and relevant conditions explicitly defined.
- Whether it is **safety** (what must never happen) or **liveness** (what should eventually happen under stated fairness, service availability, and timing assumptions). Do not treat a safety invariant as proof of successful completion.
- Authoritative source of truth and observation point, initial states, allowed transitions, external effects, concurrency/interleaving, duplicate requests, timeout after side effect, crashes, retries, message reordering, stale workers, and reconciliation where applicable.
- Named product owner, implementing owner, independent reviewer, linked acceptance criteria, expected negative control, acceptable verification coverage, and release status. Ambiguous product intent is a decision, not a checker failure to gloss over.

For example, one authorized logical purchase must produce at most one externally captured payment in its approved capture flow. That is not the same as one HTTP response, one local status row, one provider request, or one successful ledger entry. Define installment/partial capture, refunds, legitimate subsequent purchases, same-key/different-payload conflict and provider idempotency retention separately when in scope. A single successful user journey cannot establish the no-double-charge property.

Candidate examples (payment is one example, not the scope of this contract; adopt only in the approved product scope):

| Domain | Safety property | Adjacent requirement to specify separately |
|---|---|---|
| Payments | At most one successful external capture for each authorized logical purchase in a single-capture flow | Unknown provider outcome stays pending and reconciliation eventually resolves or escalates under explicit assumptions |
| Ticketing/admissions | A non-reusable ticket is admitted at most once per valid entitlement, including concurrent scanners | A denied duplicate produces an appropriate on-device result; offline sync and re-entry terms are explicit |
| Inventory | Successful reservations cannot exceed sellable stock for the same capacity pool | Expired reservations release stock under named clock/availability assumptions |
| Role permissions | A principal cannot mutate another tenant's resource without a valid explicit grant | Revocation propagation and legitimate delegated access follow separately specified rules |
| Document/approval workflow | Approval is permissible only from a submitted revision by an authorized current reviewer | Rejection, cancellation, revision conflicts and resubmission have explicit transitions and feedback |
| Client state and navigation | A reply for a former account or obsolete navigation cannot expose private data or overwrite a newer state | Back, refresh, deep-link, retry, empty and error states have defined feedback and recovery |

## 2. Coverage contract for every product workflow

Before implementation, Product/PM and Design map each approved user journey and actor to explicit states and events (including screen/view states and domain records). Engineering refines the model to actual persisting actions and API/client boundaries; QA turns the same table and property IDs into verification evidence. This applies to any user-visible or backend-only state change, not just expensive/financial flows.

### State and interaction matrix

For each feature, define the reachable domain lifecycle states, UI/view states, events, roles and current grants, ownership/tenant, input validity classes and guard conditions. Document each transition's origin, event, actor, precondition/version, permitted or rejected outcome, next state, source-of-truth change, visible response, authorized side effects (and their absence), audit/notification expectation, and failure/recovery. Include initial, intermediate, terminal and unreachable/invalid states. Make a distinction between a true rejection, idempotent replay/no-op, unresolved pending action, and transient failure.

| Coverage dimension | Minimum example partitions (adapt to each actual feature) |
|---|---|
| Domain lifecycle | Create, edit, transition, approve/reject, cancel, expire, archive/delete, restore only when supported; valid and invalid transitions, repeated event, stale version, already-terminal state |
| Persona, permission, resource | Every active persona and current role/grant; owner/assigned member, delegated role, unauthorized peer, other tenant, guest, revoked/expired access, missing/nonexistent entity; verify direct API/route access as well as visible controls |
| Inputs and controls | Required/optional, blank/valid/invalid, min/max/just-outside, duplicate and contradictory inputs; submit, double-click, edit, keyboard/focus, modal open/close, cancel and validation; use concrete boundary values from the contract |
| Navigation, UI and client lifecycle | Initial/loading/empty/success/error/pending states; direct deep-link, back/forward, refresh/reload, stale cached view, route/account switch, session expiry, multi-tab, and native background/resume/offline sync as applicable; invalid routes and access denial |
| Asynchrony and persistence | In-flight requests, response success/fail/timeout, delayed or out-of-order replies, duplicate events, repeated callbacks, crash/restart, concurrency or contention, stale worker/optimistic update, rollback/reconciliation and retry; verify persisted state and observable effects |
| Cross-persona/system outcome | Every required counterparty or downstream step, scoped notifications/audit, graceful missing dependency and recovery; validate final authoritative state and each actor's expected view, not only HTTP/visual success |

Write a compact state-by-action matrix and a state-by-role/ownership matrix; combine interacting factors in a bounded model or coverage matrix. For every defined, reachable state exercise each relevant event class and assert authorized valid transitions, invalid transitions and unauthorized attempts, including non-mutating read/denial behavior. Separately assert terminal-state and invariant properties after each observed transition. For high-risk catalogs, enumerate the full declared finite combination of interacting roles, states, input/version classes and interleavings where feasible, or explicitly bound actors/resources/retries/sequence length and document excluded combinations. Use risk-prioritized covering arrays (e.g. pairwise for lower-risk orthogonal combinations) and property/model-based testing for larger spaces; covering arrays and random generation are not exhaustive of all paths. Preserve the seed, generator, target revision, schedule/constraints, coverage denominator and chosen bounds. Do not call unbounded input, time, arbitrary event histories or unsupported/unreachable configurations covered; mark why an item is infeasible or excluded and route consequential gaps for acceptance/remediation. Unknown states are a finding, not silently omitted from the denominator.

For UI, verify meaningful results through the actual user entry point and APIs on supported web/mobile surfaces. Do not equate a button being hidden or disabled with server authorization. Check rejected/unauthorized/stale requests leave authoritative protected state and effects unchanged; test stale navigation/session replies cannot surface another principal's data or regress a newer valid view. Include cancellation/back/refresh/resume and retry after a failure (both before and after any authoritative effect). Check correct feedback and recovery choices; preserve deterministic fixture scenarios, accessibility and layout contracts.

For common real-use regressions and optional polish patterns, select applicable cases from [interaction polish and resilience](interaction-polish-and-resilience.md). Include relevant combinations in the same coverage matrix; do not mandate optional patterns in unrelated workflows. For forms, use the MF cases and record field/control classes, supported device and modality, expected/observed behavior and privacy-safe evidence, with actual device/assistive-technology gaps identified rather than waived by a synthetic model.

### Release coverage and QA gates

- Product signs off accepted state table/guards, applicable actors and expected customer-facing behavior before development, including denied, alternate, failure and recovery outcomes.
- QA records the inventory and denominator of required states, legal transitions, role/action denials, invalid transitions, critical input boundaries and async/navigation scenarios. Report covered/required counts separately, with explicit untested or infeasible cases and model scope. Require all approved reachable states and required transitions/negative cases to be covered by meaningful checks before claiming the feature verification gate passes; for larger finite designs verify the declared bound/strategy and disclose residual combinations.
- Cross-persona journeys must close end to end, with actual authoritative data/effects versus expected outcomes—not just a happy-path request, a screen snapshot, or code coverage percentage. Verify real application/DB and official sandbox boundaries where practical; unresolved mandatory paths are blocked/incomplete, never inferred from a model or an example.
- For consequential state invariants, additionally require a negative control (isolated known fault checked against its intended property), clean/restored result, available tool, model/code mapping, independent QA review and direct implementation regression. A broad test pass does not establish an unmodeled requirement or infinite path exhaustiveness. Existing release, security, accessibility, legal and approval gates remain binding.

## 3. Choose evidence proportionate to risk

Use deterministic tests and actual application/system-path checks first. For the high-risk property, choose a suitable additional technique: property-based tests, state-model exploration, a model checker such as TLC, a solver-backed code verifier, or a proof assistant. Pick the cheapest compatible method that addresses the failure class; do not introduce a new language, package, provider, or external permission simply because a demonstration mentions it. Discover whether the tool is actually available and obtain required authorization. Maintain checks in the affected app, not only in agent instructions. Run them on changed implementation paths and before claiming readiness.

An example test executes chosen cases; property-based generation samples cases and is not generally exhaustive; a bounded explorer checks reachable cases in its explicit finite model; a theorem/proof is about a stated specification, the trusted tool, and its assumptions. Report which of these you ran. A model can pass while real code has drifted. A proof cannot establish facts absent from its law, model, or assumptions, and cannot on its own verify a third-party provider. Product rules and their source-of-truth semantics are also reviewable.

Record modeled states, allowed transitions, preconditions, bounds (actors, entities, retries, time/inputs, state count, tool/config), scope of any omitted states or integrations, and whether verification checks actual implementation code or a separate model. Tool-specific timeouts, resource exhaustion, incomplete search, or unavailable integration mean **incomplete/not run**, not pass. For a separate model, map transitions to real code and run a separate implementation-level regression with the same relevant failure mode. Trace model/code correspondence to a version and re-check when either changes.

### Negative control and evidence gate

For consequential checks, deliberately inject a known fault in an isolated non-production model/fixture or test harness (for example, generating a fresh provider operation identity on retry). Require the check to detect the expected property violation with a concrete counterexample. A test that fails for an unrelated reason is not evidence of detection. Undo the mutation, confirm the clean baseline, then rerun the property check and actual code-side tests on the intended revision. Preserve distinct results: negative control fail-as-expected, clean check pass, actual implementation evidence, and residual exclusions. Never inject faults into a live customer system or make real charges to demonstrate a checker.

Product and QA review the same property ID. Include reproducible command/tool and runtime version, artifact paths, exact revision, expected and observed outcomes, bounds/assumptions, counterexample or failure, mapping to application paths, independent reviewer, and disposition. A claim of stronger assurance fails review when the checker is unrun, a mutation does not fail as intended, the model has drifted, or necessary critical-path checks remain unresolved. Keep status blocked/incomplete pending remediation or authorized release-risk decision; a waived check is not a passed check. Existing security, release and legal gates remain binding.

## 4. Reusable handoff and worked examples

Use the [invariant handoff template](../../templates/workflows/product-invariant-handoff.md) for a PRD-to-engineering/QA handoff. Preserve accepted scope, evidence status, and revision when using the [coordinated work order](coordinated-work-orders.md). Do not create customer or provider records just to populate a template.

Run `python3 scripts/demo_product_invariants.py` from this repository to explore a small synthetic model: two distinct authorized purchases, two attempts per purchase, and response delivery or timeout after the modeled provider capture. The deliberately faulty attempt-scoped provider key leads to a duplicate capture counterexample; the stable purchase-scoped key does not within the finite model, assuming atomic provider deduplication and key retention. The model has no actual database, network, payment provider, refunds, partial capture, or credentials; no successful run establishes any production invariant or liveness. Integration and sandbox tests must exercise those real boundaries in the applicable target app.

Run `python3 scripts/demo_product_interactions.py` for two independent, non-payment illustrations:

- **Approval lifecycle:** five statuses, four actor classes, reviewer grant active/revoked, five commands (including read), and current/stale/future versions; all reachable states and declared command combinations are enumerated. The clean run visits 12 concrete states and checks 720 command-state pairs (600 unique status×actor×command×version-class×grant cells because two terminal paths can reach the same status at different revisions). Four isolated faults must produce counterexamples: outside-tenant approval, revoked reviewer approval, stale revision mutation, and approval from an invalid state.
- **Client navigation/response lifecycle:** two account identities, list/detail/blocked routes, at most three navigation-epoch advances, server revision 0/1, and two in-flight synthetic requests with success or failure delivery. The clean run visits 437 states and checks 2,249 outgoing transitions, including deep-link/back/refresh/account switch and asynchronous delivery schedules. Four isolated faults must be detected: old navigation reply, cross-account private data leak, older reply replacing newer content, and failed request erasing valid data.

These are finite illustrative state explorers with explicit expected policies and known-failure controls, not browser tests, actual authorization, production concurrency guarantees, or proof of every real user interaction. Native lifecycle, forms, integration failures and other real feature states remain product-specific coverage work. The exact counts above apply only to the checked synthetic implementation and bounds.

## 5. Source and limitations

Motivated by [The Hype Kevin, “Bend 2: The Proof System That Stops Double-Charging Bugs”](https://www.tiktok.com/@thehypekevin/video/7710798394154929416), viewed using sampled captions and on-screen diagrams (11:51 video), including retry double-charging, explicit rules, deliberately breaking checks, model/implementation drift, and the limits of written laws. No numerical claims or third-party product guarantees were independently verified. These are original, stack-neutral guidelines, not a copied or installed third-party skill.

Primary resources checked on December 25, 2026:

- [Cursor/pstack create-formal-verification-skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-formal-verification-skill/SKILL.md) and [maintenance skill](https://github.com/cursor/plugins/blob/main/pstack/skills/maintain-formal-verification-skill/SKILL.md): select the method for the property, execute the check and maintain its correspondence with code.
- [Lamport et al., TLC model checking](https://lamport.azurewebsites.net/pubs/yuanyu-model-checking.pdf) and [high-level TLA+ explanation](https://lamport.azurewebsites.net/tla/high-level-view.html): model behaviors, finite-state scope, invariant checking, abstraction.
- [Bend official guide](https://github.com/bendlang/bend/blob/main/guide/GUIDE.md): language-specific laws and proof gates, including exclusions; not a general guarantee for other code or omitted requirements.

No formal verifier, compiler, or external plugin is bundled or installed by this guidance.
