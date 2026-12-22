"""Tests of the pipeline on synthetic data. They need no Bloomberg data and write only to tmp_path."""

import sys
import types

import numpy as np
import pandas as pd
import pytest

import calc_treasury_swap_basis as calc
import compare_table1
import create_ftsfr_datasets
import plot_figure
import pull_bbg_treasury_swap as pull

TENORS = [1, 2, 3, 5, 10, 20, 30]
DATES = pd.to_datetime(["2015-01-05", "2015-01-06", "2015-01-07"])


def make_legs(columns="two-level"):
    """Treasury yields of 4% and swap rates of (4 - tenor / 100)%, so the n-year spread is -n bp."""
    treasury = pd.DataFrame(4.0, index=DATES, columns=[f"GT{n} Govt" for n in TENORS])
    swap = pd.DataFrame(
        {f"USSO{n} CMPN Curncy": 4.0 - n / 100 for n in TENORS}, index=DATES
    )
    frames = []
    for df in (treasury, swap):
        if columns == "two-level":  # the files on disk
            df.index = df.index.date
            df.columns = pd.MultiIndex.from_product([df.columns, ["PX_LAST"]])
        else:  # what pull_bbg_treasury_swap.py writes
            df.columns = [f"{col}_PX_LAST" for col in df.columns]
            df = df.rename_axis("index").reset_index()
        frames.append(df)
    return frames


def compute(treasury, swap):
    return calc.compute_treasury_swap_basis(calc.prepare_data(treasury, swap))


@pytest.mark.parametrize("columns", ["two-level", "flat"])
def test_sign_units_and_tenors(columns):
    basis = compute(*make_legs(columns))
    assert list(basis.columns) == [f"Arb_Swap_{n}" for n in TENORS]
    assert basis.index.equals(DATES)
    # Treasury yields more than the swap: negative, in basis points, tenor by tenor
    for n in TENORS:
        np.testing.assert_allclose(basis[f"Arb_Swap_{n}"], -n)


@pytest.mark.parametrize("leg", [0, 1])
def test_missing_tenor_raises(leg):
    legs = make_legs()
    legs[leg] = legs[leg].drop(columns=legs[leg].columns[2])
    with pytest.raises(ValueError, match="GT3 Govt|USSO3 CMPN Curncy"):
        compute(*legs)


def test_libor_swaps_are_not_accepted():
    treasury, swap = make_legs("flat")
    swap.columns = [c.replace("USSO", "USSW").replace(" CMPN", "") for c in swap.columns]
    with pytest.raises(ValueError):
        compute(treasury, swap)


def test_no_common_dates_raises():
    treasury, swap = make_legs()
    swap.index = swap.index + pd.Timedelta(days=30)
    with pytest.raises(ValueError):
        compute(treasury, swap)


def test_gaps_are_not_filled():
    treasury, swap = make_legs()
    treasury.iloc[1, 0] = np.nan
    basis = compute(treasury, swap)
    assert basis["Arb_Swap_1"].isna().tolist() == [False, True, False]
    assert basis["Arb_Swap_2"].notna().all()


def test_pull_asks_for_ois_and_feeds_the_calculation(monkeypatch):
    asked = []

    def bdh(tickers, flds, start_date, end_date):
        asked.extend(tickers)
        columns = pd.MultiIndex.from_product([tickers, flds])
        return pd.DataFrame(4.0, index=DATES.date, columns=columns)

    monkeypatch.setitem(sys.modules, "xbbg", types.SimpleNamespace(blp=types.SimpleNamespace(bdh=bdh)))
    data = pull.pull_treasury_swap_data()
    assert asked == [f"GT{n} Govt" for n in TENORS] + [f"USSO{n} CMPN Curncy" for n in TENORS]
    assert (compute(data["treasury_yields"], data["swap_rates"]) == 0).all(axis=None)


def write_inputs(data_dir):
    treasury, swap = make_legs()
    treasury.to_parquet(data_dir / "treasury_yields.parquet")
    swap.to_parquet(data_dir / "swap_rates.parquet")


def test_rebuild_overwrites_an_old_dataset(tmp_path):
    path = tmp_path / "ftsfr_treasury_swap_basis.parquet"
    old = pd.DataFrame({"unique_id": ["Arb_Swap_1"], "ds": DATES[:1], "y": [999.0]})
    old.to_parquet(path, index=False)
    write_inputs(tmp_path)
    calc.main(data_dir=tmp_path)
    create_ftsfr_datasets.main(data_dir=tmp_path)

    new = pd.read_parquet(path)
    assert list(new.columns) == ["unique_id", "ds", "y"]
    assert len(new) == len(DATES) * len(TENORS)
    assert not new.duplicated(["unique_id", "ds"]).any()
    np.testing.assert_allclose(new.loc[new["unique_id"] == "Arb_Swap_30", "y"], -30)


def test_table1_uses_absolute_values_in_the_papers_sample():
    dates = pd.to_datetime(["2009-12-31", "2010-01-04", "2020-02-28", "2020-03-02"])
    basis = pd.DataFrame(
        {f"Arb_Swap_{n}": [500.0, -10.0, -20.0, 500.0] for n in TENORS}, index=dates
    )
    row = compare_table1.compare(basis).loc["Arb_Swap_10"]
    assert (row["mean"], row["max"], row["n"]) == (15, 20, 2)
    assert row["share_negative"] == 1
    assert row["mean_paper"] == 26


def test_replicated_chart_covers_the_papers_sample(tmp_path):
    dates = pd.to_datetime(["2009-12-31", "2010-01-04", "2020-02-28", "2020-03-02"])
    basis = pd.DataFrame({f"Arb_Swap_{n}": -float(n) for n in TENORS}, index=dates)
    fig = plot_figure.plot_figure(
        basis,
        tmp_path / "figure.html",
        start_date=compare_table1.SAMPLE_START,
        end_date=compare_table1.SAMPLE_END,
    )
    assert [trace.name for trace in fig.data] == [f"{n}Y" for n in TENORS]
    assert list(pd.to_datetime(fig.data[0].x)) == list(dates[1:3])
