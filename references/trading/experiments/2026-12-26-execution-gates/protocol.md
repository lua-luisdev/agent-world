# Experiment 006: execution-aware filter (historical reference-rate stress test)
Frozen before new holdout acquisition/outcomes. Research only; no orders, fills,
account access, virtual matches, recommendations or strategy activation.
Source: ECB stats EXR daily EUR/USD, EUR/GBP, EUR/JPY (quotes per EUR), latest vintage.
Official reference fixings explicitly not tradable quotes, so this is a mark-to-reference
hypothetical cost/delay sensitivity benchmark, not trade or execution validation.
Reuse 2010–2018 development files from Experiment 004, train 2010–2016, diagnostics
2017–2018 (no selection), new untouched ECB period 2022–2025. 2019–2021 not used.
Train per currency on all full-window daily origins; diagnostic and holdout
non-overlapping origins every five observations with no crossing period boundaries.
Features use only available past fixing changes: 1, 5, 20-day signed log change,
20-day standard deviation in bps. Fit train-only StandardScaler, fixed logistic C=0.1
for immediate five-fixing direction and ridge alpha=10 on five-fixing immediate
and delayed one-fixing-to-five-fixing bps log changes. No parameter search.
Same forecasts for all filter arms: baseline chooses signed direction from
classifier >=.5, probability confidence max(p,1-p); primary baseline acts on
every origin hypothetically, confidence arm requires >=.55, lifetime arm additionally
requires predicted immediate signed return >0, predicted delayed signed return >0
and retained expected move >=50% of immediate expected move. Value arm additionally
requires expected delayed signed return > assumed round-trip cost + 2bps buffer.
Primary cost assumption 10bps flat, sensitivity 0,5,20bps. Rejection reasons ordered:
confidence, expiry/decay, expected value. Show confidence >=90% count separately.
Signal decision t, entry at t+1 published reference, exit t+5; no use of future
realized returns in filters. Compare immediate and delayed realized signed reference
moves descriptively, actual delay of one *fixing*, NOT measured ms. Model forecast
retention is a proxy; cannot estimate real signal survival from daily data.
All arms report eligible/accepted, coverage, immediate direction accuracy and
delayed directional accuracy, gross & net bps per opportunity and per accepted,
net-positive fraction; empty selections report null per-accepted values and
zero per-opportunity by construction. Cost is hypothetical, no actual spread/fees
or liquidity data. No compounded return, fill guarantee or live-ready claim.
Primary success criterion for further research: positive average net per opportunity
vs no-trade AND unfiltered under 10bps, >=100 total accepted and positive lower
95% confidence interval (paired circular 4/12 origin blocks across all currencies,
5000 replicates) for improvement over no-trade and baseline, replication required.
A gate that merely abstains is not proof of an edge. Preserve all results.
Separate deterministic synthetic latency tests use event timestamps and input
signal validity, quote age, predicted executable move, all-in round trip cost,
minimum buffer. Deny unknown/nonfinite inputs, expired signals, stale quotes,
nonpositive predicted net after buffer and low confidence; treat equality as fail
for expiry/net. No code capable of actual orders. Actual timestamped book and fills
required for any execution assertion; offline synthetic tests verify logic only.
