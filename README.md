# Trend-Following Backtest with Execution Costs

Python backtest of a classic trend-following strategy on 8 diversified futures, with a focus
on what execution really costs: slippage, contract rolls and turnover.

> **Note:** daily data from Yahoo Finance (continuous front-month contracts, not back-adjusted),
> October 2021 - November 2026. Educational project, not investment advice.

## Strategy

- **Universe:** E-mini S&P 500, E-mini Nasdaq 100, US 10-year Treasury, EUR/USD, WTI crude oil,
  natural gas, gold, corn.
- **Signal:** long when the 50-day moving average is above the 200-day one, short otherwise.
- **Position sizing:** each market targets 10 % annual volatility (60-day estimate), so that a
  market with 6 % volatility (Treasuries) and one with 79 % (natural gas) carry the same risk.
- **No look-ahead:** positions decided at the close of day D are applied to the return of D+1.
  Without this one-day shift, the backtest would show 2.4 % a year instead of 1.5 %.

## Results

![Growth of 1 dollar](performance.png)

| | Gross | Net, 3 ticks | Net, 3 ticks + buffer | ES buy and hold |
|---|---|---|---|---|
| Annual return | 1.50 % | 1.06 % | 1.17 % | 11.12 % |
| Volatility | 4.52 % | 4.52 % | 4.57 % | 17.36 % |
| Sharpe ratio | 0.33 | 0.23 | 0.26 | 0.64 |
| Max drawdown | -5.3 % | -6.1 % | -5.8 % | -25.0 % |

The strategy does not beat equities, and is not meant to: its value is diversification. Its best
year was 2022 (+3.3 % net), when equities and bonds fell together and persistent trends emerged
in rates, energy and the dollar.

## Execution costs

- Each tick of cost per trade removes about 0.15 % a year, roughly 10 % of the gross return.
  At 3 ticks, a third of the performance is lost.
- Most turnover does not come from trend reversals but from daily resizing: the calmest markets
  carry the largest positions (1.75 x capital for Treasuries), so small changes in estimated
  volatility trigger large trades. Treasuries turn over 11.5 times a year, natural gas 1.1 times.
- A 20 % rebalancing buffer (trade only when the position drifts more than 20 % from its target)
  cuts turnover by 38 % and recovers part of the net return. Wider buffers degrade tracking.

## Contribution by market

![Contribution by market](contribution_marches.png)

Equity indices and gold, with long trends over the period, contributed most. Crude oil and
natural gas lost money: their markets were choppy after 2022, and as monthly-rolling contracts
they are the most exposed to roll gaps in non-adjusted continuous data.

## Limitations

- Continuous contracts are not back-adjusted: roll dates create artificial returns.
- Costs are modelled as a fixed number of ticks, without market impact.
- One set of parameters (50/200 days, 10 % target), not optimised: tuning them on the same data
  would overfit the backtest.

## How to run

```
pip install -r requirements.txt
python telecharger.py
python marches.py
python backtest.py
```

## About

Former CME futures and options trader (2 years) and MSc Finance student at
Université des Antilles, available from February 2027 for roles in trading,
execution, risk control or middle office in the Nordics.