# Experiment 007A — minute book snapshots, scheduled-entry model comparison
Registered before model fitting, development outcomes, or holdout file acquisition.
The first training-day schema only was inspected (two coins, timestamp precision,
book shape, row count). Research-only; no model activation, live/paper orders,
accounts, credentials, betting, leverage or actual trade advice.
Publisher: Hydromancer Reservoir, https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir
revision bd39d99988d8f8248898bb6bba36ea839bf63e36; CC BY 4.0, derived from
public chain, original dataset card permits attributed modeling. Credit:
Hydromancer, https://hydromancer.xyz/docs/reservoir, modified into aggregate research
statistics. Public HF files only, no requester-pays AWS. Official source
https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint
identifies HYPE/USDC @107; UBTC/USDC @142 identified in publisher-related market
metadata references (report pair ID separately). Spot long-only, not derivatives.
Training Jan 1–7 2026, diagnostic Jan 8–10, frozen test A Feb 1–5, test B Apr 1–5
(fresh periods for this source); all UTC. Select two markets @107/@142 before outcomes.
No synthetic filler, no forward filling. Verify SHA-256 against publisher LFS
metadata, schema, venue, unique coin-minute, noncrossed positive bid/ask, timestamp
same as block_time_ms within minute, bids/asks finite and positive sizes. Invalid
or missing minutes explicitly counted; don't replace. If missing required historical
features or future entry/exit quotes, report unavailable and use a matched
complete-row universe for evaluation; this is conditional on observable windows,
not a claim of fills. If material dropout report coverage; never claim actual execution.
Scheduled minute e, origin e-L, use only data through origin-1 min inclusive.
Snapshot timestamps are actually blocks shortly after minute boundaries; one
minute availability cushion is assumed, not measured. At e use cheap revalidation
from snapshot e (assumed available prior to e+1), simulated entry at next
snapshot e+1, exit e+1+H. All comparators use same entry/exit and one-minute
arrival delay. A minute-book snapshot is not a guaranteed fill; model small
100 USDC notional top-level quote proxy and reject insufficient top size when observed;
no actual fill or millisecond inference. No future outcome or entry data in
forecast features. Exit depth only part of evaluation (not selection); unresolved
outcomes reported, not silently forgiven. Use every minute in training, fixed
20-minute scheduled-grid origins in dev/test to prevent overlapping 15-minute holds,
within each split; no future labels crossing boundaries.
Lead L=0,1,3,5,15; hold H=5,15 minutes. Primary L=3/H=5. Compare per market and
lead, hold: train prevalence/mean baseline, logistic (C=.1) + Ridge(alpha=10),
hist-gradient-boosted classifier/regressor (100 iterations, 15 max leaves,
min 50 observations/leaf, L2=1, fixed seed 20261226). Fit per-market, per L/H,
train-only; features last 1/3/5/15 minute mid log returns, trailing 15-minute
realized mid change std, current spread bps, best bid/ask imbalance from last
snapshot. Separate train-only entry range regression (same model family) on
expected entry ask log change vs feature mid, width absolute 90% training-residual
quantile; not calibrated joint intervals. Classification is probability net positive
at 14 bps additional round-trip fee proxy; gross target is 10000*(exit_bid/entry_ask-1)
(small notional, long only). Fractional fee sensitivity additional 0/7/14/21 bps,
primary 14 (7/side illustrative from documented spot base, exact historical/user-tier
not established); spread already built into bid/ask ratio. No financing/market
impact or unmodeled fees; do not claim P&L. No-trade baseline earns zero. Calculate
directional accuracy of net-positive class, Brier vs train prevalence, coverage,
net proxy per accepted and per opportunity, outcome positive fraction, average
before/after entry movement, all arms. Prediction group no-trade if confidence
p<.55 or predicted gross<=cost+2bps, or revalidation fails. Unfiltered model
arms use same p/EV initial acceptance regardless of recheck. Revalidation at e:
actual ask within estimated entry range, spread <=10bps, displayed best ask depth
>=100 USDC, current ask movement relative to forecast entry ask reduces expected
gross (never improve expected value on favorable moves), residual > cost+2.
The actual quote at entry/exit informs only outcome and observed depth; do not
use ex-post entry depth to pick signal; if insufficient, mark unresolved with
number and avoid claiming profit from that case. No quote-level timing precision
beyond snapshot spacing. Models compared with no-trade, immediate origin model
(L=0) with same schedule/reserve, all other lead runs and early+revalidation.
Report all cells; no selection on test. Bootstrap matched target-day means by
sampling UTC days jointly across assets, separately test A/B and pooled,
5000 draws fixed seed. Require >=100 resolved qualifying cases plus positive
lower 95% paired bound vs abstention and matched immediate model under primary cost,
with independent A and B replication. Losing less than baseline/abstaining is
not a tradable edge. Do not use these results for recommendation or capital.
