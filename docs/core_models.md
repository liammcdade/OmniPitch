# core/models.py - DatasetSummary Immutable Dataclass

**Purpose**: Defines the `DatasetSummary` dataclass, a plain, immutable, UI-agnostic description of a loaded dataset.

**Key Features**:
- `@dataclass(frozen=True, slots=True)` - Immutable, memory-efficient dataclass
- Three fields:
  - `path: Path` - Path to the source CSV file
  - `row_count: int` - Number of rows in the dataset
  - `column_names: tuple[str, ...]` - Column name tuple

**Usage**:
- Returned by `core.ingestion.summarize_csv()` to describe a loaded CSV
- UI-agnostic: contains no Qt or GUI references
- Can be serialized, compared, and used as a dict key due to `frozen=True` and `slots=True`

**Imports**:
- `from __future__ import annotations` - Postponed evaluation of annotations
- `from dataclasses import dataclass`
- `from pathlib import Path`

**Design Notes**:
- `frozen=True` prevents mutation after creation
- `slots=True` reduces memory overhead and enforces fixed attribute set
- Placed in `core/` (not `ui/`) to keep it completely GUI-free