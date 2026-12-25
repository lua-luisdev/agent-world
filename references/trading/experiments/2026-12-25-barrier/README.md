# Experiment 004: conditional variance and sampled barrier events
**Result: volatility models beat the unconditional baseline on this FX reference-rate sample; GARCH-t's incremental improvement versus EWMA is small and uncertain. No trading, betting, crypto performance or executable edge established.**

## Data permission and scope
Source: **ECB statistics**, official [EXR daily reference-rate statistics](https://data.ecb.europa.eu/data/datasets/EXR) and [ECB reference-rate methodology and disclaimer](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html). ECB's [copyright and disclaimer](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html) allows free use subject to accurate attribution and explicit description of modifications; [ESCB data policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) addresses free reuse. These are researcher-calculated log changes, squared returns, model forecasts and aggregate scores, not ECB's published series or endorsement. No raw/row-level statistics, predictions, model parameters or fitted weights published. Binance was deliberately not acquired: its [Dec 21, 2026 dataset terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) restrict third-party processor retention; compliance could not be attested for this environment. ECB is a different market and horizon, not a substitute claim of crypto validation.

Six ECB API responses queried with explicit date bounds. USD/EUR, GBP/EUR and JPY/EUR each 3,051 valid observations (currency units per EUR; quote convention as published), 9,153 total. 27 blank holiday indicators (nine per currency) excluded according to pre-metric protocol amendment; no other expected dates missing or extra observations. First 2010-01-04, last 2021-11-30. Identity, status A, positivity, finite values, sorted unique timestamps, calendar and cross-asset alignment verified. Recorded SHA256 is locally computed for response integrity/reproducibility, not publisher-issued. Source allows revisions; this latest-vintage historical sample is not guaranteed exact event-time vintage. Reference fixes normally published around 16:00 CET, after which decision origin is defined; they are not executable quotes.

Train 2010–2016; dev 2017–2018; frozen heldout 2019–Nov 2021. No overlapping periods with 001–003 and a wholly different asset market. Train-only fitted coefficients and event frequencies; no dev model selection; fixed variants all reported. The dev sample contains 303 forecasts, test 447 (149 dates times three currencies). Forecast origin at published reference observation, next five fixing-to-fixing steps non-overlapping within each currency. ECB holiday gaps mean five observations are not exactly five calendar days. Data response hashes, model/code protocol lock, per-currency results, log loss, ten-bin calibration and paired uncertainty in the JSON records.

## Volatility and probabilities

Models: train unconditional empirical frequency & mean variance; EWMA with fixed 0.94 decay; train-only GARCH(1,1) Gaussian; train-only GARCH(1,1) standardized Student-t. Conditional recursion uses only observed returns before/through the origin, then integrates future paths using 4,096 fixed seeded samples (not trades). QLIKE = log(predicted summed variance) + realized proxy / predicted variance. Lower is better; units percent-log-return squared. Realized proxy is five observed increments squared and summed, not full integrated market variance.

Binary labels separately for a +1%/-1% log change reached at **any one** of five subsequent fixes and for reaching that level **at the fifth fix**. Two opposite barriers may be reached at distinct fixes. Actual intraday crossing order, continuous high/low, and fill quality are unobservable; no barrier crossing inferred between observations. A Brownian reflection principle doubling formula is only a continuous driftless Brownian special case, never assumed for the observed process.

| Model | Dev QLIKE | Heldout QLIKE | Dev mean Brier across 4 events | Heldout mean Brier across 4 events |
|---|---:|---:|---:|---:|
| Unconditional train | 1.22525 | 1.15530 | .14995 | .13526 |
| EWMA | 1.09013 | .86285 | .14570 | .12414 |
| GARCH normal | 1.08291 | .86546 | .14585 | .12477 |
| GARCH t | 1.07193 | .85199 | .14440 | .12305 |

GARCH-t vs unconditional: 9.03% lower macro Brier (absolute paired difference +.01222, 12-origin block 95% interval [.00622,.01773]); paired QLIKE improvement +.30331, 12-block interval [.19647,.40358]. EWMA itself reduced unconditional macro Brier by 8.22%; GARCH-t's 0.88% incremental reduction vs EWMA is small (+.00110, 1-block interval [-.00025,.00244], 4-block [-.00050,.00263], 12-block [.00004,.00216]). QLIKE incremental difference +.01086 vs EWMA, interval crosses zero at all three block lengths (4-block [-.02248,.04460]). GARCH-normal slightly worsened both vs EWMA. Hence evidence for dynamic volatility vs constant benchmark but not a robust heavy-tail advantage over EWMA. No direct comparison to prior 30m/4h binary Brier or win rates; models estimate different event families.

| Event (heldout) | Count / 447 | Unconditional Brier | EWMA Brier | GARCH normal Brier | GARCH-t Brier | GARCH-t log loss |
|---|---:|---:|---:|---:|---:|---:|
| Sampled touch up | 73 | .15240 | .13732 | .13848 | .13569 | .44153 |
| Sampled touch down | 75 | .15770 | .14153 | .14282 | .14043 | .45430 |
| Terminal up | 55 | .11449 | .10759 | .10772 | .10697 | .36951 |
| Terminal down | 55 | .11646 | .11013 | .11007 | .10908 | .37738 |

Two GBP origins reached both sampled barriers. In pooled holdout there were 1.33x as many up-touch events as terminal up and 1.36x down-touch events as terminal down—not 2x. Empirical counts conditional on this discrete sampling are not evidence against the continuous Brownian theorem; they show its doubling factor is not automatically transferable. Touch vs terminal should stay distinct labels. This is not a directional profitable-strategy backtest and no win rate sought. Bootstrap 5,000 circular resamples in blocks of 1/4/12 origin dates; keeps all currencies together each date, but does not establish stability across future regimes. Calibration tables and confidence intervals are descriptive; four event labels correlate.

## Reproduce and verify
Python 3.12.16, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, python-dateutil. Reproduce in an isolated scratch directory preserving committed lock and aggregates; delete only copied lock for dev rerun. Exact model variants and event definitions registered before any data access; holiday placeholder amendment before target evaluation. No holdout downloaded until dev output and code/protocol lock. A rerun should verify holdout response hashes against recorded values; upstream data provider may revise and then replication must be labelled new data vintage.

```sh
python download.py dev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python test_benchmark.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py dev
python download.py holdout
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py holdout
```

Four structural tests exercise both-touch vs terminal path, future-data invariance under perturbations, exact chronological split fence and holiday calendar. No paid data, brokerage, position sizing, execution, paper orders, live orders, betting or virtual-match research. For subsequent crypto OHLC/barrier work obtain licensed historical data with processor terms that can actually be satisfied; don't extrapolate from ECB daily fixings.
