# Markov Models and Quantitative Trading Validation

Load for Markov assumptions, state-transition probabilities, hidden regimes, or Markov-based trading research. The Quant Trader owns model qualification; the Day Trader owns session interpretation and execution coordination; the Data Specialist owns data integrity and reusable pipelines.

## Principle and model choice

The first-order Markov property is `Pr(S[t+1] | S[t], S[t-1], ...) = Pr(S[t+1] | S[t])`: conditional on the chosen current state, earlier states add no information about the next state. Treat this as a modeling assumption to assess, rather than an established property of market prices. It permits state-dependent persistence and does not imply independent returns, market efficiency, or profitable prediction.

Specify the instrument, sampling interval, forecast horizon, state definition, observable features, and information available at decision time. Candidate states may encode trend, volatility, liquidity, or returns; their economic interpretation requires evidence. Compare an observed-state Markov chain with a simpler unconditional baseline first. Use a hidden Markov model (HMM) for latent states with an observation/emission distribution, or Markov-switching regression for state-dependent coefficients or volatility when justified by the question. State count, emission assumptions and fitting choices are experiment variants.

## Transition contract

Define `P[i,j] = Pr(S[t+1]=j | S[t]=i)` using rows as source states. Every entry is nonnegative and each row sums to one within a documented numerical tolerance. For observed training states, the unsmoothed estimate is `P[i,j] = N[i,j] / sum_j N[i,j]`. Report transition counts, occupancy, training dates, sampling interval, uncertainty, and any smoothing prior. A row with no observed departures is unidentified; handle it explicitly through a documented prior, pooled fallback, or abstention. A zero count does not prove an impossible transition.

For a row-vector distribution `p[t]`, `p[t+h] = p[t] P^h` assumes a fixed transition matrix and equal time steps. Check library orientation explicitly: transpose a column-stochastic implementation before applying this convention. Gaps, overnight breaks, and irregular timestamps require explicit handling. Under homogeneous geometric state persistence, expected duration in sampling steps is `1 / (1-P[i,i])` for `P[i,i] < 1`; at one the model is absorbing. Report uncertainty and avoid extrapolating rare-state duration estimates.

A stationary distribution solves `pi P = pi`; assess irreducibility, recurrence and periodicity before asserting uniqueness or convergence. Stationary occupancy is a model property, not a near-term return forecast. Time-varying transitions require their own conditioning and multi-step propagation.

## Leakage and estimation controls

- Fit state boundaries, scaling, feature selection, model parameters and regime labels only on each training window. Preserve feature availability and delay execution until the signal can actually be observed.
- For hidden regimes, use predicted probabilities before the next observation or filtered probabilities using observations through the decision time. Historical trading signals must never use full-sample smoothed probabilities or a Viterbi path conditioned on later observations. Filtered probabilities also leak when their parameters were fitted on future data.
- Record convergence, initialization/seeds, competing optima, state occupancy, emission diagnostics and label alignment across refits. Regime numbers have no stable economic meaning by themselves.
- Assess whether lagged information improves held-out forecasts over the proposed first-order state and whether transitions remain stable across windows/sessions. Failure to detect dependence is not proof of the Markov property. Expand the state, compare another model, or reject the candidate when the evidence warrants it.

## Qualification and trading use

Prespecify chronological train/validation/test or walk-forward windows, retraining cadence, baselines, calibration and economic acceptance criteria, and a complete variant log. Separate overlapping labels across splits with appropriate gaps. Evaluate held-out probability calibration with proper scores such as log loss or multiclass Brier score, sample support and dependence-aware uncertainty. Compare a non-regime strategy and an unconditional forecast; evaluate the incremental contribution of regime conditioning.

Translate state probabilities into a separately specified action rule with conditional payoff distributions, costs, spread, slippage, turnover, drawdown, tail scenarios and account limits. High regime probability measures confidence in a state assignment; it is not the probability of a profitable trade. Require net out-of-sample economic evidence and sensitivity to states, windows, costs and execution delays. Preserve failed trials and account for multiple selection attempts under the [research qualification gates](../shared/trading-and-data-skill-routing.md#research-qualification-gates).

Prespecify abstention and review triggers for weak state support, diffuse probabilities, stale features, calibration deterioration, transition drift or liquidity changes. Freeze accepted versions for forward paper/demo evaluation and journal predictions before outcomes. Model promotion, retraining and rollback need versioned evidence; a changing model does not reset risk limits or execution authorization.

## Research candidate: causal HMM risk filter

For a calm/turbulent regime classifier, use the [Experiment 005 proposal](experiments/2026-12-26-hmm-risk/protocol.md): compare point-in-time mixture event probabilities and variance against EWMA/GARCH on newly reserved, lawful data, test future-prefix invariance and state-label permutation, and score economic exposure only separately where executable history is available. High turbulent-state probability forecasts neither direction nor a crash. Treat the proposal as unrun, research-only; no paper/demo/live activation follows.

## Required model handoff

Deliver the hypothesis and baseline; data provenance and availability; state/feature definitions; transition orientation, matrix and counts; fit windows and diagnostics; probability semantics; out-of-sample calibration and net trading results; uncertainty and sensitivity; trial history; versioned action/risk rules; drift/abstention controls; and readiness prerequisites. Label measured, estimated and hypothetical results. Apply the [execution contract](account-access-and-execution.md) for any separately authorized operational action.

## Primary references

- [UC Berkeley: Markov chains](https://www-inst.cs.berkeley.edu/~ee126/fa22/notes/markov_chains.pdf) — mathematical definitions, transitions and stationary behavior.
- [statsmodels: Markov autoregression example](https://www.statsmodels.org/stable/examples/notebooks/generated/markov_autoregression.html) — filtering, smoothing and switching models.
- [statsmodels: prediction probability options](https://www.statsmodels.org/stable/generated/statsmodels.tsa.regime_switching.markov_regression.MarkovRegression.predict.html) — select probability semantics explicitly; inspect the actual installed API and defaults during implementation.

These sources explain models and APIs; strategy qualification requires task-specific evidence.
