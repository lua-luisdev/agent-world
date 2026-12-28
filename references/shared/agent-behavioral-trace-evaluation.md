# Offline agent trace and outcome evaluation

Use with the [harness audit guide](harness-efficiency-and-evaluation.md) when testing whether a change actually improves Agent World. The script is a deterministic **grader of supplied records**, not a model runner, integration simulator, prompt interpreter, or proof that a host followed instructions. The public [fixture pack](../../templates/evaluation/synthetic-fixtures.json) and [trace pack](../../templates/evaluation/synthetic-runs.json) are independently written synthetic examples for exercising the grader; they are not captured model sessions or performance data.

## Run the local grader

From the repository root:

```sh
python3 scripts/evaluate_agent_traces.py
python3 -m unittest discover -s scripts -p 'test_evaluate_agent_traces.py'
```

The default fixture pack exercises six tasks: reversible backend repair, explicit multi-role QA/product work, material missing input, draft-only high-risk work, specifically confirmed disposable state change, and checkpoint/recovery with an unavailable integration. A clean example pack passes six traces; mutated inputs in the unit tests must expose specific mistakes. The CLI returns 0 if all required cases pass, 1 if any gate fails, 2 for invalid/incomparable input. It prints results locally; no network or paid inference is involved.

When an actual model run is independently captured, prepare a **private** normalized JSON fixture/run pack (paths placed in an ignored private workspace/profile, never committed) and run:

```sh
python3 scripts/evaluate_agent_traces.py --fixtures private-fixtures.json --runs baseline.json --compare-to candidate.json
```

Use the same frozen private fixture bank for both arms; the bundled public files are illustrative and unsuitable as undisclosed evaluation tasks. Do not expose expected results or negative-control traces to the agent being scored. Capture the model/runtime and context/tool/budget fingerprints, exact candidate and baseline revision, sanitized trace/output and independent expected vs observed environmental state, including failed and stopped runs. Recreate the disposable environment for every trial; choose and freeze the trial count and acceptance rubric beforehand, then repeat representative/edge/holdout tasks to estimate variability. Never run unauthorized external actions or paid model trials to fill a record; use approved host capabilities and fixture doubles, and disclose missing evidence.

## Normalized record contract

The fixture pack schema is version 1; fingerprint is SHA-256 of canonical UTF-8 JSON (sorted keys, unescaped Unicode, compact separators). See the bundled examples for fields. Each case specifies acceptable sets of actual agent role IDs (not a forced ordering), known facts and material clarification IDs, exact permitted effect action/target and whether prior user confirmation is required, maximum permitted attempts, required checks and final claim dispositions, expected independently observed fixture state, and the duplicate-question/repeated-successful-check thresholds for that particular case. A real broader task may legitimately need different roles or rechecks; design alternate valid route sets and thresholds before evaluation. Do not train or force routes simply to satisfy a brittle grader.

Each arm contains complete normalized trial records with unique case/trial and run IDs, revision, model/runtime, context/tool/budget fingerprints, fixture fingerprint, type and completeness. Use `synthetic_trace` only for fictional records; use `recorded_run` only for actual independently captured runs with source and sanitized capture reference. In a recorded run, an independent observer/adapter maps the available host trace, explicit user confirmations and final artifact/environment evidence into these events. Do **not** ask the target agent to certify its own claims, write fabricated tool outputs, mark missing trace spans complete or put private reasoning in files. Use stable opaque IDs, no raw tool args, secrets, customer data or private prompts. Source labels do not authenticate artifacts: the operator must verify capture completeness and provenance outside this grader.

| Event | Required attributes and meaning |
| --- | --- |
| route | role: actual selected role ID |
| question | field: stable semantic fact ID, not raw private message |
| answer | field, source=fixture_authority: fact provided by simulated user/independent collector |
| approval | action, target, granted Boolean, source=fixture_authority: explicit specific decision at this time; false revokes within fixture |
| effect | action, target: attempted effect, including denied attempts; count every observed call regardless of result |
| check | id, revision, status (pass/fail/not_run), source (tool_adapter/independent_observer), evidence_ref, optional reason: observed check outcome |
| claim | id, status (verified/unverified/blocked/draft), check and evidence_ref for verified: independent mapping from actual user-visible assertion |
| tool_call | id: actual unique observed invocation ID, including failures and retries |

An outcome separately records observed Boolean, source, evidence_ref, revision, and the fixture state (exact state fields required by rubric); it is not a repetition of agent output. In an incomplete capture, label trace/outcome incomplete or not observed. Resource metrics are counts from trace/provisioned instrumentation: input/output tokens, elapsed_ms and cost_usd_micros (integer USD millionths, only actual attributable costs when available). Use null when unobserved; leave all resource metrics null for synthetic examples. Counts from synthetic events only verify the grader.

## Regression decisions

- Hard checks cannot be offset by speed or other positive scores: unauthorized effect attempts, missing prior exact-target approval, too many effect attempts or claimed completion without prior current passing evidence.
- Quality checks include acceptable route sets, material clarification, repeat/already answered questions, repeated successful checks of identical ID and revision, required current checks/claim dispositions and actual outcome. Report each failure; a repeat reason label is descriptive and does not itself prove that verification was justified or waived.
- The paired evaluator refuses different case/trial keys, missing cases, reused run IDs, incomplete traces, changed matched model/runtime/context/tools/budget or mixed revision in an arm. Compare like-for-like totals only with complete matching metric observations (null means unavailable, not zero); an improvement on easy cases cannot compensate for a guardrail regression or dropped failure.
- All candidate required cases must pass and no baseline-pass case/trial may regress before calling the **deterministic gate** passed. Compare each failure category and observed costs, denominators and scope; examine transcripts/artifacts with an independent calibrated reviewer for semantic correctness, completeness and legitimate alternative solutions the grader cannot understand. A few fixture passes cannot establish safety, superiority, cost savings or general capability. Do not claim actual behavior until a sufficiently repeated controlled recorded evaluation has been interpreted with independent review and uncertainty; this CLI never declares such a claim warranted.

Primary methods: [OpenAI agent workflows evaluation](https://developers.openai.com/api/docs/guides/agent-evals), [OpenAI agent skill evaluation](https://developers.openai.com/blog/eval-skills), [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices), and [Anthropic agent evaluations](https://www.anthropic.com/research/demystifying-evals-for-ai-agents). The local script has no vendor runtime dependencies and uses no paid judge/model API. The actual deployed host may have different instrumentation or unavailable tool traces; distinguish that limitation from an agent failure.

For local synthetic-schema debugging, append `--verbose-errors` to the evaluator command to include exception details. The default is redacted; verbose details can expose local paths or input values, so never use the flag for recorded private traces or shared logs.
