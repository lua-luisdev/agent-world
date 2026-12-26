# Experiment 006 — signal survival and economic eligibility

**Disposition: reject model promotion.** Offline research, not a viable strategy or
tradable-price backtest. Code and protocol locked before the 2022–2025 dataset was
downloaded. No accounts, orders, broker connectivity, credentials, paid data,
virtual matches, live/paper trades or execution latency measurements.

## Why this experiment

[ThatOneQuant's 36-million-trades video](https://www.tiktok.com/@thatonequant/video/7723165003569777933)
(reviewed 2026-12-26 through sampled on-screen visuals/subtitles) describes
a transformer modeling 112 trade tokens (direction × seven size bins × eight
arrival-speed bins), context up to 256 trades, and claimed 77% right next-trade
side. The video shows a model-confidence filter at 90% covering 28% of guesses,
yet zero profitable days out of 62 in the creator's paper/simulated runs.
The clip reports average gross movement of $0.18 versus $13.72 spread and $4.50
fees and illustrates assumed 100ms delay. On those stated numbers, average net
would be -$18.04, not a verified independent result. Exact dataset, split
integrity, fill rules and performance have not been audited. The first simulation
and full-session counterfactual differ; do not treat reported trade counts as
an independently verified record. No code or data from the creator was used.

Independent motivation: [Lillo and Farmer, The long memory of the efficient market](https://arxiv.org/abs/cond-mat/0311053)
reports predictable order signs with offsetting changes in liquidity and size.
[Almgren and Chriss, Optimal Execution of Portfolio Transactions](https://doi.org/10.21314/JOR.2001.041)
models trading costs and execution risk. Next trade side, midprice movement,
executable markout, and after-cost profit are distinct outcomes. No prediction
of aggressor sign is tested here; this is a slower, deliberately simple proxy.

## Evidence and results

- Source: ECB statistics, [euro reference exchange rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html),
  [reuse terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html).
  Modified into log-return features, estimates and hypothetical markouts.
  EUR/USD, EUR/GBP, EUR/JPY. 2,304 valid historical fixing rows per asset
  in 2010–2018; train through 2016, dev 2017–2018. Fresh independent-period
  file coverage 2022–2025: 1,023 each, total 3,069 fixings; 200 matched
  non-overlapping eligible origins per asset after warm-up, 600 forecasts.
  Hashes/calendar checks recorded in JSON. Latest-vintage, not release-vintage.
- Orders are not observable. Primary cost assumption 10 bps round trip, one
  fixing entry delay and fifth-fixing exit; 0/5/20 bps sensitivity. Costs
  are assumptions, not actual spreads or commission schedules. Each origin
  is one equal-notional opportunity; overlapping currencies may be correlated.
  No portfolio compounding, capital sizing, deposits or leverage.
- 20/20 deterministic time/quote/decay/value gate tests passed (including
  high confidence with net-negative expectancy, unknown cost, missing/invalid
  times, expiry exact boundary and stale projected quote at arrival).

### Holdout, 10 bps cost

| Arm | Accepted / 600 | Strict immediate direction correct | Net bps per accepted proxy | Net bps per opportunity |
|---|---:|---:|---:|---:|
| Baseline | 600 (100%) | 48.33% | -14.193 | -14.193 |
| Confidence >= .55 | 15 (2.50%) | 40.00% | -38.803 | -0.970 |
| + expected signal retention | 14 (2.33%) | 42.86% | -38.906 | -0.908 |
| + net expectancy > costs + 2bps | 1 (0.17%) | 100% (1/1) | +19.301 | +0.032 |

Reject 599: 585 confidence, 1 expected decay, 13 net-value. The one accepted
EUR/GBP proxy was positive but cannot establish a success rate. The dev
window similarly accepted one out of 291; it lost 50.784 bps net. Holdout
Brier 0.249703 for immediate up/down (coin-flip .25); zero >=90% forecasts.
At 0 or 5bps, complete filter accepted 14, net -0.674/-0.791 bps per
opportunity; at 20bps one, +0.016 bps/opportunity. Thus a changed cost assumption
alters selection, and median/mean improvement is not a reliable profitability claim.

95% matched origin-block interval vs baseline, 4-origin blocks: +5.864 to +22.773
bps/opportunity, 12-origin blocks +6.345 to +22.089. This reflects avoiding
baseline loss, not proof of positive expectancy. Versus abstaining, both
intervals [0, +0.097]; not strictly positive. Lower bound and prespecified
minimum 100 accepted fail. No positive economic promotion. The wins are
simulated reference marks, not fills or P&L. All thresholds fixed before
new holdout. JSON retains per-asset and sensitivity results; no raw data.

## Execution data gap and next research gate

[Henker et al., Order Book Data from Six Crypto-Exchanges](https://zenodo.org/records/10600374)
and [Marszałek, WSELOB-2017](https://data.mendeley.com/datasets/3g4mhdp899/1)
are publisher-described CC BY 4.0 research datasets. Zenodo metadata API
returned HTTP 403; Mendeley listing was visible, but official public file
downloads also returned HTTP 403; no rows ingested. Do not infer 100 ms
market dynamics from fixings or assume quote/fill access. For a subsequent
authorized historical test, acquire rights-cleared trade/order/quote events with
venue timestamps and observation timestamps, sequence/tie policy, bid/ask,
depth, sizes and fees (including partial/missed fills). Evaluate next-trade sign
separately from midprice and executable delayed net markout. Freeze delays,
horizons and thresholds using training data. Compare persistence/n-gram/logistic
baselines and only then a bounded sequence transformer; use causal tokenization,
no future observations, leakage/prefix and regime tests. Estimate signal decay
with timestamped markouts and realistic arrival/fill timing plus cost scenarios.
Measure coverage and net expectancy with uncertainty; abstain if data/costs
unknown, signal expires, quote stale or profit insufficient after costs. Compare
net versus abstaining, not just losing less than a weak baseline. Replicate
on a disjoint period/instrument. Do not activate or submit orders.

## Reproduce

Python 3.12, numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0 and python-dateutil.
Run within this directory, using a private copy or separate work directory to
avoid committing datasets.

```sh
sha256sum -c lock.sha256
python -m unittest discover -s . -p 'test_*.py'
python benchmark.py --dev-path /authorized/local/previous-ecb-data --phase dev --output /tmp/dev-results.json
python download.py
python benchmark.py --dev-path /authorized/local/previous-ecb-data --test-path data --phase test --output /tmp/test-results.json
```

Previous dev inputs can be obtained via [Experiment 004 download procedure](../2026-12-25-barrier/README.md);
use matching hashes and the exact historical licensed source. Download only
approved public ECB data, do not publish raw inputs, and preserve the initial
lock and frozen results. Re-running a previously inspected period is replication
of the result, not a newly unseen holdout. The standalone helper consumes
hypothetical timestamps and forecast costs; it does not connect to any market.
