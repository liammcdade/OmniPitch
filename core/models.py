# src/omnipitch/core/models.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class DatasetSummary:
    """Plain, immutable, UI-agnostic description of a loaded dataset."""
    path: Path
    row_count: int
    column_names: tuple[str, ...]