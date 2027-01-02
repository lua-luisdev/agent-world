# Coordination, Diagrams, Teaching, Buyer Psychology & Recent Research

Load only the skill matching the active task. Each bundled package records its reviewed revision, upstream license, runtime notes, and local compatibility contract in `SOURCE.md`. Installation is separate from executing its workflows or provisioning external services.

| Skill and source | Task trigger | Relevant roles |
| --- | --- | --- |
| [chief-of-staff](../../agents-skills/skills/chief-of-staff/SKILL.md), Matt Pocock | Explicitly requested Chief of Staff or delegated long-running goal coordination, with accepted scope. | Product/PM, Executive Council, Coach, Agent Creator/Reviewer. |
| [anatomy](../../agents-skills/skills/anatomy/SKILL.md), orinocoz | Detailed interactive isometric/mechanical figures where that visual treatment fits the requested explanation/design. | Teacher, Graphics, UI/UX, Video Creator. |
| [teach](../../agents-skills/skills/teach/SKILL.md), Matt Pocock | Explicit `/teach` or requested ongoing learning workspace with lessons, mission and learning records. | Teacher; Coach can hand off a requested study/learning workspace. |
| [marketing-psychology](../../agents-skills/skills/marketing-psychology/SKILL.md), Corey Haines | Ethical buyer-behavior models, persuasion hypotheses, messaging, onboarding or conversion decisions. | Growth, Copywriting, Sales, Product/PM, UI/UX, Content. |
| [last30days](../../agents-skills/skills/last30days/SKILL.md), Matt Van Horn | Requested recent-topic/community research or explicit Last30Days workflow with a defined date window. | Council, Product/PM, Growth, Sales, Content, Teacher, Video Creator, Data Specialist, Day Trader. |

## Invocation, scope and output boundaries

Chief of Staff and Teach preserve upstream explicit invocation through their host metadata (`allow_implicit_invocation: false`). Attaching them does not turn every ordinary task into a delegated run or a stateful course. Reuse accepted task/mission inputs rather than restarting discovery. Follow actual host concurrency and tool availability. If required subagents or a companion procedure are absent, report the gap and continue independent scoped work without claiming nonexistent dispatches.

Chief of Staff references optional `retro`, `to-spec`, `to-tickets`, and `implement-spec` procedures. They are not silently installed. Scheduling, issue publication, unrelated refactors, host memory changes, and persistent wiki writes still require applicable task scope and an accepted destination. No automation is created by installation.

For explicit cross-role delivery or planning a handoff, use the [coordinated work-order contract](coordinated-work-orders.md). It defines accountable ownership, bounded permissions/budget, versioned evidence, review and external-approval states without silently activating Chief of Staff.

Filled course files, research exports, coordinator wikis and generated figures belong in the actual project/output workspace outside this instruction repository. Private lightweight preferences remain in ignored profile storage; credentials stay in the host's secret mechanism.

## Figure and teaching fidelity

Anatomy is a specialized illustration style, not the default for every chart. Preserve source meaning, actual numerical models, existing approved layouts/tokens, accessibility, and the user's requested scope. Example build success does not establish browser/WebGL audit success. Gallery submission, prompt/source upload, and session export happen only within explicit applicable authorization.

Teach's workspace is for an ongoing learning request. Use the Teacher's normal summary/explanation workflow for one-off questions. Assess actual learner work, preserve mission-change confirmation, and keep reusable lesson styles/components. Installation does not demonstrate learner mastery or learning effectiveness.

## Buyer psychology and research evidence

Use marketing psychology as a source of testable hypotheses; avoid unsupported universal claims, false social proof/urgency/scarcity, and deceptive choices. Preserve approved copy and user autonomy. Link measured conversion claims to actual evidence, not the presence of a named psychological model.

Last30Days requires its actual Python engine/runtime and conditional reference workflow. Check its `RUNTIME_REQUIREMENTS.json` and runtime reference before engine use. A separately performed web search must not be reported as an engine run. Optional provider accounts, source access, browser sessions and paid requests are not configured by installation. Do not run login, credential/cookie extraction, doctor/repair, source setup, watches, or background collection merely because the skill is installed.

For a requested research run, preserve source/date/coverage limitations and direct citations; popularity/engagement is not correctness or population evidence. Verify consequential factual claims against primary sources. For markets, also apply the [trading/data routes](trading-and-data-skill-routing.md) and [sector-news contract](../trading/sector-news-routing.md): community chatter is catalyst context, not an executable quote or trading permission. The daily-news workflow keeps its tech-only, on-demand scope.

Before collecting any requested public or authorized evidence, use the [source intake and provenance workflow](public-research-evidence.md). It selects permitted existing tools, labels incomplete coverage, and stops when access is unavailable; no third-party integration or source setup is implied.
