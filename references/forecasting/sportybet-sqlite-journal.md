# SportyBet SQLite journal

Record research decisions, constituent legs, wagers, and settlement evidence in `.local/sportybet-journal.sqlite3`. The CLI uses Python's standard library and creates the database with owner-only permissions. Keep the database and JSONL inputs in ignored local storage.

```sh
python3 scripts/sportybet_journal.py ingest .local/scheduled-virtuals-forecasts.jsonl
python3 scripts/sportybet_journal.py ingest .local/sportybet-updates.jsonl
python3 scripts/sportybet_journal.py summary
python3 scripts/sportybet_journal.py export --type ticket
```

Supply `-` to ingest from stdin or put `--db PATH` before the subcommand to choose a different private database. Each ingest commits as one transaction. Replaying identical records by ID is safe. A conflicting record ID aborts the batch.

## What to record

Use unique, stable IDs, ISO timestamps with offsets, and a source or evidence reference. Write events in dependency order. Append forecasts and their outcomes to the private [forecast JSONL journal](../../agents-skills/skills/forecast-journal-and-calibration/SKILL.md) and ingest the same records into SQLite. The CLI validates forecast and outcome revisions using the existing scorer. `export --type forecast-journal` produces compatible JSONL for that scorer.

| Record type | Fields in addition to `id` and `type` |
| --- | --- |
| `forecast`, `outcome` | Existing forecast journal fields. Preserve the original targets, model versions, available-at times, evidence, and revision links. |
| `ticket` | `recorded_at`, `source`, `decision` (`candidate` or `pass`), and `legs`. Candidates require at least one leg. Passes require a `reason`. Each leg carries `event_id`, `market`, and `selection`. Include exact decimal odds as strings when observed, with quote timestamps, product, season, round, and rules version when known. A leg can link to a `forecast_id` or an outcome `target_id`. A linked forecast must explicitly contain the same market and selection, refer to the same event and target, and have an issue time no later than the ticket. Historical records without these fields can retain an outcome target without asserting a verified forecast link. |
| `wager` | `ticket_id`, `recorded_at`, `source`, `mode` (`paper` or `reported`), `unit` (`PAPER` or `NGN`), and positive integer `stake_minor`. Include the modeled or accepted `decimal_odds` as a string when supported. One NGN subunit is one kobo. One PAPER subunit is one hundredth of a paper unit. Reserve `reported` for explicitly supplied real wagers with a known stake. |
| `settlement` | `wager_id`, `recorded_at`, `source`, and `status` (`pending`, `disputed`, `win`, `loss`, `void`, `adjusted`, or `cashout`). Terminal statuses require integer `gross_return_minor` in the wager's unit, inclusive of returned stake. A correction supplies `supersedes` with the previous settlement ID. |

Additional JSON fields survive export. Use them for quote provenance, match scores, settlement timestamps, assumptions, and evidence gaps. A historical paper wager can retain the NGN denomination documented in its source and still uses `mode: paper`.

For new research, log the candidate or pass when the decision is made. Add a wager once a specific stake is documented. Reconcile leg outcomes from the result source and record ticket settlement when the wager's payout is supported. A wager without a settlement stays pending. The summary groups by mode and unit, uses the latest settlement, and calculates net only for wagers with a recorded return. The CLI only writes to the local journal.

## Example paper wager

```jsonl
{"type":"ticket","id":"sample-ticket","recorded_at":"2026-12-10T13:00:00+01:00","source":"example paper review","decision":"candidate","legs":[{"event_id":"sample-fixture","market":"total goals 2.5","selection":"over","decimal_odds":"2.10"}]}
{"type":"wager","id":"sample-wager","ticket_id":"sample-ticket","recorded_at":"2026-12-10T13:01:00+01:00","source":"example paper fill","mode":"paper","unit":"PAPER","stake_minor":100,"decimal_odds":"2.10"}
{"type":"settlement","id":"sample-result","wager_id":"sample-wager","recorded_at":"2026-12-10T14:00:00+01:00","source":"example result and paper payout","status":"win","gross_return_minor":210}
```
