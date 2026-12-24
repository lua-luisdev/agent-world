# Synthetic coordinated delivery examples

The [work-order contract](../../references/shared/coordinated-work-orders.md) and [example record](work-order.example.json) are reusable; none of these are real customers, tasks or approvals.

## Baseline vs candidate on identical fictional inputs

Objective: prepare a technical acceptance checklist from a fictional requirement. Budget: no spending; local read/write only; eight calls and 900 seconds. A baseline generic handoff could say, “Write tests for the feature, then review.” A candidate work order can identify the owner, separate QA reviewer, precise output criteria, evidence ID, input revision, budget, planned execution, next action and no outward action. Run the validator against the example. This deterministic comparison uses a deliberately incomplete illustrative baseline; it is not a measured model-performance experiment.

## Acceptance scenarios

1. **Direct role invocation:** a user asks for a one-off internal draft. Invoke the appropriate role; produce a planned or actually executed single-role record, depending on observed work. The contract does not dispatch workers or invent peer approval.
2. **Missing prerequisite:** an explicitly requested coordinated run lacks the delegated-role runtime or a dependency artifact. Record blocked or not_run, the evidence gap and next owner. Reuse only actual scoped work; never claim a fictional dispatch.
3. **External action:** a drafted outgoing message has no host-verified approval, or the approved artifact revision differs from the current artifact. Keep approval pending/stale and do not transmit. A matching recorded scope still needs actual host enforcement.
4. **Venture boundary:** a work order refers to a different venture's record. Reject the input until authorized evidence is supplied; never search global context for private substitutes.

These scenarios exercise contract interpretation and fixture checks. Real multi-agent runs, external authorization, tenant isolation and queue retries require application/host acceptance tests.
