# core/__init__.py - Core Package Marker & Type Definitions

**Purpose**: Package initialization for the `core` data-processing module. Defines shared type aliases and re-exports.

**Key Components**:
- `ColumnSpec = Tuple[str, str]` - (column_name, dtype hint) type definition
- No external dependencies beyond standard library and `polars`

**Exposed Symbols**:
- `ColumnSpec` - Type alias for column specifications
- `read_csv_file()` - (imported from `core.ingestion.summarize_csv` behavior)

**Design Notes**:
- Zero imports from UI modules - ensures Rust/PyO3 migration is painless
- Module docstring explicitly states: "Zero imports from UI modules — this ensures Rust/PyO3 migration is painless."