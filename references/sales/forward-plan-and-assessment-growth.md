# Forward-plan signals and assessment-led growth

Use the [evidence-led-growth skill](../../agents-skills/skills/evidence-led-growth/SKILL.md), [evidence-led demo acquisition](evidence-led-demo-acquisition.md), [MEDDPICC](meddpicc-qualification.md) where applicable, and [privacy and operating mode](../shared/operating-modes-and-privacy.md). Sales qualifies accounts; Growth owns campaign and assessment hypotheses; Copywriting verifies claims; Product/PM validates delivery economics; Frontend/UI/UX own the assessment implementation and accessibility.

## Account evidence and decision contract

| Field | Rule |
| --- | --- |
| Organization and source | Canonical organization, source URL, source permission, source type, publication and checked dates, precise observed fact |
| Forward plan | Specific planned milestone/date or interval, status and evidence that it is still ahead; if ambiguous/undated, research only |
| Qualification | Specific friction/need evidence, delivery fit, legitimate buyer route, existing demand and economics; budget/decision authority unknown until evidenced |
| Alternatives | One counterexample or competing explanation, e.g. already contracted internally, vacancy not procurement |
| Decision | Stop (suppressed, duplicate, restricted, canceled/completed); hold research (unverified or stale); formal process review (procurement); internal one tailored solution/discovery question (eligible private prospect only) |
| Outcome | Never treat intent, booked call, or draft as an actual paid win; follow the existing approval contract for each external action |

Use point-in-time evidence. A company may already have delivered the project announced in a prior-year report, so require a current status check. Keep a per-prospect cap and stop when scope/approval/budget limits are met.

## Assessment and comparative experiment

- Use a short, mobile-friendly wizard and transparent progress; include unknown/not applicable options and avoid asking for sensitive details. Give results plus one prioritized practical action before any optional contact step.
- Route answers to a minimum useful next step (website discovery, appointment/booking workflow, automation, bespoke application, consulting, or no purchase yet). Explanation must reference input and alternatives; do not force a product sale when an inexpensive existing solution is enough.
- Record optional inquiry consent with clear purpose, timestamp and channel; distinguish requesting an answer/service from ongoing marketing consent; never default marketing to true. Respect accessibility, unsubscribes, suppression, retention/deletion requirements. Do not claim integrations or scheduling that are not implemented/tested.
- Test a direct inquiry cohort and an assessment cohort using like-for-like traffic and frozen attribution/eligibility. Track start, completion, result shown, voluntary inquiry, qualified inquiry, attended call, proposal, paid win; avoid tracking answers/identity in analytics unless independently justified and authorized.
- Primary metric: cost per independently qualified inquiry; secondary metrics: attended calls, paid wins and contribution margin. Record spend + labor + tools, numerator/denominator/time window, exclusions and minimum sample/stop condition before launch. Suspend if cost ceiling, consent, data quality or poor economics fails; a small sample is descriptive, not established lift.

## Offline evaluation

The [synthetic cases](../../templates/sales/evidence-led-growth-fixtures.json) exercise the forward-plan and funnel gates via [the declared-input checker](../../scripts/check_evidence_led_growth.py). Run `python3 scripts/check_evidence_led_growth.py templates/sales/evidence-led-growth-fixtures.json`. This checks only declared input conditions; it cannot verify the truth of sources, real budgets, actual conversion, consent logs, legal compliance, or authorize spending, posting or outreach.
