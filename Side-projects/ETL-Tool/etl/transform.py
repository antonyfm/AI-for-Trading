"""Transform step: clean raw price data and derive analysis-ready columns.

Each function does one clear thing so the pipeline stays easy to test and
to extend (e.g. adding a new indicator only means adding one more function
and one more line in `transform`).
"""

from __future__ import annotations

import pandas as pd


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicate rows/dates and forward-fill small gaps.

    Forward-fill (rather than dropping rows) keeps the date index
    contiguous, which downstream return/rolling calculations rely on.
    Any rows still missing "Close" after that (e.g. a gap at the very
    start) are dropped since there is nothing sensible to fill them with.
    """
    df = df[~df.index.duplicated(keep="first")].copy()
    df = df.ffill()
    df = df.dropna(subset=["Close"])
    return df


def add_daily_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Add a "daily_return" column: simple percent change of Close."""
    df = df.copy()
    df["daily_return"] = df["Close"].pct_change()
    return df


def add_moving_average(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """Add an `f"sma_{window}"` column: simple moving average of Close.

    A 20-day window is a common default for a short-term trend signal;
    callers can pass a different window per use case.
    """
    df = df.copy()
    df[f"sma_{window}"] = df["Close"].rolling(window=window).mean()
    return df


def transform(df: pd.DataFrame, sma_window: int = 20) -> pd.DataFrame:
    """Run the full transform chain: clean -> returns -> moving average."""
    df = clean(df)
    df = add_daily_returns(df)
    df = add_moving_average(df, window=sma_window)
    return df
