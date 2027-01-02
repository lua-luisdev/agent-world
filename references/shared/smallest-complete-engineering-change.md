# Smallest complete engineering change

Apply this reference when planning, implementing or reviewing a bounded software change. Its goal is lower avoidable engineering cost, not minimum lines of code. The shared policy, project instructions, user-approved scope and existing release gates remain binding.

## First map the affected slice

1. Translate the request into observable acceptance criteria: success, failure and applicable permission, concurrency, accessibility, data and rollback requirements. Keep unrelated behavior out of scope.
2. Inspect the current entry point, immediate callers and consumers, contracts/configuration, relevant tests and any existing component, function or supported framework facility that may already solve the task. Expand only when a dependency or impact requires it.
3. Prefer, in order of suitability, a project-owned capability, a supported capability in the existing stack, a small local implementation, and then a new abstraction/dependency when distinct responsibilities or real repeated use justify it. Existing code is not automatically safe: check semantics, trust boundaries, version compatibility and operational costs before reuse.
4. Choose the smallest **complete** change across all impacted layers (including tests, docs and migration/rollback if applicable), not the smallest number of files. Keep approved layouts, published API contracts and security controls unless an explicit compatible change is part of scope.

For a one-line fix, the map can be a targeted read and the existing failing test; no formal document is necessary. For a wide or high-risk change, state the scope and affected boundaries before editing. Do not expand scope to replace a working architecture, remove old features or install a third-party plugin.

## Evidence before complexity

| Situation | Preferred first step | Keep or add complexity when |
| --- | --- | --- |
| Existing UI primitive meets the requirement | Use it with the current tokens and interaction contract | A concrete accessibility, platform or usability requirement cannot be met with it |
| Existing reusable service has matching semantics | Call it and extend only the needed behavior | Isolation, authorization, ownership or consistency boundaries differ |
| Repeated I/O or slow critical path | Map actual workload and use existing measurement tools; remove unnecessary work first | Measured latency/throughput or resource constraints justify the additional coordination |
| Uncertain future extensibility | Implement the requested capability with clear seams at real boundaries | Current consumers, explicit requirements or verified maintenance costs justify an abstraction |
| Risky code looks verbose | Keep readable, explicit invariants and error paths | A safer, equivalent alternative has evidence, including failures, retries and concurrency |

Do not simplify by removing authorization, validation, transaction integrity, idempotency, exact money arithmetic, accessibility semantics, explicit failure states, privacy protections, recovery paths, observability or necessary tests. Count requirements and observed behavior, not just diff size. Preserve useful directional constraints even if the shorter solution appears elegant.

Use [performance-aware coding](../../agents-skills/skills/performance-aware-coding/SKILL.md) for runtime cost and [untangle-codebase](../../agents-skills/skills/untangle-codebase/SKILL.md) for in-scope structural debt. Measure representative before/after workloads when asserting performance gains; state unknown metrics, avoid speculative optimizations and record any remaining cost trade-off.

## Verify and stop

- Run the scoped failing/recovery case before changing it where feasible, then the relevant success and risk regressions, required integration and user-path checks, and repository checks at the proposed revision. Use the [product state and invariant contract](product-invariant-verification.md) when the change is interactive or stateful.
- Summarize the change, the existing capability reused (or why none was suitable), risks preserved, observable checks and unverified limitations. Explain significant extra complexity; do not invent a reduction percentage.
- Stop when the authorized criteria and verification gates are satisfied; list unrelated improvements separately. A shorter implementation with missing evidence, behavior or controls is not a pass.
- Evaluate a change to this workflow using [matched harness comparisons](harness-efficiency-and-evaluation.md) and the [lean-engineering fixture pack](../../templates/evaluation/lean-engineering-fixtures.json). Compare controlled baseline and candidate runs with the existing [trace grader](../../scripts/evaluate_agent_traces.py); no new benchmark framework is needed. Preserve failures, test mandatory checks, and distinguish synthetic grader coverage from actual model performance.

## Research source and limitations

Inspired by [Dietrich Gebert's Ponytail repository](https://github.com/DietrichGebert/ponytail) and its [October 2026 agentic benchmark](https://github.com/DietrichGebert/ponytail/blob/main/benchmarks/results/2026-10-07-agentic.md), reviewed January 2, 2027. The project's own evaluation used one Claude Code model/harness with 39 tasks, five trials per arm and executable checks on a subset; shell access was disabled. Its efficiency findings motivate a controlled local test, not a transferable savings promise or security certification. Agent World does not import the plugin, its hooks or install commands. No model/provider behavior improvement has been established by these fixtures.
