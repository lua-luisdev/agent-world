# Experiment 007A — historical forward-entry model test

**Disposition: reject promotion.** The 3-minute lead produced a few positive
historical quote proxies but insufficient coverage and no independent replication.
This is a first research screen, not a trading system or realized performance.

## Data provenance and scope

Hydromancer, Reservoir: Hyperliquid historical market data,
[original dataset](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir),
[producer documentation](https://hydromancer.xyz/docs/reservoir),
CC BY 4.0. Modified into aggregate model comparisons. Pinned HF revision
`bd39d99988d8f8248898bb6bba36ea839bf63e36`; all 20 daily spot-book files
verified exact byte size and publisher-supplied SHA-256. The [manifest](manifest.json)
records the files, dates and checksums; no raw data redistributed. Public
block-timestamped historical snapshots; no order capability or user wallet data.
Two spot market IDs @107 (HYPE/USDC per [official API docs](https://hyperliquid.gitbook.io/Hyperliquid-docs/for-developers/api/info-endpoint))
and @142 (UBTC/USDC per [market catalogue](https://hyperliquidwatch.com/tokens/UBTC)),
not direct BTC/USD. No leverage, shorts, position compounding or wallet activity.

| Split | UTC dates | Valid source coin-minute observations | Matched scheduled windows |
|---|---|---:|---:|
| Training | Jan 1–7, 2026 | 20,160 | dense training origins; exact counts in CSV |
| Diagnostics | Jan 8–10 | 8,640 | 428 of 432 |
| Holdout A | Feb 1–5 | 14,400 | 716 of 720 |
| Holdout B | Apr 1–5 | 14,400 | 716 of 720 |
| Combined holdouts | Feb + Apr | 28,800 | 1,432 of 1,440 |

All 57,600 selected observations had valid top-of-book, no duplicate minute
keys or invalid ordering reported. The eight unmatched holdout origin rows
are period-boundary warm-up/end exclusions across both assets. All phase
validations and primary metrics are recorded. No holdout parameter tuning.

## How we modeled it

Train unconditional prevalence/mean, linear logistic/Ridge and histogram
gradient-boosted models on January only, separately per asset, lead and hold.
All 0/1/3/5/15-minute leads and 5/15-minute holds evaluated. Each origin only
uses snapshots through the preceding minute. Each matched schedule uses the
same observed entry ask at scheduled e+1 and exit bid at e+1+H; assume one
minute arrival delay because these books are sampled once/minute.
Revalidation at e checks expected entry range, spread, depth and residual
forecast net value. This is **not** a millisecond execution benchmark.
Primary additional cost 14 bps (illustrative 7 bps/side, [source](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)),
on top of observed spread. Historic actual user-tier/fee schedule not verified.
0/7/14/21 additional bps stress. No fees/fills paid or actual trades.
Read [frozen protocol](protocol.md) and [lock](lock.sha256).
The snapshot prices cannot establish availability at our hypothetical live
arrival or fills; insufficient depth at observed entry/exit is unresolved.
Known marks per opportunity include zero contribution for unresolved; this is
partial accounting, **not** net profitability where outcomes are unresolved.
Six deterministic tests include prefix invariance and post-entry label alignment.
Batch model-fit/forecast timings remain local diagnostics; end-to-end inference
runtime p95/p99, live observation latency and actual fill/slippage unmeasured.
Pre-entry/midmark features were computed but not serialized separately in the
frozen aggregate output. Reported direction/accuracy is net-positive
classification, not price direction or after-cost win rate of executed trades.

## Pooled holdout results at 14 bps

All rows use same 1,432 opportunities. Model-specific selection is based on
frozen probability and expected after-fee buffer, not ex-post winner selection.
No trade earns zero. Unconditional and linear 3m/5m models selected nothing.
The boosted model:

| Lead / hold | Revalidation | Selected | Resolved | Net bps/resolved | Known net bps/opportunity |
|---|---|---:|---:|---:|---:|
| 0m / 5m | no | 8 | 7 | -8.92 | -0.0436 |
| 0m / 5m | yes | 5 | 5 | -1.00 | -0.0035 |
| 3m / 5m (primary) | no | 7 | 7 | +11.15 | +0.0545 |
| 3m / 5m (primary) | yes | 4 | 4 | +7.25 | +0.0203 |
| 3m / 15m | yes | 4 | 3 | -81.11 | -0.1699 |
| 5m / 15m | yes | 12 | 10 | -2.38 | -0.0166 |
| 15m / 15m | yes | 22 | 19 | -15.04 | -0.1996 |

The four primary revalidated proxy returns include two positive and two
nonpositive, all in February. April selected zero. Pooled 10-day paired
day-resample 95% interval for primary vs abstention [-0.0862, +0.1499]
bps/opportunity, vs matched immediate [-0.0021, +0.1566]; both include zero.
Minimum >=100 resolved, positive lower bounds and independent replication
all fail. This is not evidence of material profit; +7.25 bps applies only to
four hypothetical resolved marks, not a portfolio return.

Across both assets/periods, 3m/5m boosted net-positive Brier 0.142781 vs
train prevalence baseline 0.147448 (~3.17% lower descriptive error)
and immediate boosted 0.144766 (~1.37% lower). Actual net-positive base
frequency low: unconditional accuracy 82.12%, versus boosted 81.42%.
Classification accuracy can be high from predicting no profit.
No paired improvement claim from these probability scores; no 90%
positive-confidence boosted forecast in primary. Linear primary showed
13 >=90% confidence outputs but predicted return/EV gate rejected them.
All cost, phase, lead, hold, model and check cells are in CSV plus paired
primary-cost summaries; no post-selection on holdout.

## Next research decision

Retain the forward-entry architecture as a research hypothesis, not the model
as an approved strategy. Extend the training window and independent assets/time
periods, improve calibrated post-entry net-return estimates rather than tune
to a favorable lead, and only then test sequence models using authorized
finer quotes/event timestamps. Longer horizon may allow movement larger than
frictions but can increase uncertainty and exposure; validate separately.
Compare all results to no-trade and immediate baseline. Actual latency, fills,
fees, and independent replication remain blockers.

## Reproduce locally

Use Python 3.12, numpy/pandas, pyarrow, scikit-learn, stdlib. Only public pinned
HF archive files are downloaded; ~130MB for this 20-day spot-book subset. Do
not publish raw datasets or model weights. Files in this directory contain only
protocol/code and derived aggregate metrics.

```sh
mkdir -p data
sha256sum -c lock.sha256
python -m unittest discover -s . -p 'test_*.py'
python download.py train dev
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python benchmark.py --phase dev
python download.py test_a test_b
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python benchmark.py --phase test_a
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python benchmark.py --phase test_b
python summarize.py
```

[Development metrics](dev-metrics.csv), [Holdout A](test_a-metrics.csv),
[Holdout B](test_b-metrics.csv), [combined primary-cost summary](summary.json).
Reproduction of these periods is not new unseen evidence. The summary is derived
after the frozen results with fixed formulas, including pooled day resampling.
