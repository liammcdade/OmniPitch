# src/omnipitch/core/ingestion.py
from __future__ import annotations

from pathlib import Path

import polars as pl

from .models import DatasetSummary


def summarize_csv(path: str | Path) -> DatasetSummary:
    """Read a CSV with Polars and return a lightweight summary.

    Uses the LazyFrame API so that schema inspection and row counting
    don't force a full materialization for large files.
    """
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"CSV not found: {p}")

    lf = pl.scan_csv(p)
    schema = lf.collect_schema()
    row_count: int = lf.select(pl.len()).collect().item()

    return DatasetSummary(
        path=p,
        row_count=row_count,
        column_names=tuple(schema.names()),
    )