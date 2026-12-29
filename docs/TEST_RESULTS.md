# Three-year test

Tested 24 December 2026.

- **Data:** Nasdaq, 204,727 five-minute candles, December 2023 to November 2026, built from 1-minute prices
- **Cost:** 1.5 points per trade, taken off every result
- **Method:** the Pine scripts themselves, run offline. If one candle touched both stop and target, it counted as a stop.

| Setup | Trades | Win rate | Result | Worst drop |
|---|---:|---:|---:|---:|
| #5 default (London + NY AM) | 1,053 | 30% | -24R | 79R |
| #5 London only | 544 | 31% | +19R | 31R |
| #5 London, Tuesday to Thursday | 307 | 32% | +32R | 26R |
| #3 default | 40 | 28% | +18R | 14R |

![Total R over three years](three-year-test.png)

## What it means

- **No setup is proven.** Every result above is still within what luck could produce.
- **London, Tuesday to Thursday, is the best candidate.** By year: +35R, -14R, +11R. With costs of 2.5 points it falls from +32R to +13R.
- **NY AM lost money:** -43R of the default result.
- **SMT did not help.** Across all hours, trades with SMT averaged -0.09R and those without -0.07R. EMA 9/15 alignment made no clear difference either.
- **A 2R target did worse than 5R:** -80R against about -4R on the same entries, both without the partial.
- **#3 has too few trades** to judge.

## Limits

- Costs are an estimate. Slippage and news spreads are not modelled.
- The prices are not from the broker used for trading, so fills will differ.
- These are the scripts' fixed rules, not discretionary trading.
- Several versions were compared on the same data, which makes the best one look better than it is.
