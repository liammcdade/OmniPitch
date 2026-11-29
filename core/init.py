"""Core data processing module for OmniPitch.
All data ingestion, cleaning, and calculations happen here.
Zero imports from UI modules — this ensures Rust/PyO3 migration is painless.
"""

from typing import List, Tuple
import polars as pl


# Shared type definitions
ColumnSpec = Tuple[str, str]  # (column_name, dtype hint)


def read_csv_file(file_path: str) -> Tuple[int, List[str]]:
    """Read a CSV file and return row count and column names.

    Args:
        file_path: Path to the CSV file.

    Returns:
        Tuple of (row_count, column_names).
    """
    df = pl.read_csv(file_path)
    return len(df), df.columns