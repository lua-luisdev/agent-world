# Experiment 002 proposal — first 10% improvement

Status: proposed research only, not implemented, no trading or staking authority. Baseline: [Experiment 001](README.md).

## Make the goal measurable

Primary target: 10% relative reduction in Brier loss, the mean squared error of probability forecasts, compared with the frozen Experiment 001 model rerun on **the same new untouched observations**. Reference values on the disclosed old holdout: BTC best Brier .24972 -> .22475; ETH best .24945 -> .22450. These are approximate historical illustrations, not automatically the targets on a new sample. Directional accuracy as a secondary stretch target: BTC 51.90% x 1.10 = 57.09%; ETH 52.27% x 1.10 = 57.50%. Do not equate 10% relative improvement with 10 percentage points, 10% portfolio gain or a guaranteed win rate. Require honest coverage (including abstentions), paired dependence-aware uncertainty, and independently positive after-cost economics before any promotion. A candidate may improve prediction yet remain untradeable. If no model achieves these gates, report the failure.

## What to research, in order

1. **Richer existing data (highest priority, no new paid feed).** The first benchmark loaded only timestamps and OHLCV; it evaluated primarily recent returns, relative deviation and cross-asset residuals. The public archive also provides trade count, quote volume and taker-buy base/quote volume. A candidate feature family uses completed-bar normalized signed taker flow, trade intensity, volume anomalies, price range, realized volatility and multi-horizon past changes, with documented units, missing/zero-volume handling and as-of times. Signed flow from aggregate executed volumes is only a proxy, not limit-order-book imbalance; no claims about unseen cancellations/queue priority. Compare models with and without each family.
2. **Regime conditioning and time horizon.** Evaluate a small predefined set of volatility/trend state definitions, and use training-only estimates for thresholds. Test whether model errors differ by state, and whether conditioning improves held-out Brier relative to an unconditional baseline. Start with the same 30-minute target/5-minute delay; research 1-hour and 4-hour horizons separately with their own horizon-equivalent baseline, labels and gaps, not a cherry-picked winner. Finer forecasts cannot be equated with longer-horizon performance.
3. **Nonlinear challenger and probability calibration.** Begin with regularized logistic regression as a reference; compare one predeclared shallow histogram gradient-boosting family and a low-flexibility ensemble. Use inner chronological validation for any hyperparameters and calibration. Report all attempted variants, train-only fitting, calibration reliability, Brier/log loss, directional classification, coverage, sample support and paired differences. Avoid deep learning until simpler variants demonstrate stable incremental information. Calibrated probabilities are not necessarily discriminative or profitable.
4. **Magnitude, friction and abstention.** Separately evaluate conditional return magnitude and downside, not just sign. Convert neither probability nor accuracy directly into profitability: preserve a no-action comparator, realistic hypothetical fees, spread, delay, missed fills, and stress assumptions. Report performance on all forecasts as well as on the subset meeting any predeclared confidence criterion; report coverage and how selection changes the baseline. More aggressive filters can trivially raise selected accuracy at the expense of sample size.
5. **Cross-asset extensions later.** Validate a genuine lagged residual definition and instrument-specific exposure before comparing a two-leg relative-value study to the single-leg predictor of Experiment 001. Test residual stability and alternative factors, matched timestamps, hedge uncertainty and cost of both legs. Correlation is not proof of stationarity or convergence. Do not buy order-book data until a scoped, no-cost experiment has demonstrated that richer liquidity data could answer a meaningful question.

## Fresh validation protocol

- Retain Experiment 001 unchanged. Its 2026-06 to 2026-11 outcomes are already disclosed and should not be treated as untouched validation for new designs. Train/develop with separately named historical intervals (e.g. earlier available years), not the reported holdout; any re-evaluation of known intervals is explicitly exploratory.
- Freeze a versioned candidate, feature definitions, decision horizon, training cadence, baseline, performance gates and complete attempted-variant registry **before** looking at the new final evaluation outcomes. Prefer a locked future calendar period of publicly available, time-stamped bars captured or archived under a documented data-availability convention. Use time-ordered folds and purge all overlapping labels with a horizon-appropriate gap. Do not change the candidate on knowledge of the final outcomes.
- Recompute baseline and challenger on identical timestamps/labels and coverage, then compare per asset and market state with paired block uncertainty and multiple-comparison controls. Show all results, including misses, rejected data and abstentions. Estimate effect size and confidence interval rather than maximizing accuracy.
- Requirements for further qualification: 10% relative Brier reduction versus matched benchmark (primary goal), robust evidence of incremental predictive ability, no unsupported coverage changes, and separately pre-specified realistic after-cost economic tests with risk constraints and no-action/benchmark comparisons. A single successful backtest, high hit rate, or 10% scoring improvement is insufficient for live or paper strategy promotion. No strategy, positions or order connection is activated.

## Executed research cycle 002

[Read the independent earlier-history results and replication](../2026-12-25-v2/README.md). No model qualified; smaller positive four-hour forecast effects were economically non-replicating. This report is additive and does not modify Experiment 001.

## Selection robustness addendum

Apply the three search-overfitting diagnostics in the [validation addendum](selection-diagnostic.md), where a retrospective joint comparison of Experiment 001 is documented. Keep these separate from the frozen chronological holdout. PBO/DSR are proposed checks, not results; only the approximate joint Brier null diagnostic has run.

## Separate virtual/sports dataset track

When privately supplied SQLite records become available, inspect only needed schema/timestamp, season/round, match identity, pre-event probabilities/odds if captured and settled outcomes. Deduplicate event snapshots and keep prediction-time records distinct from results; confirm data completeness and chronological event ordering. Do not use personal account details or balances, and do not commit raw user data to the repository. Compare historical-only frequencies, independent no-information predictions, and normalized implied probabilities when valid contemporaneous complete odds are available. Use chronological season-level splits, retain failed episodes and evaluate probability calibration, Brier/log loss, accuracy and coverage separately from crypto. Test hypotheses about dependence across rounds versus a null, not presume a virtual generator is predictable. This is analysis only; no wagers, account access or live actions.

## Primary references and scope

- [Binance public data schema](https://github.com/binance/binance-public-data) — availability of trade counts and taker-buy volumes; not statistical edge.
- [Cont, Kukanov & Stoikov, The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402) — NYSE order-book evidence motivates microstructure hypotheses but does not validate the crypto taker-flow proxy or a 30-minute forecast.
- [Liu & Tsyvinski, Risks and Returns of Cryptocurrency](https://www.nber.org/papers/w24877) — historical crypto-specific momentum and attention findings; horizon, period and costs differ from this experiment.
- [Scikit-learn probability calibration](https://scikit-learn.org/stable/modules/calibration.html) and [time-series split](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) — scoring and temporal evaluation mechanics; calibration alone does not establish edge.
- [Bailey et al., Probability of Backtest Overfitting](https://escholarship.org/uc/item/4w1110bb) — multiple trials and model-selection risks.

These sources support testing these ideas, not a prediction that the next experiment will beat the target. No model performance or improvements claimed here.
