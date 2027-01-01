# ARKAESYS Indicators

Seven TradingView indicators (Pine Script v6) for trading Nasdaq 100 on the 5-minute chart with ICT and Quarterly Theory concepts. Each one answers a single question.

| # | Indicator | Question it answers |
|---|---|---|
| 1 | [Quarterly Clock & Cycle Grid](indicators/ICT_1_Quarterly_Clock_Cycle_Grid.pine) | **When** are we? |
| 2 | [Liquidity Map & PD Arrays](indicators/ICT_2_Liquidity_Map_PD_Arrays.pine) | **Where** can price go? |
| 3 | [MMXM Model Mapper](indicators/ICT_3_MMXM_Model_Mapper.pine) | **Which stage** of the model is this? |
| 4 | [M5 CISD & Confluence](indicators/ICT_4_M5_CISD_Confluence.pine) | **Is there a trigger?** |
| 5 | [Enigma 5R Playbook](indicators/ICT_5_Enigma_5R_Playbook.pine) | **What is the plan**, and what size? |
| 6 | [ADR Fuel Gauge](indicators/ICT_6_ADR_Fuel_Gauge.pine) | **Is there enough range left?** |
| 7 | [NY Open Expansion](indicators/ICT_7_NY_Open_Expansion.pine) | **What is the plan at the New York open?** |

## Which files for which session

| Session | Scripts | Document | Status |
|---|---|---|---|
| **New York AM** | #7, with #2 and #6 as optional helpers | [NY AM report](docs/NY_AM_Report.pdf): rules, statistics, pips, days, news, risk plan | Tested over 22 years, not yet traded live |
| **London** | #1 to #6, #5 runs the strategy | [London report](docs/London_Report.pdf): the same for London | Not proven, demo only |

- [The concept](docs/CONCEPT.md): the idea and rules behind each script
- [Test results](docs/TEST_RESULTS.md): 22 years for #7 and the London hunt, three years for the rest
- [Roadmap](docs/ROADMAP.md): where this goes next

## Status

- **The scripts run**, checked offline with a Pine engine on simulated candles, and #2 to #5 on real ones. TradingView's own compiler is the final check.
- **One tested strategy.** #7 follows the first clean move after the New York open. On 22 years of Nasdaq prices (1,545 trades), the 5R style made +519R after costs, with 35% wins and 20 of 22 years up. With slower entries and double costs it still made +401R. An independent rebuild got the same result. See the [NY AM report](docs/NY_AM_Report.pdf) and [test results](docs/TEST_RESULTS.md).
- **No trade on CPI, PPI and retail sales mornings.** Since October 2019, #7 made nothing on those 59 trades and +259R on the other 446 (5R style). The rule was chosen after seeing the numbers, so it is a caution. #7 does not know these dates.
- **The London hunt in #5 is not proven.** It lost money from 2005 to 2018 and made money from 2019 to 2026. With real-life costs, the 73% win rate of its high win rate style drops to 55%. See the [London report](docs/London_Report.pdf).

## How to use

1. Open a script and copy all of it.
2. In TradingView, open the Pine Editor, paste, save, and add it to a NAS100 5m chart.
3. After an update, remove the old copy and add the new one, because the order of settings can change. Recreate its alerts too.

For the New York open strategy, #7 is enough on its own. For everything else, keep #2 and #4 visible. Open the others when needed. Turn off "Show info box" in #1 and #2, because both sit in the top left.

Before using lot sizes from #5 or #7, set "Value of 1 point for 1 lot" from your broker's contract details.

## License

Source code: [Mozilla Public License 2.0](LICENSE). See [COPYRIGHT](COPYRIGHT). Not financial advice.
