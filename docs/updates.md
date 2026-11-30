# OmniPitch - Daily Updates

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- **2026-11-30**: Added logo display to HomeScreen (`ui/homescreen.py`). The Glossy OmniPitch CSV Analytics Logo.png now appears centered below the welcome title and scales proportionally as the window resizes (stretch=1, setScaledContents=False).
- **2026-11-30**: Updated Homescreen logo to use absolute path resolution via `BASE_DIR = Path(__file__).resolve().parent.parent` for reliable image loading regardless of working directory.
- **2026-11-29**: Added daily updates documentation system (`docs/updates.md`) with changelog format based on Keep a Changelog.

### Changed
- **2026-11-30**: Refactored `ui/homescreen.py` to import `QPixmap` from `PySide6.QtGui` and use `Path`-based logo path resolution.
- **2026-11-30**: Improved logo scaling behavior - now uses `stretch=1` in the vertical layout and `setScaledContents(False)` to maintain aspect ratio while scaling with window resize.
- **2026-11-29**: Refactored `ui/homescreen.py` to import `QPixmap` from `PySide6.QtGui` and use `Path`-based logo path resolution for reliable image loading.

### Fixed
- **2026-11-30**: Logo now properly loads from the `Logo/` directory using resolved absolute path instead of relative path.

## [0.1.0] - 2026-11-30

### Added
- Initial project setup with core data layer (`core/` package with models, ingestion, roles)
- UI layer (`ui/` package with Homescreen, MainWindow, charts, dialogs, widgets)
- CSV loading and auto-detection of HomeTeam/AwayTeam/Goals columns
- Bar chart generation (season totals, top goal values, generic X-by-Y)
- Pie chart generation (goal distribution, season goal share)
- Home/away mixing support in `build_long_table()`
- Single entry point via `python main.py` or `omnipitch` console script
- pytest test suite covering ingestion and aggregation logic
- GitHub Actions CI configuration
- Project metadata (pyproject.toml, requirements.txt, README)

### Changed
- Standardized package markers to `__init__.py` across all packages
- Removed unused `duckdb` dependency
- Fixed backend standardization (`matplotlib.use("QtAgg")`)
- Unified "OmniPitch" branding across all windows
- Added sample CSV data (`data/sample_matches.csv`)
- Fixed `graph_type_dialog` to only offer "Bar Chart" (wired-up type)
- Removed fake loading progress bar
- Standardized column auto-detection with fallback to manual picker

---
*This file was generated to track daily development updates. See each day's entry for details.*
