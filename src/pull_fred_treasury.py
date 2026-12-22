"""
Pull Treasury yields from FRED: the constant maturity series of the Federal Reserve's
H.15 release (DGS1 to DGS30), in percent.

The code of Siriwardane, Sunderam and Wallen uses the same series. They are public and
need no account. They have no values on days when the US bond market is closed.
"""

import sys
from pathlib import Path

sys.path.insert(0, "./src")

import pandas as pd

import chartbook

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
FILENAME = "h15_treasury_yields.parquet"
START_DATE = "2000-01-01"

# FRED series by tenor in years
TREASURY_SERIES = {n: f"DGS{n}" for n in [1, 2, 3, 5, 10, 20, 30]}


def pull_treasury_yields(start_date=START_DATE):
    """Constant maturity Treasury yields in percent, one column per series, indexed by date."""
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={','.join(TREASURY_SERIES.values())}"
    yields = pd.read_csv(url, index_col=0, parse_dates=True, na_values=".")
    return yields.rename_axis("date").loc[start_date:].dropna(how="all")


def load_treasury_yields(data_dir=DATA_DIR):
    """Load Treasury yields from parquet file."""
    return pd.read_parquet(Path(data_dir) / FILENAME)


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    yields = pull_treasury_yields()
    yields.to_parquet(DATA_DIR / FILENAME)
    print(f">> Saved {FILENAME} ({len(yields):,} dates, to {yields.index.max().date()})")


if __name__ == "__main__":
    main()
