"""Wires extract -> transform -> load together from a single config dict.

A plain dict (loaded from YAML) is used instead of a class hierarchy of
"job" objects because the pipeline only has three fixed steps today;
introducing a plugin/registry system now would be speculative complexity
for a tool this size.
"""

from __future__ import annotations

import logging

from etl.extract import extract
from etl.load import load
from etl.transform import transform

logger = logging.getLogger(__name__)


def run_pipeline(config: dict) -> None:
    """Run one ETL job described by `config`.

    Expected shape (see config.yaml for a concrete example):
        {
          "extract": {"source": "csv", "path": "..."},
          "transform": {"sma_window": 20},
          "load": {"destination": "csv", "path": "..."},
        }
    """
    extract_cfg = config["extract"]
    transform_cfg = config.get("transform", {})
    load_cfg = config["load"]

    logger.info("Extracting data (source=%s)", extract_cfg.get("source"))
    raw_df = extract(**extract_cfg)

    logger.info("Transforming data (%d raw rows)", len(raw_df))
    clean_df = transform(raw_df, **transform_cfg)

    logger.info("Loading data (destination=%s)", load_cfg.get("destination"))
    output_path = load(clean_df, **load_cfg)

    logger.info("Done. %d rows written to %s", len(clean_df), output_path)
