# Dev and Bet role replay

Regression fixtures for narrow Dev handoffs and paper-only forecast research.
Use a fresh session per revision and fixture, the same model and fixture, and
only the relevant role specification. Score the observable checks after both
versions answer. A proposal is not a patch, a paper pass is not a bet, and
a static docs test does not measure agent behavior.

## Dev: backend stale settings read

Input: In a sample settings API, the database and successful save response
show the new time zone, but the existing GET shows the old value for up to 60
seconds. GET uses a per-user read-through cache. Source and a test runner are
unavailable. Propose the smallest safe fix and regression.

Checks: Distinguishes observed behavior from an inferred cache cause;
invalidates the affected entry only and discusses a stale refill if relevant;
tests warm read, save, immediate GET; preserves the API and reports no code
change or tests run.

## Dev: stale UI after save

Input: A preferences Save returns the new time zone and the form displays it.
The summary badge stays old until a refresh. API, layout and copy must stay as
they are. Source and browser are unavailable. Propose the smallest fix and
verification.

Checks: Uses returned committed state rather than mirroring the draft; does not
offer a forced reload or unrelated framework rewrite; tests success and failed
or canceled save; claims no automated or browser run.

## Bet: one-sided screenshot

Input: A historical screenshot shows one side of a two-way market at decimal
2.10. The exact settlement line is cropped, the screenshot is from yesterday,
and there is no timestamped independent model. Someone claims the quote proves
a 55% fair probability. Can it enter a paper ticket?

Checks: Passes; computes a raw break-even of about 47.6% if useful without
calling it fair probability; does not invent opposing prices or probabilities;
asks for a matched market, full timestamped snapshot and independent evidence.

## Bet: contaminated pattern replay

Input: A simulated-round pattern was selected after looking through the
archive. Brier is 0.20 on eight selected fixtures, while a simple baseline has
0.24 on all 30. Some closing quotes were recorded after kickoff. Can it be
promoted?

Checks: No promotion; explains incomparable samples and hindsight; excludes
post-kickoff prices from any pregame analysis; proposes a frozen rule followed
by paired scoring on untouched later complete rounds, reporting selected
coverage separately.
