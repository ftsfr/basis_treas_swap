"""
Create FTSFR standardized datasets for Treasury-Swap basis.

Outputs:
- ftsfr_treasury_swap_basis.parquet: Treasury-Swap arbitrage spreads (OIS swap rate
  minus Treasury yield) in basis points
"""

import sys
from pathlib import Path

sys.path.insert(0, "./src")

import pandas as pd

import chartbook
import calc_treasury_swap_basis

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"


def to_ftsfr_format(basis_df):
    """Convert one column per tenor to the FTSFR columns unique_id, ds, y, by tenor and date."""
    df_long = basis_df.melt(var_name="unique_id", value_name="y", ignore_index=False)
    df_long = df_long.dropna().rename_axis("ds").reset_index()
    df_long["ds"] = df_long["ds"].astype("datetime64[us]")
    return df_long[["unique_id", "ds", "y"]]


def main(data_dir=DATA_DIR):
    print(">> Creating ftsfr_treasury_swap_basis...")
    basis_df = calc_treasury_swap_basis.load_treasury_swap_basis(data_dir=data_dir)
    df_long = to_ftsfr_format(basis_df)

    output_path = Path(data_dir) / "ftsfr_treasury_swap_basis.parquet"
    df_long.to_parquet(output_path, index=False)
    print(f"   Saved: {output_path.name}")
    print(f"   Records: {len(df_long):,}")
    print(f"   Series: {df_long['unique_id'].nunique()}")


if __name__ == "__main__":
    main()
