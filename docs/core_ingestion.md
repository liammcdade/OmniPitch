# core/ingestion.py - CSV Summarization with Lazy Polars

**Purpose**: Provides `summarize_csv()` - reads a CSV file and returns a `DatasetSummary` using Polars' lazy API for efficiency.

**Key Function**: `summarize_csv(path: str | Path) -> DatasetSummary`

**How It Works**:
1. Validates the file exists using `pathlib.Path.is_file()`, raises `FileNotFoundError` if missing
2. Uses `pl.scan_csv(p)` to create a LazyFrame - this does NOT materialize the data
3. Inspects schema via `lf.collect_schema()` without full materialization
4. Gets row count via `lf.select(pl.len()).collect().item()` - lazy aggregation
5. Constructs and returns `DatasetSummary(path, row_count, column_names)`

**Lazy Evaluation Benefits**:
- Schema inspection and row counting happen without reading all rows into memory
- Critical for large CSV files where full materialization would be expensive
- Only when data is actually needed does Polars materialize

**Imports**:
- `from __future__ import annotations` - Postponed evaluation
- `from pathlib import Path` - File path operations
- `import polars as pl` - Dataframe library (core dependency)
- `from .models import DatasetSummary` - Reuses the immutable summary dataclass

**Design Notes**:
- Single responsibility: read CSV + produce summary
- No Qt imports - architecture guardrail compliance
- Uses `Path` type hint via `str | Path` (Python 3.10+ style, enabled by `from __future__ import annotations`)