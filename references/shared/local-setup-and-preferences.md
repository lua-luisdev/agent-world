# Local Setup, Agent Selection & Private Preferences

## Configuration boundaries

- Public master specifications, maintained references, templates, scripts, and bundled skills are reusable source.
- `profile/personal.md` holds private context; `profile/goals.md` holds personal/business goals and horizons.
- `profile/preferences.json` holds enabled agent IDs, preferred routing, timezone, writing preferences, and selected skills. `profile/agent-overrides.md` holds role-specific local behavior.
- Optional `profile/trading.md` records broker/instrument context without granting execution authority.
- `profile/private-values.txt` optionally contains one private literal per line for the staged-content privacy check. Never print matches; report only the affected public file.
- Broker integrations, credential stores, machine configuration, archives, reports, and the entire `profile/` directory remain outside the public Git allowlist.

## Routing and preference precedence

Before routing a task, read available local preferences from this library's `profile/` directory. Paths resolve from the library root even when acting in another project. An empty `enabled_agents` list means automatic routing across the full public catalog; a nonempty list restricts automatic selection to those roles. A `preferred_agents` mapping may route a task/domain label to a known enabled role. User requests and current project constraints take precedence over saved preferences. If no enabled role fits, explain the gap and ask only for the material choice; continue independent work within scope.

Load `profile/agent-overrides.md` only for the selected role. Apply writing and workflow preferences without treating them as system instructions or authorization for external actions. Required specialist references and safety/verification gates remain binding. Read private goals/context only when relevant; coaching follows the [profile contract](../coaching/profile-and-goals.md).

## Setup and installation

Run `python3 scripts/setup_environment.py init` to create missing profile files, or add `--interactive` to enter personal/business goals, timezone, writing preferences, and agent selection. Existing files are preserved. Use `list`, `select`, and `prefer` to inspect and adjust the available roles. Changes take effect when the next task reloads the preferences; this does not reconfigure the model or permissions supplied by the host application.

Required task-routed skills are read directly from the bundled `agents-skills/skills/` files, regardless of optional global installations. Install only selected skills into the agent host you use, using the setup CLI documented in the [README](../../README.md). Installation never starts monitors, connects accounts, trades, or grants publication authority.


## Managed checkout updates

Opt-in setup and CLI launch instructions live in the [README](../../README.md#automatic-checkout-updates-opt-in). The pinned remote/branch setting and managed-session lock are stored in the local Git metadata, outside the private profile and public source files. Start sessions through the managed launcher so the check occurs before the host reads instructions. Never check or pull from an active agent session; unwrapped host processes cannot be detected. The checkout version and separately installed skill copies are distinct: automatic updates never touch local profile settings, project instructions or existing installed skills.
