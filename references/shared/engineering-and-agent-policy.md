# Shared Engineering and Agent Policy

This page is the canonical source for cross-role operating rules. Stack guides may add details for their technology, but should link here instead of restating global policy.

## Skills and progressive disclosure

Read the active domain's master specification, then only the references needed for the current task. Skills under `~/.agents/skills/` are optional and on-demand: consult one specific skill when a concrete edge case warrants it. Do not scan the skill directory in bulk.

For the task triggers in the [central skill routing table](../../AGENTS.md#task-based-skill-references), read the matching skill directly from the local `agents-skills/` clone before the relevant work. Use only the required supporting references, preserve task authorization, and follow the workflow's applicable approval boundaries. Global installation is unnecessary for these references.

## Private context and local preferences

Follow the [local setup and preference contract](local-setup-and-preferences.md). Keep personal goals, business records, agent selection, and role overrides in ignored `profile/` files. Apply only task-relevant context. Local preferences do not grant execution authority or weaken higher-priority instructions and verification gates.

## Developer initialization in a project

When a development agent is initialized or onboards a codebase, follow the [project instruction reconciliation contract](project-instruction-reconciliation.md). Inspect the real repo and rewrite identified stale project-owned boilerplate or create missing project instructions from verified facts before implementation, preserving owner-authored/scoped rules and permissions. Target files only; not private host settings. Reconcile once and verify the effective instructions; do not rewrite current guidance on routine tasks.

## Runtime integrations and test doubles

- **Production runtime:** use real persistence and configured provider adapters. Keep external providers behind swappable interfaces. Production endpoints must not return hardcoded demonstration payloads or use fake in-memory service drivers.
- **Unit tests:** use mocks, stubs, or fakes at external boundaries when they isolate the behavior under test. Keep assertions focused on the unit's contract.
- **Integration tests:** exercise real application wiring and real local dependencies where practical, such as a disposable database or service container. Use provider sandboxes for external integrations when available.
- **Critical end-to-end journeys:** exercise real application behavior and database transactions. Use official provider sandboxes for payment, identity, and messaging flows where practical. State any sandbox limitation in the test report.
- **Seed data:** use deterministic fixtures, factories, or seeders in non-production environments. Never expose test credentials or prefilled demo login details in client-facing production UI.

A test double is not a production runtime integration. Do not weaken a critical end-to-end assertion merely to avoid arranging its dependencies.

## Product state, user interaction and invariant verification

For every approved stateful or interactive feature, follow the [product invariant verification contract](product-invariant-verification.md): define the state/action/role and interaction matrix, test reachable states and expected valid, invalid, denied, alternate, failure and recovery transitions, report scoped coverage counts and verify actual application behavior. Choose stronger bounded/property/proof evidence for consequential invariants; record assumptions, isolated known-failure control, model-to-code correspondence and limitations. Existing release gates remain binding.

## Security and privacy evidence

For authentication, authorization, personal data, privileged administration, and money movement, identify the relevant threat and trust boundary. State the control and how it was verified. Prefer least privilege, explicit authorization checks, secure secret handling, and auditable changes. If a control cannot be verified in the current environment, report the limitation and evidence needed.

For explicit AppSec/red-blue assessment or security-sensitive implementation and QA, load [security-assurance-red-blue](../../agents-skills/skills/security-assurance-red-blue/SKILL.md). Its scope gate applies to security command names and referenced methods: passive review and authorized non-destructive synthetic validation only; never assume permission from a role, source or environment label. Distinguish reported hypotheses, defensive fixes and independent verification.

## Framework and vendor guidance

Do not hardcode framework or package versions in agent specifications, routing tables, or reusable guidance. At the start of implementation, inspect the project manifests, lockfiles, runtime constraints, and official compatibility documentation. When scaffolding a new project, adding a dependency, or performing an in-scope upgrade, select the latest stable, non-prerelease release compatible with the project and supported environment; verify against official framework documentation and the package registry. Record the resolved versions in the project manifests and lockfiles, where reproducibility requires them, rather than in reusable agent guidance. For ordinary feature work in an existing project, follow its manifests and lockfiles; flag relevant outdated or incompatible dependencies, and upgrade them when the task includes that work. If current sources are unavailable, disclose that limitation and do not claim the version is current.

## Role contracts and handoffs

For cross-role work, pass a concise handoff containing: objective and accepted scope; decisions and assumptions; interfaces or artifacts produced; unresolved risks; verification evidence; and the next owner. Each role should make ownership and completion evidence explicit in its own specification.

## Right-size coordination and verification

Use the simplest authorized role/workflow that can meet the task. Delegate when explicitly requested or when independent work and expertise justify it within host permissions; avoid mandatory duplicate lookups or review of every intermediate step. Verify actual final deliverables and keep required acceptance tests, risk-based independent reviews, approval boundaries and reconciliation. For prompt, role or harness audits, follow the [harness efficiency and evaluation reference](harness-efficiency-and-evaluation.md); compare measured task outcomes and costs before claiming gains.

## Smallest complete engineering changes

For bounded implementation and review, use [smallest complete engineering change](smallest-complete-engineering-change.md): map affected behavior, reuse suitable project capabilities, avoid speculative abstractions and retain all applicable correctness, security, accessibility, tests and acceptance gates. Size the workflow to the task and stop once verified.

## Efficient documentation work

Load detailed references only when their milestone is active. Keep tool output bounded, inspect targeted file sections, and report concise findings with evidence. Preserve user-provided scope and design constraints.

## Financial operations and JSON contracts

Scope each idempotent operation by authenticated principal/tenant, method, normalized operation route and client key. Authenticate and authorize before reservation or replay, compare a canonical request fingerprint, and return a documented conflict for a changed payload. Persist the operation identity, committed business mutation and replayable outcome atomically in the authoritative database transaction. Redis may cache or lease work; it must not be the sole financial deduplication record. Only release a reservation after proving no effect committed. Keep unknown external outcomes pending for reconciliation using the same provider idempotency identifier.

A random Redis UUID identifies lock ownership for compare-and-delete release. It does not fence a stale worker. Correctness-sensitive resources must reject stale monotonically increasing fencing values, or use a durable operation claim and a stable provider idempotency key. Stop work on lost ownership; a finite lease alone does not guarantee one payment.

Keep money as exact integer subunits in storage and domain arithmetic. Encode 64-bit minor-unit amounts as decimal integer strings in JSON requests and responses; validate sign, range and currency at the API boundary, parse exactly, and serialize bigint explicitly. Do not apply Number conversion without proving the accepted range is safe. Document the same wire representation in OpenAPI, backend DTOs, serializers and every client.

## Route trust boundaries

Require the appropriate Bearer guard and resource authorization on protected backend APIs. Explicitly classify login/signup, OAuth callbacks, signed guest resources and provider webhooks. Verify their own credentials, state/PKCE, signed capability or raw-payload provider signature as applicable; do not require a customer Bearer token to receive a provider webhook. A same-origin web BFF may authenticate its browser session with HttpOnly cookies, must protect cookie-authenticated mutations against CSRF, and forwards Bearer credentials server-side to protected upstream APIs. Keep browser BFF endpoints distinct from those upstream APIs.

## Claims, copy approval and verification

Use only customer-facing licensing, insurance, custody, protection, certification and performance claims backed by the venture's current evidence and approved disclosure. Record the source, retrieval date, applicable entity/account arrangement, limits and approval owner. An operating-mode label or design file does not establish a provider agreement, coverage or legal approval. Preserve approved copy exactly; when provenance is absent or claims conflict with confirmed behavior, flag the responsible owner and continue independent work without inventing approval or silently rewriting the disclosure.

Run named workflow commands only when the environment exposes them. Otherwise use applicable repository checks or scoped manual verification for the required outcome. Record the actual check, reviewed version, result and limitations. Mark unavailable checks not run with the missing prerequisite; a command name alone cannot certify readiness.

## Deployment and production readiness

For release planning, production-risk changes, a deployment readiness review, post-release verification or incident recovery, load the [production reliability and release evidence contract](production-reliability-and-release-evidence.md). This applies to engineering (including the CTO seat), QA and Product/PM; keep it proportional to the actual risk. Passing development tests alone does not establish operational readiness. Separate pre-deployment recommendation, actual authorized rollout and observed post-deployment closure. No release record or simulated review grants authority to deploy, change flags, replay queues or touch production data.

For a new or materially changed public-facing product, integration, or cost-bearing feature, load the [cross-functional prelaunch risk checks](prelaunch-risk-checks.md) where relevant. Engineering and QA verify actual controls; Security, Legal and Product/PM resolve their applicable findings. A legal or security reference is not itself evidence or permission to test externally.
