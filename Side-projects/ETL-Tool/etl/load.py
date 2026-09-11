"""Load step: persist the transformed DataFrame to a destination.

CSV is the default because it needs no extra setup and is easy to inspect;
SQLite is offered for when downstream code wants to query the data with SQL
without introducing a database server dependency.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def load_to_csv(df: pd.DataFrame, path: str | Path) -> Path:
    """Write `df` to `path`, creating parent directories as needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path)
    return path


def load_to_sqlite(df: pd.DataFrame, db_path: str | Path, table: str) -> Path:
    """Write `df` to a table in a SQLite database, replacing it if present."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table, conn, if_exists="replace", index=True, index_label="Date")
    return db_path


def load(df: pd.DataFrame, destination: str, **kwargs) -> Path:
    """Dispatch to the configured destination: "csv" or "sqlite"."""
    if destination == "csv":
        return load_to_csv(df, kwargs["path"])
    if destination == "sqlite":
        return load_to_sqlite(df, kwargs["db_path"], kwargs["table"])
    raise ValueError(f"Unknown load destination: {destination!r} (expected 'csv' or 'sqlite')")
