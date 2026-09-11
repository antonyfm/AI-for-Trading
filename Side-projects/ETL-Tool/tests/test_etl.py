"""Unit tests for the ETL tool.

All tests use in-memory/temp-file data (no network calls), so they run
fast and deterministically in CI.
"""

import sqlite3

import pandas as pd
import pytest

from etl.extract import extract_from_csv
from etl.load import load_to_csv, load_to_sqlite
from etl.pipeline import run_pipeline
from etl.transform import add_daily_returns, add_moving_average, clean, transform


@pytest.fixture
def raw_df() -> pd.DataFrame:
    """A tiny synthetic OHLCV frame with a duplicate row and a gap to clean."""
    dates = pd.to_datetime(
        ["2023-01-01", "2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04"]
    )
    return pd.DataFrame(
        {
            "Open": [10.0, 10.0, 11.0, None, 13.0],
            "Close": [10.5, 10.5, 11.5, None, 13.5],
        },
        index=pd.Index(dates, name="Date"),
    )


def test_extract_from_csv_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_from_csv(tmp_path / "does_not_exist.csv")


def test_extract_from_csv_reads_and_sorts(tmp_path):
    csv_path = tmp_path / "prices.csv"
    # Written out of order on purpose to check that extract sorts by date.
    csv_path.write_text("Date,Close\n2023-01-02,11.0\n2023-01-01,10.0\n")

    df = extract_from_csv(csv_path)

    assert list(df.index) == list(pd.to_datetime(["2023-01-01", "2023-01-02"]))
    assert df["Close"].tolist() == [10.0, 11.0]


def test_clean_drops_duplicates_and_fills_gaps(raw_df):
    cleaned = clean(raw_df)

    # Duplicate 2023-01-01 row collapsed to one.
    assert cleaned.index.is_unique
    # The NaN Close on 2023-01-03 should be forward-filled from 2023-01-02.
    jan_3 = cleaned.loc["2023-01-03", "Close"]
    assert jan_3 == 11.5


def test_add_daily_returns():
    df = pd.DataFrame({"Close": [100.0, 110.0, 99.0]})
    result = add_daily_returns(df)

    assert result["daily_return"].iloc[0] != result["daily_return"].iloc[0]  # first is NaN
    assert result["daily_return"].iloc[1] == pytest.approx(0.10)
    assert result["daily_return"].iloc[2] == pytest.approx(-0.10)


def test_add_moving_average_window():
    df = pd.DataFrame({"Close": [1.0, 2.0, 3.0, 4.0]})
    result = add_moving_average(df, window=2)

    assert "sma_2" in result.columns
    assert result["sma_2"].iloc[1] == pytest.approx(1.5)
    assert result["sma_2"].iloc[3] == pytest.approx(3.5)


def test_transform_end_to_end(raw_df):
    result = transform(raw_df, sma_window=2)

    assert {"daily_return", "sma_2"}.issubset(result.columns)
    assert len(result) == 4  # duplicate row collapsed


def test_load_to_csv_creates_parent_dirs(tmp_path):
    df = pd.DataFrame({"Close": [1.0]}, index=pd.Index([pd.Timestamp("2023-01-01")], name="Date"))
    out_path = tmp_path / "nested" / "out.csv"

    result_path = load_to_csv(df, out_path)

    assert result_path.exists()
    reloaded = pd.read_csv(result_path)
    assert reloaded["Close"].tolist() == [1.0]


def test_load_to_sqlite_writes_table(tmp_path):
    df = pd.DataFrame({"Close": [1.0, 2.0]}, index=pd.Index(
        pd.to_datetime(["2023-01-01", "2023-01-02"]), name="Date"
    ))
    db_path = tmp_path / "out.db"

    load_to_sqlite(df, db_path, table="prices")

    with sqlite3.connect(db_path) as conn:
        rows = conn.execute("SELECT COUNT(*) FROM prices").fetchone()[0]
    assert rows == 2


def test_run_pipeline_csv_to_csv(tmp_path):
    input_path = tmp_path / "in.csv"
    input_path.write_text(
        "Date,Close\n2023-01-01,10.0\n2023-01-02,11.0\n2023-01-03,12.0\n"
    )
    output_path = tmp_path / "out.csv"

    config = {
        "extract": {"source": "csv", "path": str(input_path)},
        "transform": {"sma_window": 2},
        "load": {"destination": "csv", "path": str(output_path)},
    }

    run_pipeline(config)

    result = pd.read_csv(output_path)
    assert "daily_return" in result.columns
    assert "sma_2" in result.columns
    assert len(result) == 3
