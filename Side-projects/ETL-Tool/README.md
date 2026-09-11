# ETL Tool

A small, dependency-light ETL (Extract, Transform, Load) pipeline for
stock price data, built for this trading repo.

## What it does

1. **Extract** — reads OHLCV price data either from a local CSV file
   (works fully offline, good for tests/demos) or downloads it live via
   [`yfinance`](https://pypi.org/project/yfinance/).
2. **Transform** — cleans the data (removes duplicate dates, forward-fills
   small gaps) and derives two columns commonly used as a starting point
   for trading analysis: daily returns and a simple moving average.
3. **Load** — writes the result to a CSV file, or to a table in a SQLite
   database if you want to query it with SQL later.

## Why it's structured this way

- **One function per concern** (`extract.py`, `transform.py`, `load.py`)
  so each step can be tested and changed independently, and so adding a
  new source/destination/indicator later means adding one function
  rather than editing a monolith.
- **Plain dict config** (`config.yaml`) instead of a class-based job
  system — three fixed pipeline stages don't need a plugin architecture;
  that would be speculative complexity for a tool this size.
- **CSV extract path has no network dependency**, so the pipeline and its
  tests run anywhere without hitting a live API; `yfinance` is imported
  lazily and only required if you actually select the "yahoo" source.

## Project layout

```
ETL-Tool/
├── config.yaml          # describes one ETL job: extract -> transform -> load
├── main.py              # CLI entry point
├── requirements.txt
├── etl/
│   ├── extract.py       # extract_from_csv / extract_from_yahoo
│   ├── transform.py     # clean / add_daily_returns / add_moving_average
│   ├── load.py          # load_to_csv / load_to_sqlite
│   └── pipeline.py       # run_pipeline(config) wires the three steps together
├── data/
│   ├── raw/             # sample input CSV lives here
│   └── processed/       # pipeline output is written here
└── tests/
    └── test_etl.py
```

## Usage

```bash
cd Side-projects/ETL-Tool
pip install -r requirements.txt

# Run with the bundled sample data (config.yaml -> data/raw/sample_prices.csv)
python main.py

# Run with a different config (e.g. pointing at live Yahoo Finance data)
python main.py --config my_config.yaml
```

To pull live data instead of the sample CSV, edit `config.yaml`'s
`extract` section to:

```yaml
extract:
  source: yahoo
  ticker: AAPL
  start: "2023-01-01"
  end: "2023-12-31"
```

## Tests

```bash
pytest tests/
```

All tests run against synthetic/temp-file data — no network access
required.
