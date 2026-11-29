# OmniPitch

> **Local-first desktop sports data analysis application**  
> Load football/soccer match CSVs, explore the data in a table, and generate bar & pie charts (home vs. away goals, goal distributions, season totals, top goal values, and more).

[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://python.org)
[![PySide6](https://img.shields.io/badge/gui-PySide6-green.svg)](https://qt.io)
[![Polars](https://img.shields.io/badge/data-polars-purple.svg)](https://pola.rs)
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

## 🚀 Quick Start

### Install

```bash
# Clone the repo
git clone https://github.com/liammcdade/OmniPitch.git
cd OmniPitch

# Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # macOS / Linux

# Install dependencies
pip install -e .
```

### Run the app

```bash
# Option 1: via the repo-root entry point
python main.py

# Option 2: via the registered console script (after `pip install -e .`)
omnipitch
```

Both launch the **HomeScreen**, where you can choose *View CSV Data* or *Generate Charts*.

### Try it with the included sample data

A sample match CSV is included at `data/sample_matches.csv` (8 Premier League-style matches with columns `HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`). Open it from the app and then generate charts — everything should work out of the box, no extra files needed.

---
## 🗂️ Folder Structure — What Every Folder Does

```
OmniPitch/
├── main.py                # Application entry point (runs ui.app.run())
├── pyproject.toml         # Project metadata + build config (setuptools)
├── requirements.txt       # Runtime dependencies (polars, PySide6)
├── test_chart.py          # Standalone CSV/polars smoke-test script
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── .gitattributes         # Git attributes
├── data/                  # ─── SAMPLE DATA ───
│   └── sample_matches.csv # 8 sample matches to test with immediately
├── core/                  # ─── DATA / LOGIC LAYER (no Qt imports) ───
│   ├── __init__.py        # Package marker (core data-processing module)
│   ├── models.py          # DatasetSummary dataclass (immutable dataset description)
│   ├── ingestion.py       # summarize_csv() — lazy CSV scan → DatasetSummary
│   └── roles.py           # build_long_table() + aggregate() — chart data prep
├── ui/                    # ─── DESKTOP UI LAYER (PySide6) ───
│   ├── __init__.py        # Package marker
│   ├── app.py             # run() — launches the home screen
│   ├── homescreen.py      # Welcome window: View CSV Data / Generate Charts
│   ├── main_window.py     # CSV table viewer + bar-chart generator
│   ├── charts_window.py   # Charts window: loads CSV → 4-chart grid
│   ├── dialogs/           #   Modal dialogs
│   │   ├── __init__.py
│   │   ├── axis_select_dialog.py   # Pick X/Y axes, aggregation, side labels
│   │   └── graph_type_dialog.py    # Pick graph type (Bar Chart)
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
| **`data/`** | Sample CSV files for immediate testing (`data/sample_matches.csv`). |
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
| **Single entry point** | ✅ | `python main.py` / `omnipitch` console script → `ui.app:run()` → `HomeScreen`. |
| **CI** | ✅ | GitHub Actions runs `pytest` on every push/PR to `main`. |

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
1. ✅ **Package naming (`__init__.py` vs `init.py`)** — **RESOLVED.** All package markers are now `__init__.py` (`core/`, `ui/`, `ui/dialogs/`, `ui/widgets/`). Python treats them as proper packages and relative imports (e.g. `from .models import ...` in `core/ingestion.py`) work in install contexts.
2. ✅ **Confusing / duplicate entry points** — **RESOLVED.** There is now a single clear entry point: `python main.py` (or the `omnipitch` console script) → `ui.app:run()` → `HomeScreen`. `main_window.py:main()` remains available as a standalone launcher but is no longer the registered console-script entry point.
3. ✅ **Project metadata mismatch** — **RESOLVED.** `pyproject.toml` now uses `name = "omnipitch"` and console script `omnipitch = "ui.app:run"`, matching `main.py` which calls `ui.app:run`.
4. ✅ **`graph_type_dialog` offers unimplemented types** — **RESOLVED.** The dialog now lists only "Bar Chart" (the only chart type actually wired up). No more dangling Pie/Line/Scatter options.
5. ✅ **Unused dependency** — **RESOLVED.** `duckdb` has been removed from `pyproject.toml` and `requirements.txt` since nothing imports it.

### Medium priority
6. ✅ **Fake loading progress bar** — **RESOLVED.** The misleading "files loaded" progress bar (which counted `**/*.py` files) was removed. CSV load now reports the real row/column count.
7. ✅ **Inconsistent matplotlib backends** — **RESOLVED.** Backend is standardized on `QtAgg` for embedding in PySide6 windows (`main_window.py`, `chart_grid.py` with `matplotlib.use("QtAgg")`). File output uses `fig.savefig()`, which is backend-agnostic.
8. ✅ **`_on_generate_chart` is never wired** — **RESOLVED.** The "Bar Chart" button in `main_window.py` is now connected to `_on_generate_chart` (the rich chart-generation method).
9. ✅ **Window title inconsistency** — **RESOLVED.** All windows use the "OmniPitch" brand (`OmniPitch`, `OmniPitch - Goal Charts`, `OmniPitch - Charts`, `OmniPitch - Sports Data Analysis`). No more "OpenPitch".
10. ✅ **No example data** — **RESOLVED.** `data/sample_matches.csv` (8 matches) is included so new users can test immediately.

### Low priority / nice-to-have
11. ⚠️ **Packaging layout** — Code lives at the repo root (not a `src/` layout). `main.py`'s outdated `src/omnipitch/__main__.py` comment has been corrected, and `pyproject.toml` uses setuptools auto-discovery at the root. Optionally move to `src/omnipitch/` later.
12. ✅ **CI/CD** — **RESOLVED.** `.github/workflows/ci.yml` runs `pytest tests/` on push/PR to `main` (Python 3.12 on Ubuntu).
13. ❌ **Persistence / database** — Currently CSV-only in memory. Future work: cache/query larger datasets via DuckDB or SQLite.
14. ❌ **Error handling** — Mostly `QMessageBox` pop-ups. Future work: add logging + graceful degradation.
15. ❌ **Documentation** — No docstrings on many UI methods. Future work: add docstrings and usage examples.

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

CI runs the same suite on every push/PR via GitHub Actions (`.github/workflows/ci.yml`).

---

## 📊 Project Score: 750 / 1000

| Category | Score /200 | Notes |
|----------|-----------|-------|
| **Functionality** | 170/200 | CSV load, table view, bar + pie charts, column detection, home/away mixing all work. Entry points consolidated, dialog cleaned up, chart handler wired. |
| **Code quality** | 150/200 | Clean core/UI separation, typed functions, dataclasses, and tests. `__init__.py` fixed, fake progress bar and unused dependency removed, backends and titles standardized. |
| **Architecture** | 150/200 | Strong core/UI separation with guardrail test; modular graph/dialog/widget structure; single clear entry point. |
| **Testing** | 130/200 | pytest suite covers ingestion + aggregation logic; CI integration added. No UI tests yet. |
| **Documentation / UX** | 150/200 | Clear purpose, usable UI, example data included, consistent "OmniPitch" branding. Still light on docstrings/usage examples. |
| **Total** | **750 / 1000** | |

**Verdict:** A solid, functional MVP. Remaining work is polish: DuckDB/SQLite persistence, logging, and UI docstrings could push this toward 850+.

---

## 🤝 Contributing

1. Fork the repo and create a feature branch.
2. Make your changes; add tests for any new chart type or aggregation.
3. Run `pytest tests/` before opening a PR.
4. Open a pull request describing the change.

**Note:** Package markers are already `__init__.py` and there is a single entry point (`main.py` / `omnipitch` console script), so you don't need to rename `init.py` or consolidate entry points for new contributions.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) if added, otherwise default all rights reserved.

---

*Built with [Polars](https://pola.rs), [PySide6](https://www.qt.io/qt-for-python), and [Matplotlib](https://matplotlib.org).*