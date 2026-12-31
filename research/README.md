# Research code

The scripts behind [Part 3 of the test results](../docs/TEST_RESULTS.md). They expect the data and each other under `/tmp`, so change the paths first.

## Data (not stored here)
- **2005 to May 2020:** OANDA NAS100_USD one-minute candles, github.com/FutureSharks/financial-data. Times are UTC. The column order is time, close, high, low, open, volume.
- **2016 to November 2026:** HistData and Dukascopy one-minute candles, github.com/Darthh/Nasdaq-QQQ-Options-Data, folder `nasdaq100/nas100-m1`. Times are New York.
- **US news calendar from October 2019:** github.com/sharifndlovu123/trading-ict, `v1/ict_engine/news/us_calendar.csv`.

## Scripts
| File | What it does |
|---|---|
| `trend.py` | The New York open rule on 5-minute candles |
| `ny.py`, `delay.py`, `live.py` | Targets, late entries and costs on one-minute prices |
| `neigh.py` | About 60 changes to the settings |
| `news.py`, `prop.py` | News days, prop challenge simulation |
| `report.py`, `news2.py`, `pipday.py`, `chk3.py` | Every number in the NY AM report: days, times, pips, news, risk levels, half risk after a 10R drop |
| `ldn.py`, `ldn_stats.py`, `ldn2.py`, `ldn3.py` | The London hunt on one-minute prices: real-life costs, news, risk levels, London next to New York |
| `mk_docs.py`, `mk_london.py`, `mkpdf.py` | Build the two PDFs |
| `independent_audit.py` | The second program, written from the rules alone |
| `core.py`, `lib.py`, `eng.py` | The London hunt |
| `lab.py`, `london_candidates_*.py`, `exam.py` | London search on 2008 to 2020, and the one-time test on 2020 to 2026 |
| `frozen_test_plan.txt` | The plan written before the first run on the old data |

## Do not repeat
- London reversals, breakouts and drift on 5-minute candles: over 20,000 variants, nothing held up.
- 2005 to 2026 has now been used. Only new trades can test #7 further.
