# Replication notes: Treasury-swap basis

The method in detail, comparisons with the papers, and limits of the data. For how to get the data, see the [README](../README.md).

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
  (`GT{n} Govt`) differ from them by about 1 bp on average from 2010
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

## Papers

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
