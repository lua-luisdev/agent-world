# Executed-trade volume structure: development-only feasibility

## Scope

The three earlier direction-prediction experiments used OHLCV and related features. A candle does not preserve the price-volume distribution or actual signed executed flow. This structural milestone validates event-level accounting and time-cutoff mechanics; it is **not a prediction experiment**, no holdout is evaluated and no trade recommendation, P&L or risk-sizing result is produced. It does not use Binance data, live feeds, paid subscriptions or credentials.

An authentic supplementary test uses **DEX executed swaps**, not centralized limit-order-book transactions. An AMM swap may traverse multiple marginal price levels. We place a swap's whole volume in the bucket of its *gross average execution price* (absolute quote token delta divided by absolute base token delta); we cannot reconstruct actual volume by individual marginal tick from only these fields. The direction is the pool-relative base transfer: negative WETH pool delta means a base buyer, positive means a seller. It is not an individual wallet's net position, CEX maker/taker label, price direction, resting order-book imbalance, open interest or positions. The dataset sample is not asserted complete or representative.

## Data and rights gate

- **Selected:** datastore.sh (2026), *Ethereum DEX Swaps Dataset (Uniswap V2/V3)*, [dataset card and licence](https://huggingface.co/datasets/DataStore/ethereum-dex-swaps-uniswap-dataset). The data publisher explicitly licenses its sample under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), permitting attributed processing and derivative publications; [Hugging Face's terms](https://huggingface.co/terms-of-service) retain the licence attached to public content. The dataset comes from public Ethereum mainnet swap events, not a mirror of a licensed centralized exchange. No account or paid download was used. The provider's full-history product has separate terms/prices and was **not** accessed. We downloaded only its 100-row free sample CSV from the publisher's pinned repository revision `3ca161a` ([source file](https://huggingface.co/datasets/DataStore/ethereum-dex-swaps-uniswap-dataset/blob/main/ethereum_dex_swaps.csv)), SHA-256 `6c94373bb140a86d95ad41077ade91b753f2782432ba19239688f45c21f64d08`. All 100 IDs were unique. We did not independently verify individual on-chain transaction receipts; authenticity is based on the clearly identified publisher's description and the structural event schema. Wallet/sender/recipient fields were not used or serialized into results; raw CSV stays local. Aggregate outputs are attributed to datastore.sh and are generated from a selected sample, not investment advice.
- **First-party contract semantics:** [Uniswap V3 official pool Swap event](https://github.com/Uniswap/v3-core/blob/main/contracts/interfaces/pool/IUniswapV3PoolEvents.sol) reports signed changes in pool token balances. [Canonical WETH metadata and USDC address/decimal registry](https://github.com/gnosis/dex-contracts/blob/master/scripts/data/tokenList.json); [Circle official USDC Ethereum address](https://developers.circle.com/stablecoins/usdc-contract-addresses). WETH = 18 decimal places; USDC = 6. Quote currency remains USDC, not assumed fiat dollars.
- **Not ingested:** [Binance Vision updated terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) impose scope/processor/publication constraints; don't use Binance-origin mirrors under nominal open licences. [Kraken historical API guide](https://docs.kraken.com/exchange/guides/general/historical-data) supports historical backtesting/research and no authentication for public endpoints, but [applicable terms](https://docs-legacy.kraken.com/api/docs/guides/global-intro/) restrict non-personal commercial use and publication/processor rights were not sufficiently established for this project. [Tardis terms](https://docs.tardis.dev/legal/terms-of-service) govern free samples and third-party exchange data. [Coin Metrics community data description](https://github.com/coinmetrics/product-docs/blob/master/docs/packages/coin-metrics-community-data.md) labels community datasets licensed but this does not establish free access or processor/publication rights for a specific CEX trade feed; no data requested. A genuine CEX aggressor-side dataset remains a separate source-permission gate.

## Reproduction

Python 3.12, standard library only. Offline synthetic suite:

```sh
python -B -m unittest discover -s . -p 'test_*.py' -v
python -B volume_structure.py
```

Optional local historical source-sample check (attribution and licence as above; no secrets/accounts needed). The tests skip the optional authentic sample when it is not present. Download locally only after checking the source, licence and project scope still apply:

```sh
curl --fail --silent --show-error --location --max-time 30 --max-filesize 100000 \
  'https://huggingface.co/datasets/DataStore/ethereum-dex-swaps-uniswap-dataset/resolve/3ca161a/ethereum_dex_swaps.csv' \
  --output sample-private.csv
sha256sum sample-private.csv
python -B -m unittest discover -s . -p 'test_*.py' -v
python -B sample_structure.py
```

`sample_structure.py` verifies the exact file digest and expected sample composition. There is no automated trade action in the code. `results.json` contains only derived aggregate metrics (data attribution as above), not raw wallet/transaction identifiers. For a production implementation, replace demonstration `assert` guards with explicit exceptions and preserve full event ordering, exact source identifiers, real observation/availability timestamps, venue/pair scope, missingness controls and finality state.

## Results

### Synthetic accounting and identifiability

Four trades each: `[100,105,100,105]`, OHLC `(100,105,100,105)` and gross base volume 10 in both fixtures; signed observations differ. One fixture has `[2,1,3,4]` base sizes with sides `[+,-,+,-]`; other `[1,5,1,3]` with same directions. True signed base flow 0 vs -6; close-open signed-volume heuristic +10 in both. Exact price-profile total-variation disagreement against assigning all volume to the candle close is 50% and 20%. This directly demonstrates two same-OHLCV sequences can have different price-volume and signed-flow information. Exact accounting, instrument filtering, duplicate-event and ambiguous-order checks, exact price bucket boundaries, no future or late unavailable events, ordering invariance, and invalid data rejection are tested.

### Attributed 100-event development sample

The file spans 2026-11-16 08:29:23–08:30:47 UTC. 31 WETH/USDC V3 swap events in three separate pools (22, 6, 3) were selected solely for structural testing, with fixed width 5 USDC/WETH bins and 60-second candles formed from the observed sample. Prices are swap averages; 15-minute assumed availability lag is a demonstration only: actual provider availability and finalized block time were not observed. No historical causality/performance claim is made. The prefix invariance check through 08:30:00 was identical with and without later records. The independent integer token deltas agree exactly with volume, signed flow, quote notional and price bucket memberships for each pool.

| Pool events | Gross WETH | Actual buy WETH | Actual sell WETH | Signed WETH | Candle-direction proxy | Price-profile TV |
|---:|---:|---:|---:|---:|---:|---:|
| 22 | 623.515878 | 310.562498 | 312.953380 | -2.390882 | +623.515878 | 99.2706% |
| 6 | 69.776227 | 32.651227 | 37.125000 | -4.473773 | +69.776227 | 53.2058% |
| 3 | 3.389452 | 1.987248 | 1.402204 | +0.585044 | +2.449474 | 13.6372% |

TV is half the sum of absolute differences between normalized price-bucket weight distributions; it is bounded [0,1] and is not predictive error. Candle proxies are deliberately lossy examples, not substitutes for event data. The sample is tiny, event-truncated and not representative; the differences show information loss **in these observed records only**, not general expected performance or alpha.

All 20 tests passed on the local verified sample (14 synthetic structure tests, 5 synthetic adapter checks, 1 authentic sample invariant test). The next stage requires a lawful, point-in-time, substantial and complete executed-trade dataset; CEX aggressor flags cannot be inferred from DEX signs or from candles. Collect and freeze a source-specific coverage manifest before forecasting. No raw sample is included when transferring these checked files.
