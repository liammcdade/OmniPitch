# OmniPitch Documentation Overview

## Project Structure

```
OmniPitch/
├── main.py                  # Application entry point
├── pyproject.toml           # Project metadata & dependencies
├── requirements.txt         # Runtime dependencies
├── README.md                # High-level overview
├── data/                    # Sample CSV data
│   └── sample_matches.csv   # 8 Premier League-style matches
├── core/                    # DATA / LOGIC LAYER (no Qt imports)
│   ├── __init__.py          # Package marker, type definitions
│   ├── models.py            # DatasetSummary dataclass
│   ├── ingestion.py         # CSV summarization (lazy Polars)
│   └── roles.py             # Data melting & aggregation
├── ui/                      # DESKTOP UI LAYER (PySide6 + Matplotlib)
│   ├── __init__.py          # Package marker
│   ├── app.py               # Launches HomeScreen
│   ├── homescreen.py        # Welcome window
│   ├── main_window.py       # CSV table viewer + bar chart generator
│   ├── charts_window.py     # Charts grid window
│   ├── dialogs/             # Modal dialogs
│   │   ├── __init__.py
│   │   ├── graph_type_dialog.py   # Graph type selector
│   │   └── axis_select_dialog.py # X/Y axis selector
│   ├── graphs/              # Matplotlib chart generators
│   │   ├── __pycache__/
│   │   ├── graph_bar.py         # Season totals, top goals, column detection
│   │   ├── graph_generic.py     # Generic X-by-Y bar chart
│   │   ├── graph_pie.py         # Goal distribution & season-share pies
│   │   └── GraphHome.py         # Re-exports graph_bar + graph_pie
│   └── widgets/             # Reusable Qt widgets
│       ├── __init__.py
│       └── chart_grid.py        # Responsive grid of embedded figures
└── tests/                   # pytest tests
    ├── test_ingestion.py
    └── test_roles.py
```

## Core Design Principles

- **Core/UI Separation**: `core/` never imports PySide6, Qt, or any GUI dependencies. This enables future Rust/PyO3 migration without touching the data layer.
- **Single Entry Point**: `main.py` → `ui.app:run()` → `HomeScreen`. No duplicate entry points.
- **Lazy Evaluation**: CSV scanning uses Polars LazyFrame API to avoid full materialization for large files.
- **Home/Away Mixing**: `build_long_table()` supports "mix two" mode where pair X + pair Y emits two rows per match (home + away), so a team is counted regardless of playing location.

## Data Flow

1. User loads CSV → `main_window.py._on_open_clicked()` reads with `pl.read_csv()` → stores DataFrame → displays in `QTableView`
2. User generates charts → axis selection dialog → `build_long_table()` melts X/Y columns → `aggregate()` groups by X → matplotlib figures rendered
3. Charts can be displayed in `charts_window.py` (4-chart grid) or `main_window.py` (single bar chart)

## Key Types

- `DatasetSummary(path, row_count, column_names)` - Immutable dataclass describing a loaded dataset (core/models.py)
- `AxisSelection(x_columns, y_columns, x_label, y_label, agg, side_labels)` - Result of axis selection dialog (ui/dialogs/axis_select_dialog.py)