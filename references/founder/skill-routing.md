# Founder Toolkit: Task Routing & Evidence Boundaries

Load only the skill needed for the active business decision. The toolkit supplements each master role; its three-lens board does not replace the Council's seven-seat contract, and its business plan does not replace the project's PRD, release gates, or approved dossier.

## Ownership and triggers

| Task | Skill | Primary owners and handoffs |
| --- | --- | --- |
| Pressure-test a new business model | [founder-board](../../agents-skills/skills/founder-board/SKILL.md) | Executive Council; Life & Business Coach for venture opportunity triage. |
| Research proven categories in other markets and independently adapt to Nigerian or other local buyer needs | [cross-market opportunity discovery](cross-market-opportunity-discovery.md) (local discovery playbook) | Council Stage 0; PM, Growth and Sales support; Legal, CTO and CFO review material gates before commitment. |
| Evaluate subscriptions/memberships for recurring local service jobs, including operator partnerships | [recurring physical services and software-led operators](cross-market-opportunity-discovery.md#optional-stage-0-lens-recurring-physical-services-and-software-led-operators) (optional Stage 0 lens) | Council, PM, Growth and Sales; CFO/CTO/Legal review capacity, pricing, renewal, runway, rights and responsibility. |
| Map alternatives, competitor evidence and gaps | [founder-competitors](../../agents-skills/skills/founder-competitors/SKILL.md) | Council, Product/PM, Growth, Sales. |
| Explore buyer objections through simulated personas | [founder-consumer](../../agents-skills/skills/founder-consumer/SKILL.md) | Council, Product/PM, Growth, Sales; real interviews/experiments remain separate evidence. |
| Compare digital product journeys, offers or network-effect hypotheses with a bounded explicitly requested synthetic panel | [digital product simulation](digital-product-simulation.md) (optional reference) | Council moderator, PM, Growth and Sales; native subagents if allowed; independent review and real-world validation separate. |
| Explore price sensitivity and testable price ranges | [founder-pricing](../../agents-skills/skills/founder-pricing/SKILL.md) | Growth, Sales, Council; Data Specialist checks supplied numerical evidence. |
| Design deliverable offers and objection responses | [founder-offer](../../agents-skills/skills/founder-offer/SKILL.md) | Sales, Copywriting, Growth. |
| Qualify evidence-backed business leads and test a tailored concept | [evidence-led demo acquisition](../sales/evidence-led-demo-acquisition.md) (local shared playbook) | Sales and PM; Growth/Copywriting, Design/Frontend and QA handoffs. Treat private leads and procurement separately; external action requires exact approval. |
| Model contribution, break-even, cash runway and scenarios | [founder-cfo](../../agents-skills/skills/founder-cfo/SKILL.md) | Council financial lens; Data Specialist for reproducible calculations. |
| Plan positioning, acquisition and launch campaigns | [founder-marketing](../../agents-skills/skills/founder-marketing/SKILL.md) | Growth; Copywriting and Content for messaging/campaign assets. |
| Develop brand promise, voice, naming and visual brief | [founder-brand](../../agents-skills/skills/founder-brand/SKILL.md) | Copywriting and Graphics; use the existing brand-domain research route for actual naming/domain checks. |
| Plan business routines, suppliers, staffing and dependencies | [founder-ops](../../agents-skills/skills/founder-ops/SKILL.md) | Product/PM and Coach; specialist legal/technical decisions stay with their owners. |
| Define real-world experiments and launch run sheets | [founder-launch](../../agents-skills/skills/founder-launch/SKILL.md) | Product/PM and Growth; publishing/outreach/spending still follow explicit task scope. |
| Compile the supported business plan and evidence gaps | [founder-plan](../../agents-skills/skills/founder-plan/SKILL.md) | Council and Product/PM; Coach for review of user-defined venture goals. |

## Applying the toolkit

- Reuse the conversation and existing accepted source data; avoid restarting discovery or automatically running all eleven skills.
- Store `founder/` artifacts in the actual venture/output workspace outside this instruction library. Do not put private plans/customer profiles into the public skill tree or Git staging set.
- Read the selected skill's integration preface. Resolve its directory and commands from the actual host. The pack uses Claude syntax upstream; availability, concurrency, accounts and permissions must be checked in the current environment.
- For real subagent workflows, respect the active task's delegation scope and current slots. A simulation is not customer research, a probability estimate, or proof of demand. Do not disguise a single-agent exercise as an independent panel or fabricate panel answer files.
- Keep projected figures, actual business results, simulated panel evidence, and real experiments distinct. A tool's `Profitable` label is a conditional scenario result, including any missing evidence; it cannot establish production readiness or actual profitability.
- Financial scripts retain upstream floating-point/dollar-report conventions. Use them for matching exploratory scenarios, preserve currency/provenance, and independently verify material decisions using currency-correct exact arithmetic. Production money continues to follow the shared integer-subunit/wire contract.
- Draft plans and copy within scope; a workflow describing ads, outreach, suppliers, budgets, guarantees or launch actions does not itself authorize external commitments.

## Installation and provenance

All eleven skills are bundled under `agents-skills/skills/founder-*`, each with the upstream MIT license and a pinned `SOURCE.md`. Selective installation uses the existing setup CLI. `founder-plan` requires the sibling `founder-cfo` skill; install both when selecting the plan compiler.

The [upstream repository](https://github.com/Jakeschincariol/founder-skill) was reviewed at `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`. Python helpers were retained unchanged; local compatibility changes are documented per skill. The upstream test suite validates supplied tools, not whether simulated customers predict real demand or projections will occur.
