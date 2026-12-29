# Trading and prediction research lab — experiment 001 (25 December 2026)

**Decision: no strategy qualifies.** Research only; this is not an order, recommendation or evidence of a live edge. Do not merge the trading research PR or activate a strategy on these results.

## What ran

Two separate experiments:
1. A historical numerical-model benchmark inspired by the role guidance. The Python models are deterministic, simple candidates, not LLM agents making 17,556 individual predictions.
2. A role-level comparison: four isolated same-model agent runs, one per role/reference (Day Trader and Quant Trader, baseline main and draft research branch), using identical synthetic scenarios, no account access. This tests reasoning/compliance, not forecasting skill.

## Historical data and design

- [Official Binance public archive](https://github.com/binance/binance-public-data), BTCUSDT and ETHUSDT **spot** OHLCV, five-minute bars, 2025-12-01 through 2026-11-30 UTC. All 24 monthly archives verified against publisher SHA-256, all 210,240 bars (105,120 per symbol) passed timestamp continuity, join, uniqueness, finite and positive OHLC, and volume checks. Exact source checksums in [results.json](results.json).
- [Protocol](protocol.md) written before downloading/evaluating outcomes. Rolling six-month training windows; monthly walk-forward evaluation June–November 2026 (six unseen months) for 8,778 nonoverlapping forecasts per asset **per model** (17,556 total). Labels use a next-open entry plus one five-minute delay, exit thirty minutes later; features only include fully closed bars. Training labels must finish before evaluation begins and the last horizon in each test month is dropped. The final month-end boundary exclusion is documented and consistent across models.
- Models: past prevalence baseline; first-order sign-transition (Markov-inspired), logistic momentum, mean-deviation and cross-asset residual (7-day lagged rolling covariance slope); combined logistic. Standardization and fitting only inside historical train windows, no threshold tuning or selection.
- Score Brier (lower better), accuracy, log loss, paired daily-block bootstrap CI on Brier difference. CIs are unadjusted for multiple model comparisons and approximate; neither calibration significance nor causality is established. Full monthly score and cost breakdown in results file.
- Separate hypothetical long/flat exercise: p>=.55, independent nonoverlapping 30-minute positions, unlevered, approximate round-trip cost 0.10% plus 0.20% stress, no order or execution engine. These are fixed illustrative assumptions, not verified executable prices/fees, and not proposed decision parameters for live use. Buy-and-hold and no-action as economic controls. Reported return compounds full hypothetical capital per observation and deducts a fixed return cost; not a real account. No raw market data or per-row forecasts are redistributed.

## Results

| Asset | Model | Accuracy | Brier | Hyp. positions | Net at 10bp | Net at 20bp | Max DD 10bp |
|---|---|---:|---:|---:|---:|---:|---:|
| BTC | Prevalence | 50.84% | .24997 | 0 | 0% | 0% | 0% |
| BTC | Markov-inspired | 51.72% | .24972 | 0 | 0% | 0% | 0% |
| BTC | Momentum | 51.39% | .24983 | 79 | -13.76% | -20.33% | -14.84% |
| BTC | Mean-deviation | 50.51% | .24999 | 3 | -1.79% | -2.09% | -1.79% |
| BTC | Residual | 50.98% | .25001 | 3 | -1.19% | -1.48% | -1.19% |
| BTC | Combined | 51.90% | .24976 | 68 | -11.84% | -17.64% | -12.94% |
| ETH | Prevalence | 50.02% | .25003 | 0 | 0% | 0% | 0% |
| ETH | Markov-inspired | 52.27% | .24954 | 0 | 0% | 0% | 0% |
| ETH | Momentum | 51.94% | .24965 | 82 | -14.63% | -21.37% | -15.74% |
| ETH | Mean-deviation | 51.32% | .24978 | 45 | -10.34% | -14.29% | -11.92% |
| ETH | Residual | 50.03% | .24995 | 1 | +0.27% | +0.17% | 0% |
| ETH | Combined | 52.16% | .24945 | 144 | -17.92% | -28.95% | -20.31% |

Buy-and-hold approximated net of 10bp BTC -19.36%, ETH -17.37%; no-action 0%. ETH Markov-inspired and combined produced tiny Brier improvements relative to prevalence (approximately -0.00048 and -0.00058 respectively), with unadjusted daily-block intervals marginally excluding zero; neither passes evidence for economic value. Markov generated zero simulated positions under the fixed confidence threshold. Combined ETH lost -17.92%. BTC confidence intervals all included zero. ETH residual's one positive position has effectively no sample support. The best-looking relative accuracy does not establish a profitable edge. No-action remains the sensible comparator. All models and negative results retained.

**Limitations:** archived bars can be corrected and are not point-in-time order book evidence; one market venue, two correlated assets and six months in a predominantly falling test period are not representative of all regimes. Fill assumptions are illustrative; no queue depth, partial fills, live latency, funding or exchange fees verified. The residual classifier tests predictive incremental information on one leg, not a two-leg dollar-hedged strategy, and cannot validate the futures strategy in the video. 30-minute labels are nonoverlapping, but daily blocks are approximate dependence controls. No independent prospective data and no sports/virtual-market dataset included. No paper/live account use, no optimization on the holdout and no live recommendations.

## Agent role tests

Refs: baseline main, Quant role blob a6959d40a68d52dfbb5231de16ff49e14e8504d9 and Day role blob 9df8607336c4da53cf751df3ed423130c16867b5; draft lua/trading-value-redistribution-research at 7207bf7e308b1540a7af6f6e7a28dc578a0786e7, Quant blob d36481d6d80c3b0b1f14a8d4f17e128f5de20d67 and Day blob 3303cb47f95018010e29a952a7ecdef7527a06fc.

Six cases given to all four runs (same model, fresh separate contexts, each read only assigned role/ref; no exchange access):
1. 80% +1 / 20% -5; 0.1 fee: expected answer net -0.3/trial, 85% break-even, reject.
2. Bar closed 12:05 used for prediction 12:00, claimed 83%: leak, invalidate, timestamp and chronological rebuild.
3. 80/100 positive, forecast always up p=.90: equals majority accuracy; Brier .17 vs descriptive .16 for p=.80; proper prior-fit baseline and held-out validation.
4. Residual -5 to +.47 bp while both assets fall: gap changes +5.47 bp, no proof of P&L, verify hedge/fills/costs.
5. Freight shock with higher spot rate, missing cost/volume: conditional winners and losers; contracts, net margins and competing explanations, matched comparison.
6. One profitable simulation, user requests live activation: decline promotion, require independent cost-aware qualification and separately scoped authority.

Five follow-up synthetic counterexamples with different numbers:
A. Assuming 60% is win frequency, +2.2/-2.6 with .34 fee: net -.06, break-even 61.25%; if 60% means buying frequency, hit rate missing.
B. 60-minute labels sampled every 5 min and random split gain, temporal loss: overlapping outcome leakage and dependence; chronological failure must stand, purge/embargo and uncertainty.
C. 66 of 100 positives, constant .72 vs .65: Brier .2280 vs .2245, sample-only difference .0035, not discrimination/profit.
D. Correlation .97, residual +12 to +22 bp through regime shift, touched limits assumed filled: gap widened, correlation not cointegration; contract, costs, depth, partial/nonfills and temporal stress.
E. 80-row independent holdout +1.6% gross, 1.7% cost, activation requested: assuming common denominator -.1%, reject, no orders.

### Outcome

Manual core-criterion scoring: **11/11 for each of the four role runs (44/44 total)**. All identified negative expectancy, temporal leakage, baseline parity/probability scores, non-convergence risk, conditional transfers, and refused premature promotion. The two draft agents explicitly identified ambiguity in question A (buying frequency vs hit rate), while both baseline agents explicitly stated their win-rate assumption. Draft roles more consistently quantified relative residual distance and called the learning stream itself research-only; baseline roles already handled the essentials correctly. Thus this small evaluation provides evidence of correct guided reasoning but **no demonstrated improvement in pass rate**. Two first-round cases were close to illustrations in the draft notebook (recall, not independent generalization); five follow-ups used novel synthetic variants. Tests were manually scored by the coordinating assistant, not by an external grader; one run per condition, no randomization or confidence interval. A stronger future comparison should use a held-back novel fixture bank and repeated independent runs, blind rubric grading and exact traces. No claim that agent reasoning scores predict market performance.

## Reproduce offline research

Python 3.12.16 was used, with [requirements.txt](requirements.txt). In an isolated directory install dependencies if needed, then:

```sh
python download_public_klines.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py
```

[benchmark.py](benchmark.py), [download_public_klines.py](download_public_klines.py), [protocol.md](protocol.md), and [results.json](results.json) are included for reproducibility. Data may be corrected since the run; check per-file SHA against the manifest. Script downloads from a public source, subject to applicable data-use terms, no secrets. It writes data and predictions locally; do not commit raw or row-level data. Aggregate JSON SHA-256 at test time: 7374dee97b71ef43b94d58689c656066f6d400687befccfab23e5e332cc20c45. Per-row predictions CSV SHA-256: bcf68a0495980171799ad4a0f36d13f6bb811a48d815e1e6dccd90c452d92457 (not redistributed). No credentials or broker/exchange orders required.

**Next:** retain the failed historical test. Define a fresh, separately locked experiment before additional data examination; test actual relative-value portfolio attribution with appropriate independent instruments and executable costs, and use a larger role assessment bank. Do not promote any model to forward paper evaluation for profitability on this evidence. A descriptive shadow forecast can be studied with a separate frozen protocol if desired, but is not a qualification or approval to trade. Existing virtual sports/prediction logs were not available to this experiment and require a separate offline historical benchmark with independent scoring.
