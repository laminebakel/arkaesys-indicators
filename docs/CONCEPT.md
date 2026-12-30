# The concept

Time comes first, then location, then the trigger:

**Clock (1) → Map (2) → Model (3) → Trigger (4) → Plan (5)**, with **Range (6)** checking that the target still fits.

## Shared rules

All times are New York time. The trading day starts at 18:00.

| Session | Time | Quarters |
|---|---|---|
| Asia | 18:00-00:00 | 4 x 90 min |
| London | 00:00-06:00 | 4 x 90 min |
| NY AM | 06:00-12:00 | 4 x 90 min |
| NY PM | 12:00-18:00 | 4 x 90 min |

- **London window:** 01:30-04:30 (London Q2 and Q3). **NY AM window:** 07:30-10:30.
- **Day type:** Asia's range against the average of up to 10 earlier Asia ranges. Below 80% is AMDX, above 120% is XAMD, in between is unclear.
- **Sweep and break (#2):** a wick through a level that closes back inside on the next candle is a SWEEP. A close beyond it is a BREAK.
- **CISD:** a candle closes beyond the open of the candle run that made the extreme.
- **SMT:** Nasdaq is compared with US500, US30 and USDX. USDX is flipped first, because the dollar usually moves against indices.
- **Entry:** near edge of the FVG left by the reversal, or of an opposite FVG it closed through.
- **Stop:** beyond the sweep wick, not the CISD candle.

## The six scripts

### 1. Quarterly Clock & Cycle Grid
Sessions, 90-minute quarters, London prime (02:00-04:00), macros and your own news events. Labels the day AMDX or XAMD when Asia ends.

### 2. Liquidity Map & PD Arrays
Dealing range with premium and discount, PDH/PDL, session and weekly levels, midnight open, equal highs and lows, opening gaps, order blocks, FVGs, IFVGs and breakers. The "Strict filter" switch shows only zones that pass every rule, or all of them.

### 3. MMXM Model Mapper
Follows one market maker model at a time: consolidation, leg out, smart money reversal, entry, result. The panel shows the stage, what must happen next and what cancels the model. Default: London, Tuesday to Thursday, at least 4R of room, profit taken at 5R.

### 4. M5 CISD & Confluence
Shows a CISD after a sweep, marks one entry zone, and lists what backs it: sweep, SMT, EMA 9/15 and time window. Also shows the price that would trigger the next CISD.

### 5. Enigma 5R Playbook
Six neutral fact layers and one plan, using the same CISD, entry and stop rules as #4. Position size is always rounded down.

**Status: study tool.** The hunt below lost money from 2005 to 2018 and made money from 2019 to 2026, so it is not proven.

**5R hunt (default):** London 01:30-04:30, Tuesday to Thursday, at most 2 trades a day. Price takes the Asia or previous-day high/low, then a candle closes back through the open of the run that made the extreme, with a move from the wick above 10% of the average daily range. Entry at that close, stop beyond the wick, target 5R. Three styles with the same entry and stop: high win rate (80% off at 0.4R, the rest runs to 5R), balanced (70% off at 0.6R) or all or nothing. The older FVG setup is still there under "Hunt setup". With the hunt off, the older management applies: 25% off at 2.5R with the stop moved to entry, then 5R.

### 6. ADR Fuel Gauge
How much of the 5-day average range is used, how many points are left each way, and whether a 5R target still fits. Short holiday sessions are left out of the average.

### 7. NY Open Expansion
Follows the displacement after the New York open instead of fading a sweep.

- **Band:** how far price normally is from the 09:30 open at this minute of the day, averaged over the last 14 full sessions. It starts from the higher (or lower) of today's open and the last 16:00 close.
- **Signal:** a finished 5-minute candle closes outside the band and beyond the last 8 candles, the efficiency ratio over 20 candles is above 0.40, and EMA 16 points the same way. The efficiency ratio does most of the work.
- **Window:** entries from 09:40 to 10:30 New York, Monday to Friday, at most two a day. US holidays and short days are skipped.
- **Trade:** market entry, stop 2 x ATR 14 from the fill, out at 15:55 New York. Take profit at 5R (default), at 2R (for a best-day rule), or 80% off at 0.4R with the rest to 5R (many wins, thin edge).

The idea comes from published work on intraday momentum (Zarattini, Aziz and Barbon) and a public strategy replicated in Darthh/NasdaqBacktests. The script and the tests here are our own code.
