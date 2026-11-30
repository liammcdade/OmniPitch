# ui/app.py - Application Entry Point

**Purpose**: Single entry point that launches the HomeScreen (main window).

**Key Function**: `run() -> int`
- Returns the exit code from the Qt application event loop
- Called by `main.py` as `from ui.app import run; raise SystemExit(run())`

**Imports**:
- `from __future__ import annotations` - Postponed evaluation
- `import sys` - For sys.argv passed to QApplication
- `from PySide6.QtWidgets import QApplication` - Qt application wrapper
- `from .homescreen import main` - Imports the main() function from homescreen.py

**Execution Flow**:
1. `ui.app.run()` is called
2. Imports `HomeScreen.main()` from `ui.homescreen`
3. `main()` creates QApplication, HomeScreen window, shows it, and starts `app.exec()`
4. Exit code is propagated back to `main.py`

**Design Notes**:
- Minimal file: just glues `ui.homescreen.main()` into an entry point
- Follows the single-entry-point principle: `python main.py` or `omnipitch` console script both resolve to this function
- No direct data processing - delegates to homescreen for UI setup