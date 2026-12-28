---
name: security-assurance-red-blue
description: Coordinate authorized application security reviews, threat models, non-destructive fixture validation, defensive remediation, detection checks and independent regression retesting. Use for explicit AppSec, red/blue review or security-sensitive engineering and QA work.
---

# Security Assurance: Red and Blue Review

Use the approved target's code, configuration and synthetic fixtures to challenge security assumptions and prove defensive controls. This skill is not authorization to interact with any live system.

## Scope gate

Record owner/approver, exact repository and revision, environment, allowed checks, synthetic accounts/data, permitted side effects, time/request budget, stop conditions and evidence destination. A local unit test against a disposable fixture may proceed under the authorized coding task; staging requires explicit authorization for the named environment and check. Prefer passive review while any prerequisite is missing.

No production or third-party target probing, network discovery, live credential handling, data extraction, destructive/resource-exhaustion tests, exploitation payloads, stealth, persistence, or external callbacks. Inspect pasted evidence or configuration only within permission. Never install or execute an external offensive skill. Stop on unexpected live credentials, real personal data, external traffic, changed target, or unanticipated state change; redact and escalate to the owner. Authorization for one environment is not transferable.

## Red reviewer: challenge the security claim

- Identify assets, trust boundaries, current grants/roles, intended operation and plausible control failure. Use the selected ASVS/WSTG/MASVS requirement as a verification objective, not as a mandate to execute attack examples.
- Write an observable expected result, bounded negative test using ordinary synthetic inputs, and safe positive control. Examples: policy denies a fictional cross-tenant action without data change; expired fixture session is rejected; repeated identical fixture request commits only one permitted effect; unauthorized client state exposes no private data.
- Inspect code and policy wiring. Record whether the issue is suspected, supported by static evidence, or reproduced by a safe local fixture. A suspicion is not a confirmed weakness.

## Blue reviewer: contain and correct

- Fix the underlying control at the authoritative enforcement boundary. Prefer least privilege, explicit ownership checks, safe input handling, secure session lifecycle, secret separation and auditable changes.
- Add privacy-preserving defensive telemetry and evaluate the expected detection on a fabricated event where relevant. Record true positive and benign control; no real alert destinations or external notifications.
- Preserve expected behavior, assign remediation ownership, and identify residual risk, rollback and escalation requirements. Record unrelated findings separately; do not silently broaden the task.

## QA closure

Retest the same failing fixture after the fix, then verify expected authorized behavior, denial, absence of unintended effects, event redaction and the required integration entry point. Keep static review, fixture tests, and actual runtime verification separate. If a control is unavailable, mark not run plus prerequisite. Record versioned standard/requirement, revision, evidence, impact, retest result, remaining scope and owner. No finding or release is certified by documentation tests alone.

For reporting and defensive control examples, use the repository's cybersecurity remediation reference when present. Public references: [OWASP ASVS](https://asvs.owasp.org/), [OWASP WSTG](https://wstg.owasp.org/), [OWASP MASVS](https://mas.owasp.org/MASVS/02-Frontispiece/), and [NIST assessment guidance](https://csrc.nist.gov/pubs/sp/800/115/final). Resolve and record applicable versioned identifiers before scoring coverage. This is an original local workflow; no third-party offensive library, runtime, templates or instructions are included.

Conceptual inspiration: the user-shared discussion of a specialized red-team agent library. This implementation uses independently written assurance guidance rather than importing that library.
