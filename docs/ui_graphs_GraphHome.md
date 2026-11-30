# ui/graphs/GraphHome.py - Re-export Module for Graph Functions

**Purpose**: Re-exports the chart generation functions from `graph_bar.py` and `graph_pie.py` with renamed imports to avoid namespace conflicts. Provides a unified API for accessing all chart functions.

**Import Re-exports**:
From `graph_bar.py`:
- `detect_columns as detect_columns_bar` - Column auto-detection for bar charts
- `plot_season_totals` - Season total home vs. away goals bar chart
- `plot_top_goals` - Top N most likely goal values bar chart

From `graph_pie.py`:
- `detect_columns as detect_columns_pie` - Column auto-detection for pie charts
- `plot_goal_distribution_pie` - Home/away goal distribution pie charts
- `plot_season_summary_pie` - Season goal-share pie chart

**__all__** (module export list):
- `"detect_columns_bar"`
- `"plot_season_totals"`
- `"plot_top_goals"`
- `"detect_columns_pie"`
- `"plot_goal_distribution_pie"`
- `"plot_season_summary_pie"`

**Usage**:
- Intended for use by other modules that need access to the chart functions without dealing with the graph_bar/graph_pie namespace directly
- `charts_window.py` imports from this module indirectly via its own direct imports from graph_bar.py and graph_pie.py
- The re-export pattern allows flexible importing: `from ui.graphs.GraphHome import detect_columns_bar, plot_season_totals, etc.`

**Design Notes**:
- Created to consolidate the scattered imports across the codebase
- The dual `detect_columns` (bar vs pie) exist as separate aliases since the underlying functions are identical but conceptually belong to different chart families
- No additional logic - purely an import/re-export layer
- Sits at `ui/graphs/GraphHome.py` level (note the capital H in "Home" vs `graph_home` naming convention)

**Imports**:
- `from __future__ import annotations`
- `.graph_bar import (...)` - Relative imports within the ui.graphs package
- `.graph_pie import (...)` - Relative imports within the ui.graphs package

**Location**: `ui/graphs/GraphHome.py` - Sits alongside `graph_bar.py`, `graph_pie.py`, `graph_generic.py` in the graphs subpackage.