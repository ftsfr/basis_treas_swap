# Treasury-Swap Basis

Daily spread between the fixed rate on overnight indexed swaps (OIS) and the Treasury yield of the same tenor, for seven tenors, from December 2001 to August 2025.

**Replication.** It replicates the Treasury-swap columns of Table 1 in Siriwardane, Sunderam and Wallen (2025): every number matches to within rounding, for all seven tenors (see the [replication notes](docs_src/replication_notes.md#comparison-with-the-paper)).

## What you get

| File in `_data/` | Content |
|---|---|
| `ftsfr_treasury_swap_basis.parquet` | Daily spread in basis points: `Arb_Swap_1`, `_2`, `_3`, `_5`, `_10`, `_20`, `_30` (tenor in years) |

Columns: `unique_id` (the tenor), `ds` (date) and `y` (spread).

## Quickstart

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and a Bloomberg Terminal, open on the same computer.

```bash
git clone https://github.com/ftsfr/basis_treas_swap.git
cd basis_treas_swap
BLOOMBERG_TERMINAL_OPEN=1 uv run --extra bloomberg doit
```

In PowerShell, the last line is `$env:BLOOMBERG_TERMINAL_OPEN=1; uv run --extra bloomberg doit`.

The files are written to `_data/`, and a site with charts and documentation to `docs/index.html`.
Later, `uv run doit` rebuilds from the Bloomberg files in `_data/` without a terminal.

### Check that your data match ours

To match the data used on the current version of the FTSFR website, run:

```bash
uv run chartbook lock --check
```

It compares your files with the hashes in `chartbook.lock`. They match if every line has a ✓: `exact match`, or
`rows match through <date>` if your pull has newer rows. A ✗ names the dates that differ, for example because the source
has revised its data.

## Before you use the data

- **The spread is signed.** Negative means that the Treasury yields more than the swap: buying the Treasury and paying fixed on the swap is the arbitrage. The paper works with absolute values.
- **The series start at different dates.** The 1-year starts in December 2001, and the 20- and 30-year on 2011-09-27.
- **Nothing is filtered or filled.** Some OIS quotes look wrong or late, nearly all after February 2020. The notes list them.

## Method

```
spread = (n-year OIS swap rate - n-year Treasury yield) × 100
```

This is the Treasury-swap spread of Siriwardane, Sunderam and Wallen. The rates are subtracted as quoted, as in the paper.

## Data sources

- **FRED:** constant maturity Treasury yields, `DGS{n}`
- **Bloomberg:** USD OIS swap rates on the fed funds rate, `USSO{n} CMPN Curncy`

## References

- Siriwardane, E., A. Sunderam, and J. Wallen (2025). "Segmented Arbitrage." *Journal of Finance* 80(5), 2543-2590.
- Jermann, U. (2020). "Negative Swap Spreads and Limited Arbitrage." *Review of Financial Studies* 33(1).
- Du, W., B. Hébert, and W. Li (2023). "Intermediary Balance Sheets and the Treasury Yield Curve." *Journal of Financial Economics* 150(3).

## More

- [Replication notes](docs_src/replication_notes.md): the method in detail, comparisons with the papers, and limits of the data
- [Changelog](CHANGELOG.md): changes to the data
