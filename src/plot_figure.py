"""
Plot Treasury-Swap Figures.

Utilities to create and save the replicated, updated, and supplementary plots using Plotly.
"""

import sys
from pathlib import Path
from datetime import date
from typing import Optional

sys.path.insert(0, "./src")

import numpy as np
import pandas as pd
import plotly.graph_objects as go

import chartbook
import calc_treasury_swap_basis
import pull_bbg_treasury_swap
import pull_fred_treasury
from compare_table1 import SAMPLE_END, SAMPLE_START

# Defaults for plotting windows
DEFAULT_START_DATE = pd.Timestamp("1998-01-01")
DEFAULT_END_DATE = None  # None means use full available range

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
OUTPUT_DIR = BASE_DIR / "_output"


def plot_figure(
    arb_df: pd.DataFrame,
    save_path: str | Path,
    start_date: Optional[date | pd.Timestamp] = DEFAULT_START_DATE,
    end_date: Optional[date | pd.Timestamp] = DEFAULT_END_DATE,
) -> go.Figure:
    """
    Create and save the primary Treasury-Swap arbitrage plot using Plotly.

    Parameters
    - arb_df: DataFrame with arbitrage spreads by tenor
    - save_path: File path for the saved plot (HTML)
    - start_date: Start date for the plot window
    - end_date: End date for the plot window

    Returns
    - Plotly Figure object
    """
    start_dt = pd.to_datetime(start_date) if start_date is not None else None
    end_dt = pd.to_datetime(end_date) if end_date is not None else None

    fig = go.Figure()

    for year in [1, 2, 3, 5, 10, 20, 30]:
        col_name = f"Arb_Swap_{year}"
        if col_name not in arb_df.columns:
            continue
        series = arb_df[col_name]
        if start_dt is not None and end_dt is not None:
            series = series.loc[start_dt:end_dt].dropna()
        elif start_dt is not None:
            series = series.loc[start_dt:].dropna()
        else:
            series = series.dropna()

        fig.add_trace(
            go.Scatter(
                x=series.index,
                y=series.values,
                mode="lines",
                name=f"{year}Y",
            )
        )

    fig.update_layout(
        title="Treasury-Swap Arbitrage Spreads (OIS swap rate minus Treasury yield)",
        xaxis_title="Date",
        yaxis_title="Arbitrage Spread (bps)",
    )

    fig.write_html(save_path)
    return fig


def plot_supplementary(
    legs_df: pd.DataFrame,
    save_path: str | Path,
    start_date: Optional[date | pd.Timestamp] = DEFAULT_START_DATE,
    end_date: Optional[date | pd.Timestamp] = DEFAULT_END_DATE,
) -> None:
    """
    Create and save supplementary plots of log Treasury and Swap rates using Plotly.

    Parameters
    - legs_df: Output of calc_treasury_swap_basis.prepare_data
    - save_path: Base file path; one file per tenor will be saved
    - start_date: Start date for the plot window
    - end_date: End date for the plot window
    """
    start_dt = pd.to_datetime(start_date) if start_date is not None else None
    end_dt = pd.to_datetime(end_date) if end_date is not None else None

    base_path = Path(save_path)

    for year in [1, 2, 3, 5, 10, 20, 30]:
        trea = legs_df[f"{year}Y_Treasury"]
        swap = legs_df[f"{year}Y_Swap"]

        if start_dt is not None and end_dt is not None:
            trea = trea.loc[start_dt:end_dt]
            swap = swap.loc[start_dt:end_dt]
        elif start_dt is not None:
            trea = trea.loc[start_dt:]
            swap = swap.loc[start_dt:]

        # Drop non-positive values before taking logs
        trea_plot = trea.dropna()
        trea_plot = trea_plot[trea_plot > 0]
        swap_plot = swap.dropna()
        swap_plot = swap_plot[swap_plot > 0]

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=trea_plot.index,
                y=np.log(100 * trea_plot),
                mode="lines",
                name=f"{year}Y Treasury",
            )
        )

        fig.add_trace(
            go.Scatter(
                x=swap_plot.index,
                y=np.log(100 * swap_plot),
                mode="lines",
                name=f"{year}Y OIS swap",
            )
        )

        fig.update_layout(
            title="Treasury Yields and OIS Swap Rates",
            xaxis_title="Date",
            yaxis_title="Log Rates",
        )

        year_path = base_path.with_name(f"{base_path.stem}{year}{base_path.suffix}")
        fig.write_html(year_path)


def plot_main(data_dir: Path = DATA_DIR, output_dir: Path = OUTPUT_DIR) -> None:
    """
    Create and save the replicated, updated, and supplementary plots.

    - Replicated plot covers the sample of Siriwardane, Sunderam and Wallen,
      January 2010 to February 2020.
    - Updated plot uses the full available range.
    - Supplementary plots show the two legs from 2010.
    """
    arb_df = calc_treasury_swap_basis.load_treasury_swap_basis(data_dir=data_dir)
    legs_df = calc_treasury_swap_basis.prepare_data(
        pull_fred_treasury.load_treasury_yields(data_dir=data_dir),
        pull_bbg_treasury_swap.load_swap_rates(data_dir=data_dir),
    )

    output_dir = Path(output_dir)
    plot_figure(
        arb_df,
        output_dir / "replicated_swap_spread_arb_figure.html",
        start_date=SAMPLE_START,
        end_date=SAMPLE_END,
    )
    plot_figure(arb_df, output_dir / "updated_swap_spread_arb_figure.html")
    plot_supplementary(
        legs_df, output_dir / "replication_figure.html", start_date=SAMPLE_START
    )


if __name__ == "__main__":
    plot_main()
