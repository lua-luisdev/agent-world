# Design direction and conversion quality handoff

Load this reference for new or explicitly redesigned campaign visuals, landing pages and acquisition concepts, for AIDA/PAS/BAB variant work, or when reviewing those handoffs. Do not load it for unrelated maintenance, educational videos or backend work. Existing brand tokens, approved copy, accessibility rules and project-specific acceptance criteria remain authoritative. The [marketing-psychology route](additional-skill-routing.md) and role-specific design, production and editorial references still apply. Creative ideation and specialist render techniques remain separate opt-in workflows; this contract does not install tools or prescribe a renderer.

Use the [blank handoff template](../../templates/workflows/design-conversion-handoff.md) in the private project/output workspace. Reference IDs and revision IDs should resolve to artifacts in that workspace, not copied client/prospect data in this instruction repository. Never include credentials, personal information or proprietary reference media here.

## Design brief before production

Graphics and UI/UX supply intentional art direction; Frontend implements the approved design and QA independently verifies the relevant output. If only one role is actually available, label any self-review and do not invent independent review.

| Required field | Meaning |
| --- | --- |
| Brief ID and revision | Identifies the exact brief, owner and artifact revision; note greenfield, approved concept or preservation-only maintenance. |
| Audience, brand and goal | Named audience and brand/voice constraints; one measurable conversion goal and one primary action. Preserve approved claim/copy IDs and CTA. |
| Reference board | For each reference, record URL or authorized local artifact, date, and the specific principle borrowed (hierarchy, cropping, rhythm). References are inspiration, not permission to reuse logos, artwork or distinctive layout. |
| Approved asset register | ID, source/creator, license or permission evidence, allowed use (including modification and channel), approval and any restrictions. Use original or properly licensed assets; record unresolved rights as a blocker for use. |
| Typography and composition | Display/body pairing, scale, weight, fallback/font rights, hierarchy, spacing/negative space, focal subject, contrast and alignment. State how choices support the one goal, not a generic aesthetic. |
| Motion and responsive direction | Intent, trigger, duration/easing, static or reduced-motion alternative, desktop/mobile behavior, breakpoints and target platform dimensions/safe zones; opt out of motion when it adds no value. |
| Deliverable and review | Target file format or implementation route, approved reference revision, intended use, review owner, acceptance checks and approval state. |

For concept previews, visibly mark concept/not-live status where applicable, use synthetic rather than private customer data, no invented metrics or testimonials, and no real payment or unintended form submissions. An asset approved for internal review is not necessarily licensed for public distribution.

## Visual and implementation review

Review actual outputs against the approved brief, recording check result as pass, fail, blocked or not applicable with rationale. Cite the artifact revision and evidence for each applicable check. A storyboard, successful build or screenshot alone is not a complete visual acceptance test.

- **Desktop and mobile:** capture representative viewports or target media dimensions; inspect layout, whitespace, text wrapping, image crops, hierarchy, touch controls and target safe areas. Record actual viewport/dimensions.
- **Accessible interaction:** check semantic structure, keyboard focus and operation, reading order, sufficient contrast, descriptive alt text/captions where appropriate, reduced-motion behavior and zoom/reflow. Record manual and automated checks separately; static media should receive format-appropriate contrast/readability checks.
- **Copy and goal:** compare exact approved copy and claim IDs, verify the one primary CTA and destination, and check meaningful loading/error/empty states when relevant. Label illustrative concepts honestly; unchanged approved legal text and brand layouts must remain intact.
- **Rights and final delivery:** confirm actual approved asset and font IDs, licenses, no unsupported claims, correct exports, no private material or inappropriate live interactions. Check actual output playback for video under the production contract; do not report a render if only a brief exists.

Record a failed or blocked applicable check as needing correction or an explicitly accepted limitation; never call it verified. If the brief or candidate changes materially, recheck affected requirements and obtain renewed approval when the previous approval covered a different version. Permission to draft does not authorize public sharing, spending or sending to prospects.

## Conversion variants: AIDA, PAS and BAB

Start from verified positioning, real buyer context and the existing PAS route. Use each framework only when testing alternative persuasive structures is useful; avoid adding all three to every deliverable.

| Framework | Structure and good fit |
| --- | --- |
| AIDA | Attention, Interest, Desire, Action — start with a relevant hook, connect to a concrete benefit, make the desired outcome credible, then provide the agreed action. Useful when buyers need context or awareness. |
| PAS | Problem, Agitate, Solution — state a verified problem, explain its genuine consequence without exaggeration, then present the solution. Reuse the existing Copywriting PAS pattern; useful when the problem is already recognized. |
| BAB | Before, After, Bridge — describe the current state, a plausible desired state, and how the offer helps bridge the gap. Useful for explaining a concrete process transition. Label hypothetical outcomes as such, not measured results. |

The same audience, offer, channel, primary CTA and verified claim/evidence set should remain fixed when comparing frameworks. Prepare one card per variant with framework and revision ID, copy sections, hypothesis, claim IDs/source and confidence, CTA, owner, approval state and selection rationale. Remove or qualify unsupported claims rather than borrowing persuasive language from fabricated testimonials, scarcity or false social proof. Copywriting applies the role's existing editorial filter. Growth and Sales select one approved variant appropriate to the buyer; Content and Video consume that exact approved variant and design brief rather than reinterpreting claims or switching the goal. Updating wording, assets or CTA requires reviewing the changed revision.

## Experiment and selection

First perform a desk review: reject unsupported claims, wrong audience/offer/CTA, incorrect framework or privacy/rights violations; choose one eligible variant based on documented buyer context. Label this recommendation as a hypothesis, not an empirical winner. Never deliver multiple variants to one prospect as a test. A small pilot may use one selected variant per qualified prospect and report descriptive outcomes only.

When a controlled comparison is justified and authorized, predefine the hypothesis, eligibility, mutually exclusive comparable cohorts, random assignment where practical, consistent channel/offer/CTA, primary event and denominator, window, minimum sample and stopping rule. Log the approved delivered artifact revision, delivery/exposure, clicks (secondary only), qualified replies or bookings/host signups (as appropriate), costs, opt-outs and exclusions. Count unique eligible units consistently; for outreach the denominator is approved delivered messages or unique delivered recipients, as specified in advance. Report counts and denominator, rate and limitations; no denominator means no rate. A missing/insufficient cohort, uncontrolled differences or ambiguous outcomes do not establish a winner. Do not select based on impressions alone or imply causal lift from a tiny nonrandom pilot.

Use the [synthetic fixture](../../templates/workflows/design-conversion-example.json) and its tests for contract review, not proof of real buyer conversion or live agent/renderer behavior.
