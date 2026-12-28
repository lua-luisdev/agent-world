# Project agent instruction reconciliation — template

Use [developer initialization workflow](../../references/shared/project-instruction-reconciliation.md). This is a template, not source-of-truth project instructions; replace the placeholders with evidence from the authorized repository or mark unknown. Keep the project owner's existing manual rules intact.

<!-- agent-world:project-init:start -->
## Project facts and scope
- Repository/package(s), current branch and initialization scope:
- Actual stack/runtime and compatible versions (manifest/lockfile references):
- Source layout and established architecture/conventions:
- Authoritative README, ADRs, API contracts and scoped instruction files:

## Actual commands
| Purpose | Verified project command/source | Check result or not-run reason |
|---|---|---|
| Development/start | | |
| Build | | |
| Test | | |
| Lint/format/typecheck | | |
| Safe local services and migration/reset | | |

## Implementation boundaries
- Auth/authorization, tenant and data handling, state/financial invariants when applicable:
- Working conventions, component/API boundaries, and migration compatibility:
- Existing provider interfaces and secrets policy (reference names only, never secret values):
- Required acceptance tests and review/approval boundaries:
- Not applicable instructions omitted; unresolved conflicts and owner:
<!-- agent-world:project-init:end -->

## Manual/project-owner guidance
Preserve any existing guidance here and elsewhere outside a confirmed generated region. Do not insert constraints that were not verified.

## Initialization evidence (private workspace or PR summary)
- Files and prior versions, selected canonical file, alias/symlink choices:
- Evidence and scoped diff of stale boilerplate reconciliation:
- Preserved rules, unresolved conflicts, actual commands run, and not-run prerequisites:
