# ui/widgets/chart_grid.py - Responsive Chart Grid Window

**Purpose**: Displays multiple matplotlib figures in a responsive grid layout within a PySide6 widget. Wraps figures in a scrollable grid with individual cards, title bars, and responsive font sizing.

**Type Alias**: `Chart = Tuple[str, Figure]` - (title, matplotlib Figure)

**Key Function**: `make_responsive(canvas, base_font=11.0, ref_size=(800, 600))`
- **Purpose**: Embed matplotlib figure rescaling for Qt widgets
- **Mechanism**:
  1. Enables `fig.set_constrained_layout(True)` on the figure to prevent title/label overlap
  2. Defines inner `apply()` function that:
     - Gets canvas width/height
     - Computes scale: `scale = min(w / ref_w, h / ref_h)`
     - Sets font size: `size = max(7.0, base_font * scale)`
     - Iterates through all artists in each axis (title, x-label, y-label, xticklabels, yticklabels, texts) and sets their font size to `size`
     - Calls `fig.canvas.draw_idle()` to redraw
  3. Calls `apply()` once on init
  4. Connects canvas `resize_event` to lambda that calls `apply()` - enables responsive resizing when user drags window edges
  5. Wraps `canvas.resizeEvent` to call `apply()` after the original resize event

**Class**: `ChartGridWindow(charts, parent=None)`
- **Inherits**: `QWidget`
- **Purpose**: Display multiple matplotlib figures in a responsive grid

**Constructor Workflow**:
1. Sets window title "OmniPitch - Charts" and resize to 1200×800
2. Creates QVBoxLayout with 12px margins and 12px spacing
3. Creates QScrollArea with `setWidgetResizable(True)` and transparent background stylesheet
4. Creates container QWidget with expanding size policy and #fafafa background
5. Creates QGridLayout on container with 16px spacing and 8px margins
6. Determines grid dimensions:
   - If `n == 0` charts: cols=1, rows=1, adds empty "No charts to display." label
   - Else: `cols = ceil(sqrt(n))`, `rows = ceil(n / cols)` - roughly square grid
7. Iterates through `(title, fig)` pairs from `charts` sequence:
   - Creates card QWidget with white background, 1px solid #ddd border, 8px border-radius
   - Creates QVBoxLayout on card with 10px margins, 8px spacing
   - Adds title QLabel (centered, bold, #2c3e50, 14px, bottom border)
   - Creates FigureCanvas widget from the matplotlib figure
   - Sets minimum size 400×300, expanding size policy
   - Calls `make_responsive(canvas)` for responsive font scaling
   - Adds canvas to card layout with stretch=1
   - Adds card to grid at position `(row, col)`
8. After all charts added:
   - Sets column stretch factors: all columns get stretch=1
   - Sets row stretch factors: all rows get stretch=1
   - If n==0, the empty label is already in the grid

**Design Notes**:
- **Responsive font scaling**: The `make_responsive()` function is the core innovation - as the user resizes the window, font sizes scale proportionally so small charts remain readable and large charts don't have tiny text
- **Grid layout**: Uses `math.ceil(math.sqrt(n))` for columns, ensuring approximately square grids (2×2 for 4 charts, 3×3 for 9, etc.)
- **Card style**: Each figure is enclosed in a card-like widget with subtle border and padding
- **Scroll area**: Essential for cases where many charts are generated (scrollable if n > cols × rows)
- **No standalone main()**: This widget is always created parented to another window (typically `ChartWindow` from `charts_window.py`)
- **FigureCanvasQTAgg**: Uses matplotlib's QtAgg backend canvas so figures can be embedded in PySide6 without needing `plt.show()`

**Imports** (comprehensive):

**Standard library**:
- `from __future__ import annotations`
- `from math import ceil, sqrt`
- `from typing import Sequence, Tuple`

**Third-party**:
- `import matplotlib` + `matplotlib.use("QtAgg", force=True)` - Forces QtAgg backend at module level (critical for PySide6 embedding)
- `from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas` - Qt-compatible canvas
- `from matplotlib.figure import Figure` - Base figure class

**PySide6**:
- `from PySide6.QtCore import Qt` - Alignment constant
- `from PySide6.QtWidgets import`:
  - `QGridLayout, QGridLayout` - Grid layout manager
  - `QLabel, QScrollArea` - Display and scrolling
  - `QSizePolicy` - Widget resize behavior
  - `QVBoxLayout, QHBoxLayout` - Vertical/horizontal layouts
  - `QWidget` - Base widget

**Project-local**: None (this is the only widget in the widgets/ folder)

**Design Notes on Qt Backend**: The `matplotlib.use("QtAgg", force=True)` at module level is critical - without it, matplotlib would try to use a different backend and the figures wouldn't render in PySide6 windows. This is the same pattern used in `main_window.py` and differs from the `pyproject.toml` which only lists polars and PySide6 as dependencies.

**Flow Connection**: 
- `charts_window.py` creates `ChartGridWindow(charts, self)` 
- The grid window is shown as a child/panel within the charts window
- User can scroll, resize, and use the Save as PNG action