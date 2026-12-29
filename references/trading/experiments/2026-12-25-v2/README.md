# Experiment 002 — independent historical improvement cycles (25 December 2026)

**Decision: no strategy qualifies; the first 10% forecast-loss improvement objective was not achieved.** Research only, no account access, no live or paper orders, no virtual-match prediction work. Experiment 001 is unchanged. Objective defined in the [prior plan](../2026-12-25/next-experiment.md).

## Three cycles, deliberately separate chronological samples

| Cycle | Archived data (both assets) | Target | Final evaluation | Locked challenger |
|---|---|---|---|---|
| A | Dec 2024–Nov 2025 | 30m | Sep–Nov 2025 | Equal blend of rich logistic and shallow gradient boosting |
| B1 | Dec 2023–Nov 2024 | 60m | Sep–Nov 2024 | Same blend |
| B2 | Dec 2023–Nov 2024 | 240m | Sep–Nov 2024 | Rich logistic |
| C | Dec 2022–Nov 2023 | 240m | Jun–Nov 2023 | Same B2 rich logistic, fixed without selecting again |

A/B protocols were written before inspecting their market outcomes. Each first six months train, three development months for selecting one shared candidate using pooled Brier, three earlier historical holdout months. Cycle C fixed the prior 4h candidate, used six months training and six months held-out earlier replication, no development search. All evaluated months use rolling six-month estimation, recent complete features, one five-minute delay, nonoverlapping decision horizons, training labels completed before evaluation begins. Prior comparator fixed from Experiment 001 (BTC Markov-inspired, ETH combined), recomputed using identical task horizon and observations; unconditional prevalence and both old models also retained. No comparisons of raw accuracy across different targets count as a 10% improvement. Development scripts open only the first nine months; the holdout executable verifies exact locked code and protocol hashes and runs only the chosen variant and controls.

Source: [Binance public archive](https://github.com/binance/binance-public-data) checksums verified for 72 monthly files. A has 210,240 original price bars; B has 210,816; C has 210,208 (631,264 unique raw bars across cycles, B1/B2 reuse same source). In March 2023 C's original strict completeness check halted with 16 missing timestamps per asset, no extras/duplicates. Structural timestamp-only diagnosis led to a documented pre-result amendment: reindex with explicit NaNs, no financial data imputation, and exclude feature/label windows lacking required data. Original protocol and lock preserved. Candidate was unchanged. The first failed validation produced no forecasts.

Richer candidate features include normalized executed taker-buy share, relative trade count/volume, realized volatility, ranges, multi-horizon past returns, cross-asset residual and UTC hour. Regime interaction candidate and shallow gradient boost compete against regularized logistic and fixed blend, with no hyperparameter optimization. Executed taker flow is not order-book imbalance. The numerical models are Python experiments inspired by the agent research, not thousands of LLM-agent calls. Horizon experiments have dependent underlying observations (B1/B2 in same calendar period).

## Primary results

Brier (lower better), accuracy, and hypothetical returns. "Relative improvement" is (fixed matched comparator loss - challenger loss)/comparator loss, not a portfolio return.

| Cycle | Final predictions pooled | Comparator Brier | Challenger Brier | Relative Brier improvement | Comparator accuracy | Challenger accuracy |
|---|---:|---:|---:|---:|---:|---:|
| A 30m | 8,730 | .249879 | .250127 | -0.100% | 51.83% | 51.02% |
| B1 60m | 4,362 | .248947 | .249181 | -0.094% | 53.65% | 54.68% |
| B2 240m | 1,086 | .248875 | .247858 | +0.409% | 52.76% | 53.04% |
| C 240m replication | 2,184 | .248123 | .247355 | +0.310% | 52.98% | 55.17% |

All pooled paired daily block-bootstrap 95% improvement intervals included zero, for each block length 1, 7, 14 days. These are research diagnostics, no adjusted family-wise claim across horizons/periods. The 4h replication improved point direction in pooled Brier but ETH worsened individually (-0.234% Brier improvement); BTC's +0.845% was also uncertain. Across B2 and C, the 10% target was not remotely met. In C, the old combined model on both assets actually had lower pooled Brier (.246450) than rich logistic (.247355). Never treat the prior comparator as the strongest possible benchmark.

All four challengers lost to the fixed matched baseline during A development. The predeclared least-bad challenger was nonetheless evaluated to preserve the negative result; a development-only joint centered max bootstrap (5,000 resamples at each 1,7,14-day block length, all four pooled candidates) returned p=.9968/.9986/.9988 respectively: no superiority evidence. B1's blended candidate improved development Brier but not pooled holdout Brier. B2's least-bad rich logistic did not beat the prior champion during development; better holdout outcome was then treated as a **discovery** in specifying C, not as confirmatory validation. PBO/DSR not computed: four fixed variants, small effective sample, no reliable positive economics and unequal/sparse simulated position support; preserve the proposal for properly qualified future studies.

## Simulated economics — kept separate from prediction scoring

Fixed illustrative p>=.55 exposure/no-action diagnostic on nonoverlapping labels, no leverage, no actual fills; use arithmetic hypothetical round-trip cost 10bps or 20bps. Compounding of full hypothetical capital is diagnostic, not a recommended or realistic allocation. No-action remains 0%. All figures after modeled costs (negative or positive).

| Cycle / asset | Positions | 10bp return | 20bp return | 10bp max drawdown |
|---|---:|---:|---:|---:|
| A BTC | 442 | -37.00% | -59.53% | -38.08% |
| A ETH | 611 | -47.13% | -71.33% | -50.28% |
| B1 BTC | 427 | -28.57% | -53.42% | -30.38% |
| B1 ETH | 339 | -23.92% | -45.82% | -26.91% |
| B2 BTC | 178 | +25.68% | +5.20% | -5.05% |
| B2 ETH | 148 | +6.83% | -7.87% | -11.45% |
| C BTC | 360 | -4.12% | -33.12% | -10.27% |
| C ETH | 306 | -15.55% | -37.83% | -20.56% |

The B2 positive cost-adjusted outcomes did not replicate on C. Forecast accuracy improved on C, yet both simulated positions lost money even at the lower assumed costs. This directly illustrates the predictability–tradability gap. No Kelly allocation, real orders or operational readiness. Cost simulation excludes order-book depth, queue, market impact, taxes, financing, venue tier and real execution delay beyond stipulated bar; should not be read as actual return.

## Reproducibility and independence

All code and aggregate outputs are included; no raw market archives or per-row forecast files committed. Set up Python 3.12 with [requirements.txt](requirements.txt); download files and verify publisher checksums via each directory's download.py, then run the phase commands on a clean output directory (do not overwrite existing selection locks; included outputs are historical artifacts; remove/copy only generated lock/output files into a separate reproducibility directory when running development). Compare source manifest/selection lock; data may be corrected. Commands:
- [002A](002A/protocol.md): `python download.py`; `python benchmark002.py dev`; `python benchmark002.py holdout`; `python dev_selection.py`.
- [002B](002B/protocol.md): `python download.py`; `python benchmark60.py dev`; `python benchmark60.py holdout`; `python benchmark240.py dev`; `python benchmark240.py holdout`.
- [002C](002C/protocol.md): `python download.py`; use the included amended lock and `python benchmark240.py holdout`. The pre-amendment [original protocol](002C/protocol-original.md) and original lock are retained.

Aggregate results: [A development](002A/dev-results.json), [A holdout](002A/holdout-results.json), [A dev selection diagnostic](002A/dev-selection-diagnostic.json); [B 60m development](002B/h60-dev-results.json), [B 60m holdout](002B/h60-holdout-results.json), [B 240m development](002B/h240-dev-results.json), [B 240m holdout](002B/h240-holdout-results.json), [C fixed replication](002C/h240-holdout-results.json). Full per-asset calibration bins, score/returns, paired intervals and checksums in files. Data provenance is archive-based, not point-in-time order book.

## Next self-research decision

Keep simpler baselines and all failures. Do not escalate to deep learning or repeated parameter sweeps. The 4h point forecast warrants a bounded follow-up as a falsifiable hypothesis, not a selected investment strategy: add a separate conditional return-magnitude target with a realistic executable-cost/no-action baseline and check unconditional drift, volatility and turnover drivers. Predefine scope and lock genuinely later unseen data; improvements measured on previously disclosed periods are exploratory only. Require a matched 10% relative Brier reduction, uncertainty controls and economically meaningful net positive robustness before considering promotion. No virtual-match evaluation until explicitly resumed and supplied data available.
