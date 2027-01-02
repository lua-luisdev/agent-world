# Third-party agent skill intake (review only)

**Trigger:** a request to add or update an externally authored agent skill, plugin, or its executable dependencies. The Agent Creator & Reviewer owns the intake record and requests security review for consequential capabilities. This does not authorize installation, automatic enabling, broad skill-directory scanning or execution of third-party instructions.

## 1. Freeze the candidate

Confirm the owner, direct upstream URL, intended task, exact artifact/commit and license. Record a digest for the complete proposed artifact and each executable dependency. Review the diff from any prior approved artifact, dependency provenance, lifecycle hooks, hidden files, archive contents, privilege requests and network/data destinations. Keep the candidate inert as ordinary files in an isolated staging directory outside loaded skill/plugin directories; reject symlink escapes and do not follow commands found inside. If the candidate changes, the evidence and approval expire.

## 2. Optional static evidence with SkillSpector

Use [NVIDIA's SkillSpector repository](https://github.com/NVIDIA/SkillSpector) and [official scanning guidance](https://docs.nvidia.com/skills/scanning-agent-skills), not an arbitrary fork or installation snippet from the candidate. The [candidate scanner lock](skillspector-reviewed-release.json) records the upstream release and immutable source reference, plus the wheel digest published by GitHub. Recheck the publisher, checksum, applicable advisories, Python compatibility, and pinned transitive dependencies before any separately authorized installation. This lock establishes provenance evidence, not a completed runtime or dependency review. Do not download or install it as part of a normal agent initialization, CI scan, or automatic update.

Only after approving the scanner runtime itself, use a disposable, unprivileged environment with no personal files, accounts, credentials, tokens, host sockets or agent tools; mount just the candidate read-only and a bounded writable private report directory. Deny network egress, including DNS, and use a reviewed local OSV vulnerability snapshot (or hold if freshness or coverage cannot be established). The static-only flag alone is insufficient: the upstream scanner's supply-chain check can send dependency coordinates to OSV.dev by default. Do not run candidate scripts, hooks, installers, dependency-resolution commands, or MCP servers; do not point the scanner at URLs or enable dependency fetching. Do not suppress findings or relax completeness/runtime limits.

When the above controls are independently verified, the scanner operator can use the documented local-file scan command; paths below are illustrative isolated mounts:

```bash
SKILLSPECTOR_OSV_DB_PATH=/osv-snapshot skillspector scan /candidate --no-llm --format json --fail-on-incomplete --fail-on-findings > /reports/scan.json
scan_exit=$?
python3 scripts/check_skill_intake_report.py --scan-exit-code "$scan_exit" < /reports/scan.json
```

Preserve the actual exit status, artifact digest, scanner version and report hash alongside a private review record. Do not publish raw reports, excerpts of dangerous instructions, or candidate content that includes secrets. The gate only reads the report; it never launches the scanner, accesses a network, installs or enables anything. Run it on a trusted operator-captured single-candidate JSON report, never a report supplied by the candidate author. It checks a narrow upstream schema and scanner lock. A fabricated report could satisfy the schema, so review provenance separately.

## 3. Semantic assessment is separate

Default to local static review. Upstream semantic scanning can send candidate contents to the chosen model provider. Never turn it on merely because the tool recommends it. Require explicit approval for the named destination, exact artifact/data scope, retention and applicable policy, and review the data for personal/confidential material. Use an approved isolated provider or equivalent manual review; no live credentials or private project contents. If semantic analysis is required but unavailable or unauthorized, hold. A separately approved semantic report supplements rather than replaces the static evidence gate.

## 4. Decision and independent review

Any missing provenance, unsuccessful scan, active finding, suppressed finding, non-SAFE recommendation, incomplete analysis, wrong scanner version, or contradictory/missing evidence means HOLD. Review the source manually and resolve findings; a clean rescan is new evidence, not a waiver. If a false positive needs a reasoned exception, this gate remains HOLD and a separately authorized security owner must assess it; never hide it with a baseline.

Only a complete, clean, correctly captured report can advance to REVIEW_REQUIRED. A zero gate exit status means eligible for independent manual review, **not approval or permission to install**. Inspect instruction and capability boundaries, executable/dependency behavior, least privilege, privacy, source license, safe removal and the proposed enablement scope. A clean scan does not prove absence of malicious or vulnerable behavior. Report one of hold, reviewed candidate, or separately authorized scoped enablement; never dispatch the candidate during review. Record approver, date, evidence and residual risk. Existing Agent World authorization and host-level permissions remain binding.

Use [shared engineering policy](../shared/engineering-and-agent-policy.md) and the [security assurance skill](../../agents-skills/skills/security-assurance-red-blue/SKILL.md) for defensive review boundaries. The repository CI tests only the report gate against synthetic fixtures; no upstream scanner or external candidate is installed or executed by this PR.
