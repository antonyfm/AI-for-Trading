"""CLI entry point for the ETL tool.

Usage:
    python main.py                      # run with config.yaml
    python main.py --config other.yaml  # run with a different config file
"""

from __future__ import annotations

import argparse
import logging

import yaml

from etl.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the trading-data ETL pipeline.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the YAML config file describing the extract/transform/load steps.",
    )
    return parser.parse_args()


def main() -> None:
    # INFO level by default so the pipeline's step-by-step logging (see
    # etl/pipeline.py) is visible without extra flags.
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    args = parse_args()
    with open(args.config) as f:
        config = yaml.safe_load(f)

    run_pipeline(config)


if __name__ == "__main__":
    main()
