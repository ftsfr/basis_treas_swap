"""
Compare the spreads with Table 1 of Siriwardane, Sunderam and Wallen.

Their Table 1 (p. 61 of HBS working paper 24-030, October 2023) summarizes the absolute
value of each daily spread, in basis points, from January 1, 2010 to February 29, 2020.

Output: _output/table1_comparison.csv, with our numbers beside the paper's.
"""

import sys

sys.path.insert(0, "./src")

import pandas as pd

import chartbook
import calc_treasury_swap_basis

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
OUTPUT_DIR = BASE_DIR / "_output"

SAMPLE_START = "2010-01-01"
SAMPLE_END = "2020-02-29"

STATISTICS = ["mean", "p50", "std", "min", "max", "n"]
PAPER_TABLE1 = pd.DataFrame(
    {
        "Arb_Swap_1": [6, 5, 5, 0, 32, 2541],
        "Arb_Swap_2": [10, 9, 6, 0, 34, 2541],
        "Arb_Swap_3": [12, 10, 8, 0, 36, 2541],
        "Arb_Swap_5": [17, 15, 10, 0, 44, 2541],
        "Arb_Swap_10": [26, 25, 12, 0, 59, 2541],
        "Arb_Swap_20": [35, 35, 15, 8, 70, 2105],
        "Arb_Swap_30": [54, 51, 19, 23, 100, 2105],
    },
    index=STATISTICS,
).T


def summarize(basis_df):
    """Table 1 statistics of the absolute spreads, and the share of negative spreads."""
    sample = basis_df.loc[SAMPLE_START:SAMPLE_END]
    spreads = sample.abs()
    n = spreads.count()
    return pd.DataFrame(
        {
            "mean": spreads.mean(),
            "p50": spreads.median(),
            "std": spreads.std(),
            "min": spreads.min(),
            "max": spreads.max(),
            "n": n,
            "share_negative": (sample < 0).sum() / n,
        }
    )


def compare(basis_df):
    """Our statistics joined to the paper's (suffix _paper), one row per tenor."""
    return (
        summarize(basis_df)
        .join(PAPER_TABLE1, rsuffix="_paper")
        .rename_axis("unique_id")
        .round(3)
    )


def main(data_dir=DATA_DIR, output_dir=OUTPUT_DIR):
    basis_df = calc_treasury_swap_basis.load_treasury_swap_basis(data_dir=data_dir)
    table = compare(basis_df)
    table.to_csv(output_dir / "table1_comparison.csv")
    print(table.to_string())


if __name__ == "__main__":
    main()
