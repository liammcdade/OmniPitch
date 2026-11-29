# OmniPitch

> **Local-first desktop sports data analysis application**  
> Load football/soccer match CSVs, explore the data in a table, and generate bar & pie charts (home vs. away goals, goal distributions, season totals, top goal values, and more).

[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://python.org)
[![PySide6](https://img.shields.io/badge/gui-PySide6-green.svg)](https://qt.io)
[![Polars](https://img.shields.io/badge/data-polars-purple.svg)](https://pola.rs)
[![DuckDB](https://img.shields.io/badge/storage-duckdb-orange.svg)](https://duckdb.org)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-red.svg)](https://pytest.org)

---

## 📖 Overview

**OmniPitch** is a desktop (PySide6) application for analyzing sports match data — primarily football/soccer — from CSV files. It lets you:

1. **Load a CSV** of matches (e.g. columns like `HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`).
2. **View the data** in a scrollable table with row/column summary.
3. **Generate charts**:
   - Season total goals (Home vs. Away)
   - Top-N most likely goal values (home and away)
   - Goal distribution pie charts
   - Season goal-share pie charts
   - Generic bar charts: aggregate any Y column by any X column (sum/count/mean/min/max), including the "mix two" home/away mode where a team is counted whether it played at home or away.

The project is intentionally **core/UI separated**: the `core/` package never imports PySide6, so the data layer can later be migrated to Rust/PyO3 without touching the UI.

---
## 🗂️ Folder Structure — What Every Folder Does

```
OmniPitch/
├── main.py                # Application entry point (runs ui.app.run())
├── pyproject.toml         # Project metadata + build config (setuptools)
├── requirements.txt       # Runtime dependencies (polars, PySide6, duckdb)
├── test_chart.py          # Standalone CSV/polars smoke-test script
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── .gitattributes         # Git attributes
├── core/                  # ─── DATA / LOGIC LAYER (no Qt imports) ───
│   ├── __init__.py        # Package marker (core data-processing module)
│   ├── models.py          # DatasetSummary dataclass (immutable dataset description)
│   ├── ingestion.py       # summarize_csv() — lazy CSV scan → DatasetSummary
│   └── roles.py           # build_long_table() + aggregate() — chart data prep
├── ui/                    # ─── DESKTOP UI LAYER (PySide6) ───
│   ├── __init__.py        # Package marker + an older standalone MainWindow
│   ├── app.py             # run() — launches the home screen
│   ├── homescreen.py      # Welcome window: View CSV Data / Generate Charts
│   ├── main_window.py     # CSV table viewer + bar-chart generator
│   ├── charts_window.py   # Charts window: loads CSV → 4-chart grid
│   ├── dialogs/           #   Modal dialogs
│   │   ├── __init__.py
│   │   ├── axis_select_dialog.py   # Pick X/Y axes, aggregation, side labels
│   │   └── graph_type_dialog.py    # Pick graph type (Bar/Pie/Line/Scatter)
│   ├── graphs/            #   Matplotlib chart generators
│   │   ├── GraphHome.py          # Re-exports graph_bar + graph_pie
│   │   ├── graph_bar.py          # Season totals, top-goals, column detection
│   │   ├── graph_generic.py      # Generic bar chart (X by Y)
│   │   └── graph_pie.py          # Goal-distribution & season-share pies
│   └── widgets/           #   Reusable Qt widgets
│       ├── __init__.py
│       └── chart_grid.py        # Responsive grid of embedded matplotlib figures
└── tests/                 # ─── TESTS (pytest) ───
    ├── test_ingestion.py   # Tests summarize_csv + core-does-not-import-Qt guardrail
    └── test_roles.py       # Tests build_long_table & aggregate (home/away mixing)
```

### Folder-by-folder breakdown

| Folder | Responsibility |
|--------|----------------|
| **`core/`** | Pure data layer. Reads CSVs with Polars, produces lightweight summaries, and melts/aggregates match data into long tables for charting. Deliberately free of any GUI imports. |
| **`ui/`** | PySide6 desktop frontend. Windows, dialogs, charts, and widgets. Orchestrates `core` to turn CSV data into visual output. |
| **`ui/dialogs/`** | Modal dialogs: axis selection (X/Y columns, aggregation function, home/away side labels) and graph-type selection. |
| **`ui/graphs/`** | Matplotlib figure builders: bar charts (season totals, top goals, generic X-by-Y) and pie charts (goal distribution, season goal share). Includes shared column auto-detection. |
| **`ui/widgets/`** | Reusable Qt widgets: `ChartGridWindow` displays many matplotlib figures in a responsive, scrollable grid. |
## ✅ What Works

| Area | Status | Details |
|------|--------|---------|
| **CSV loading** | ✅ | Load any match CSV via file dialog; displayed in a `QTableView` with row/column counts. |
| **Column auto-detection** | ✅ | Automatically detects `HomeTeam`/`AwayTeam`/`HomeGoals`/`AwayGoals` columns using common name variants (FTHG/FTAG, HG/AG, etc.). Falls back to a manual column picker if detection fails. |
| **Home/away mixing** | ✅ | `build_long_table()` supports "mix two" mode: pair X + pair Y (e.g. HomeTeam+AwayTeam vs FTHG+FTAG) so a team is counted whether it played home or away. |
| **Aggregations** | ✅ | `sum`, `count`, `mean`, `min`, `max` over any Y column grouped by X. |
| **Bar charts** | ✅ | Season total home vs. away, top-N goal values, and generic X-by-Y bar charts with value labels. |
| **Pie charts** | ✅ | Home/away goal distribution pies and season goal-share pie. |
| **Chart grid** | ✅ | `ChartGridWindow` renders multiple matplotlib figures in a responsive, scrollable grid that resizes with the window. |
| **Tests** | ✅ | pytest suite covers ingestion summary and the roles/aggregation logic (including the ManCity/Arsenal/Liverpool home-away example). |
| **Core/UI separation** | ✅ | `core` has zero PySide6 imports (enforced by a guardrail test). |

### Example CSV format the app expects

```csv
HomeTeam,AwayTeam,FTHG,FTAG
ManCity,Liverpool,3,1
Arsenal,Tottenham,2,0
ManCity,Arsenal,1,1
Liverpool,Tottenham,2,1
```

The detector also recognizes `HG`/`AG`, `home_goals`/`away_goals`, `ft_home`/`ft_away`, etc.

---


---
## ⚠️ What Needs Improvement

### High priority
1. **Package naming (`__init__.py` vs `init.py`)** — The package markers are named `init.py` (`core/init.py`, `ui/init.py`, `ui/dialogs/init.py`) instead of `__init__.py`. Python won't treat these as proper packages, which breaks relative imports (e.g. `from .models import ...` in `core/ingestion.py`) in many install contexts. Rename them to `__init__.py`.
2. **Confusing / duplicate entry points** — There are several "main" files (`main.py`, `ui/app.py`, `ui/main_window.py:main`, `ui/init.py:main`) and two different `MainWindow` classes. Consolidate into a single clear entry point.
3. **Project metadata mismatch** — `pyproject.toml` registers the project as `omnich-pitch` with console script `omnich-pitch = "ui.main_window:main"`, but `main.py` calls `ui.app:run`. Fix the name/entry point to match reality.
4. **`graph_type_dialog` offers unimplemented types** — It lists Pie Chart, Line Chart, Scatter Chart, but only **Bar Chart** is actually wired up in `main_window`. Either implement the others or remove them from the list.
5. **Unused dependency** — `duckdb` is listed in `pyproject.toml`/`requirements.txt` but never imported anywhere. Remove it or use it.

### Medium priority
6. **Fake loading progress bar** — `main_window.py` shows a progress bar that counts Python files in the project folder (`**/*.py`) and calls it "files loaded." This is misleading; remove or replace with real loading state.
7. **Inconsistent matplotlib backends** — Mix of `QtAgg` (for embedding) and `Agg` (for file output) across modules; can cause backend conflicts. Standardize on one backend per use case.
8. **`_on_generate_chart` is never wired** — `main_window.py` has a rich chart-generation method (`_on_generate_chart`) but the "Bar Chart" button is connected to `_on_chart_clicked` instead. Connect the right handler.
9. **Window title inconsistency** — The app flips between "OmniPitch" and "OpenPitch" in different windows. Pick one brand.
10. **No example data** — No sample CSV is included, so new users have nothing to test with immediately.

### Low priority / nice-to-have
11. **Packaging** — Comments reference a `src/omnipitch/` layout but the code lives at the repo root. Either move to a `src` layout or update the comments and `pyproject` package discovery.
12. **CI/CD** — No GitHub Actions workflow for running pytest on push/PR.
13. **Persistence / database** — Currently CSV-only in memory. DuckDB is already a dependency; consider caching/querying larger datasets via DuckDB.
14. **Error handling** — Mostly `QMessageBox` pop-ups; consider logging + graceful degradation.
15. **Documentation** — No docstrings on many UI methods; add usage examples.

## 🧪 Running the Tests

```bash
pip install pytest
pytest tests/
```

The test suite verifies:
- `summarize_csv` correctly reports row count and column names.
- `core` never imports PySide6 (architecture guardrail).
- `build_long_table` correctly mixes home/away rows (6 rows from 3 matches).
- `aggregate` computes correct sums per team (ManCity 4, Arsenal 4, Liverpool 2).
- All five aggregations (`sum`, `count`, `mean`, `min`, `max`) are supported.

---

## 📊 Project Score: 640 / 1000

| Category | Score /200 | Notes |
|----------|-----------|-------|
| **Functionality** | 150/200 | CSV load, table view, bar + pie charts, column detection, home/away mixing all work. Held back by duplicate entry points, unimplemented dialog options, and a never-wired chart handler. |
| **Code quality** | 110/200 | Clean separation of core/UI, typed functions, dataclasses, and tests are good. Held back by `init.py` vs `__init__.py`, fake progress bar, unused dependencies, and inconsistent backends/titles. |
| **Architecture** | 130/200 | Strong core/UI separation with a guardrail test; modular graph/dialog/widget structure. Held back by package naming and scattered entry points. |
| **Testing** | 110/200 | pytest suite covers the most important logic, including the tricky home/away join. No UI tests and no CI integration. |
| **Documentation / UX** | 140/200 | Clear purpose, usable UI, helpful auto-detection + manual fallback. Held back by no example data, no docs, and confusing naming (Omni vs OpenPitch). |
| **Total** | **640 / 1000** | |

**Verdict:** A solid, functional MVP with a well-thought-out data layer and good charting. With the package naming, entry-point consolidation, and dialog cleanup fixed, this could easily reach 800+.

---

## 🤝 Contributing

1. Fork the repo and create a feature branch.
2. Rename `init.py` → `__init__.py` in all package directories.
3. Add tests for any new chart type or aggregation.
4. Run `pytest tests/` before opening a PR.
5. Open a pull request describing the change.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) if added, otherwise default all rights reserved.

---

*Built with [Polars](https://pola.rs), [PySide6](https://www.qt.io/qt-for-python), [Matplotlib](https://matplotlib.org), and [DuckDB](https://duckdb.org) (declared dependency).*