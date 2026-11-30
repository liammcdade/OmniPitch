# ui/main_window.py - Main Window with Table View and Chart Generation

**Purpose**: The primary UI window for loading CSV data, viewing it in a table, and generating bar charts. This is the window shown when the user clicks "View CSV Data" from the HomeScreen.

**Class**: `MainWindow(QMainWindow)`

**Core Attributes**:
- `self._dataframe: pl.DataFrame | None` - The loaded Polars DataFrame (None initially)
- `self.model: PandasModel` - Table model bridging Polars DataFrame → QTableView
- `self.table_view: QTableView` - Table display with alternating row colors
- `self.summary_label: QLabel` - Shows row/column summary or error messages
- `self.open_button: QPushButton` - "Open CSV…" button
- `self.chart_button: QPushButton` - "Bar Chart" button

**Data Loading**: `_on_open_clicked()`
1. Opens `QFileDialog.getOpenFileName()` to select a CSV
2. Reads the file with `pl.read_csv(path)`
3. Stores the full DataFrame in `self._dataframe`
4. Calls `self.model.setDataframe(df)` to update the table view
5. Renders summary via `self._render_summary(df)`
6. Catches exceptions and shows error via `self._show_error(exc)`

**CSV View**: `_show_csv_view()`
- Displays row count, column count, and first 10 column names in a `QMessageBox.information()`

**Chart Generation**: `_on_generate_chart()` (the main chart workflow, ~80 lines)
This is the central chart orchestration method. Step-by-step:

1. **Validate data**: If `self._dataframe is None`, show error and return
2. **Choose graph type**: Opens `GraphTypeDialog` - only "Bar Chart" is supported; others show error
3. **Pick X and Y axes**: Opens `AxisSelectDialog` with the loaded CSV columns
   - User selects X column(s), Y column(s), aggregation function (sum/count/mean/min/max), and side labels (home/away)
   - Returns `AxisSelection` dataclass with: `x_columns`, `y_columns`, `x_label`, `y_label`, `agg`, `side_labels`
4. **Build long table**: Calls `core.roles.build_long_table()` with the selected parameters
   - This melts the data into a long format suitable for aggregation
   - Supports "mix two" home/away mode when both X and Y have 2 columns
5. **Aggregate Y by X**: Calls `core.roles.aggregate()` with the long table and aggregation function
   - Result is a grouped DataFrame sorted by X
6. **Check for empty data**: If the grouped result is empty, show error and return
7. **Draw bar chart**: Calls `ui.graphs.graph_generic.plot_bar()` with:
   - X values from the grouped result
   - Y values from the grouped result
   - Labels and title from the axis selection
8. **Show chart**: `plt.show()` to display the matplotlib figure

**Column Detection**: `_detect_columns(df)`
- Auto-detects `HomeTeam`, `AwayTeam`, `Home Goals`, `Away Goals` columns
- Uses a mapping of lowercased column names to actual names (`col_names = {c.lower(): c for c in df.columns}`)
- Defines `key_terms` dict mapping roles to lists of possible column name variants:
  - `home_team`: ["home", "hometeam", "home_team", "home team"]
  - `away_team`: ["away", "awayteam", "away_team", "away team"]
  - `home_goals`: ["goals", "hg", "home_goals", ... , "fthg"]
  - `away_goals`: ["goals", "ag", "away_goals", ... , "ftag"]
- Iterates through key terms, finds first match for each role
- Returns dict mapping role → actual column name, or `None` if any role unmatched
- Falls back to `_select_columns_manual(df)` for user-guided column selection

**Manual Column Selection**: `_select_columns_manual(df)`
- Shows `QInputDialog.getItem()` for each of the 4 required roles
- Presents the user with the available column names to choose from
- Verifies all 4 selected columns exist in the CSV
- Returns dict mapping role → selected column name, or `None` if user cancels

**Rendering**: `_render_summary(df)`
- Shows `"{row_count:,} rows, {col_count} columns"` in the summary label

**Error Handling**: `_show_error(exc: Exception)`
- Sets summary label to `⚠ Failed to read file: {exc}`
- Clears the model (`self.model.setDataframe(None)`)
- Clears table selection (`self.table_view.clearSelection()`)

**Standalone Entry**: `main() -> int`
- Standalone entry point that shows the CSV + chart main window
- Can be run directly: `python -c "from ui.main_window import main; main()"`
- Creates QApplication, MainWindow, shows it, returns app.exec()

**Imports** (comprehensive - this is the most import-heavy file in the project):

**Standard library**:
- `from __future__ import annotations`

**Third-party**:
- `import polars as pl` - Data loading and processing
- `import matplotlib` + `matplotlib.use("QtAgg")` - Sets QtAgg backend for embedding in PySide6
- `import matplotlib.pyplot as plt` - Plotting

**PySide6**:
- `from PySide6.QtCore import QAbstractTableModel, Qt` - Table model base class and alignment constant
- `from PySide6.QtWidgets import`:
  - `QFileDialog` - File open dialog
  - `QLabel` - Text display
  - `QMainWindow` - Base main window class
  - `QPushButton` - Push buttons
  - `QTableView` - Table display view
  - `QVBoxLayout` - Vertical layout
  - `QWidget` - Base widget
  - `QMessageBox` - Message popups
  - `QInputDialog` - Column selection dialogs

**Project-local**:
- `from core.roles import build_long_table, aggregate` - Core data transformation
- `from ui.dialogs.graph_type_dialog import GraphTypeDialog` - Graph type selector
- `from ui.dialogs.axis_select_dialog import AxisSelectDialog` - Axis/column selection dialog
- `from ui.graphs.graph_generic import plot_bar` - Generic bar chart generator

**Design Notes**:
- **Core/UI boundary**: Imports from `core/` (no Qt) and `ui/` (Qt-only) - proper separation
- **Lazy chart imports**: `plot_bar` is imported at top level since it's a pure matplotlib function with no Qt dependency
- **matplotlib backend**: `matplotlib.use("QtAgg")` at module level ensures the Qt backend is active when `plt.show()` is called
- **Flow orchestration**: This file is the "conductor" - it gathers user choices, calls core functions for data transformation, then hands off to matplotlib for rendering
- **Side label handling**: The `side_labels` from the axis dialog are passed to `build_long_table()` which uses them to label the home/away rows in the long table
- **Error handling pattern**: Try/except with `# noqa: BLE001` comments around each external call (file I/O, data processing, plotting)
- **Single responsibility**: Each method does one thing (loading, summarizing, detecting columns, selecting manually, rendering, showing error, generating charts)