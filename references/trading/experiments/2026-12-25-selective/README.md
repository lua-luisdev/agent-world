# Experiment 003 — material events and confidence abstention

**Verdict: not qualified for use; draft research only.** A more precise target improved the challenger’s heldout probability scores modestly versus simple logistic, but abstention did not achieve a reliable 90% hit rate, and simulated cost-adjusted returns were indistinguishable from zero. The study is separate from the prior binary-direction experiments; their raw Brier scores are not directly comparable.

## Reproduction and integrity

Source: [Binance public data repository](https://github.com/binance/binance-public-data), [BTCUSDT 5m archive](https://data.binance.vision/?prefix=data/spot/monthly/klines/BTCUSDT/5m/), [ETHUSDT 5m archive](https://data.binance.vision/?prefix=data/spot/monthly/klines/ETHUSDT/5m/). We verified 24 ZIPs against their matching publisher SHA256 checksums: 210,240 raw bars, 210,238 valid bars. No missing timestamp grid rows; two nonstandard close-time bars in Dec 2021 were invalidated before any model evaluation (protocol amendment). Missing bars never imputed. Archive manifests and exact hashes are in the aggregate result files.

Python 3.12.16, numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0; run in an isolated directory, with dependencies installed separately. Preserve the supplied lock and result files: to rerun development in a separate working copy, remove the copied lock, download dev archives, run dev; compare hashes and resulting cutoffs; only then download/score holdout. No market data or per-event predictions committed.

```sh
python download.py dev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py dev
python download.py holdout
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py holdout
```

Protocol, code and download script hashes locked before the heldout archives were downloaded. Train Dec 2021–May 2022, cutoff-only dev Jun–Aug 2022, test Sep–Nov 2022. Earlier calendar history than 001/002, so distinct but retrospective—not a forward live market validation. Fixed models: train-only class prevalence, simple logistic, rich logistic; no holdout refit.

Target: 4-hour spot return from open at decision+5 minutes to open at decision+245 minutes, non-overlapping decisions every 4 hours. UP >= +0.5%, DOWN <= -0.5%, otherwise FLAT. Features use only completed bars. All 1,090 heldout forecasts share observations across models (545 per asset). Pooled class counts: DOWN 288 (26.42%), FLAT 518 (47.52%), UP 284 (26.06%). Always-FLAT hindsight control achieves 47.52% accuracy; it is not a probabilistic forecasting model.

## All-event probability results

| Model | Dev Brier (1,102) | Heldout Brier (1,090) | Heldout top-class accuracy |
|---|---:|---:|---:|
| Train prevalence | 0.662156 | 0.646028 | 41.93% |
| Simple logistic | 0.665936 | 0.647172 | 41.83% |
| Rich logistic | 0.665345 | 0.627640 | 46.15% |

Multiclass Brier is the sum over three classes (range 0–2; lower is better). Relative improvement vs simple +3.018%, below 10%; vs prevalence +2.846%. Paired absolute Brier improvement +0.01953; 95% circular calendar-day block intervals at 1 day [0.00122,0.03733], 7 days [-0.00279,0.04391], 14 days [-0.00505,0.05039]. Day-block sampling keeps BTC/ETH dependence and same-day observations together; longer blocks include zero. BTC +4.22%, ETH +1.89% relative to simple. Dev improvement was only +0.089%; the target cannot be claimed an improvement over the old binary direction model because both label and Brier scale changed.

## Selective directional predictions (rich challenger)

Abstain unless UP/DOWN is most likely class and the probability exceeds cutoff. Dev's directional confidence top decile yielded a frozen numerical cutoff of 0.560068 (simple cutoff 0.420706), not a per-holdout percentile; thus actual coverage can shrink. Fixed thresholds were predeclared. Brier remains an all-event score; abstentions are not deleted from Brier evaluation.

| Cutoff | Heldout calls | Coverage | Hits | Selective accuracy |
|---|---:|---:|---:|---:|
| Dev top decile | 20 | 1.83% | 11 | 55.00% |
| 0.60 | 12 | 1.10% | 7 | 58.33% |
| 0.70 | 3 | 0.28% | 1 | 33.33% |
| 0.80 | 1 | 0.09% | 0 | 0% |
| 0.90 | 1 | 0.09% | 0 | 0% |

Top-decile selective 95% intervals (calendar-day block bootstrap): 1d [33.3%,75.0%]; 7d [34.6%,85.7%]; 14d [34.3%,87.5%]. Just 11 correct calls among 1,090 total opportunities (~1.0%); it is not 55% overall directional success. On the same 20 observations the simple/prevalence classifiers scored 40%/35% (class argmax, no matched cutoff); simple's own frozen top-decile cutoff delivered 12/22 (54.5%) at 2.02% coverage. The two assets separately yielded 5/9 BTC and 6/11 ETH for rich. Tiny-sample bootstrap intervals, especially 1 observation, are degenerate and not valid evidence of reliable probabilities. The only 90%-confidence directional call was incorrect. No 90% selective or overall performance.

## Illustrative economics and constraints

Long-only spot diagnostic: only selected UP forecasts get hypothetical gross open-to-open return minus roundtrip fee; all abstentions and DOWN forecasts count as zero, no sizing or actual trades. Equal observation-weighted pooled mean (not an account equity curve or portfolio return); no-action comparator zero. Frozen dev cutoff produced 9 UP calls / 1,090 events; mean net +0.152 bp/event after 10bp cost, +0.069 bp/event after 20bp cost. 7-day block intervals respectively [-0.451,+0.725] and [-0.588,+0.635] bp/event, both encompass zero; actual slippage/liquidity not modeled, so no positive economic edge established. 0.90 cutoff had one UP call, negative mean net. No broker, account, money, live/paper orders, virtual matches, or deployment.

Recommendation: don't promote models or tighten confidence thresholds on this revealed sample. Better-calibrated event probabilities and richer independent inputs are worth research, but freeze a new hypothesis on a distinct dataset before another holdout or forward observation. More complexity cannot turn confidence into certainty. Report coverage and calibration, not headline win rate, and keep costs/no-action control.
