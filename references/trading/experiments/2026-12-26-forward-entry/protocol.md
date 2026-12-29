# Experiment 007 proposal — forward-entry forecasting and scheduled revalidation

**Research-only proposal. No market fit or performance result yet.** The founder's
idea is to generate a forward-looking forecast minutes before its planned entry,
rather than forecasting the next trade and racing the market to execute it.
[Rolling-origin multi-step evaluation](https://otexts.com/fpptr/tscv.html) provides
the general validation framework. [Experiment 006](../2026-12-26-execution-gates/README.md)
already evaluated a delayed daily fixing proxy and failed promotion. That proxy
does not validate a three-minute lead or executable prices.

## Define the target before observing outcomes

For origin t, lead L, entry e=t+L, and holding horizon H, forecast the
joint/conditional distribution of executable return **between e and e+H**, not
between t and e. Separate forecast of the entry price range, exit/return
distribution, adverse movement and probability of positive return after costs.
An opportunity can disappear before e. A forecast issued at 16:27 uses only data
available by 16:27, with a planned evaluation at 16:30 and exit label at
16:35 (H=5m) or 16:45 (H=15m). This is a fictional timing example, not a current
market call. Store timestamps in UTC, with display timezone separately.

Pre-register primary lead 3 minutes / hold 5 minutes and secondary leads
1, 5 and 15 minutes, holds 5 and 15 minutes, all matched by target entry
time. Include immediate origin at e subject to measured computation and
arrival delay; no instantaneous hindsight fills. Report every specified cell;
do not select winners from the holdout. Extra horizons require a new protocol.
A later forecast has fresher information but less time to compute; an earlier
forecast can be stale. Compare like targets rather than treating longer
forecast windows as automatically more profitable.

## Two-stage, offline decision contract

1. **Forecast** at the frozen origin: record data/event availability cutoff,
   source revision, full feature provenance, model revision, target schedule,
   predicted entry range and conditional post-entry distribution, estimated
   cost assumptions, expected net return, uncertainty and invalidation
   conditions. The complete forecast must be generated and logged before the
   pre-agreed preparation/latency reserve. No retroactive refresh of origin,
   delay, threshold, or target when a move has already occurred.
2. **Revalidation** at planned entry: only then-available quotes/inputs; compute
   a cheap predeclared check of actual price versus expected entry interval,
   spread/depth, quote age, regime/event invalidation, residual after-cost
   expectancy and measured processing/arrival budget. Treat a missed time
   window, expired setup, insufficient depth, stale/missing quote or
   nonpositive conservative residual net as abstention. No re-optimizing
   filters or chasing a missed entry. If a full new forecast is requested, it
   is a new version with a new origin, not evidence for the original forecast.
3. **Evaluate** with a historical replay only, using side-specific bid and ask,
   timestamps, estimated time-to-arrival, bounded depth and actual venue costs.
   Mark unresolved, missed and partial fills honestly; no order is sent.
   Use the existing [execution gate evidence](../2026-12-26-execution-gates/README.md);
   the cheap check complements rather than replaces it. Keep a record of all
   planned entries and all invalidations, not just completed/positive cases.

## Study design for later qualification

- First secure permitted timestamped trades and quotes with event and observation
  timestamps, exact session/market mapping, clock/tie handling, stable depth
  and venue fee schedules. Aggregate to closed bars only when boundary/arrival
  timing is known and necessary; bars without quotes cannot establish execution
  economics. No ingestion from previously blocked sources unless access legitimately
  changes. No actual data or account credentials needed to run the synthetic
  contract fixture.
- Freeze chronological train/development/untouched test periods, label horizon
  purge/embargo at boundaries, data availability and all feature/target rules.
  Prefer a returns baseline (zero drift), simple causal momentum/regression
  and calibrated quantile or distribution model before any neural model.
  For multihorizon models compare jointly trained vs separate direct returns;
  use causal features, train-only transforms and no future fill-derived feature.
- Compare at the same planned entry/exit timestamps and opportunity universe:
  no-trade, immediate-origin with processing delay, frozen early forecast,
  frozen early forecast + cheap revalidation. Revalidation inputs must never
  leak back into the earlier forecast. Keep execution assumptions consistent.
  Compare separately per venue, session regime and horizon; out-of-sample
  multiple-testing/selection adjustment and replication required.
- Report forecast accuracy/calibration by lead/hold, entry-range coverage and
  interval width, realized movement before entry vs after entry, net bps and
  tails per opportunity and per accepted simulated case, trade coverage,
  missed/skip rate, fill/latency uncertainty, measured inference/revalidation
  runtime p50/p95/p99, residual signal lifetime, and cost-stress sensitivity.
  Use dependence-aware paired uncertainty across matched origins; no blind
  annualization or unearned P&L claims.
- Initial research bar: positive net over abstaining and immediate-origin
  comparator under prespecified conservative costs/latency, positive lower
  95% paired confidence interval, at least 100 qualified cases **and**
  independent period/instrument replication. Lock cost ranges and minimum
  coverage before inspecting test data; include no-trade results. A smaller
  loss or a high win rate at negligible coverage is insufficient.
- Longer lead only reduces the portion of latency spent on analysis. It
  does not eliminate feed latency, price changes, order routing, fill risk,
  adverse selection or spread. No strategy activation or paper/live order
  construction follows; actual execution data and further validation remain
  blockers.

## Synthetic schedule contract

`future_entry_contract.py` and `test_future_entry_contract.py` are deliberately
minimal offline fixtures for chronology, no-lookahead, target window and
invalidation checks. They do not model returns distributions, simulate fills,
measure actual latency or validate profitability. Quote freshness is checked at
the intended arrival, not just the check time. The forecast origin and target
schedule are immutable for the fixture. A missing input fails closed.

```sh
python -m unittest discover -s . -p 'test_*.py'
```

## Completed first minute-snapshot screen

[Experiment 007A](minute-benchmark/README.md) implements the research comparison on 1,432 matched holdout windows from a rights-cleared historical market archive. No qualified economic edge; no activation. This addendum does not change the original proposal.
