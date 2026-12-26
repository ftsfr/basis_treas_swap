# Changelog

## December 2026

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
