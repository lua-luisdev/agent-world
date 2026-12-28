# Agent World

Portable master agent instructions, domain references, private goal scaffolding, and selectively installed skills for Codex, Claude Code, and Antigravity.

## Repository layout

- [AGENTS.md](AGENTS.md) is the workspace entry point for task routing and shared rules.
- [Project index](PROJECT_INDEX.md#master-specifications) lists the role specifications in [agents/](agents/).
- [references/](references/) contains the playbooks loaded by each role.
- [agents-skills/](agents-skills/) contains bundled skills and installation guidance.
- [templates/](templates/) contains reusable scaffolding. [scripts/](scripts/) contains setup, validation, and offline tools.

## New environment

Requires Git and Python 3.10+; timezone validation during interactive setup also requires the system timezone database. The setup and checks use the Python standard library.

Agent World is public and can be cloned over HTTPS without a GitHub account.

```sh
git clone https://github.com/luisthe-dev/agent-world.git
cd agent-world
python3 scripts/setup_environment.py init --interactive
python3 scripts/setup_environment.py list
python3 scripts/audit_docs.py
python3 -m unittest discover -s scripts
```

For an unattended setup, use `python3 scripts/setup_environment.py init` and edit the generated local profile files afterward. Run `python3 scripts/setup_environment.py --help` or add `--help` after a subcommand to inspect its options.

Complete setup by selecting the roles you want, saving any preferred routes, and installing skills for your agent host:

```sh
python3 scripts/setup_environment.py select life_business_coach executive_council product_project_manager
python3 scripts/setup_environment.py prefer planning product_project_manager
python3 scripts/setup_environment.py skills --target codex --dry-run
python3 scripts/setup_environment.py skills --target codex
```

Replace `codex` with `claude`, `antigravity`, or `agents` for the corresponding host. Use `select all` to enable every role. The sections below explain profile editing, role-specific preferences, and selective skill installation.

Open this repository as your agent workspace. Codex reads `AGENTS.md`; `CLAUDE.md` points to the same instructions. For another workspace or host, explicitly point the agent at this repository's absolute `AGENTS.md` path and have it resolve references relative to the library. Antigravity can use that instruction path in its workspace rules; no host-specific global configuration is silently overwritten.

## Automatic checkout updates (opt-in)

Use a dedicated Agent World clone, not your product repository. After reviewing the trusted repository URL and branch, enable managed updates once. For the canonical upstream clone:

```sh
python3 scripts/setup_environment.py update enable --remote origin --branch main --url https://github.com/luisthe-dev/agent-world.git
python3 scripts/setup_environment.py update status
```

For a fork or another approved remote, use that remote's exact configured URL and approved main/master branch; do not copy the example blindly. Choose the reviewed branch where your normal PR/merge governance publishes changes. Enable does not fetch or change files.

Make the following the normal way you start a new CLI agent session (from the library, or use the absolute setup-script path from your project directory):

```sh
python3 /path/to/agent-world/scripts/setup_environment.py update launch codex
python3 /path/to/agent-world/scripts/setup_environment.py update launch claude
```

You can create a one-time shell alias to the command instead of typing it each time; arguments after the host executable are forwarded unchanged, except for one optional leading `--` separator consumed by the wrapper. Use two separators if the host must receive a literal leading `--`. The wrapper calls the installed CLI in your current working directory, checks once before launch, and keeps a checkout lock while that managed process is active. A simultaneous managed launch returns busy without starting another session; wait for the existing session to close, or use a separate dedicated checkout. It never updates an in-flight managed session. The checkout's selected bundled skills and instructions are available on the next new session; existing project/host instructions and separately installed global/custom skill copies stay untouched.

For direct/unwrapped Codex, Claude, Antigravity or ChatGPT app sessions there is no universal startup hook installed by Agent World. Configure a supported host pre-launch integration exactly once, or run this command **before** opening the host and avoid concurrent sessions against the same clone:

```sh
python3 /path/to/agent-world/scripts/setup_environment.py update check
```

Do not invoke updates from within a running agent task. The wrapper protects managed sessions only; it cannot detect unrelated editors, direct Git operations or unwrapped agents. Close all readers of a shared checkout before any manual check or pull. Re-running setup `init` for an enabled checkout checks first and uses the current initializer.

Automatic checks only fetch the pinned remote branch and fast-forward a clean matching checkout. Dirty, divergent, detached, other-branch or misconfigured checkouts are preserved and reported, never stashed, reset or switched. Offline checks continue to use the last available revision for a managed launch. A merge that did not complete blocks launch so you can inspect the checkout. The check has a bounded Git time budget, suppresses interactive Git prompts, and reports before/after commit IDs. No push, background job, task restarting, host configuration change or global skill reinstallation occurs. A trusted remote URL is not code-signature verification; only trust branch changes you actually approve.

The updater always uses the currently installed public-path allowlist, never the incoming revision's allowlist. The reviewed CI workflow at `.github/workflows/agent-world-ci.yml` is included; other new workflow paths are not implicitly approved. If a future release changes the allowlist and introduces a newly permitted path together, the updater reports `skipped_unsafe_paths` and retains the previous checkout. With all managed sessions closed, review the upstream diff and its new path/object modes against the public-source policy before manually integrating the exact reviewed revision with a clean-checkout fast-forward (`git merge --ff-only --no-overwrite-ignore <reviewed-commit>`). Then run the documentation audit, public-index check and tests before launching another session. Do not bypass private-path checks or broaden the allowlist just to make an update pass.

```sh
python3 scripts/setup_environment.py update disable
python3 scripts/setup_environment.py update launch --no-update codex
```

Disable is persistent for this checkout. The launch override is one session only. Existing explicitly installed skill copies can be refreshed through the normal reviewed `skills` workflow; automatic Git updates deliberately never overwrite them.

## Private goals and preferences

Setup creates ignored `profile/personal.md`, `profile/goals.md`, `profile/preferences.json`, and `profile/agent-overrides.md` with owner-only permissions on POSIX systems. Enter personal/business goals, baselines, targets, review dates, and working preferences there. Blank fields remain unknown. Existing profile files are never overwritten by setup.

```sh
python3 scripts/setup_environment.py select life_business_coach executive_council product_project_manager
python3 scripts/setup_environment.py prefer planning product_project_manager
python3 scripts/setup_environment.py select all
```

Agent IDs are the filenames in `agents/` with the `_agent_md.md` suffix removed. An empty enabled list uses automatic routing across the catalog. Edit local JSON for timezone, writing preferences, selected skills, and preferred task/domain routes. Edit the local override Markdown for individual role tweaks. The routing contract loads these preferences before selecting a role. Host-supplied model choice, permissions, and tools stay under the host's control.

Private profiles do not travel through Git. Back up and transfer `profile/` through your own private storage, then rerun setup to create any missing files. Secrets belong in the host's secret mechanism. Local broker runtimes and existing archives remain on the originating machine.

## Install skills

Run `python3 scripts/setup_environment.py list` to see the bundled skills. Task-based loading works directly from `agents-skills/skills/`, which is also where source changes and upstream license attribution belong.

```sh
python3 scripts/setup_environment.py skills --target codex --dry-run
python3 scripts/setup_environment.py skills --target codex
python3 scripts/setup_environment.py skills --target claude --skill performance-aware-coding
python3 scripts/setup_environment.py skills --target antigravity --skill exness-research
python3 scripts/setup_environment.py skills --target agents --all
```

The default selection comes from local preferences (four general skills in a fresh profile). Use repeatable `--skill` flags or `--all` to select explicitly. Defaults install to `~/.codex/skills`, `~/.claude/skills`, `~/.gemini/config/skills`, or `~/.agents/skills`; `CODEX_HOME` and `CLAUDE_CONFIG_DIR` are respected. Use `--dest /chosen/skills` for another directory. Existing skills are protected; `--replace` explicitly refreshes same-named destinations after you review local edits. Restart or reload your agent host if it caches installed skills.

## Founder toolkit

The eleven [founder skills](references/founder/skill-routing.md) are bundled with their upstream MIT license and pinned provenance. Relevant strategy, Product/PM, Growth, Sales, Copywriting, Graphics, Content, Coach, and Data roles load only the workflow needed for the active task.

```sh
python3 scripts/setup_environment.py skills --target codex --skill founder-board
python3 scripts/setup_environment.py skills --target codex --skill founder-plan --skill founder-cfo
python3 scripts/setup_environment.py skills --target codex --all
```

`founder-plan` imports a sibling helper from `founder-cfo`, so install both when selecting the compiler. Existing installations stay protected unless you explicitly choose `--replace`. The installed skills are available on the next turn; reload/restart your host if it caches skill discovery.

Board lenses and buyer panels are simulations; financial outputs are conditional projections. The upstream financial helpers use floating-point calculations and dollar-formatted reports, so preserve currency/assumptions and verify material decisions independently with exact, currency-correct arithmetic. They do not replace production ledger rules, real customer validation, or specialist approval. Keep filled `founder/` artifacts in the actual venture workspace outside this instruction library.

## Additional coordination, visual, teaching and research skills

The [additional skill route](references/shared/additional-skill-routing.md) maps `chief-of-staff`, `anatomy`, `teach`, `marketing-psychology`, and `last30days` to the relevant agents. Chief of Staff and Teach retain their upstream explicit-invocation policy; the other skills load only for matching tasks.

```sh
python3 scripts/setup_environment.py skills --target codex --skill chief-of-staff --skill anatomy --skill teach --skill marketing-psychology --skill last30days
```

Anatomy includes its local examples/runtime helpers; Last30Days includes its engine and conditional references. Check each package's `RUNTIME_REQUIREMENTS.json` and skill instructions before execution. Installation does not install browser/provider dependencies, authorize external publication, configure credentials, create a course/wiki, or start background research. Upstream revision, license, original metadata and local adaptations are documented per skill. Existing shared/global skill copies are preserved; the requested Codex installations use the reviewed bundled versions.

## Creative capability routes

Five instruction-only [creative skills](references/shared/creative-skill-routing.md) map AntiAlgorithm, Scrolltide, Visualize, Claude Shorts and Sprite Stacking concepts to suitable roles. They do not install upstream engines or redistribute proprietary assets.

```sh
python3 scripts/setup_environment.py skills --target codex --skill creative-divergence --skill scroll-driven-web --skill interactive-visual-explainer --skill cartoon-short-production --skill pixel-sprite-stacking
```

## Teacher and video workflows

Use `teacher_explainer` for questions, project walkthroughs, document summaries, and learning material. Use `video_creator` for explanatory, product/platform, promotional, documentary, social, and creative videos. The teacher supplies the learning/source map; the video creator owns script adaptation, visuals, narration, editing, captions, rendering, and playback QA. Copywriting, Graphics, and Content contribute their relevant expertise.

```sh
python3 scripts/setup_environment.py select teacher_explainer video_creator copywriting_positioning graphics_designer content_creator
python3 scripts/setup_environment.py prefer explanations teacher_explainer
python3 scripts/setup_environment.py prefer video video_creator
python3 scripts/setup_environment.py skills --target codex --skill source-grounded-explainer --skill video-production
```

`select` replaces the enabled-role list; include other roles you want, or use `select all`. Existing explicit selections stay unchanged when new roles are added. Example requests: “Summarize this project for a new teammate,” “Explain this document to a beginner,” “Turn this design document into a narrated explainer,” or “Create a product walkthrough/social clip from these assets.”

Both agents can grill you or ask focused questions to confirm understanding. Ask “Grill me before you start” for a discovery round, or let them clarify material ambiguity automatically. They reuse prior answers, ask up to three focused questions per round, reflect back decisions, and stop when the brief is clear or you ask them to proceed. The Teacher can also use a short teach-back/application question to check learning when appropriate.

Expanded workflows load detail only when needed:

| Teacher / Explainer | Video Creator |
| --- | --- |
| Long-document and cross-source synthesis, conflicts and version coverage | Story treatments, scene/shot design, generated-shot prompts and visual continuity |
| Adaptive tutoring, lessons/curricula, worked examples and misconception correction | Narration/dialogue, sound, editing and actual-duration timing |
| Requested study plans, practice, feedback and assessment rubrics | Captions, subtitles/dubbing, localization and aspect variants |
| Project/change walkthroughs and source-mapped learning handoffs | Multi-service job/budget tracking, render QA and revision impact |

For a larger task, start from the [teaching brief](templates/workflows/teaching-brief.md) or [video production brief](templates/workflows/video-production-brief.md), filling only relevant fields in your project/private output workspace. For example: “Compare these documents and explain their disagreements,” “Teach this concept with a worked example and practice,” or “Adapt this lesson into a narrated video with portrait and landscape versions, captions, and an editable source.”

The production workflow discovers available tools and services for each job. Installing these skills does not install a video engine, provision provider accounts, authorize paid generations, or publish media. Missing render prerequisites are reported explicitly while useful script/storyboard work continues. See the [video service workflow](references/video/production-workflow-and-services.md) and [tool routes](references/video/tools-and-skills.md).

## Sports betting and prediction markets

Use [Sports Betting Research](agents/sports_betting_agent_md.md) to analyze fixtures, sportsbook lines, and simulated wagers. Use [Prediction Market Research](agents/prediction_market_agent_md.md) for event probabilities, contract wording, and simulated contract pricing. For a sports event listed on both, each role evaluates its venue's settlement terms before comparing the results.

Both roles use public or supplied data, timestamp their evidence, and support [logged forecasts and paper evaluation](references/forecasting/forecast-validation-and-paper-evaluation.md). Example requests include “Evaluate this fixture against these three-way odds” and “Compare my forecast with this contract's order book and resolution rules.”

The workspace routes the [forecast journal](agents-skills/skills/forecast-journal-and-calibration/SKILL.md), [sportsbook odds](agents-skills/skills/sportsbook-odds-and-settlement/SKILL.md), and [event contract](agents-skills/skills/event-contract-resolution-and-pricing/SKILL.md) skills directly from their bundled copies.

Use [Scheduled Virtuals Research](agents/scheduled_virtuals_agent_md.md) for SportyBet's scheduled simulated leagues. It tests patterns in completed virtual rounds against league baselines and records forward paper entries.

The [SportyBet SQLite journal](references/forecasting/sportybet-sqlite-journal.md) tracks forecasts, ticket legs, wagers, and settlement history locally.

## Git and privacy checks

The root `.gitignore` is an allowlist for reusable source. Keep local reviews and implementation notes in `docs/` and personal context in `profile/`. The documentation audit checks the maintained public source.

```sh
python3 scripts/audit_docs.py
python3 -m unittest discover -s scripts
git add .
python3 scripts/check_public_index.py
git diff --cached --stat
```

The index check examines the exact staged blobs, rejects private/ignored paths and private-key material, and compares content against optional private literals in `profile/private-values.txt`. It prints filenames rather than matched private values. It is a focused guard, not a universal PII detector; inspect the staged diff before committing or pushing. Ignoring files does not remove data from existing history. This repository is initialized from the public allowlist; a later accidental disclosure requires history cleanup and any necessary credential rotation.

See the [project index](PROJECT_INDEX.md), [routing instructions](AGENTS.md), and [local preference contract](references/shared/local-setup-and-preferences.md).
