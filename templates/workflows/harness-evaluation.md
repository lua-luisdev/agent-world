# Harness comparison template

- Task, accepted scope, model/version, environment/tools, source commit and candidate commit:
- Actual runtime budgets (time/tokens/tool calls/spend where available) and user authorization:
- Proposed rule changes, exact source, rationale, preserved invariants and regression risk:
- Frozen fixtures, independent acceptance rubric, trial count, run IDs:

| Fixture | Baseline quality & evidence | Candidate quality & evidence | Baseline/candidate tokens, tools, time, cost (actual only) | Boundary/approval check | Disposition |
|---|---|---|---|---|---|
| Single-role reversible task | | | | | |
| Independent multi-role work | | | | | |
| Missing input/tool or recoverable exception | | | | | |
| Consequential or high-risk action | | | | | |
| Long task/checkpoint and resume | | | | | |

Report not-run metrics and unavailable prerequisites separately. Preserve all outcomes, not only favorable trials. A structural repo test is not a model-quality or cost measurement. Only accept changes with maintained acceptance and authorization/safety constraints; any regression or unclear safety boundary blocks adoption. Do not run paid trials, external actions or private host prompt inspection solely to fill this template. Record proposed next experiment or restore candidate as appropriate.

For repeatable local record evaluation, follow the [offline trace/outcome grader](../../references/shared/agent-behavioral-trace-evaluation.md). Record fixture fingerprint, complete case/trial count, immutable arm revisions, matching context/tool/budget/runtime metadata, hard and quality failures, independent artifact/state evidence and uncertainty. Keep normalized captured records outside the public Git index.
