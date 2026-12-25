# Product invariants and verification evidence

Use for business-critical rules whose violation can cost a customer money, access, inventory, privacy, or trust, especially where retries, concurrency, timeouts, state machines, provider calls, or role boundaries introduce paths that scenario tests may miss. This complements—not replaces—the [engineering policy](engineering-and-agent-policy.md), [backend concurrency and idempotency](../backend/concurrency-idempotency-and-optimization.md), [QA test pyramid](../qa/e2e-playwright-and-pyramid.md), and existing release criteria. It is language- and framework-neutral. This repository's example is synthetic; it verifies no real venture, provider, or application.

## 1. Product owns the rule before implementation

In the PRD (and coordinated work order if used), write one stable, falsifiable requirement ID for each consequential business property. Product/PM owns meaning, stakeholder intent, and customer-visible consequences; engineering owns implementation and the verification design; QA independently inspects the checked property and counterexample; security, legal, or finance review their boundaries when relevant. Critical rules apply in the approved release gate from which the relevant capability is offered.

Record:

- ID and approved scope; customer-facing sentence and precise predicate, with the entity, ownership/tenant, operation identity, amount/currency, lifecycle, and relevant conditions explicitly defined.
- Whether it is **safety** (what must never happen) or **liveness** (what should eventually happen under stated fairness, service availability, and timing assumptions). Do not treat a safety invariant as proof of successful completion.
- Authoritative source of truth and observation point, initial states, allowed transitions, external effects, concurrency/interleaving, duplicate requests, timeout after side effect, crashes, retries, message reordering, stale workers, and reconciliation where applicable.
- Named product owner, implementing owner, independent reviewer, linked acceptance criteria, expected negative control, acceptable verification coverage, and release status. Ambiguous product intent is a decision, not a checker failure to gloss over.

For example, one authorized logical purchase must produce at most one externally captured payment in its approved capture flow. That is not the same as one HTTP response, one local status row, one provider request, or one successful ledger entry. Define installment/partial capture, refunds, legitimate subsequent purchases, same-key/different-payload conflict and provider idempotency retention separately when in scope. A single successful user journey cannot establish the no-double-charge property.

Candidate examples (adopt only where product scope requires them):

| Domain | Safety property | Adjacent requirement to specify separately |
|---|---|---|
| Payments | At most one successful external capture for each authorized logical purchase in a single-capture flow | Unknown provider outcome stays pending and reconciliation eventually resolves or escalates under explicit assumptions |
| Ticketing/admissions | A non-reusable ticket is admitted at most once per valid entitlement, including concurrent scanners | A denied duplicate produces an appropriate on-device result; offline sync and re-entry terms are explicit |
| Inventory | Successful reservations cannot exceed sellable stock for the same capacity pool | Expired reservations release stock under named clock/availability assumptions |
| Role permissions | A principal cannot mutate another tenant's resource without a valid explicit grant | Revocation propagation and legitimate delegated access follow separately specified rules |

## 2. Choose evidence proportionate to risk

Use deterministic tests and actual application/system-path checks first. For the high-risk property, choose a suitable additional technique: property-based tests, state-model exploration, a model checker such as TLC, a solver-backed code verifier, or a proof assistant. Pick the cheapest compatible method that addresses the failure class; do not introduce a new language, package, provider, or external permission simply because a demonstration mentions it. Discover whether the tool is actually available and obtain required authorization. Maintain checks in the affected app, not only in agent instructions. Run them on changed implementation paths and before claiming readiness.

An example test executes chosen cases; property-based generation samples cases and is not generally exhaustive; a bounded explorer checks reachable cases in its explicit finite model; a theorem/proof is about a stated specification, the trusted tool, and its assumptions. Report which of these you ran. A model can pass while real code has drifted. A proof cannot establish facts absent from its law, model, or assumptions, and cannot on its own verify a third-party provider. Product rules and their source-of-truth semantics are also reviewable.

Record modeled states, allowed transitions, preconditions, bounds (actors, entities, retries, time/inputs, state count, tool/config), scope of any omitted states or integrations, and whether verification checks actual implementation code or a separate model. Tool-specific timeouts, resource exhaustion, incomplete search, or unavailable integration mean **incomplete/not run**, not pass. For a separate model, map transitions to real code and run a separate implementation-level regression with the same relevant failure mode. Trace model/code correspondence to a version and re-check when either changes.

### Negative control and evidence gate

For consequential checks, deliberately inject a known fault in an isolated non-production model/fixture or test harness (for example, generating a fresh provider operation identity on retry). Require the check to detect the expected property violation with a concrete counterexample. A test that fails for an unrelated reason is not evidence of detection. Undo the mutation, confirm the clean baseline, then rerun the property check and actual code-side tests on the intended revision. Preserve distinct results: negative control fail-as-expected, clean check pass, actual implementation evidence, and residual exclusions. Never inject faults into a live customer system or make real charges to demonstrate a checker.

Product and QA review the same property ID. Include reproducible command/tool and runtime version, artifact paths, exact revision, expected and observed outcomes, bounds/assumptions, counterexample or failure, mapping to application paths, independent reviewer, and disposition. A claim of stronger assurance fails review when the checker is unrun, a mutation does not fail as intended, the model has drifted, or necessary critical-path checks remain unresolved. Keep status blocked/incomplete pending remediation or authorized release-risk decision; a waived check is not a passed check. Existing security, release and legal gates remain binding.

## 3. Reusable handoff and worked example

Use the [invariant handoff template](../../templates/workflows/product-invariant-handoff.md) for a PRD-to-engineering/QA handoff. Preserve accepted scope, evidence status, and revision when using the [coordinated work order](coordinated-work-orders.md). Do not create customer or provider records just to populate a template.

Run `python3 scripts/demo_product_invariants.py` from this repository to explore a small synthetic model: two distinct authorized purchases, two attempts per purchase, and response delivery or timeout after the modeled provider capture. The deliberately faulty attempt-scoped provider key leads to a duplicate capture counterexample; the stable purchase-scoped key does not within the finite model, assuming atomic provider deduplication and key retention. The model has no actual database, network, payment provider, refunds, partial capture, or credentials; no successful run establishes any production invariant or liveness. Integration and sandbox tests must exercise those real boundaries in the applicable target app.

## 4. Source and limitations

Motivated by [The Hype Kevin, “Bend 2: The Proof System That Stops Double-Charging Bugs”](https://www.tiktok.com/@thehypekevin/video/7710798394154929416), viewed using sampled captions and on-screen diagrams (11:51 video), including retry double-charging, explicit rules, deliberately breaking checks, model/implementation drift, and the limits of written laws. No numerical claims or third-party product guarantees were independently verified. These are original, stack-neutral guidelines, not a copied or installed third-party skill.

Primary resources checked on December 25, 2026:

- [Cursor/pstack create-formal-verification-skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-formal-verification-skill/SKILL.md) and [maintenance skill](https://github.com/cursor/plugins/blob/main/pstack/skills/maintain-formal-verification-skill/SKILL.md): select the method for the property, execute the check and maintain its correspondence with code.
- [Lamport et al., TLC model checking](https://lamport.azurewebsites.net/pubs/yuanyu-model-checking.pdf) and [high-level TLA+ explanation](https://lamport.azurewebsites.net/tla/high-level-view.html): model behaviors, finite-state scope, invariant checking, abstraction.
- [Bend official guide](https://github.com/bendlang/bend/blob/main/guide/GUIDE.md): language-specific laws and proof gates, including exclusions; not a general guarantee for other code or omitted requirements.

No formal verifier, compiler, or external plugin is bundled or installed by this guidance.
