# Value redistribution and market adjustment — research notebook

**Status: exploratory / unqualified.** This is a working research lens, not a validated strategy, signal, market law, or authority to place orders. Keep research versions and counterexamples; do not activate this research stream, construct orders, or promote it to paper/demo/live trading while its scope is knowledge building.

## Research question

When market conditions change, where does economic value move, who gains or bears cost, through what mechanism, and over what horizon? The goal is to understand how profit opportunities and risks adjust, not to presume that another participant's loss guarantees an investable gain.

Distinguish three concepts:

- An accounting transfer or contractual payoff can be offsetting within a defined boundary (for example, opposing derivative payoffs before fees, credit losses and other frictions).
- Physical trade, production and services can create or destroy value. A supply disruption can reduce aggregate welfare even when an alternative supplier or intermediary earns more. Do not assume gains equal losses.
- The balance of trade (exports minus imports) is a different aggregate accounting measure. A trade deficit or surplus alone neither identifies winners nor creates a trading signal.

## Analysis protocol

1. **Define the boundary.** Specify the shock, affected product/region, value chain, currency, event timestamp, measurement horizon and baseline. Separate evidence available before any decision from later disclosures.
2. **Map the participants.** Identify constrained producers, alternative suppliers, intermediaries, logistics providers, end customers, substitutes and relevant hedgers. For each, record the exposure, proposed winner/loser or ambiguous effect, transmission channel, lag and source.
3. **Explain the mechanism and alternatives.** Distinguish price, volume, spread/margin, inventory, logistics, financing, hedging, regulation, bargaining power and substitution. An observed profit rise may reflect multiple channels or unrelated factors. Trace who bears costs; avoid double-counting transfers. Consider value creation/destruction, not only redistribution.
4. **Record measurable evidence.** Compare price and basis changes, volume, costs, margins, earnings, inventories and capacity against a defined baseline where data is available. Separate reported profit from cash flow, shareholder distributions, and market-price returns; record uncertainty and competing explanations. Do not label an economic beneficiary as a profitable trade without evidence of an instrument, price, timing and incremental information.
5. **Specify what would disprove the thesis.** Record adverse or null cases, e.g. higher input costs swamp wider margins, hedges offset exposure, substitutes remove pricing power, disruption destroys demand, or benefits are already priced in. Record when a prediction expires and avoid changing the claim after observing outcomes.
6. **Handoff for later validation only.** Quant Trader and Data Specialist may formulate a versioned, point-in-time test specification against a matched baseline. Control for common factors, lag, revisions, survivorship, multiple testing, costs and liquidity. Apply the [research qualification gates](../shared/trading-and-data-skill-routing.md#research-qualification-gates) before considering a separate promotion request. No trading, order construction or broker action follows from this notebook.

### Suggested observation record

Date/time first known; source/date observed; shock and boundary; baseline; participant; economic exposure and hypothesized direction; transmission channel and expected lag; measurable prediction and disconfirming evidence; observed outcome; alternative explanations; uncertainty; next research question. Label each claim as observed, inferred, hypothetical or contradicted. Preserve unsuccessful cases.

## Initial case: commodity market disruption (2026-12-23)

Trafigura reported FY2026 net profit of approximately USD 8.3 billion and traded oil/petroleum volumes around 19% above the previous year. Management attributed the results primarily to higher volumes and margins, with supply disruption increasing the complexity and risk of moving commodities. This is an issuer-reported historical outcome, not independent causal proof; the reported profit is not interchangeable with market returns or an equal loss somewhere else.

Illustrative hypotheses to investigate: buyers facing constrained supply may pay more; alternate suppliers may gain bargaining power, and intermediaries able to source and deliver replacement supplies may earn wider margins. Financing, logistics and hedging costs may absorb those gains. Other producers and consumers can lose real value from lost production or demand. Compare actual contemporaneous data across participants before concluding redistribution occurred.

Sources for the initial observation: [Trafigura FY2026 annual results](https://www.trafigura.com/news-and-insights/press-releases/2026/trafigura-publishes-2026-annual-results/) and [management review](https://www.trafigura.com/news-and-insights/insights/2026-trafigura-annual-results/chief-executive-officers-review/). These support the issuer's reported outcome and stated explanation, not a tested strategy.

## Second case: Panama Canal drought (2023–24; reviewed 2026-12-23)

**Observed during the shock.** In its [2023-10-31 analysis](https://www.eia.gov/todayinenergy/detail.php?id=60842), EIA reported planned capacity of 24 daily transits versus a typical 36. Gas-carrier spot freight for Houston–Chiba climbed to USD 250/ton (week ending September 29), then retreated to USD 176/ton (week ending October 13) as some charterers withdrew demand, even while the constraint persisted. EIA also identified stronger East Asian propane demand as a contributor. This is a dated report of freight prices, not evidence of realized carrier margins.

**Observed after the fiscal year.** The [Canal Authority's FY2024 operating report](https://pancanal.com/en/presents-financial-results-for-fy24-with-a-focus-on-sustainability-and-the-future/) reported 9,944 deep-draft transits, down 21%. Its [audited statements](https://pancanal.com/wp-content/uploads/2021/08/Fin-Stmnts-IV-Quarter-FY-2024-Final-1.pdf#page=3) show that toll revenue declined by B/.169.3 million, other transit-service revenue grew by B/.201.1 million, and overall revenue grew by B/.17.9 million. Profit increased by B/.232.8 million, of which B/.136.7 million came from increased net finance income. Direct contributions to the national treasury, however, fell from B/.2.545 billion to B/.2.471 billion ([FY2024 annual report, treasury contributions](https://pancanal.com/wp-content/uploads/2021/08/Informe-2024Eng79.pdf#page=44); [FY2024 contributions announcement](https://pancanal.com/en/the-panama-canal-makes-direct-contributions-to-the-national-treasury/)). Figures compare fiscal years ending September 30; the balboa is at par with the USD. Operator profit, toll revenue, and treasury receipts are different measures. These retrospective disclosures cannot be assumed known at the time of the shock or attributed entirely to drought.

**Who initially bears cost?** [Dorian LPG FY2024 Form 10-K](https://www.sec.gov/Archives/edgar/data/1596993/000159699324000030/lpg-20240331x10k.htm) describes how voyage expenses generally fall on the vessel operator for spot voyages and on the charterer for time charters. Actual risk allocation depends on the individual contract; final pass-through to consumers is unproven. Delays and additional fuel consume productive resources, whereas an auction payment is a transfer. The same bottleneck can generate a higher quoted freight rate and a smaller margin if incremental expenses outweigh revenue. Dorian's [quarter ended December 31, 2024 filing](https://www.sec.gov/Archives/edgar/data/1596993/000159699325000013/lpg-20241231x10q.htm) reports time-charter-equivalent rates of USD 36,071 per available day versus USD 71,938 one year earlier; it attributes the decrease mainly to lower spot rates, partly offset by cheaper bunker fuel. The Ras Tanura–Chiba comparator also declined; it is not an unaffected control.

**Falsifiable research questions, not trade recommendations.** Does the more exposed freight route respond differently from less exposed routes after allowing for fuel costs, regional demand, seasonality and other disruptions? Do spot-exposed carriers and fixed-rate charter participants have different net voyage economics after costs? If not, do not claim profitable value capture. Reconstruct evidence availability at each timestamp, test counterexamples, and keep reported operating profit separate from market returns. No causal estimate, backtest, paper results or live trading evidence is established by this case.

## Related learning research

The [quant finance learning notebook](quant-finance-learning-research.md) adds measurement, market microstructure, costly information, transportable research gates, and risk-model caveats. Keep the historical cases above separate from these educational concepts and hypothetical arithmetic.

## Research change log

- **2026-12-23 — v0.1:** Initial value-redistribution hypothesis, non-zero-sum boundary, transmission map and falsification workflow. No historical trading backtest, paper results or live evidence. Add future observations, contradictory cases and revisions here; preserve prior claims and distinguish evidence from conjecture.
- **2026-12-23 — v0.2:** Panama Canal drought case added: freight-price reversal, contract-dependent cost incidence, divergent revenue and treasury outcomes, and falsification criteria. No strategy promotion.

- **2026-12-25 — v0.3:** Added a separate source-traceable learning notebook based on selected QuantFinanceToGo video texts and syllabus, checked against primary references. Both trading roles route relevant educational questions to it. No new empirical performance claim or trading activation.

- **2026-12-25 — v0.4:** Second pass expanded learning coverage to 46 distinct caption/transcript-reviewed lessons. Added cross-asset contract, factor attribution, real-return, stochastic-model and engineering-fit research gates. No account action, strategy promotion or empirical result.
