# ui/graphs/graph_generic.py - Generic Bar Chart

**Purpose**: Provides `plot_bar()` - a generic bar chart function that can display any X column aggregated by any Y column with any aggregation function.

**Function**: `plot_bar(x_values, y_values, x_label="X", y_label="Y", title=None) -> object`
- **Returns**: A matplotlib Figure instance
- **Caller responsibility**: Show/close the figure with the Qt backend active

**Process**:
1. Creates figure with `fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)`
2. Converts x_values to strings: `x_str = [str(v) for v in x_values]`
3. Converts y_values to floats, treating None as 0: `y_num = [float(v if v is not None else 0) for v in y_values]`
4. Creates bar chart: `bars = ax.bar(x_str, y_num, color="#3498db", edgecolor="#2980b9")`
5. Sets labels: `ax.set_xlabel(x_label)`, `ax.set_ylabel(y_label)`
6. Sets title: `ax.set_title(title or f"{y_label} by {x_label}", fontsize=12, fontweight="bold")`
7. Adds horizontal grid: `ax.grid(axis="y", alpha=0.3)`
8. Rotates x-tick labels 45° right-aligned: `plt.setp(ax.get_xticklabels(), rotation=45, ha="right")`
9. Annotates each bar with its value on top:
   - `ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{val:g}", ha="center", va="bottom", fontsize=9)`
10. Sets y-axis limit: `ax.set_ylim(0, max(y_num) * 1.25)` if y_num is non-empty
11. Returns the figure

**Design Notes**:
- **Simplicity**: Minimal functionality - just a basic bar chart with value annotations
- **No aggregation**: The caller is responsible for pre-aggregating the data (e.g., using `core.roles.aggregate()`) before passing to this function
- **Font scaling**: Uses `constrained_layout=True` to prevent overlap, but does NOT include the responsive font scaling that `chart_grid.py`'s `make_responsive()` provides
- **Color scheme**: Fixed blue bars with dark blue edges (`#3498db`, `#2980b9`)
- **Purpose**: Meant for quick generic bar charts; the more specialized functions in `graph_bar.py` (season totals, top goals) have richer formatting (percentages, suptitles, etc.)

**Imports**:
- `from __future__ import annotations`
- `from typing import Sequence`
- `import matplotlib.pyplot as plt`

**Usage Context**: Used by `main_window.py._on_generate_chart()` as a fallback/early implementation, and exported via `GraphHome.py` for potential external use.