# Roadmap

The indicators now read the chart well. What is missing is proof that the setups make money. So the order is: **find the edge, then make it simple, then automate it.**

## Stage 1: Make it solid
- [ ] Confirm all six in TradingView on NAS100 5m
- [x] Add a "Tuesday to Thursday only" switch to #5
- [x] Shorten #5's alert to one line: `LONG 27850 | SL 27828 | TP 27960 | 0.9 lots`
- [ ] Connect or remove the settings in #2 that do nothing yet: OB lookback, displacement bars, EQ lookback, IFVG extend

## Stage 2: Find the edge
- [x] Study London trades by day type, range used and what was swept
- [x] Choose filters using the first two years only, then test them **once** on the third
- [ ] Forward test the 5R hunt (big sweep setup) with rules frozen on 30 December 2026: 60 trades or more, no changes on the way
- [ ] Study news days, which needs a full CPI, FOMC and NFP calendar
- [ ] Compare real trade history with the script: which trades were skipped, and did skipping help?
- [ ] Turn what the winning trades share into rules
- [ ] Keep, change or drop SMT and EMA based on results

**Move on only if** the setup stays positive on the unseen year, still works at 2.5 points of cost, and has at least 100 trades.

## Stage 3: Make it simple
- [ ] Put the shared logic (sessions, liquidity, CISD, FVG) in one Pine library, so a fix is made once
- [ ] Reduce six scripts to two: **Map** (1, 2 and 6) and **Trade** (3, 4 and 5)
- [ ] One panel, one set of settings, one alert

## Stage 4: Prove it live
- [ ] Follow the rules on a demo account for at least 50 trades
- [ ] Compare results with the backtest, including real spread and slippage

## Stage 5: cTrader (needs a Windows PC or Mac)
- [ ] Rewrite Map and Trade in C#, using the broker's own prices
- [ ] Order button with stop, target and size already filled in
- [ ] Repeat the test on the broker's price history

cTrader's Android app does not run custom indicators.

## Stage 6: Automate, only if stages 2 to 4 pass
- [ ] Bot with a daily loss limit, a maximum number of trades and a stop switch
- [ ] Check that the prop firm allows bots
- [ ] Start at the smallest size

## Ideas for later
- Join the Deep Quarterly Theory work with #1, so both use one classifier
- Test the same rules on US500 and US30
- An automatic journal that saves every plan and its result
