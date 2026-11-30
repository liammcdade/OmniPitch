# ui/charts_window.py - Charts Window with Grid of Figures

**Purpose**: Window shown when user clicks "Generate Charts" from HomeScreen. Loads a CSV and displays 4 different matplotlib charts in a responsive grid.

**Class**: `ChartWindow(QMainWindow)`

**UI Components**:
- `QLabel` - Instruction text ("Please load a CSV file to generate charts")
- `QPushButton "Load CSV File"` - Triggers `_on_load_clicked()`
- `QLabel` - Info label showing match count, total goals, chart count
- Layout: QVBoxLayout with label at top, button, info label, then chart grid added dynamically

**Key Method**: `_on_load_clicked()`
This is the main orchestration method for the charts workflow:

1. **File selection**: Opens `QFileDialog.getOpenFileName()` to select a CSV
2. **Read data**: Imports `polars` locally (`import polars as pl`) and reads the CSV with `pl.read_csv(path)`
3. **Column detection**:
   - Calls `detect_columns(df)` from `ui.graphs.graph_bar` to auto-detect HomeTeam/AwayTeam/HomeGoals/AwayGoals columns
   - If auto-detection fails, falls back to `_select_columns_manual(df)` (same dialog as main_window.py)
4. **Show season totals**: Calls `plot_season_totals(df, close=False)` - generates the home vs. away goals bar chart
5. **Compute total goals**: Sums home + away goals from the detected column map
6. **Build chart list**: Creates 4 figures:
   - `"Season Total Goals"` → `plot_season_totals(df, close=False)`
   - `"Top Goal Values"` → `plot_top_goals(df, close=False)`
   - `"Goal Distribution"` → `plot_goal_distribution_pie(df, close=False)`
   - `"Season Summary"` → `plot_season_summary_pie(df, close=False)`
7. **Open chart grid window**: Creates `ChartGridWindow(charts, self)` with the list of (title, figure) tuples
   - The grid window fills the screen with a responsive layout
   - User can scroll, resize, and save as PNG
8. **Update UI**: 
   - Sets `self.label` to the CSV filename
   - Sets `self.info_label` to `{len(df)} matches • {total_goals:,} total goals • {len(charts)} charts displayed`
   - Calls `_add_action_buttons(charts)` to add Save/PNG and Select CSV buttons at bottom right

**_add_action_buttons(charts)**:
- Clears layout widgets except the label and info_label
- Creates a `button_container` QWidget with QHBoxLayout
- Adds two buttons:
  - **"Save as PNG"** → Triggers `_save_charts_as_png(charts)`
  - **"Select Different CSV"** → Triggers `_on_select_new_csv()` (which calls `_on_load_clicked()` again)
- Buttons are styled and spaced, positioned to the bottom right via `layout.addWidget(button_container, stretch=0)`

**_save_charts_as_png(charts)**:
- Opens `QFileDialog.getSaveFileName()` for PNG save location
- Calculates total width (sum of individual figure widths) and max height (max of individual figure heights)
- Creates a new matplotlib figure with 1 row × N columns (N = number of charts)
- For each chart, copies the figure's axes content into the new subplot
- Sets each subplot's title
- Saves the composite figure as PNG with `fig.savefig(path, dpi=100, bbox_inches="tight")`
- Closes the composite figure with `plt.close(fig)`
- Shows success/failure message box

**_on_select_new_csv()**:
- Simply calls `_on_load_clicked()` to restart the workflow with a new CSV

**_select_columns_manual(df)**:
- Same manual column selection dialog as in `main_window.py` - shows QInputDialog for each of the 4 required roles (home_team, away_team, home_goals, away_goals)
- User picks from available column names
- Validates all 4 columns exist
- Returns dict or None

**Imports** (comprehensive):

**Standard library**:
- `from __future__ import annotations`
- `import sys`
- `from pathlib import Path`

**Third-party**:
- `import matplotlib.pyplot as plt`
- `from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas` - Qt-compatible canvas for embedding matplotlib in PySide6

**PySide6**:
- `from PySide6.QtCore import Qt` - Alignment constant
- `from PySide6.QtWidgets import`:
  - `QApplication, QMainWindow, QWidget` - Base classes
  - `QVBoxLayout, QHBoxLayout` - Layout managers
  - `QLabel, QPushButton` - UI elements
  - `QMessageBox` - Pop-up messages
  - `QFileDialog` - File dialogs
  - `QInputDialog` - Column selection dialogs

**Project-local**:
- `from ui.graphs.graph_bar import plot_season_totals, plot_top_goals, detect_columns` - Bar chart generators and column detection
- `from ui.graphs.graph_pie import plot_goal_distribution_pie, plot_season_summary_pie` - Pie chart generators
- `from ui.widgets.chart_grid import ChartGridWindow` - Grid display widget
- `Chart = Tuple[str, Figure]` - Type alias: (title, matplotlib Figure)

**Design Notes**:
- **4-chart grid**: Always displays exactly 4 charts: season totals, top goals (home/away), goal distribution (home/away pie), and season goal-share pie
- **close=False pattern**: All chart functions are called with `close=False` to keep figures alive for embedding in the Qt grid window (rather than closing for `plt.show()`)
- **Lazy polars import**: `import polars as pl` inside `_on_load_clicked()` to keep the module import light (polars is a heavy dependency)
- **ChartGridWindow reuse**: The grid window is modeless - it stays open while the user can load new CSVs or save PNGs
- **Action buttons**: Distinctive feature - after charts are generated, Save as PNG and Select Different CSV appear at the bottom right, which is not present in the initial load state
- **Responsive sizing**: The chart grid automatically adjusts columns based on sqrt(n) (for 4 charts → 2×2 grid)