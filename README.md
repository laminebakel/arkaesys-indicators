# ARKAESYS Indicators

Six TradingView indicators (Pine Script v6) for trading Nasdaq 100 on the 5-minute chart with ICT and Quarterly Theory concepts. Each one answers a single question.

| # | Indicator | Question it answers |
|---|---|---|
| 1 | [Quarterly Clock & Cycle Grid](indicators/ICT_1_Quarterly_Clock_Cycle_Grid.pine) | **When** are we? |
| 2 | [Liquidity Map & PD Arrays](indicators/ICT_2_Liquidity_Map_PD_Arrays.pine) | **Where** can price go? |
| 3 | [MMXM Model Mapper](indicators/ICT_3_MMXM_Model_Mapper.pine) | **Which stage** of the model is this? |
| 4 | [M5 CISD & Confluence](indicators/ICT_4_M5_CISD_Confluence.pine) | **Is there a trigger?** |
| 5 | [Enigma 5R Playbook](indicators/ICT_5_Enigma_5R_Playbook.pine) | **What is the plan**, and what size? |
| 6 | [ADR Fuel Gauge](indicators/ICT_6_ADR_Fuel_Gauge.pine) | **Is there enough range left?** |

- [The concept](docs/CONCEPT.md): the idea and rules behind each script
- [Test results](docs/TEST_RESULTS.md): three years of real prices
- [Roadmap](docs/ROADMAP.md): where this goes next

## Status

- **The scripts run**, checked offline with a Pine engine on simulated candles, and #2 to #5 on real ones. TradingView's own compiler is the final check.
- **One candidate, not proven.** The 5R hunt in #5 (Nasdaq, London, Tuesday to Thursday) won 71% of trades and made +11R over three years after costs in its default style, or +87R with 29% wins when held to 5R. The same rules lost money on US500 and US30. See [test results](docs/TEST_RESULTS.md) and the [strategy guide](docs/5R_London_Hunt_Strategy.pdf).

## How to use

1. Open a script and copy all of it.
2. In TradingView, open the Pine Editor, paste, save, and add it to a NAS100 5m chart.
3. After an update, remove the old copy and add the new one, because the order of settings can change. Recreate its alerts too.

For live use, keep #2, #4 and #5 visible. Open the others when needed. Turn off "Show info box" in #1 and #2, because both sit in the top left.

Before using lot sizes from #5, set "Value of 1 point for 1 lot" from your broker's contract details.
