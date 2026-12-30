# Evidence-led demo acquisition

Use this playbook when the user requests business-prospect discovery, qualification, a tailored software concept, or a demo-led campaign. Sales owns qualification; Product/PM owns scope and delivery fit. Reuse the [founder offer and launch routes](../founder/skill-routing.md), [MEDDPICC](meddpicc-qualification.md) for applicable deal tiers, and [shared privacy and claims policy](../shared/engineering-and-agent-policy.md). No bulk speculative builds or automatic outreach.

## 1. Evidence before production

For forward-plan public signals and incoming assessment or educational campaign leads, additionally use [forward-plan signals and assessment-led growth](forward-plan-and-assessment-growth.md). Verify the plan remains relevant and ahead; acquisition economics and contact consent are independent evidence gates.

Define the venture, offer, ICP, budget, effort ceiling, channel and review owner. Work from authorized public business sources or user-supplied records. Capture an evidence ID, source URL/reference, observed date, precise observation, source access permission, and whether the observation was verified or inferred. Separate an observed manual booking form from the hypothesis that the business wants replacement software. Treat missing or conflicting evidence as unknown; test alternatives and keep a counterexample. Record the work performed, not an assumed live scrape. Avoid private personal contacts, credentials, restricted sources, claims of consent based on public listings, or collecting information beyond the task.

Screen a small cohort first (e.g. ten prospects, at most three concepts; configurable by the owner). Deduplicate by organization and check suppression, prior active relationship, evidence freshness, credible opportunity, delivery fit, and a legitimate decision-maker route. If the pain, frequency/effort, budget owner, or current solution is unknown, mark discovery questions before promising ROI. Prefer an inexpensive audit or qualified question over a demo when it would provide equal value. The opportunity cost of a concept includes research, design, hosting, model spend, and QA.

## 2. Route the opportunity

- **Private lead:** a source-backed specific business friction, plausible service fit, buyer route and no known suppression or conflicts can justify an internal draft/concept. A poor-looking website alone is insufficient. Validated signals do not establish willingness to pay. Weak or unknown leads stay in research; explicitly record evidence gaps rather than creating speculative demos.
- **Procurement:** use the issuing body's formal notice, source reference/identifier, deadline with time zone, scope, eligibility and required documentation. Verify open status and mandatory requirements. Unknown/conflicting or expired requirements block tender advancement pending review. Route only through the official process; no speculative private pitch or demo to bypass it.
- **Suppressed, prohibited, duplicated or unsupported:** reject/hold rather than escalating activity. No fabricated lead records or promises of automatic delivery.

The local offline [decision fixture](../../templates/sales/lead-acquisition-fixtures.json) illustrates three routing scenarios and the [validation helper](../../scripts/qualify_demo_lead.py) tests declared gates. A passing fixture is not external evidence verification, legal advice, real-agent evaluation, or authorization.

## 3. Role handoffs and internal concept

| Role | Accepts | Returns |
| --- | --- | --- |
| Sales/Business Development | Venture/offer scope and authorized evidence | Candidate sheet, evidence IDs, route, buyer context, unknowns, disqualifiers, one clear discovery/CTA hypothesis |
| Product/PM | Qualified candidate and scope | Outcome to demonstrate, bounded effort estimate (range/assumptions), budget ceiling, proposed acceptance, decision whether audit/question is sufficient |
| Growth + Copywriting | Approved evidence, intended outcome, CTA | One selected truthful outreach draft; alternative copy limited to the same audience/offer hypothesis, not multiple messages to the same lead |
| Graphics + UI/UX | Approved outcome, references, assets/rights | Original labeled concept brief, approved asset provenance, mobile/desktop intent; no misleading association with the prospect |
| Frontend | Bounded concept brief and QA checklist | Isolated internal preview artifact, no client/production credentials, real data, payment processing, forms sending data, impersonation or public indexing |
| QA | Versioned preview artifact and message | Verify mobile/desktop behavior, private access, expiry, source-supported claims, no broken interactions or unintended network actions; report unexecuted checks |

If actual role dispatch is unavailable, record a single-agent review and unrun independent checks. Do not invent separate reviewers or persist project/prospect artifacts in the instruction repository. Keep internal previews authenticated or time-limited and clearly labeled as speculative; `noindex` alone is not access control. Use lawful assets, no copied proprietary design; don't claim features not shipped. Keep only needed evidence and artifact versions in the approved private workspace.

## 4. Approval and outcome gates

An internal draft is neither approved nor sent. For each proposed external step record exact action, recipient/channel or destination, artifact version/hash, price/spend/currency (including zero), requested audience and permitted time window. Human authority must explicitly approve that exact action before the execution system checks policy, validates current approval and suppression, and acts. A changed draft, recipient, destination, spend, expired or revoked approval requires new review. Never send, publish, pay, bid, register, or sign based on a skill load, fixture output, model statement, screenshot, previous proposal or soft signal. Keep outreach restricted to authorized channels, honor opt-outs and suppression, and avoid volume-based spam.

Record funnel stages with timestamped evidence: screened, qualified, draft/QA ready, approved, actually delivered, positive reply, meeting, proposal, won/lost, opt-out, revenue actually received. No invented conversions. Track qualified yield, research and production cost per qualified lead, positive replies per delivered message, meetings/proposals, paid contracts, and gross contribution per labor hour including model/hosting costs. Compare to a measured baseline with comparable cohorts. Small pilots are descriptive; do not infer a causal lift from a few responses. Stop when effort or approval limits are exceeded; review failed cases and revise the next bounded pilot.
