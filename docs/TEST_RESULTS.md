# Test results

## Part 1: the six scripts as they were

Tested 24 December 2026. "Default" below means the settings of #5 before the 5R hunt was added.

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

### What it means

- **No setup is proven.** Every result above is still within what luck could produce.
- **London, Tuesday to Thursday, is the best candidate.** By year: +35R, -14R, +11R. With costs of 2.5 points it falls from +32R to +13R.
- **NY AM lost money:** -43R of the default result.
- **SMT did not help.** Across all hours, trades with SMT averaged -0.09R and those without -0.07R. EMA 9/15 alignment made no clear difference either.
- **A 2R target did worse than 5R:** -80R against about -4R on the same entries, both without the partial.
- **#3 has too few trades** to judge.

### Limits

- Costs are an estimate. Slippage and news spreads are not modelled.
- The prices are not from the broker used for trading, so fills will differ.
- These are the scripts' fixed rules, not discretionary trading.
- Several versions were compared on the same data, which makes the best one look better than it is.

## Part 2: the 5R hunt

Tested 30 December 2026. Goal: 5R trades only, London, Tuesday to Thursday.

**Method:** about 45 ideas were compared on the first two years only. The ones that agreed on Nasdaq, US500 and US30 were locked, then checked once on the third year.

| #5 on Nasdaq, after 1.5 points of cost | Trades | Full 5R | Result | Worst drop |
|---|---:|---:|---:|---:|
| Old default | 1,053 | | -24R | 79R |
| London, Tuesday to Thursday, old exits | 307 | 17% | +32R | 26R |
| **5R hunt** | 199 | 26% | **+72R** | 23R |

![5R hunt over three years](5r-hunt-test.png)

By test year (December to November): +48R, +1R, +23R. At 3 points of cost: +55R.

### What helped
- **All or nothing at 5R** did better than the partial and break-even on all three markets.
- **Skipping reversals inside an unfilled 1H/4H FVG** helped on Nasdaq in every year, including the unseen one.

### What did not hold
- Skipping AMDX days, and taking only 90-minute sweeps, looked good on two years and failed on the third.
- SMT, EMA alignment and trading with the daily or 1H trend gave no reliable help.

### Why it is not proven
- **About two thirds of the gain came in the first half of 2024.** Since July 2024 it made +18R in 159 trades.
- The FVG rule did not help on US500 or US30 in the third year, or in other sessions.
- After trying about 45 ideas, one can look good by luck.
- The longest losing streak was 22 trades.
