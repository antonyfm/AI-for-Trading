"""Extract step: pull raw OHLCV price data from a source into a DataFrame.

Two sources are supported:
  - "csv":    read a local CSV file (works fully offline, good for tests/CI)
  - "yahoo":  download live data via yfinance (requires network access)

Keeping both means the pipeline is testable without network access, while
still being usable to fetch fresh market data when that's available.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def extract_from_csv(path: str | Path) -> pd.DataFrame:
    """Load OHLCV data from a CSV file.

    Expects a "Date" column (parsed as the index) plus at least a "Close"
    column; "Open"/"High"/"Low"/"Volume" are optional but passed through
    if present.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"CSV source not found: {path}")

    df = pd.read_csv(path, parse_dates=["Date"], index_col="Date")
    df.sort_index(inplace=True)  # ensure chronological order regardless of file order
    return df


def extract_from_yahoo(ticker: str, start: str, end: str) -> pd.DataFrame:
    """Download OHLCV data for `ticker` between `start` and `end` (YYYY-MM-DD).

    Imported lazily so `yfinance` is only a hard dependency when this
    source is actually used (the "csv" path works without it installed).
    """
    try:
        import yfinance as yf
    except ImportError as exc:
        raise ImportError(
            "yfinance is required for the 'yahoo' source. Install it with "
            "`pip install yfinance`."
        ) from exc

    df = yf.download(ticker, start=start, end=end, progress=False)
    if df.empty:
        raise ValueError(f"No data returned for ticker '{ticker}' in range {start}..{end}")
    df.index.name = "Date"
    return df


def extract(source: str, **kwargs) -> pd.DataFrame:
    """Dispatch to the configured source. `source` is "csv" or "yahoo"."""
    if source == "csv":
        return extract_from_csv(kwargs["path"])
    if source == "yahoo":
        return extract_from_yahoo(kwargs["ticker"], kwargs["start"], kwargs["end"])
    raise ValueError(f"Unknown extract source: {source!r} (expected 'csv' or 'yahoo')")
