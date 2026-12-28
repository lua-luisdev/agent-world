# Digital product simulation panel (on demand)

MiroFish-inspired, optional hypothesis generation for digital products. Use only when
the founder or authorized task explicitly calls for a simulated market, customer
panel or digital-product scenario comparison. Do not run this automatically during
Council, onboarding, development, testing or routine discovery. Physical businesses
require direct local observations of location, equipment, staffing, power, queues,
safety and paid demand; a persona panel cannot reproduce those conditions.

## Choose the smallest useful method

Reuse [founder-consumer](../../agents-skills/skills/founder-consumer/SKILL.md) for
independent buyer interviews and [founder-board](../../agents-skills/skills/founder-board/SKILL.md)
for decision review. This reference adds controlled comparisons, journeys and
optional interaction between personas, without creating another mandatory agent.
Council moderates; Product/PM defines hypotheses and actual journeys; Growth and
Sales review objections, offer and channel assumptions. A separate reviewer
challenges conclusions, never fabricates panel responses.

- Default: host-native subagents when the requested run permits delegation.
  Select a small, diverse panel (for example 6–12 fictional adults or business
  buyer roles), using bounded waves, actual concurrency and agreed resource limits;
  enlarge only for a concrete reason. If delegation is unavailable, report a
  single-agent perspective exercise as such, not an independent panel.
- Optional external engine reference: [MiroFish](https://github.com/666ghj/MiroFish)
  and its [maintainer FAQ](https://github.com/666ghj/MiroFish/issues/726).
  It is an agent-based simulation project, not a verified demand-prediction service.
  No external engine, model, graph service, installation or credentials are bundled.
  Before any separately authorized use, verify the current upstream license
  (AGPL-3.0 at reference review), version, dependencies, security, data flow,
  provider terms, hosting cost, and applicable deployment/network-source
  obligations. Prefer a separate, explicitly approved environment and synthetic
  inputs; no automatic dependency downloads, credential sharing, API calls or
  publication. A static demo is not an executed simulation.

## Run protocol

1. **Define the decision:** product/version, target market, decision owner,
   journey and baseline, competing variants, falsifiable hypotheses, the observed
   measures and stop criteria established before seeing results. Set total panel
   size, rounds, model/tool/spend/time cap and permissible inputs. If actual
   resources cannot be bounded, perform a smaller authorized exercise or stop.
2. **Build fictional cards:** segment by relevant jobs, budgets, device/network
   context, experience, trust concerns, accessibility needs and alternatives.
   Ground assumptions in consented/authorized aggregate observations or public
   permitted evidence, noting date and confidence. Don't infer personal traits,
   reproduce real people's identities, copy customer records, include secrets,
   or transfer private company information to an external engine. Mark unsupported
   attributes explicitly hypothetical; do not stereotype demographic groups.
3. **Freeze comparable stimuli:** provide all buyers the same factual scope,
   prices, available/absent capabilities, journey and scenario constraints. For A/B
   comparisons randomly counterbalance variant order or use independent matched
   arms; keep all non-treatment factors fixed. Record persona seed/IDs, variant
   revision, prompt, actual model/runtime, limits and assignment. No leading
   instructions, invented product facts, or sharing prior answers before
   independent responses.
4. **Collect independently:** ask each actual worker to walk the scenario and
   report action choice, reason, objection, evidence gaps, confusing step, expected
   alternative, and what observation could change their mind. Retain refusals,
   contradictory responses and incomplete runs; no retries to get preferred
   answers. For network effects (e.g. marketplace coordination), allow only
   bounded, explicitly modeled interactions after the independent round. Log
   assumptions/topology, order, events and shared context; keep social influence
   outcomes separate from independent responses. No actual accounts, payments,
   messages, sign-ups, website interaction or paid tests.
5. **Challenge:** compare with the simple independent-panel or no-network baseline.
   Repeat with distinct persona seeds/order, sensitivity to segment composition,
   skeptical framing and assumptions within budget. Record disagreement, instability,
   failed cases, sample denominator and missing responses. Similar LLMs/prompts
   have correlated biases; multiple agents are not independent real people.
6. **Report and transfer:** preserve provenance, hypothetical assumptions, actual
   run counts, objections/themes, variant differences, dissent and confidence
   limitations. State which conclusions change under alternative assumptions.
   Send PM a ranked list of product hypotheses, proposed design changes and
   falsifiable real-world validation (e.g. consented usability test, observed
   funnel metrics or lawful opt-in pilot) with success threshold, denominator,
   owner and budget. A reviewer checks whether the advice follows from results.
   Store artifacts in the authorized private venture workspace, not this repo.

## Output contract

| Field | Required evidence |
| --- | --- |
| Decision and input | Product/scenario revision, factual sources, assumptions and missing evidence |
| Arms and run metadata | Baseline, variant, frozen stimulus, synthetic persona IDs, seed/order, actual model/runtime, declared and actual resource use |
| Result | Actual completed/attempted counts, reasons, objections, failure points, disagreements and missing responses |
| Robustness | Differences across seeds/arms, sensitivity and stated limits, reviewer critique |
| Validation handoff | Ranked hypothesis, measurable real test, threshold, owner, budget/approval gate |

An example request: "Simulate a digital subscription checkout with monthly versus
annual pricing, using the same capability disclosure. Include first-time users and
experienced administrators, compare objections, then propose how to test the
observed friction." No results are implied by this template.

**Hard boundary:** Synthetic personas are not real customers or survey respondents.
Counts are scenario outputs, not calibrated conversion, churn, revenue, market
share, statistical population confidence or evidence of product-market fit. Never
use them as testimonials, demand proof, launch/financial/regulatory approval or
a reason to skip human tests. Even digital UX claims require actual application
and user evidence; Council Stage 5 and all existing authorization gates still apply.
