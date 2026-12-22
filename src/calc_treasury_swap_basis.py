"""
Calculate Treasury-Swap arbitrage spreads.

    Arb_Swap_n = (n-year OIS swap rate - n-year Treasury yield) * 100

in basis points, signed. This is the OIS swap spread that Siriwardane, Sunderam and
Wallen, "Segmented Arbitrage", use as the Treasury-swap arbitrage spread (Section 3.1.1,
p. 16 of HBS working paper 24-030). A negative spread means that the Treasury yields
more than the swap (the Treasury is cheap to swaps); that is the arbitrage. A positive
spread is not a guaranteed arbitrage.

Data Sources:
    - FRED constant maturity Treasury yields, H.15 (DGS{n}), as in the paper's code
    - Bloomberg USD OIS swap rates (USSO{n} CMPN Curncy)

As in the paper, the two rates are subtracted as quoted: the OIS rate is annual ACT/360,
the Treasury yield is semi-annual. See the README for the size of this.
"""

import sys
from pathlib import Path

sys.path.insert(0, "./src")

import pandas as pd

import chartbook
import pull_bbg_treasury_swap
import pull_fred_treasury
from pull_bbg_treasury_swap import SWAP_TICKERS
from pull_fred_treasury import TREASURY_SERIES

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"

TENORS = list(TREASURY_SERIES)

# Output column names (in basis points)
OUTPUT_COLUMNS = {tenor: f"Arb_Swap_{tenor}" for tenor in TENORS}


def select_tickers(df, tickers, suffix):
    """
    Return one column per tenor, named "{tenor}Y_{suffix}", with a DatetimeIndex.

    The Bloomberg columns may be two-level, ("USSO1 CMPN Curncy", "PX_LAST"), or flat,
    "USSO1 CMPN Curncy_PX_LAST" or "USSO1 CMPN Curncy". Dates are in the index or in a column "index".

    Raises
    ------
    ValueError
        If a tenor is missing or has no data.
    """
    if "index" in df.columns:
        df = df.set_index("index")
    names = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    df = df.set_axis([name.removesuffix("_PX_LAST") for name in names], axis=1)

    missing = [t for t in tickers.values() if t not in df.columns or df[t].isna().all()]
    if missing:
        raise ValueError(f"No {suffix} data for {missing}. Columns: {list(df.columns)}")

    df = df[list(tickers.values())]
    df.columns = [f"{tenor}Y_{suffix}" for tenor in tickers]
    df.index = pd.to_datetime(df.index)
    return df


def prepare_data(treasury_df, swap_df):
    """
    Put Treasury yields and swap rates side by side, on the dates that both have.

    Parameters
    ----------
    treasury_df : pd.DataFrame
        Treasury yields from FRED, in percent
    swap_df : pd.DataFrame
        OIS swap rates from Bloomberg, in percent

    Returns
    -------
    pd.DataFrame
        Columns "{tenor}Y_Treasury" and "{tenor}Y_Swap", indexed by date
    """
    return select_tickers(treasury_df, TREASURY_SERIES, "Treasury").merge(
        select_tickers(swap_df, SWAP_TICKERS, "Swap"),
        left_index=True,
        right_index=True,
        how="inner",
    )


def compute_treasury_swap_basis(df_merged):
    """
    Compute (swap rate - Treasury yield) * 100 for each tenor.

    A spread is missing when either leg is missing: nothing is filled forward.

    Parameters
    ----------
    df_merged : pd.DataFrame
        Output of prepare_data

    Returns
    -------
    pd.DataFrame
        Signed spreads in basis points, one column per tenor
    """
    basis_df = pd.DataFrame(
        {
            OUTPUT_COLUMNS[tenor]: (
                df_merged[f"{tenor}Y_Swap"] - df_merged[f"{tenor}Y_Treasury"]
            )
            * 100
            for tenor in TENORS
        }
    )
    empty = [col for col in basis_df.columns if basis_df[col].isna().all()]
    if empty:
        raise ValueError(f"No date has both a swap rate and a Treasury yield for {empty}")
    return basis_df.dropna(how="all")


def calculate_treasury_swap_basis(data_dir=DATA_DIR):
    """Load the FRED and Bloomberg files and return the spreads in basis points."""
    treasury_df = pull_fred_treasury.load_treasury_yields(data_dir=data_dir)
    swap_df = pull_bbg_treasury_swap.load_swap_rates(data_dir=data_dir)
    return compute_treasury_swap_basis(prepare_data(treasury_df, swap_df))


def load_treasury_swap_basis(data_dir=DATA_DIR):
    """Load calculated Treasury-Swap spreads from parquet file."""
    return pd.read_parquet(Path(data_dir) / "treasury_swap_basis.parquet")


def main(data_dir=DATA_DIR):
    print(">> Calculating Treasury-Swap basis...")
    basis_df = calculate_treasury_swap_basis(data_dir=data_dir)
    basis_df.to_parquet(Path(data_dir) / "treasury_swap_basis.parquet")
    print(f">> Saved treasury_swap_basis.parquet ({len(basis_df):,} dates)")


if __name__ == "__main__":
    main()
