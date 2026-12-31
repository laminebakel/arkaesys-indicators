# Test results

## Part 3: 22 years of prices (31 December 2026)

**Data:** Nasdaq 100 one-minute prices from two public archives, January 2005 to November 2026. They agree with each other and with the first three-year data set (correlation of 5-minute moves 0.996 or higher).

### NY Open Expansion (#7)

Days, entry times, pips, news days and risk levels are in the [NY AM report](NY_AM_Report.pdf).

| Take profit | Trades | Wins | Test: at once, 2 points | 1 minute late, 4 points | Worst drop | Losing run | Years up |
|---|---:|---:|---:|---:|---:|---:|---:|
| **5R target** (default) | 1,545 | 35% | +519R | +401R | 29R | 17 | 20 of 22 |
| Challenge: 2R | 1,545 | 43% | +308R | +172R | 21R | 10 | 18 of 22 |
| High win rate: 80% off at 0.4R | 1,545 | 75% | +124R | +19R | 14R | 5 | 15 of 22 |

Costs are points at an index level of 22,000 and scale with price.

![NY Open Expansion over 22 years](ny-open-test.png)

| 5R target by period | 2005-07 | 2008-11 | 2012-15 | 2016-19 | 2020-23 | 2024-26 |
|---|---:|---:|---:|---:|---:|---:|
| Total | +28R | +95R | +51R | +96R | +139R | +109R |

- The rule was published on 2020 to 2025 prices, so 2005 to 2015 are years it had never seen.
- About 60 changes to the settings all stayed profitable.
- An independent rebuild from the written rules got the same totals within 2R and found no look-ahead.
- The script matched the research code on 189 of 189 trades over the last three years.
- Late entries: 3 minutes +486R, 10 minutes +430R, with stop and target set as distances from the fill.

**Limits:** the best 5% of trades made 74% of the 5R profit. The entry window to 10:30 was chosen with hindsight. At the worst price of the first minute, almost no profit was left. A chart with cash hours only cuts the edge in half. Plan for a drop of 40R to 50R.

### The London hunt (#5) on the same data

| Market entry, after costs | Trades | High win rate | Balanced | All or nothing |
|---|---:|---:|---:|---:|
| 2005 to 2018 | 745 | -50R | -48R | -33R |
| 2019 to 2026 | 446 | +26R | +59R | +168R |

On one-minute prices (735 trades before 2019, 446 since), with the levels from the alert:

| Take profit | Before 2019: at once, 2 points | Before 2019: 1 minute late, 4 points | Since 2019: at once, 2 points | Since 2019: 1 minute late, 4 points |
|---|---:|---:|---:|---:|
| All or nothing: 5R | -48R | -80R | +162R (27% wins) | +142R (27%) |
| Balanced: 70% off at 0.6R | -55R | -92R | +57R (66%) | +37R (51%) |
| High win rate: 80% off at 0.4R | -55R | -91R | +29R (73%) | +10R (55%) |

News days (since October 2019) did better than quiet days here, and closing before the 08:30 news made the result worse. Days, times, pips and risk levels are in the [London report](London_Report.pdf).

Three separate searches then tried over 20,000 London variations on 2008 to May 2020. The best ones ran once on June 2020 to November 2026, and none was positive in both halves of that period.

Everything below is the earlier work on three years of data, kept for the record.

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

Tested 30 December 2026. Goal: 5R trades only, Nasdaq, London, Tuesday to Thursday.

### Correction
An earlier version of this page said the first hunt setup made +72R in 199 trades and hit 5R 26% of the time. That was too good. When a new signal came on the same candle that filled a waiting entry, the script erased that trade, and all 8 erased trades were losers. Also, 26% was the share of winning trades; full 5R hits were 23%. The bug is fixed. With the fix, that setup makes +63R in 202 trades and hits 5R 22% of the time, with a worst drop of 24R.

### The setup used now: "Big sweep"
1. In London, price takes the Asia or previous-day high/low.
2. A candle closes back through the open of the candle run that made the extreme.
3. The move from the wick is bigger than 10% of the 5-day average range.
4. Entry at that close, stop 2 ticks beyond the wick, target 5R. Unfilled orders are cancelled at 04:30 NY.

| Nasdaq, after 1.5 points of cost | Trades | Wins | Result | Worst drop |
|---|---:|---:|---:|---:|
| **High win rate**, the default (80% off at 0.4R, rest to 5R) | 168 | 71% | +11R | 6R |
| **Balanced** (70% off at 0.6R, rest to 5R) | 168 | 63% | +23R | 10R |
| **All or nothing** (full 5R hit 22% of the time) | 168 | 29% | +87R | 16R |

![5R hunt over three years](5r-hunt-test.png)

All or nothing by test year (December to November): +33R, +27R, +28R. The third year was not used to choose the setup. At 3.5 points of cost: +79R. Longest losing streak: 15.

High win rate by test year: 63%, 77% and 72% wins, for -1R, +7R and +5R. At 3.5 points of cost only +3R is left. Longest losing streak: 5.

### Entering by hand
The script counts a trade when price touches the signal close. By hand, speed and order type matter. The first two rows use the stop, targets and lots from the alert and skip trades that already moved 0.4R.

| How you enter | High win rate | Balanced | All or nothing |
|---|---:|---:|---:|
| Market order at once | 71% wins, +12R | 64% wins, +23R | 28% wins, +85R |
| Market order 5 minutes late | 53% wins, +9R | 48% wins, +22R | 27% wins, +71R |
| Limit order 5 minutes late | 65% wins, -3R | 57% wins, +4R | 26% wins, +57R |

A late limit order misses the trades that run and catches the ones that fail.

### Why it is not proven
- 783 variants were tried on the first two years, so some of the result is luck.
- **The same rules lost money on US500 (-4R) and US30 (-24R).**
- The leg size matters: at 11% instead of 10%, the average on the first two years fell from +0.54R to +0.31R.
- Without its ten best trades, all or nothing made +38R.
- No variant came near a 60% win rate with the full position held to 5R. The 71% comes from a close first target: a coin-flip entry also reaches 0.4R before the stop about 71% of the time. The possible edge is the runner, which reached 5R in 22% of trades against about 17% by chance.
- With 168 trades, the true value of the +11R could be anywhere from -10R to +33R.
- Two extra filters (a fast reversal, and entry in the discount or premium half of the previous-day range, both with a stop of at most 16% of ADR) won 81% on the first two years, then 70% and 63% on the third. They were left out.

### What did not help
OTE, order block, deep FVG and 03:00-04:00 "silver bullet" entries, SMT, EMA alignment, trading with the higher timeframe trend, and skipping AMDX days.
