# Treasury-Swap Basis

Treasury-swap arbitrage spreads by tenor: the fixed rate on overnight indexed swaps (OIS) minus the
Treasury yield of the same tenor.

## Overview

```
Arb_Swap_n = (n-year OIS swap rate - n-year Treasury yield) * 100
```

Results are daily and signed, in basis points. This is the Treasury-swap arbitrage spread of
Siriwardane, Sunderam and Wallen, "Segmented Arbitrage" (Section 3.1.1, p. 16 of HBS working paper
24-030, October 2023). The paper works with absolute values; the file here keeps the sign.

## Interpretation

- **Negative**: the Treasury yields more than the swap. The Treasury is cheap to swaps. This is the
  arbitrage: buy the Treasury and pay fixed on the swap.
- **Positive**: the Treasury yields less than the swap. The Treasury is rich to swaps. This is not a
  guaranteed arbitrage.

## Series

- Arb_Swap_1: 1-Year spread
- Arb_Swap_2: 2-Year spread
- Arb_Swap_3: 3-Year spread
- Arb_Swap_5: 5-Year spread
- Arb_Swap_10: 10-Year spread
- Arb_Swap_20: 20-Year spread (from 2020-05-21)
- Arb_Swap_30: 30-Year spread

## Data Sources

- **Bloomberg**: generic on-the-run Treasury yields, `GT{n} Govt`. These are not constant maturity
  yields.
- **Bloomberg**: USD OIS swap rates on the fed funds rate, `USSO{n} CMPN Curncy`

The swaps are OIS because the paper defines the spread on OIS. LIBOR swaps (`USSW{n}`) carry the bank
credit risk in LIBOR, and the panel-based USD LIBOR settings ended in June 2023.

## Outputs

- `_data/ftsfr_treasury_swap_basis.parquet`: Daily Treasury-Swap spreads for all tenors
- `_output/updated_swap_spread_arb_figure.html`: the spreads, full range
- `_output/replicated_swap_spread_arb_figure.html`: the spreads, January 2010 to February 2020
- `_output/table1_comparison.csv`: comparison with Table 1 of the paper

## Comparison with the Paper

Absolute spreads in basis points, 2010-01-01 to 2020-02-29, as mean / median / standard deviation /
maximum. `src/compare_table1.py` makes this table from the data; the numbers here are for data pulled
in August 2025.

| Tenor | Paper | Ours | Days, paper | Days, ours | Share negative, ours |
|---|---|---|---|---|---|
| 1Y | 6 / 5 / 5 / 32 | 5.8 / 4.0 / 5.2 / 34.0 | 2,541 | 2,651 | 55% |
| 2Y | 10 / 9 / 6 / 34 | 9.6 / 8.4 / 6.0 / 35.0 | 2,541 | 2,651 | 80% |
| 3Y | 12 / 10 / 8 / 36 | 11.2 / 9.9 / 7.8 / 36.1 | 2,541 | 2,651 | 85% |
| 5Y | 17 / 15 / 10 / 44 | 16.7 / 14.0 / 10.0 / 41.1 | 2,541 | 2,651 | 97% |
| 10Y | 26 / 25 / 12 / 59 | 25.6 / 23.3 / 12.0 / 57.1 | 2,541 | 2,643 | 100% |
| 20Y | 35 / 35 / 15 / 70 | none | 2,105 | 0 | none |
| 30Y | 54 / 51 / 19 / 100 | 53.7 / 51.3 / 19.0 / 99.8 | 2,105 | 2,199 | 100% |

- **Number of days.** The paper has 2,541 days and we have about 2,651. The other 110 are US bond
  market holidays (see below).
- **Sign.** The paper's Internet Appendix (A.1.5) gives the share of negative spreads, that is,
  arbitrages: 65, 81, 89, 97, 100, 100 and 100% from the 1-year to the 30-year. Ours are close, except
  the 1-year (55%).
- **Levels.** Our means are up to 1 bp lower because the Treasury leg is a different series. With
  constant maturity yields from FRED the table matches the paper's, including the 20-year; see
  "Matching the paper's Treasury leg".

## Limits of the Data

- **Compounding and day count.** The OIS rate is annual, ACT/360. The Treasury yield is semi-annual.
  They are subtracted as quoted, as in the paper. Converting the OIS rate to a semi-annual bond
  basis would add at most 1.9 bp to a spread. From 2010 to February 2020 the mean absolute spread
  would fall by 0.3 bp (1-year) to 1.8 bp (30-year).
- **US holidays.** Bloomberg quotes swaps on days when the US bond market is closed and usually
  repeats the last Treasury quote. We keep these days. There are 110 in the paper's sample, and they change the
  means in the table by less than 0.1 bp. From July 2008 to February 2024 the spread on such a day
  differs from the average of the two days around it by 1 to 2 bp on average, against less than 1 bp
  on other days, and by up to 29 bp.
- **Doubtful OIS quotes.** Nothing is filtered. Some quotes look wrong or late, nearly all after the
  paper's sample. The clearest are isolated OIS quotes: the 20-year on 2022-10-07 (3.82%, between 3.38% and
  3.37%) and the 3-year on 2022-03-04 and 2023-04-13. On these other days since 2009, some spread
  jumps by 15 bp or more and comes back the next day: 2012-04-06, 2020-03-16, 2022-03-18, 2022-04-18,
  2022-06-15, 2022-08-05, 2022-09-13, 2022-10-13, 2022-11-10, 2022-11-11, 2023-02-03, 2023-03-13,
  2023-03-16, 2023-10-09, 2023-11-14, 2023-12-13, 2024-04-10, 2024-05-24, 2024-06-07, 2024-07-15,
  2024-08-02 and 2024-10-04. Two of them, 2022-11-11 and 2023-10-09, are holidays. On several others,
  such as 2022-11-10 and 2024-04-10, the OIS quote had not yet followed the Treasury yield.
- **20-year.** `GT20 Govt` starts on 2020-05-21, with the new 20-year bond. The paper's 20-year spread
  starts in September 2011, with the OIS rate.
- **Gaps.** A spread is missing when either leg is missing; nothing is filled forward. The 1-year
  starts in June 2008 and the 3-year has no values from 2007-11-30 to 2008-11-10, because of missing
  Treasury quotes.
- **Before 2010** the data are outside the paper's sample.

## Matching the Paper's Treasury Leg

The paper's code takes Treasury yields from FRED: the constant maturity series (H.15). Using them gives
the paper's number of days, its 20-year spread from 2011, and no holidays. This is not the default,
because it changes the values of the published dataset. To do it:

1. From [FRED](https://fred.stlouisfed.org), download the daily series DGS1, DGS2, DGS3, DGS5, DGS10,
   DGS20 and DGS30 (percent, from 2000-01-01) as one CSV file, `_data/h15_treasury_yields.csv`, with
   the date in the first column and one column per series.
2. From the root of this repository, run:

   ```python
   import sys
   sys.path.insert(0, "./src")
   import pandas as pd
   import calc_treasury_swap_basis as calc
   import compare_table1
   import pull_bbg_treasury_swap as pull

   h15 = pd.read_csv("_data/h15_treasury_yields.csv", index_col=0, parse_dates=True, na_values=".")
   h15 = h15.dropna(subset=["DGS10"])  # drops the holidays
   h15.columns = [f"GT{name.removeprefix('DGS')} Govt" for name in h15.columns]
   legs = calc.prepare_data(h15, pull.load_swap_rates())
   basis = calc.compute_treasury_swap_basis(legs)
   print(compare_table1.compare(basis).to_string())
   ```

3. The table should show 2,541 days for the 1- to 10-year and 2,105 for the 20- and 30-year.
4. To make it the default, build `h15` in `calculate_treasury_swap_basis` in place of
   `load_treasury_yields`, and change the text that names the Treasury source.

## Corrections (December 2026)

The code and the text said Treasury yield minus LIBOR swap rate, while the data file held OIS swap
rate minus Treasury yield. The file was right and its values have not changed. But a rebuild after a
new pull would have reversed the sign and replaced OIS by LIBOR swaps under the same series names.

- The pull asked for LIBOR swaps (`USSW`) and `USGG` yields; it now asks for the tickers in the data.
- The calculation did not recognize the columns of the files on disk and returned an empty table. It
  now accepts them, and stops with an error if a tenor is missing.
- An existing dataset was kept instead of rebuilt. It is now always rebuilt.
- The calculation filled gaps forward without limit. It no longer does.
- "Treasury-rich" and "Treasury-cheap" were exchanged.
- The charts read files that no step of the pipeline wrote. Everything now reads
  `_data/treasury_swap_basis.parquet` and the two pulled files.

## Requirements

- Bloomberg Terminal running
- Python 3.10+
- xbbg package

## Setup

1. Ensure Bloomberg Terminal is running
2. Install dependencies: `pip install -r requirements.txt`
3. Run pipeline: `doit`. It asks whether the Bloomberg terminal is open. Answer `y` to pull new data
   (this overwrites the two pulled files), or press Enter to rebuild from the files in `_data`.
4. Run tests: `pytest src`. They need no data.

## Academic References

- **Siriwardane, Sunderam, and Wallen (2025)** - "Segmented Arbitrage", Journal of Finance 80(5),
  2543-2590
  - The definition of the spread used here. Page numbers refer to HBS working paper 24-030.

- **Jermann (2020)** - "Negative Swap Spreads and Limited Arbitrage", Review of Financial Studies 33(1)
  - Since October 2008, fixed rates on 30-year interest rate swaps have been mostly below Treasury yields
  - Costs of holding bonds limit the arbitrage and can explain negative swap spreads

- **Du, Hebert, and Li (2023)** - "Intermediary Balance Sheets and the Treasury Yield Curve", Journal
  of Financial Economics 150(3)
  - Dealers went from net short to net long in Treasuries, and swap spreads from positive to negative,
    around the financial crisis

The 30-year spread here starts in September 2011 and is negative on every day.
