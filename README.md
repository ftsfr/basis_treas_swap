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
- Arb_Swap_20: 20-Year spread (from 2011-09-27)
- Arb_Swap_30: 30-Year spread

## Data Sources

- **FRED**: constant maturity Treasury yields from the Federal Reserve's H.15 release, `DGS{n}`. The
  paper's code uses the same series.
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

| Tenor | Paper | Ours | Days, paper | Days, ours | Share negative, paper | Share negative, ours |
|---|---|---|---|---|---|---|
| 1Y | 6 / 5 / 5 / 32 | 5.9 / 4.5 / 5.3 / 32.5 | 2,541 | 2,541 | 65% | 65% |
| 2Y | 10 / 9 / 6 / 34 | 9.9 / 8.9 / 6.0 / 34.4 | 2,541 | 2,541 | 81% | 81% |
| 3Y | 12 / 10 / 8 / 36 | 11.5 / 10.5 / 7.8 / 36.3 | 2,541 | 2,541 | 89% | 89% |
| 5Y | 17 / 15 / 10 / 44 | 17.3 / 14.8 / 9.9 / 44.1 | 2,541 | 2,541 | 97% | 97% |
| 10Y | 26 / 25 / 12 / 59 | 26.5 / 24.7 / 11.7 / 58.8 | 2,541 | 2,541 | 100% | 100% |
| 20Y | 35 / 35 / 15 / 70 | 34.7 / 34.8 / 15.2 / 70.5 | 2,105 | 2,105 | 100% | 100% |
| 30Y | 54 / 51 / 19 / 100 | 53.8 / 51.4 / 19.0 / 100.0 | 2,105 | 2,105 | 100% | 100% |

Every number agrees with the paper's to within rounding, including the number of days. The paper's shares
of negative spreads, that is, of arbitrages, are in its Internet Appendix (A.1.5).

## Limits of the Data

- **Compounding and day count.** The OIS rate is annual, ACT/360. The Treasury yield is semi-annual.
  They are subtracted as quoted, as in the paper. Converting the OIS rate to a semi-annual bond
  basis would add at most 1.9 bp to a spread. From 2010 to February 2020 the mean absolute spread
  would fall by 0.3 bp (1-year) to 1.8 bp (30-year).
- **Constant maturity yields.** The H.15 yields are read off a curve fitted to many Treasuries. They are
  not the yield of one bond that can be bought. The generic on-the-run yields from Bloomberg
  (`GT{n} Govt`), which this repository used before, differ from them by about 1 bp on average from 2010
  to February 2020, and by more than 10 bp on some days outside those years.
- **US holidays.** There are no spreads on days when FRED has no Treasury yields, although Bloomberg
  quotes swaps on them.
- **Doubtful OIS quotes.** Nothing is filtered. Some quotes look wrong or late, nearly all after the
  paper's sample. The clearest are isolated OIS quotes: the 20-year on 2022-10-07 (3.82%, between 3.38% and
  3.37%) and the 3-year on 2022-03-04 and 2023-04-13. On these other days since 2009, some spread
  jumps by 15 bp or more and comes back the next day: 2020-03-09, 2020-03-16, 2021-04-05, 2022-03-18,
  2022-04-18, 2022-06-15, 2022-08-05, 2022-09-13, 2022-10-13, 2022-11-10, 2023-02-03, 2023-03-13,
  2023-03-14, 2023-03-16, 2023-11-14, 2023-12-13, 2024-04-10, 2024-05-24, 2024-06-07, 2024-07-15,
  2024-08-02 and 2024-10-04. On several of them, such as 2022-11-10 and 2024-04-10, the OIS quote had not
  yet followed the Treasury yield.
- **First dates.** The series start when the OIS quotes do: the 1-year in December 2001, the 10-year in
  July 2008, the 20- and 30-year on 2011-09-27. A spread is missing when either leg is missing;
  nothing is filled forward.
- **Last date.** The spreads end with the last Bloomberg pull of the swap rates, not with the Treasury
  yields.
- **Before 2010** the data are outside the paper's sample.

## Corrections (December 2026)

**The Treasury leg now comes from FRED.** It was Bloomberg's on-the-run yields, which gave no 20-year spread
before May 2020, about 110 US holidays in the paper's sample, and means up to 1 bp lower. Every
spread in the dataset changes, by 1 to 2 bp on average.

The code and the text said Treasury yield minus LIBOR swap rate, while the data file held OIS swap
rate minus Treasury yield. The file had the right sign. But a rebuild after a
new pull would have reversed the sign and replaced OIS by LIBOR swaps under the same series names.

- The pull asked for LIBOR swaps (`USSW`); it now asks for the OIS tickers in the data.
- The calculation did not recognize the columns of the files on disk and returned an empty table. It
  now accepts them, and stops with an error if a tenor is missing.
- An existing dataset was kept instead of rebuilt. It is now always rebuilt.
- The calculation filled gaps forward without limit. It no longer does.
- "Treasury-rich" and "Treasury-cheap" were exchanged.
- The charts read files that no step of the pipeline wrote. Everything now reads
  `_data/treasury_swap_basis.parquet` and the two pulled files.

## Requirements

- Bloomberg Terminal running, for the swap rates. The Treasury yields need only an internet connection
- Python 3.12, which uv installs if it is missing

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). On the first run it installs Python and every
   package, at the versions in `uv.lock`
2. Run pipeline: `uv run doit`
3. Run tests: `uv run pytest src`. They need no data.

To pull from Bloomberg, open the Bloomberg Terminal on the same computer and run

```bash
BLOOMBERG_TERMINAL_OPEN=1 uv run --extra bloomberg doit
```

In PowerShell: `$env:BLOOMBERG_TERMINAL_OPEN=1; uv run --extra bloomberg doit`. This overwrites the Bloomberg files in
`_data`. It also installs `xbbg` 0.7.7 and Bloomberg's `blpapi`. Without the setting, `uv run doit` uses the files in
`_data` and does not contact Bloomberg.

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
